import json
import time
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.core.database import Base, engine
from app.models import (
    ServiceRequest,
    Staff,
    StaffRole,
    AuditLog,
    AgentRun,
    AgentRunState,
)
from app.schemas.assistant import AgentApprovalDecisionRequest, AgentRunResponse, ApprovalRecordResponse
from app.services.knowledge_service import get_citations_by_chunk_ids, ensure_knowledge_seeded
from app.agents.workflow import (
    run_agent_workflow,
    resume_agent_workflow,
    CHECKPOINT_STORE,
)


def _ensure_tables(db: Session) -> None:
    try:
        Base.metadata.create_all(bind=engine)
        ensure_knowledge_seeded(db)
        CHECKPOINT_STORE.ensure_table(db)
    except Exception:
        db.rollback()


def _serialize_agent_run(db: Session, run: AgentRun) -> AgentRunResponse:
    missing_fields = json.loads(run.missing_fields_json or "[]")
    chunk_ids = json.loads(run.source_chunk_ids_json or "[]")
    tool_trace = json.loads(run.tool_trace_json or "[]")
    citations = get_citations_by_chunk_ids(db, chunk_ids)

    approval_resp = None
    if run.approval is not None:
        approval_resp = ApprovalRecordResponse.model_validate(run.approval)

    return AgentRunResponse(
        id=run.id,
        request_id=run.request_id,
        station_id=run.station_id,
        triggered_by=run.triggered_by,
        state=run.state.value,
        redacted_input=run.redacted_input,
        summary_draft=run.summary_draft,
        suggested_service_type=draft_type if (draft_type := run.suggested_service_type) else "general_enquiry",
        missing_fields=missing_fields,
        answer_draft=run.answer_draft,
        source_chunk_ids=chunk_ids,
        citations=citations,
        needs_review=run.needs_review,
        tool_trace=tool_trace,
        model_used=run.model_used,
        latency_ms=run.latency_ms,
        request_version_at_draft=run.request_version_at_draft,
        created_at=run.created_at,
        approval=approval_resp,
    )


def generate_request_draft(db: Session, request_id: int, staff: Staff) -> AgentRunResponse:
    _ensure_tables(db)
    req = db.scalar(
        select(ServiceRequest).where(
            ServiceRequest.id == request_id,
            ServiceRequest.station_id == staff.station_id
        )
    )
    if req is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service request not found"
        )

    start_ts = time.perf_counter()
    wf_state = run_agent_workflow(db, request_id=req.id, station_id=staff.station_id)
    elapsed_ms = int((time.perf_counter() - start_ts) * 1000)

    if wf_state.get("error"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=wf_state["error"]
        )

    draft = wf_state["draft_output"]
    minimized = wf_state["minimized_record"]
    thread_id = wf_state.get("thread_id", f"station-{staff.station_id}-req-{req.id}")

    agent_run = AgentRun(
        request_id=req.id,
        station_id=staff.station_id,
        triggered_by=staff.id,
        state=AgentRunState.REVIEW_REQUIRED,
        redacted_input=minimized["redacted_description"],
        summary_draft=draft["summary"],
        suggested_service_type=draft["suggested_service_type"],
        missing_fields_json=json.dumps(draft["missing_fields"], ensure_ascii=False),
        answer_draft=draft["answer"],
        source_chunk_ids_json=json.dumps(draft["source_chunk_ids"]),
        needs_review=draft["needs_review"],
        tool_trace_json=json.dumps(wf_state.get("tool_trace", []), ensure_ascii=False),
        model_used=wf_state.get("model_used", "grounded-sop-engine"),
        latency_ms=elapsed_ms,
        request_version_at_draft=req.version,
    )

    db.add(agent_run)
    db.flush()

    CHECKPOINT_STORE.bind_run_id(db, thread_id=thread_id, run_id=agent_run.id)

    audit = AuditLog(
        staff_id=staff.id,
        request_id=req.id,
        action="assistant_draft_generated",
        details=(
            f"AgentRun #{agent_run.id} (thread={thread_id}) interrupted at REVIEW_REQUIRED checkpoint "
            f"(chunks={draft['source_chunk_ids']}, latency={elapsed_ms}ms, version={req.version})"
        )
    )
    db.add(audit)
    db.commit()
    db.refresh(agent_run)

    return _serialize_agent_run(db, agent_run)


def get_request_drafts(db: Session, request_id: int, staff: Staff) -> list[AgentRunResponse]:
    _ensure_tables(db)
    req = db.scalar(
        select(ServiceRequest).where(
            ServiceRequest.id == request_id,
            ServiceRequest.station_id == staff.station_id
        )
    )
    if req is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service request not found"
        )

    runs = db.scalars(
        select(AgentRun)
        .where(
            AgentRun.request_id == request_id,
            AgentRun.station_id == staff.station_id
        )
        .order_by(AgentRun.created_at.desc())
    ).all()

    return [_serialize_agent_run(db, r) for r in runs]


def apply_approved_draft_decision(
    db: Session,
    run_id: int,
    data: AgentApprovalDecisionRequest,
    staff: Staff
) -> AgentRunResponse:
    _ensure_tables(db)
    if staff.role != StaffRole.COORDINATOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Coordinator access required to review AI drafts"
        )

    run = db.scalar(
        select(AgentRun).where(
            AgentRun.id == run_id,
            AgentRun.station_id == staff.station_id
        )
    )
    if run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent draft run not found"
        )

    if run.state != AgentRunState.REVIEW_REQUIRED or run.approval is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Duplicate approval prevented: This draft run has already been reviewed"
        )

    resumed_state = resume_agent_workflow(
        db=db,
        run=run,
        decision=data.decision,
        expected_version=data.expected_version,
        remarks=data.remarks,
        edited_summary=data.edited_summary,
        edited_answer=data.edited_answer,
        reviewer_id=staff.id,
        reviewer_username=staff.username,
    )

    conflict_err = resumed_state.get("version_conflict_error")
    if conflict_err:
        db.rollback()
        if conflict_err.startswith("NOT_FOUND:"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=conflict_err.split("NOT_FOUND:", 1)[1],
            )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=conflict_err.split("CONFLICT:", 1)[-1],
        )

    db.commit()
    db.refresh(run)

    return _serialize_agent_run(db, run)