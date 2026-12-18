"""Integration test for readiness against a real Postgres/pgvector database."""

import os

import pytest
from fastapi.testclient import TestClient

from sentinelops.api.main import create_app

pytestmark = pytest.mark.integration


@pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="DATABASE_URL is not set; skipping integration test",
)
def test_ready_against_real_database(monkeypatch) -> None:
    monkeypatch.setenv("JWT_SECRET", "x" * 32)
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/healthz/ready")
        assert response.status_code == 200
        assert response.json()["status"] == "ready"
