from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import ServiceRequest, RequestNote, AuditLog, Staff
from app.schemas.note import RequestNoteCreate

def create_request_note(db: Session, request_id: int, data: RequestNoteCreate, staff: Staff):
    request = db.scalar(
        select(ServiceRequest).where(
            ServiceRequest.id == request_id,
            ServiceRequest.station_id == staff.station_id
        )
    )

    if request is None:
        return None

    note = RequestNote(
        request_id=request.id,
        staff_id=staff.id,
        note=data.note
    )

    db.add(note)
    db.flush()

    audit = AuditLog(
        staff_id=staff.id,
        request_id=request.id,
        action="request_note_added",
        details=f"Internal note added to request {request.reference_number}"
    )

    db.add(audit)
    db.commit()
    db.refresh(note)

    return note

def get_request_notes(db: Session, request_id: int, staff: Staff):
    request = db.scalar(
        select(ServiceRequest).where(
            ServiceRequest.id == request_id,
            ServiceRequest.station_id == staff.station_id
        )
    )

    if request is None:
        return None

    return db.scalars(
        select(RequestNote)
        .where(RequestNote.request_id == request_id)
        .order_by(RequestNote.created_at.asc())
    ).all()