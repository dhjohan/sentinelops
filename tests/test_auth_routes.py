"""Auth route and RBAC dependency tests."""

from collections.abc import Iterator

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from sentinelops.api.main import create_app
from sentinelops.auth.rbac import Principal, require_roles

_DB = "postgresql+psycopg://u:p@localhost/db"
_SECRET = "s" * 32


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setenv("DATABASE_URL", _DB)
    monkeypatch.setenv("JWT_SECRET", _SECRET)
    monkeypatch.setenv("ENABLE_DEMO_TOKEN_ISSUER", "false")
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


def test_demo_token_disabled_by_default(client: TestClient) -> None:
    response = client.post(
        "/auth/demo-token",
        json={"sub": "a", "roles": ["intern"], "regions": ["US"]},
    )
    assert response.status_code == 404


def test_me_requires_token(client: TestClient) -> None:
    response = client.get("/api/me")
    assert response.status_code == 401


def test_me_rejects_invalid_token(client: TestClient) -> None:
    response = client.get("/api/me", headers={"Authorization": "Bearer garbage"})
    assert response.status_code == 401


def test_demo_token_enabled_roundtrip(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", _DB)
    monkeypatch.setenv("JWT_SECRET", _SECRET)
    monkeypatch.setenv("ENABLE_DEMO_TOKEN_ISSUER", "true")
    app = create_app()
    with TestClient(app) as client:
        issued = client.post(
            "/auth/demo-token",
            json={"sub": "analyst-1", "roles": ["ap_analyst"], "regions": ["EMEA"]},
        )
        assert issued.status_code == 200
        token = issued.json()["access_token"]

        me = client.get("/api/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200
        assert me.json()["sub"] == "analyst-1"
        assert me.json()["roles"] == ["ap_analyst"]


def test_demo_token_unknown_role_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", _DB)
    monkeypatch.setenv("JWT_SECRET", _SECRET)
    monkeypatch.setenv("ENABLE_DEMO_TOKEN_ISSUER", "true")
    app = create_app()
    with TestClient(app) as client:
        response = client.post(
            "/auth/demo-token",
            json={"sub": "a", "roles": ["root"], "regions": ["US"]},
        )
        assert response.status_code == 422


def test_require_roles_forbids_missing_role() -> None:
    dependency = require_roles("vp_finance")
    principal = Principal(sub="u", roles=["intern"], regions=["US"], scopes=[])
    with pytest.raises(HTTPException) as exc_info:
        dependency(principal)
    assert exc_info.value.status_code == 403


def test_require_roles_allows_present_role() -> None:
    dependency = require_roles("vp_finance")
    principal = Principal(sub="u", roles=["vp_finance"], regions=["US"], scopes=[])
    assert dependency(principal) is principal
