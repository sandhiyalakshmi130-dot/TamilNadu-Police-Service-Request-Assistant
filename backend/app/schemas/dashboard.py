from pydantic import BaseModel
from app.schemas.request import ServiceRequestResponse

class StatusCount(BaseModel):
    status: str
    count: int

class ServiceTypeCount(BaseModel):
    service_type: str
    count: int

class DashboardResponse(BaseModel):
    total_requests: int
    status_counts: list[StatusCount]
    service_type_counts: list[ServiceTypeCount]
    recent_requests: list[ServiceRequestResponse]