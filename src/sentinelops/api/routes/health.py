"""Health and readiness endpoints."""

from typing import Final

import structlog
from fastapi import APIRouter, Request, Response
from sqlalchemy.ext.asyncio import AsyncEngine

from ...core.db import check_database_ready

router: Final = APIRouter()
logger = structlog.get_logger(__name__)


@router.get("/healthz", status_code=200)
async def healthz() -> dict[str, str]:
    """Liveness probe; does not touch external dependencies."""
    return {"status": "ok"}


@router.get("/healthz/ready")
async def ready(request: Request, response: Response) -> dict[str, str]:
    """Readiness probe; returns 503 if the database is unavailable."""
    engine: AsyncEngine = request.app.state.engine
    try:
        await check_database_ready(engine)
    except Exception as exc:
        logger.warning("database readiness check failed", error=str(exc))
        response.status_code = 503
        return {"status": "unavailable", "reason": str(exc)}
    return {"status": "ready"}
