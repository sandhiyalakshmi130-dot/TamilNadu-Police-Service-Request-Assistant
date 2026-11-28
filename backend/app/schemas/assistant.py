from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.knowledge import KnowledgeChunkCitation


class DraftSchema(BaseModel):
    """
    Strict structured output schema required by Section 04 (Page 5):
    summary, suggested_service_type, missing_fields, answer, source_chunk_ids, needs_review
    """
    summary: str = Field(min_length=5, max_length=2000)
    suggested_service_type: Literal["document_request", "permission_request", "general_enquiry"]
    missing_fields: list[str] = Field(default_factory=list)
    answer: str = Field(min_length=5, max_length=4000)
    source_chunk_ids: list[int] = Field(default_factory=list)
    needs_review: bool = True

    model_config = ConfigDict(extra="forbid")


class AssistantDraftRequest(BaseModel):
    request_id: int = Field(ge=1)

    model_config = ConfigDict(extra="forbid")


class ApprovalRecordResponse(BaseModel):
    id: int
    run_id: int
    request_id: int
    reviewer_id: int
    decision: str
    final_summary: str
    final_answer: str
    remarks: str
    reviewed_version: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AgentRunResponse(BaseModel):
    id: int
    request_id: int
    station_id: int
    triggered_by: int
    state: str
    redacted_input: str
    summary_draft: str
    suggested_service_type: str
    missing_fields: list[str]
    answer_draft: str
    source_chunk_ids: list[int]
    citations: list[KnowledgeChunkCitation] = Field(default_factory=list)
    needs_review: bool
    tool_trace: list[dict] = Field(default_factory=list)
    model_used: str
    latency_ms: int
    request_version_at_draft: int
    created_at: datetime
    approval: ApprovalRecordResponse | None = None


class AgentApprovalDecisionRequest(BaseModel):
    expected_version: int = Field(ge=1)
    decision: Literal["approve", "edit_and_approve", "reject"]
    edited_summary: str | None = Field(default=None, max_length=2000)
    edited_answer: str | None = Field(default=None, max_length=4000)
    remarks: str = Field(min_length=3, max_length=2000)

    model_config = ConfigDict(extra="forbid")


class AuditLogResponse(BaseModel):
    id: int
    staff_id: int | None
    request_id: int | None
    action: str
    details: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
