from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class RequestNoteCreate(BaseModel):
    note: str = Field(min_length=3, max_length=2000)

class RequestNoteResponse(BaseModel):
    id: int
    request_id: int
    staff_id: int
    note: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)