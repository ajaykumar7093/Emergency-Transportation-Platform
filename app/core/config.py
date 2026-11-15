import os
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Emergency Transportation Management Platform"
    PROJECT_DESCRIPTION: str = "Cloud-native centralized emergency dispatch and fleet management platform"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Security
    SECRET_KEY: str = "emergency-dispatch-super-secret-key-change-in-production-2026-xyz"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    COOKIE_NAME: str = "access_token"
    CSRF_SECRET: str = "csrf-protection-secret-key-change-in-production"

    # Database
    # Default to PostgreSQL, or SQLite for local dev/testing if PostgreSQL is not running
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/emergency_db"
    DATABASE_CONNECT_TIMEOUT: int = 5

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Tracking & Stale Detection
    LOCATION_STALE_THRESHOLD_SECONDS: int = 300  # 5 minutes
    LOCATION_UPDATE_INTERVAL_SECONDS: int = 5
    SPEED_MAX_KMH: float = 200.0  # Validation limit for ground vehicles

    # Allocation Engine Weights (Must sum to 1.0)
    WEIGHT_TRAVEL_TIME: float = 0.40
    WEIGHT_CAPABILITY: float = 0.25
    WEIGHT_AVAILABILITY: float = 0.15
    WEIGHT_CAPACITY: float = 0.10
    WEIGHT_GEO_COVERAGE: float = 0.10

    # Critical Priority Scaling Factor
    CRITICAL_TIME_WEIGHT_BOOST: float = 0.15

    # External Integrations (with explicit status detection)
    OSRM_BASE_URL: str = "https://router.project-osrm.org"
    NOMINATIM_BASE_URL: str = "https://nominatim.openstreetmap.org"
    GOOGLE_MAPS_API_KEY: Optional[str] = None

    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: str = "noreply@emergency-dispatch.org"
    SMTP_USE_TLS: bool = True

    SMS_API_KEY: Optional[str] = None
    SMS_SENDER_ID: Optional[str] = None

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
