"""Health endpoint and correlation middleware tests."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from sentinelops.api.main import create_app


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@localhost/db")
    monkeypatch.setenv("JWT_SECRET", "x" * 32)
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


def test_healthz(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_correlation_id_echoed_when_valid(client: TestClient) -> None:
    response = client.get("/healthz", headers={"X-Correlation-ID": "abc-123_XY.z"})
    assert response.headers["X-Correlation-ID"] == "abc-123_XY.z"


def test_correlation_id_generated_when_invalid(client: TestClient) -> None:
    response = client.get("/healthz", headers={"X-Correlation-ID": "bad id!"})
    correlation_id = response.headers["X-Correlation-ID"]
    assert correlation_id != "bad id!"
    assert len(correlation_id) == 32
