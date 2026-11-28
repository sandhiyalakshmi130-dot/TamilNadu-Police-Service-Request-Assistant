from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_current_staff
from app.models import Staff
from app.schemas.assistant import (
    AssistantDraftRequest,
    AgentRunResponse,
    AgentApprovalDecisionRequest,
)
from app.schemas.knowledge import KnowledgeDocumentResponse, KnowledgeChunkCitation
from app.services.assistant_service import (
    generate_request_draft,
    apply_approved_draft_decision,
)
from app.services.knowledge_service import (
    list_approved_documents,
    search_approved_knowledge,
)

router = APIRouter()


@router.post("/assistant/draft", response_model=AgentRunResponse, status_code=status.HTTP_201_CREATED)
def create_assistant_draft(
    payload: AssistantDraftRequest,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return generate_request_draft(db, payload.request_id, current_staff)


@router.post("/approvals/{run_id}/decision", response_model=AgentRunResponse)
def submit_agent_approval_decision(
    run_id: int,
    payload: AgentApprovalDecisionRequest,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return apply_approved_draft_decision(db, run_id, payload, current_staff)


@router.get("/knowledge/documents", response_model=list[KnowledgeDocumentResponse])
def get_approved_documents(
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return list_approved_documents(db)


@router.get("/knowledge/search", response_model=list[KnowledgeChunkCitation])
def search_knowledge_endpoint(
    q: str = Query(..., min_length=2, description="Search query in English or Tamil"),
    service_type: str | None = Query(default=None),
    limit: int = Query(default=4, ge=1, le=10),
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return search_approved_knowledge(db, query=q, service_type=service_type, limit=limit)
