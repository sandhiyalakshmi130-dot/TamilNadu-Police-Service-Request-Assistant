from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models import ServiceRequest, Staff, RequestStatus, ServiceType

def get_dashboard_data(db: Session, staff: Staff):
    total_requests = db.scalar(
        select(func.count(ServiceRequest.id)).where(
            ServiceRequest.station_id == staff.station_id
        )
    ) or 0

    status_results = db.execute(
        select(
            ServiceRequest.status,
            func.count(ServiceRequest.id)
        )
        .where(ServiceRequest.station_id == staff.station_id)
        .group_by(ServiceRequest.status)
    ).all()

    status_map = {
        status.value: count
        for status, count in status_results
    }

    status_counts = [
        {
            "status": status.value,
            "count": status_map.get(status.value, 0)
        }
        for status in RequestStatus
    ]

    service_type_results = db.execute(
        select(
            ServiceRequest.service_type,
            func.count(ServiceRequest.id)
        )
        .where(ServiceRequest.station_id == staff.station_id)
        .group_by(ServiceRequest.service_type)
    ).all()

    service_type_map = {
        service_type.value: count
        for service_type, count in service_type_results
    }

    service_type_counts = [
        {
            "service_type": service_type.value,
            "count": service_type_map.get(service_type.value, 0)
        }
        for service_type in ServiceType
    ]

    recent_requests = db.scalars(
        select(ServiceRequest)
        .where(ServiceRequest.station_id == staff.station_id)
        .order_by(ServiceRequest.created_at.desc())
        .limit(5)
    ).all()

    return {
        "total_requests": total_requests,
        "status_counts": status_counts,
        "service_type_counts": service_type_counts,
        "recent_requests": recent_requests
    }