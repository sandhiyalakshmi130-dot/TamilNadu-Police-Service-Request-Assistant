
from pydantic import BaseModel, Field
from app.schemas.request import ServiceRequestResponse

class ExecutionRequest(BaseModel):
    expected_version: int = Field(ge=1)

class ExecutionResponse(BaseModel):
    request: ServiceRequestResponse
    execution_reference: str
    previous_status: str
    current_status: str
