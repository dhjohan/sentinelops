"""Application factory and lifecycle."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from ..auth.router import router as auth_router
from ..auth.tokens import validate_demo_issuer_settings
from ..core.config import Settings
from ..core.db import create_engine
from ..core.logging import configure_logging
from ..core.middleware import CorrelationIdMiddleware
from .routes import health


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # pydantic-settings injects DATABASE_URL from the environment; mypy cannot model env defaults.
    settings = Settings()  # type: ignore[call-arg]
    if not settings.jwt_secret:
        raise ValueError("JWT_SECRET is required to run the API")
    validate_demo_issuer_settings(settings)
    configure_logging(settings.log_level)
    engine = create_engine(settings)
    app.state.settings = settings
    app.state.engine = engine
    try:
        yield
    finally:
        await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="SentinelOps API", lifespan=lifespan)
    app.add_middleware(CorrelationIdMiddleware)
    app.include_router(health.router)
    app.include_router(auth_router)
    return app


app = create_app()
