from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    course_dir: Path = Path("./course")
    code_execution_timeout_seconds: int = 30
    frontend_origin: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.course_dir.mkdir(parents=True, exist_ok=True)
    (settings.course_dir / "runs").mkdir(parents=True, exist_ok=True)
    (settings.course_dir / "progress").mkdir(parents=True, exist_ok=True)
    return settings
