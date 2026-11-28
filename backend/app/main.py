import sys
from pathlib import Path
from fastapi import FastAPI, Depends
from fastapi.responses import RedirectResponse
import sqlalchemy as sa
from sqlalchemy.orm import Session

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.config import settings
from app.core.database import Base, engine, SessionLocal, get_db
from app.api.auth import router as auth_router
from app.api.requests import router as requests_router
from app.api.assistant import router as assistant_router
from app.api.dependencies import get_current_staff
from app.models import Staff
from app.services.dashboard_service import get_dashboard_data
from app.services.knowledge_service import ensure_knowledge_seeded
from app.schemas.dashboard import DashboardResponse


def ensure_database_schema_ready() -> None:
    try:
        Base.metadata.create_all(bind=engine)
        with engine.begin() as conn:
            inspector = sa.inspect(conn)
            if "service_requests" in inspector.get_table_names():
                cols = {c["name"] for c in inspector.get_columns("service_requests")}
                if "language" not in cols:
                    conn.execute(
                        sa.text(
                            "ALTER TABLE service_requests ADD COLUMN language VARCHAR(10) NOT NULL DEFAULT 'en'"
                        )
                    )
        db = SessionLocal()
        try:
            ensure_knowledge_seeded(db)
            staff_count = db.scalar(sa.select(sa.func.count(Staff.id))) or 0
            if staff_count == 0:
                from database.seed.seed_pilot_data import seed_all_data
                seed_all_data()
        finally:
            db.close()
    except Exception:
        pass


ensure_database_schema_ready()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Internal pilot for administrative service requests and approved knowledge assistance"
)

app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(requests_router, prefix="/requests", tags=["Service Requests"])
app.include_router(assistant_router, tags=["AI Assistant & Approved Knowledge"])


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.app_name
    }


@app.get("/staff/me")
def get_staff_profile(current_staff: Staff = Depends(get_current_staff)):
    return {
        "id": current_staff.id,
        "username": current_staff.username,
        "full_name": current_staff.full_name,
        "role": current_staff.role.value,
        "station_id": current_staff.station_id
    }


@app.get("/dashboard", response_model=DashboardResponse)
def dashboard(
    db: Session = Depends(get_db),
    current_staff: Staff = Depends(get_current_staff)
):
    return get_dashboard_data(db, current_staff)
