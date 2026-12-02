"""MCP server for AI headhunters, served over streamable HTTP at /mcp.

The tools are generated from the REST API's own OpenAPI schema when the app starts
(zollo_platform.mcp): every operation becomes a tool named after its `operationId`,
with an input schema built from its path/query parameters and request body, and a
call to a tool runs the real REST route in-process (same validation, permissions and
errors). Adding or changing a route changes the MCP server with no extra code.
Operations that make no sense for an AI client are listed in `EXCLUDED` with the
reason; `tests/test_mcp.py` fails if an entry there goes stale, and CI fails if
`docs/mcp-tools.json` (the published tool list) differs from what the code serves.

Auth: `Authorization: Bearer <API key or session token>` belonging to a headhunter,
or `?key=<API key>` on the URL for clients that only take a URL. Candidates get a
401. The transport is stateless (JSON responses, no session affinity), so any number
of backend replicas can serve it.
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from zollo_platform import mcp as platform_mcp
from zollo_platform.mcp import MCP_PATH, OpenAPIMCP, Operation, ToolOptions, tools_document

from app.config import settings
from app.db import AsyncSessionLocal
from app.models.user import User
from app.services import user_service

__all__ = [
    "EXCLUDED",
    "INSTRUCTIONS",
    "MCP_PATH",
    "SERVER_NAME",
    "Operation",
    "build_operations",
    "create_mcp",
    "tools_document",
]

SERVER_NAME = "trove"

INSTRUCTIONS = """\
Trove is a job-search portal. You act as a headhunter for one or more candidates.
Typical workflow:
1. list_candidates, then get_candidate to read their search preferences
   (titles, categories, employment types, locations, work modes, salary range, notes).
2. get_base_resume to read the candidate's detailed base resume as text.
3. Search for matching openings yourself, then create_job for each good match,
   with a fit_score from 1 (poor) to 5 (excellent) and notes explaining the fit.
   Use list_jobs first to avoid duplicates; create_job rejects a repeated apply_url.
4. Rewrite the base resume for that specific posting and upload it with
   upload_optimized_resume (Markdown in content_text is fine).
5. Use update_job to mark postings expired/unavailable when they close.
"""

# Operations that are not exposed as tools, and why. Everything else is.
EXCLUDED: dict[str, str] = {
    "health": "Infrastructure probe.",
    "readiness": "Infrastructure probe.",
    "login": "MCP clients authenticate with an API key.",
    "register_candidate": "MCP clients authenticate with an API key.",
    "redeem_login_link": "MCP clients authenticate with an API key.",
    "auth_config": "Only tells the sign-in page what to render.",
    "google_authorize": "Browser sign-in flow.",
    "google_login": "Browser sign-in flow.",
    "google_link": "Browser sign-in flow.",
    "google_unlink": "Account settings for people, not AI clients.",
    "list_users": "Account management stays with people; list_candidates covers candidates.",
    "create_user": "Account management stays with people.",
    "update_user": "Account management stays with people (it can set passwords).",
    "list_api_keys": "API keys can't manage API keys.",
    "create_api_key": "API keys can't manage API keys.",
    "delete_api_key": "API keys can't manage API keys.",
    "create_login_link": "Sign-in links are handed to candidates by people, never by AI tools.",
    "list_login_links": "Sign-in links are handed to candidates by people, never by AI tools.",
    "revoke_login_links": "Sign-in links are handed to candidates by people, never by AI tools.",
    "download_base_resume": "Returns file bytes; get_base_resume gives the text (and base64).",
    "download_optimized_resume": (
        "Returns file bytes; get_optimized_resume gives the text (and base64)."
    ),
    "upload_optimized_resume_file": "Multipart twin of upload_optimized_resume (JSON).",
    "update_candidate_profile": (
        "Replaces the whole profile; preferences are the candidate's to set, not an AI's."
    ),
    "delete_job": "Deleting is left to people; update_job marks a closed posting.",
    "delete_base_resume": "Deleting is left to people; no tool could put it back.",
    "delete_optimized_resume": "Deleting is left to people; upload_optimized_resume replaces it.",
    "upload_base_resume": (
        "Multipart upload typed by the file name's extension, which a generated tool can't "
        "send; candidates upload their own base resume."
    ),
}

UNAUTHORIZED = "A headhunter API key is required (Authorization: Bearer trove_…)."
_OPTIONS = ToolOptions(excluded=EXCLUDED)


def build_operations(spec: dict[str, Any]) -> dict[str, Operation]:
    """The tools generated from an OpenAPI spec, keyed by operationId."""
    return platform_mcp.build_operations(spec, _OPTIONS)


async def _resolve_headhunter(token: str) -> User | None:
    """The active headhunter behind a bearer token; candidates can't use MCP."""
    async with AsyncSessionLocal() as db:
        user = await user_service.resolve_token(db, token)
    return user if user is not None and user.is_headhunter else None


def create_mcp(app: FastAPI) -> OpenAPIMCP:
    """Trove's MCP server for `app` (call `.mount()` once the API routes are added)."""
    return OpenAPIMCP(
        app,
        name=SERVER_NAME,
        title="Trove",
        version=settings.app_version,
        instructions=INSTRUCTIONS,
        website_url=settings.public_url,
        excluded=EXCLUDED,
        resolve_user=_resolve_headhunter,
        unauthorized_detail=UNAUTHORIZED,
        # Resumes may arrive base64-encoded inside JSON.
        max_request_body_size=settings.max_upload_bytes * 2 + 64 * 1024,
    )
