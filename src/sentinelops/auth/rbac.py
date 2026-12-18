"""Authentication and role-based access control dependencies."""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from pydantic import BaseModel

from .tokens import AuthError, decode_token


class Principal(BaseModel):
    """The authenticated caller."""

    sub: str
    roles: list[str]
    regions: list[str]
    scopes: list[str]


def get_principal(request: Request) -> Principal:
    """Extract and verify the bearer token, returning the principal."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="missing bearer token",
        )
    token = header.removeprefix("Bearer ").strip()
    settings = request.app.state.settings
    try:
        claims = decode_token(settings, token)
    except AuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid token",
        ) from exc
    return Principal(
        sub=claims.sub,
        roles=claims.roles,
        regions=claims.regions,
        scopes=claims.scopes,
    )


def require_roles(*roles: str) -> Callable[[Principal], Principal]:
    """Build a dependency that requires the principal to hold at least one of ``roles``."""

    def dependency(
        principal: Annotated[Principal, Depends(get_principal)],
    ) -> Principal:
        if not any(role in principal.roles for role in roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="insufficient role",
            )
        return principal

    return dependency
