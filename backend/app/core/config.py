from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "Tamil Nadu Police Service Request & Knowledge Assistant"
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://postgres:your_password@localhost:5432/police_assistant"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "replace_after_model_selection"
    jwt_secret_key: str = "dev-pilot-placeholder-secret-key-change-in-env-32bytes"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
