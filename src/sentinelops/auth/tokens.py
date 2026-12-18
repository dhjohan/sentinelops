"""JWT issuance and verification.

Human demo tokens are read-only by construction; ``erp:write`` is reserved for the
workflow service identity and is never issued here (see docs/auth.md).
"""

import time
from typing import Final

import jwt
from pydantic import BaseModel, Field, ValidationError, field_validator

from ..core.config import Settings

ROLE_VALUES: Final[frozenset[str]] = frozenset(
    {"intern", "ap_analyst", "finance_mgr", "legal", "vp_finance"}
)
REGION_VALUES: Final[frozenset[str]] = frozenset({"US", "EMEA", "GLOBAL"})
SCOPE_VALUES: Final[frozenset[str]] = frozenset({"erp:read", "erp:write", "policy:read"})


class TokenClaims(BaseModel):
    """Validated JWT claim set."""

    sub: str = Field(min_length=1)
    roles: list[str]
    regions: list[str]
    scopes: list[str] = Field(default_factory=list)
    iss: str
    aud: str
    exp: int
    iat: int

    @field_validator("roles")
    @classmethod
    def _roles_known(cls, value: list[str]) -> list[str]:
        unknown = sorted(set(value) - ROLE_VALUES)
        if unknown:
            raise ValueError(f"unknown roles: {unknown}")
        return value

    @field_validator("regions")
    @classmethod
    def _regions_known(cls, value: list[str]) -> list[str]:
        unknown = sorted(set(value) - REGION_VALUES)
        if unknown:
            raise ValueError(f"unknown regions: {unknown}")
        return value

    @field_validator("scopes")
    @classmethod
    def _scopes_known(cls, value: list[str]) -> list[str]:
        unknown = sorted(set(value) - SCOPE_VALUES)
        if unknown:
            raise ValueError(f"unknown scopes: {unknown}")
        return value


class AuthError(Exception):
    """Raised when a token cannot be trusted."""


def validate_demo_issuer_settings(settings: Settings) -> None:
    """Fail closed if the demo issuer is enabled with a weak or placeholder secret."""
    if not settings.enable_demo_token_issuer:
        return
    secret = settings.jwt_secret.encode("utf-8")
    if len(secret) < 32 or b"change-me" in secret or b"placeholder" in secret:
        raise ValueError(
            "ENABLE_DEMO_TOKEN_ISSUER requires a strong JWT_SECRET (>= 32 bytes, non-placeholder)"
        )


def issue_demo_token(
    settings: Settings,
    sub: str,
    roles: list[str],
    regions: list[str],
    expires_in: int = 900,
) -> str:
    """Mint a short-lived, read-only demo token."""
    validate_demo_issuer_settings(settings)
    now = int(time.time())
    payload = {
        "sub": sub,
        "roles": roles,
        "regions": regions,
        "scopes": ["erp:read", "policy:read"],
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": now,
        "exp": now + expires_in,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_token(settings: Settings, token: str) -> TokenClaims:
    """Verify signature, issuer, audience, and expiry; validate claim enums."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=["HS256"],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
        )
    except jwt.PyJWTError as exc:
        raise AuthError(str(exc)) from exc
    try:
        return TokenClaims.model_validate(payload)
    except ValidationError as exc:
        raise AuthError(str(exc)) from exc
