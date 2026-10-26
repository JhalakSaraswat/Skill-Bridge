
from pydantic_settings import BaseSettings, SettingsConfigDict


def _normalize_db_url(url: str) -> str:
    """Normalize PostgreSQL database URL schemes."""
    url = url.strip()

    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)

    return url


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./skillbridge.db"

    # Authentication and security
    SECRET_KEY: str = "dev-secret-key-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Frontend and environment
    FRONTEND_URL: str = "http://localhost:5173"
    ENVIRONMENT: str = "development"

    # Gmail SMTP settings
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_APP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""

    # Email verification settings
    OTP_EXPIRE_MINUTES: int = 10
    OTP_RESEND_COOLDOWN_SECONDS: int = 60
    OTP_MAX_ATTEMPTS: int = 5

    # AI career assistant
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-sonnet-5"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    @property
    def sqlalchemy_database_url(self) -> str:
        """Return a normalized URL for SQLAlchemy."""
        return _normalize_db_url(self.DATABASE_URL)


settings = Settings()


# Prevent unsafe default secrets in production.
if settings.ENVIRONMENT.lower() == "production":
    if settings.SECRET_KEY == "dev-secret-key-change-me":
        raise RuntimeError(
            "Set a strong SECRET_KEY in production environment variables."
        )

    if len(settings.SECRET_KEY) < 32:
        raise RuntimeError(
            "Production SECRET_KEY must contain at least 32 characters."
        )

    if settings.DATABASE_URL.startswith("sqlite"):
        raise RuntimeError(
            "Production must use PostgreSQL. Configure DATABASE_URL."
        )
