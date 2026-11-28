import re
import secrets
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import ServiceRequest, Staff, AuditLog
from app.schemas.request import ServiceRequestCreate

TAMIL_UNICODE_RE = re.compile(r"[\u0B80-\u0BFF]")


def detect_language(text: str, explicit_lang: str | None = None) -> str:
    if explicit_lang == "ta" or TAMIL_UNICODE_RE.search(text or ""):
        return "ta"
    return "en"


def create_service_request(db: Session, data: ServiceRequestCreate, staff: Staff):
    reference_number = f"SR-{datetime.now(timezone.utc):%Y%m%d}-{secrets.token_hex(4).upper()}"
    language = detect_language(data.description, getattr(data, "language", "en"))

    request = ServiceRequest(
        reference_number=reference_number,
        station_id=staff.station_id,
        created_by=staff.id,
        applicant_name=data.applicant_name,
        applicant_contact=data.applicant_contact,
        description=data.description,
        language=language,
        service_type=data.service_type
    )

    db.add(request)
    db.flush()

    audit = AuditLog(
        staff_id=staff.id,
        request_id=request.id,
        action="request_created",
        details=f"Request {reference_number} created (language={language}, type={data.service_type.value})"
    )

    db.add(audit)
    db.commit()
    db.refresh(request)

    return request


def get_station_requests(db: Session, staff: Staff):
    statement = (
        select(ServiceRequest)
        .where(ServiceRequest.station_id == staff.station_id)
        .order_by(ServiceRequest.created_at.desc())
    )

    return db.scalars(statement).all()


def get_station_request(db: Session, request_id: int, staff: Staff):
    statement = select(ServiceRequest).where(
        ServiceRequest.id == request_id,
        ServiceRequest.station_id == staff.station_id
    )

    return db.scalar(statement)


def get_request_audit_logs(db: Session, request_id: int, staff: Staff):
    request = get_station_request(db, request_id, staff)
    if request is None:
        return None

    statement = (
        select(AuditLog)
        .where(AuditLog.request_id == request_id)
        .order_by(AuditLog.created_at.desc())
    )
    return db.scalars(statement).all()
