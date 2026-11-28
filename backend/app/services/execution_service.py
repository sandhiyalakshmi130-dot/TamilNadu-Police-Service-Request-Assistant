from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models import ServiceRequest, Staff, StaffRole, RequestStatus, AuditLog

def execute_approved_action(db: Session, request_id: int, expected_version: int, staff: Staff):
    if staff.role != StaffRole.COORDINATOR:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Coordinator access required")

    request = db.scalar(
        select(ServiceRequest)
        .where(
            ServiceRequest.id == request_id,
            ServiceRequest.station_id == staff.station_id
        )
        .with_for_update()
    )

    if request is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service request not found")

    if request.version != expected_version:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Request was updated. Refresh and try again.")

    if request.status != RequestStatus.APPROVED:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only approved requests can be executed")

    execution_reference = f"ACK-{uuid4().hex[:12].upper()}"
    previous_status = request.status

    audit = AuditLog(
        staff_id=staff.id,
        request_id=request.id,
        action="approved_action_executed",
        details=f"Synthetic acknowledgement record generated. Reference: {execution_reference}"
    )

    request.status = RequestStatus.COMPLETED
    request.version += 1
    request.updated_at = datetime.now(timezone.utc)

    db.add(audit)

    try:
        db.commit()
        db.refresh(request)
    except Exception:
        db.rollback()
        raise

    return {
        "request": request,
        "execution_reference": execution_reference,
        "previous_status": previous_status.value,
        "current_status": request.status.value
    }