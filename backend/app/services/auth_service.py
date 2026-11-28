from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import Staff
from app.core.security import verify_password, create_access_token

def authenticate_staff(db: Session, username: str, password: str):
    statement = select(Staff).where(
        Staff.username == username,
        Staff.is_active == True
    )
    staff = db.scalar(statement)

    if staff is None:
        return None

    if not verify_password(password, staff.password_hash):
        return None

    token = create_access_token({
        "sub": str(staff.id),
        "station_id": staff.station_id,
        "role": staff.role.value
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }