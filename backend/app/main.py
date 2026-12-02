"""Trove FastAPI application: REST API at /api, MCP at /mcp."""
from __future__ import annotations

import logging
import secrets
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from zollo_platform.errors import install_error_handler
from zollo_platform.mcp import MCP_PATH
from zollo_platform.observability import install_observability

from app.api.routes import api_router
from app.config import settings
from app.db import AsyncSessionLocal
from app.mcp_server import create_mcp
from app.models.user import UserRole
from app.services import user_service

logger = logging.getLogger("trove")

DESCRIPTION = """\
Trove is a job-search portal shared by **candidates** and their **headhunters**
(human or AI).

* Authenticate with `Authorization: Bearer <token>`: a session token from
  `POST /api/auth/login`, or a headhunter API key (`trove_…`) created in the UI.
* Wherever a `candidate_id` is accepted, `me` means the caller.
* The same operations are **MCP tools** over streamable HTTP at `/mcp` (headhunters
  only), generated from this schema: each tool is named after the `operationId` of its
  REST counterpart.
"""


async def _bootstrap_headhunter() -> None:
    """Create the initial headhunter account if it does not exist yet."""
    async with AsyncSessionLocal() as db:
        if await user_service.get_by_email(db, settings.bootstrap_headhunter_email):
            return
        password = settings.bootstrap_headhunter_password or secrets.token_urlsafe(12)
        await user_service.create_user(
            db,
            email=settings.bootstrap_headhunter_email,
            password=password,
            display_name="Headhunter",
            role=UserRole.headhunter,
        )
        if settings.bootstrap_headhunter_password:
            logger.info("Bootstrapped headhunter %s", settings.bootstrap_headhunter_email)
        else:
            logger.warning(
                "Bootstrapped headhunter %s with generated password %s "
                "(set BOOTSTRAP_HEADHUNTER_PASSWORD to choose one)",
                settings.bootstrap_headhunter_email,
                password,
            )


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    try:
        await _bootstrap_headhunter()
    except Exception:  # noqa: BLE001
        # Don't crash the API if bootstrap fails (e.g. migrations not yet run).
        logger.exception("Headhunter bootstrap failed; continuing")
    async with mcp.lifespan():
        yield


app = FastAPI(
    title="Trove",
    description=DESCRIPTION,
    version=settings.app_version,
    lifespan=lifespan,
)
mcp = create_mcp(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# JSON logs with request ids, Prometheus metrics at /metrics; ?key= is redacted.
install_observability(app, service="trove")
install_error_handler(app)

app.include_router(api_router)
mcp.mount()


@app.get("/", include_in_schema=False)
async def root() -> dict:
    return {"name": "Trove", "version": app.version, "docs": "/docs", "mcp": MCP_PATH}
