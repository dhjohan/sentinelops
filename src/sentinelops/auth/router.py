"""Auth routes: demo token issuer (opt-in) and current-user echo."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field

from ..core.config import Settings
from .rbac import Principal, get_principal
from .tokens import REGION_VALUES, ROLE_VALUES, issue_demo_token

router = APIRouter()


class DemoTokenRequest(BaseModel):
    sub: str = Field(min_length=1)
    roles: list[str]
    regions: list[str]


@router.post("/auth/demo-token")
async def demo_token(body: DemoTokenRequest, request: Request) -> dict[str, str]:
    """Mint a demo token. Returns 404 unless ENABLE_DEMO_TOKEN_ISSUER=true."""
    settings: Settings = request.app.state.settings
    if not settings.enable_demo_token_issuer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")

    unknown_roles = sorted(set(body.roles) - ROLE_VALUES)
    if unknown_roles:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"unknown roles: {unknown_roles}",
        )
    unknown_regions = sorted(set(body.regions) - REGION_VALUES)
    if unknown_regions:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"unknown regions: {unknown_regions}",
        )

    token = issue_demo_token(settings, body.sub, body.roles, body.regions)
    return {"access_token": token, "token_type": "bearer"}


@router.get("/api/me")
async def me(
    principal: Annotated[Principal, Depends(get_principal)],
) -> dict[str, object]:
    """Echo the authenticated principal."""
    return principal.model_dump()
