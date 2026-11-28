from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.models import ServiceType, RequestStatus


class ServiceRequestCreate(BaseModel):
    applicant_name: str = Field(min_length=2, max_length=100)
    applicant_contact: str | None = Field(default=None, max_length=30)
    description: str = Field(min_length=5)
    language: str = Field(default="en", pattern="^(en|ta)$")
    service_type: ServiceType


class ServiceRequestResponse(BaseModel):
    id: int
    reference_number: str
    station_id: int
    created_by: int
    applicant_name: str
    applicant_contact: str | None
    description: str
    language: str = "en"
    service_type: ServiceType
    status: RequestStatus
    created_at: datetime
    updated_at: datetime
    version: int

    model_config = ConfigDict(from_attributes=True)


class CoordinatorDecision(BaseModel):
    expected_version: int = Field(ge=1)
    decision: str
    remarks: str = Field(min_length=3, max_length=2000)

    model_config = ConfigDict(extra="forbid")
