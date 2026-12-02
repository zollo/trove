"""Smoke test: the FastAPI app builds and its schema generates.

(tests/test_mcp.py checks that every operation is an MCP tool or excluded.)
"""
from __future__ import annotations


def test_app_and_openapi_build():
    from app.main import app

    assert app.title == "Trove"
    schema = app.openapi()
    paths = schema["paths"]
    assert "/api/health" in paths
    assert "/api/jobs" in paths
    assert "/api/candidates/{candidate_id}/resume" in paths
    assert "/mcp" not in paths
    # Starting Google sign-in works anonymously; only linking needs a session.
    assert {} in paths["/api/auth/google/authorize"]["post"]["security"]


def test_production_refuses_placeholder_secret():
    import pytest
    from pydantic import ValidationError

    from app.config import Settings

    with pytest.raises(ValidationError):
        Settings(TROVE_ENV="production", SECRET_KEY="change-me")
    assert Settings(TROVE_ENV="production", SECRET_KEY="x" * 64).env == "production"


def test_metrics_label_full_route_templates(client):
    """Prometheus /metrics labels requests by their full route template (with /api)."""
    client.get("/api/jobs/00000000-0000-0000-0000-000000000000")
    metrics = client.get("/metrics").text
    assert 'route="/api/jobs/{job_id}"' in metrics


def test_access_log_redacts_keys():
    """Keys passed as ?key= (URL-only MCP clients) never reach the logs."""
    import logging

    import app.main  # noqa: F401  (configures logging)

    record = logging.LogRecord(
        "uvicorn.access", logging.INFO, "", 0, '%s - "%s %s HTTP/%s" %d',
        ("1.2.3.4", "POST", "/mcp?key=trove_secret&x=1", "1.1", 200), None,
    )
    handlers = logging.getLogger().handlers
    assert handlers
    for handler in handlers:
        assert handler.filter(record)
    assert "trove_secret" not in record.getMessage()
    assert "/mcp?key=[redacted]&x=1" in record.getMessage()
