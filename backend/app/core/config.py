from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "PHARMAFLOW AI"
    API_VERSION: str = "0.1.0"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str = Field(
        default="postgresql+psycopg2://pharmaflow:pharmaflow@postgres:5432/pharmaflow"
    )
    SECRET_KEY: str = Field(default="change-me-in-production")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    JWT_ALGORITHM: str = "HS256"

    STORAGE_ROOT: Path = Path("/app/storage")
    REPORTS_ROOT: Path = Path("/app/storage/reports")
    MAX_UPLOAD_MB: int = 25
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    LOW_STOCK_DAYS_THRESHOLD: int = 7
    EXPIRY_RISK_DAYS: int = 30
    TARGET_SERVICE_LEVEL_DAYS: int = 14

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
