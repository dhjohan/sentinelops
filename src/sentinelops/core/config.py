"""Application settings loaded from environment variables and .env."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration.

    All values are injected from the environment; there are no hard-coded secrets.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = Field(
        description="Postgres DSN, e.g. postgresql+psycopg://user:pass@host/db"
    )
    jwt_secret: str = Field(
        description="HS256 signing secret; must be >= 32 bytes and not a placeholder"
    )
    jwt_issuer: str = "sentinelops-demo"
    jwt_audience: str = "sentinelops-api"
    enable_demo_token_issuer: bool = False
    log_level: str = "INFO"
    otel_sdk_disabled: bool = True
