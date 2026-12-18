"""Database engine and readiness checks."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from .config import Settings


def create_engine(settings: Settings) -> AsyncEngine:
    """Create an async SQLAlchemy engine from settings."""
    return create_async_engine(settings.database_url, pool_pre_ping=True)


async def check_database_ready(engine: AsyncEngine) -> None:
    """Raise if the database is not reachable."""
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))
