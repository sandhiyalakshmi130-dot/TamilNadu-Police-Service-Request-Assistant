from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_current_staff
from app.models import Staff
from app.schemas.request import (
    ServiceRequestCreate,
    ServiceRequestResponse,
    CoordinatorDecision,
)
from app.schemas.note import RequestNoteCreate, RequestNoteResponse
from app.schemas.execution import ExecutionRequest, ExecutionResponse
from app.schemas.assistant import AgentRunResponse, AuditLogResponse
from app.services.request_service import (
    create_service_request,
    get_station_requests,
    get_station_request,
    get_request_audit_logs,
)
from app.services.note_service import create_request_note, get_request_notes
from app.services.approval_service import submit_coordinator_decision
from app.services.execution_service import execute_approved_action
from app.services.assistant_service import generate_request_draft, get_request_drafts

router = APIRouter()


@router.post("/", response_model=ServiceRequestResponse, status_code=status.HTTP_201_CREATED)
def create_request_endpoint(
    data: ServiceRequestCreate,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return create_service_request(db, data, current_staff)


@router.get("/", response_model=list[ServiceRequestResponse])
def list_requests_endpoint(
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return get_station_requests(db, current_staff)


@router.get("/{request_id}", response_model=ServiceRequestResponse)
def get_request_endpoint(
    request_id: int,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    request = get_station_request(db, request_id, current_staff)
    if request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service request not found",
        )
    return request


@router.post("/{request_id}/notes", response_model=RequestNoteResponse, status_code=status.HTTP_201_CREATED)
def add_note_endpoint(
    request_id: int,
    data: RequestNoteCreate,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    note = create_request_note(db, request_id, data, current_staff)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service request not found",
        )
    return note


@router.get("/{request_id}/notes", response_model=list[RequestNoteResponse])
def list_notes_endpoint(
    request_id: int,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    notes = get_request_notes(db, request_id, current_staff)
    if notes is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service request not found",
        )
    return notes


@router.post("/{request_id}/decision", response_model=ServiceRequestResponse)
def submit_decision_endpoint(
    request_id: int,
    data: CoordinatorDecision,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return submit_coordinator_decision(db, request_id, data, current_staff)


@router.post("/{request_id}/execute", response_model=ExecutionResponse)
def execute_request_endpoint(
    request_id: int,
    data: ExecutionRequest,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return execute_approved_action(db, request_id, data.expected_version, current_staff)


@router.post("/{request_id}/draft", response_model=AgentRunResponse, status_code=status.HTTP_201_CREATED)
def generate_draft_for_request_endpoint(
    request_id: int,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return generate_request_draft(db, request_id, current_staff)


@router.get("/{request_id}/drafts", response_model=list[AgentRunResponse])
def list_drafts_for_request_endpoint(
    request_id: int,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    return get_request_drafts(db, request_id, current_staff)


@router.get("/{request_id}/audit", response_model=list[AuditLogResponse])
def list_audit_logs_for_request_endpoint(
    request_id: int,
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff),
):
    logs = get_request_audit_logs(db, request_id, current_staff)
    if logs is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service request not found",
        )
    return logs
