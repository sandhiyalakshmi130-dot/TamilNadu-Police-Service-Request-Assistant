import enum
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey, Boolean, Integer, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class AgentRunState(str, enum.Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("service_requests.id"), nullable=False, index=True)
    station_id: Mapped[int] = mapped_column(ForeignKey("stations.id"), nullable=False, index=True)
    triggered_by: Mapped[int] = mapped_column(ForeignKey("staff.id"), nullable=False)
    state: Mapped[AgentRunState] = mapped_column(
        Enum(AgentRunState, name="agent_run_state"),
        default=AgentRunState.QUEUED,
        nullable=False
    )
    redacted_input: Mapped[str] = mapped_column(Text, nullable=False)
    summary_draft: Mapped[str] = mapped_column(Text, nullable=False)
    suggested_service_type: Mapped[str] = mapped_column(String(50), nullable=False)
    missing_fields_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    answer_draft: Mapped[str] = mapped_column(Text, nullable=False)
    source_chunk_ids_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    needs_review: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    tool_trace_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    model_used: Mapped[str] = mapped_column(String(100), default="local-fallback", nullable=False)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    request_version_at_draft: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    approval = relationship("ApprovalRecord", back_populates="agent_run", uselist=False)


class ApprovalRecord(Base):
    __tablename__ = "approvals"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("agent_runs.id"), unique=True, nullable=False, index=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("service_requests.id"), nullable=False, index=True)
    reviewer_id: Mapped[int] = mapped_column(ForeignKey("staff.id"), nullable=False)
    decision: Mapped[str] = mapped_column(String(30), nullable=False)  # approve / edit_and_approve / reject
    final_summary: Mapped[str] = mapped_column(Text, nullable=False)
    final_answer: Mapped[str] = mapped_column(Text, nullable=False)
    remarks: Mapped[str] = mapped_column(Text, nullable=False)
    reviewed_version: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    agent_run = relationship("AgentRun", back_populates="approval")
