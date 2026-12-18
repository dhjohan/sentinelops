"""Readiness endpoint tests."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncEngine

from sentinelops.api.main import create_app
from sentinelops.api.routes import health


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@localhost/db")
    monkeypatch.setenv("JWT_SECRET", "x" * 32)
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


def test_ready_returns_503_when_database_unavailable(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def boom(_engine: AsyncEngine) -> None:
        raise RuntimeError("database is down")

    monkeypatch.setattr(health, "check_database_ready", boom)
    response = client.get("/healthz/ready")
    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "unavailable"
    assert "database is down" in body["reason"]
