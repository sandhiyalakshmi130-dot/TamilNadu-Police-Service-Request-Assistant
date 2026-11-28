import glob
import os
import sys
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import settings


def _register_windows_postgres_dll_dirs() -> None:
    """
    On Windows 11 with Smart App Control, psycopg_binary's .pyd C-extension may be blocked.
    Registering the official signed PostgreSQL bin/lib folders allows psycopg's pure-Python
    mode (PSYCOPG_IMPL=python) to load the signed libpq.dll via ctypes.
    """
    if os.name != "nt":
        return
    patterns = [
        r"C:\Program Files\PostgreSQL\*\bin",
        r"C:\Program Files\PostgreSQL\*\lib",
        r"C:\Program Files (x86)\PostgreSQL\*\bin",
    ]
    for pat in patterns:
        for match in sorted(glob.glob(pat), reverse=True):
            if os.path.isdir(match):
                os.environ["PATH"] = match + os.pathsep + os.environ.get("PATH", "")
                if hasattr(os, "add_dll_directory"):
                    try:
                        os.add_dll_directory(match)
                    except Exception:
                        pass


def _purge_psycopg_modules() -> None:
    for mod_name in list(sys.modules.keys()):
        if mod_name == "psycopg" or mod_name.startswith("psycopg.") or mod_name.startswith("psycopg_"):
            sys.modules.pop(mod_name, None)


def _build_engine():
    db_url = settings.database_url

    if db_url.startswith("sqlite"):
        return create_engine(
            db_url,
            connect_args={"check_same_thread": False},
            pool_pre_ping=True,
        )

    # 1. Try standard PostgreSQL driver (psycopg)
    try:
        return create_engine(db_url, pool_pre_ping=True)
    except ImportError:
        pass

    # 2. If Windows Smart App Control blocked psycopg_binary._psycopg, switch to
    #    psycopg's pure-Python implementation (PSYCOPG_IMPL=python) using signed libpq.dll
    try:
        _purge_psycopg_modules()
        _register_windows_postgres_dll_dirs()
        os.environ["PSYCOPG_IMPL"] = "python"
        return create_engine(db_url, pool_pre_ping=True)
    except Exception:
        pass

    # 3. Try pure-Python pg8000 driver if installed (0 DLLs / .pyd files)
    try:
        pg8000_url = (
            db_url.replace("postgresql+psycopg://", "postgresql+pg8000://")
            .replace("postgresql://", "postgresql+pg8000://")
        )
        return create_engine(pg8000_url, pool_pre_ping=True)
    except Exception:
        pass

    # 4. Final resilient fallback to local SQLite database so Uvicorn never crashes
    fallback_path = Path(__file__).resolve().parents[3] / "live_pilot.db"
    fallback_url = f"sqlite:///{fallback_path}"
    print(
        f"[WARNING] PostgreSQL C-extension blocked by Windows policy; using local SQLite fallback at {fallback_path}"
    )
    return create_engine(
        fallback_url,
        connect_args={"check_same_thread": False},
        pool_pre_ping=True,
    )


engine = _build_engine()

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
