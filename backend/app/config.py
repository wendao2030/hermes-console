"""Application configuration loaded from environment variables."""

from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_name: str = "Hermes Console"
    debug: bool = True

    # Database (SQLite for lightweight deployment)
    database_url: str = f"sqlite+aiosqlite:///{BASE_DIR / 'data' / 'console.db'}"

    # JWT
    secret_key: str = "change-me-in-production-use-a-long-random-string"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours

    # File uploads
    upload_dir: Path = BASE_DIR / "uploads"
    skills_dir: Path = BASE_DIR / "uploads" / "skills"
    max_upload_size: int = 50 * 1024 * 1024  # 50 MB

    model_config = {"env_prefix": "CONSOLE_", "env_file": ".env"}


settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.skills_dir.mkdir(parents=True, exist_ok=True)
