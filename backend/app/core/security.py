"""Password hashing, session JWTs and personal API keys (zollo_platform.security)."""
from __future__ import annotations

import uuid
from typing import Any

from zollo_platform.security import ApiKeys, TokenIssuer, hash_password, verify_password

from app.config import settings

# Headhunter API keys (REST and MCP) start with this, so they're easy to spot and
# can't be confused with a session JWT.
API_KEY_PREFIX = "trove_"

api_keys = ApiKeys(API_KEY_PREFIX)
_tokens = TokenIssuer(
    settings.secret_key,
    algorithm=settings.jwt_algorithm,
    expire_minutes=settings.access_token_expire_minutes,
)

__all__ = [
    "API_KEY_PREFIX",
    "create_access_token",
    "decode_access_token",
    "generate_api_key",
    "hash_api_key",
    "hash_password",
    "is_api_key",
    "verify_password",
]


def create_access_token(subject: str | uuid.UUID, extra: dict[str, Any] | None = None) -> str:
    return _tokens.create(subject, extra)


def decode_access_token(token: str) -> dict[str, Any]:
    return _tokens.decode(token)


generate_api_key = api_keys.generate
hash_api_key = api_keys.hash
is_api_key = api_keys.is_key
