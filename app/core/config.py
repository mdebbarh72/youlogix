"""Application configuration using Pydantic Settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and `.env`."""

    APP_NAME: str = "YouExpress"
    APP_VERSION: str = "0.1.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = (
        "postgresql+psycopg://youexpress:youexpress_dev_password@localhost:5432/youexpress_db"
    )

    # --- JWT Authentication ---
    JWT_SECRET_KEY: str = "change-me-in-production-use-a-long-random-secret-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # --- External LLM / vLLM API (Customer Support Chatbot) ---
    LLM_API_URL: str = "http://localhost:8001/v1/chat/completions"
    LLM_API_KEY: str = "EMPTY"
    LLM_MODEL: str = "youexpress-support"
    LLM_TIMEOUT_SECONDS: float = 30.0
    LLM_MAX_TOKENS: int = 512
    LLM_TEMPERATURE: float = 0.2

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
