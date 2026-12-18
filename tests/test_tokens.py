"""Unit tests for JWT issuance and verification."""

import pytest

from sentinelops.auth import tokens
from sentinelops.auth.tokens import AuthError
from sentinelops.core.config import Settings

_SECRET = "s" * 32


def make_settings(**overrides: object) -> Settings:
    base: dict[str, object] = {
        "database_url": "postgresql+psycopg://u:p@localhost/db",
        "jwt_secret": _SECRET,
        "enable_demo_token_issuer": True,
    }
    base.update(overrides)
    return Settings(**base)  # type: ignore[arg-type]


def test_issue_and_decode_roundtrip() -> None:
    settings = make_settings()
    token = tokens.issue_demo_token(settings, "analyst-1", ["ap_analyst"], ["EMEA"])
    claims = tokens.decode_token(settings, token)
    assert claims.sub == "analyst-1"
    assert claims.roles == ["ap_analyst"]
    assert claims.regions == ["EMEA"]
    assert "erp:write" not in claims.scopes


def test_tampered_signature_rejected() -> None:
    settings = make_settings()
    token = tokens.issue_demo_token(settings, "u", ["intern"], ["US"])
    tampered = token[:-2] + ("ab" if not token.endswith("ab") else "cd")
    with pytest.raises(AuthError):
        tokens.decode_token(settings, tampered)


def test_expired_token_rejected() -> None:
    settings = make_settings()
    token = tokens.issue_demo_token(settings, "u", ["intern"], ["US"], expires_in=-10)
    with pytest.raises(AuthError):
        tokens.decode_token(settings, token)


def test_wrong_audience_rejected() -> None:
    settings = make_settings()
    token = tokens.issue_demo_token(settings, "u", ["intern"], ["US"])
    other = make_settings(jwt_audience="some-other-service")
    with pytest.raises(AuthError):
        tokens.decode_token(other, token)


def test_unknown_role_rejected_on_decode() -> None:
    settings = make_settings()
    token = tokens.issue_demo_token(settings, "u", ["root"], ["US"])
    with pytest.raises(AuthError):
        tokens.decode_token(settings, token)


def test_demo_issuer_rejects_weak_or_placeholder_secret() -> None:
    with pytest.raises(ValueError):
        # Intentionally weak secret to assert the demo issuer refuses it.
        tokens.validate_demo_issuer_settings(make_settings(jwt_secret="short"))  # noqa: S106
    with pytest.raises(ValueError):
        tokens.validate_demo_issuer_settings(make_settings(jwt_secret="change-me-" + "a" * 32))


def test_demo_issuer_allows_strong_secret() -> None:
    tokens.validate_demo_issuer_settings(make_settings())
