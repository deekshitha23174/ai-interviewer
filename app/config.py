
import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

IS_VERCEL = bool(os.getenv("VERCEL"))

if IS_VERCEL:
    DEFAULT_DATABASE_URL = "sqlite:////tmp/ai_interviewer.db"
    UPLOAD_DIR = Path("/tmp/uploads")
else:
    DEFAULT_DATABASE_URL = f"sqlite:///{BASE_DIR / 'ai_interviewer.db'}"
    UPLOAD_DIR = BASE_DIR / "uploads"


class Settings(BaseSettings):
    app_name: str = "AI Interviewer"
    app_env: str = "development"
    app_secret_key: str = "replace-me-in-production"
    database_url: str = DEFAULT_DATABASE_URL
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    beyond_presence_api_key: str = ""
    beyond_presence_base_url: str = ""
    max_upload_mb: int = 5
    max_interview_questions: int = 5
    cors_origins: str = "*"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
