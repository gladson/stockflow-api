"""Application settings loaded from environment variables.

Uses pydantic-settings for type-safe configuration.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application-wide settings.

    Values can be overridden via environment variables or a .env file.
    """

    # Database
    DATABASE_URL: str = "sqlite:///./inventory.db"

    # Security
    SECRET_KEY: str = "dev-secret-change-in-production"

    # App
    APP_NAME: str = "Inventory Manager"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


settings = Settings()
