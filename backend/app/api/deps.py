"""Shared FastAPI dependencies: authentication (zollo_platform.auth) + role checks."""
from __future__ import annotations

from fastapi import Depends, HTTPException, status
from zollo_platform.auth import BearerAuth

from app.core.security import is_api_key
from app.db import get_db
from app.models.user import User
from app.services import user_service

# Accepts either a session JWT (from /api/auth/login) or a `trove_…` API key.
auth = BearerAuth(
    get_db=get_db,
    resolve_token=user_service.resolve_token,
    is_api_key=is_api_key,
    description="A session token from POST /api/auth/login, or a headhunter API key (trove_…).",
)
bearer_scheme = auth.scheme

# The caller; 401 without a valid session token or API key.
get_current_user = auth.get_current_user
# The caller if a valid bearer token was sent, else None.
get_optional_user = auth.get_optional_user


async def get_current_headhunter(user: User = Depends(get_current_user)) -> User:
    if not user.is_headhunter:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Headhunter privileges required"
        )
    return user
