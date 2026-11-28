from pydantic import BaseModel, ConfigDict

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class StaffProfile(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    station_id: int

    model_config = ConfigDict(from_attributes=True)