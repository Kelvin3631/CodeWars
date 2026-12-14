from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application
    app_env: str = "development"

    # Database
    database_url: str = "sqlite:///./dev.db"

    # Authentication
    jwt_secret: str = ""
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # CORS
    cors_origins: str = "http://localhost:5173"

    # Code execution
    # Options: auto, local, judge0
    executor: str = "auto"
    judge0_url: str = ""
    judge0_auth_token: str = ""
    judge0_rapidapi_key: str = ""
    judge0_rapidapi_host: str = "judge0-ce.p.rapidapi.com"

    # Public URL
    public_base_url: str = "http://localhost:5173"

    # Certificates
    cert_storage_dir: str = "storage/certificates"

    # Admin account
    admin_email: str = ""
    admin_password: str = ""

    # Gemini AI Tutor (OpenAI-compatible API)
    # Keep AI_API_KEY in backend/.env only. Never expose it to the frontend.
    ai_api_key: str = ""
    ai_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai"
    ai_model: str = "gemini-2.5-flash"
    ai_timeout_seconds: float = 60.0

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()

    if not settings.jwt_secret or settings.jwt_secret == "CHANGE_ME":
        raise RuntimeError(
            "JWT_SECRET must be set to a strong random value "
            "(see .env.example)."
        )

    if settings.ai_timeout_seconds <= 0:
        raise RuntimeError("AI_TIMEOUT_SECONDS must be greater than zero.")

    return settings
