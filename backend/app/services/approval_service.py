
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models import ServiceRequest, Staff, StaffRole, RequestStatus, AuditLog
from app.schemas.request import CoordinatorDecision

def submit_coordinator_decision(db: Session, request_id: int, data: CoordinatorDecision, staff: Staff):
    if staff.role != StaffRole.COORDINATOR:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Coordinator access required")

    if data.decision not in ["approve", "reject", "request_information", "start_review"]:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid decision")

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

    if request.version != data.expected_version:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Request was updated. Refresh and try again.")

    if request.status in [RequestStatus.APPROVED, RequestStatus.COMPLETED, RequestStatus.REJECTED]:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Request is already closed for coordinator decisions")

    status_map = {
        "approve": RequestStatus.APPROVED,
        "reject": RequestStatus.REJECTED,
        "request_information": RequestStatus.NEEDS_INFORMATION,
        "start_review": RequestStatus.UNDER_REVIEW
    }

    previous_status = request.status
    request.status = status_map[data.decision]
    request.version += 1
    request.updated_at = datetime.now(timezone.utc)

    audit = AuditLog(
        staff_id=staff.id,
        request_id=request.id,
        action=f"coordinator_{data.decision}",
        details=f"Status changed from {previous_status.value} to {request.status.value}. Remarks: {data.remarks}"
    )

    db.add(audit)
    db.commit()
    db.refresh(request)

    return request
