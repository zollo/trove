"""MCP server: headhunter-only auth, tools generated from the OpenAPI schema, and an
AI-headhunter workflow over real calls."""
from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from app.main import app, mcp
from app.mcp_server import EXCLUDED, build_operations, tools_document

MCP_HEADERS = {
    "Accept": "application/json, text/event-stream",
    "Content-Type": "application/json",
}


def _api_key(client, hh) -> str:
    return client.post("/api/api-keys", json={"name": "test"}, headers=hh).json()["key"]


def _key(client, hh) -> dict[str, str]:
    return {**MCP_HEADERS, "Authorization": f"Bearer {_api_key(client, hh)}"}


def _rpc(client, headers, method, params=None, id_=1, url="/mcp"):
    body = {"jsonrpc": "2.0", "id": id_, "method": method}
    if params is not None:
        body["params"] = params
    resp = client.post(url, headers=headers, content=json.dumps(body))
    assert resp.status_code == 200, resp.text
    return resp.json()


def _initialize(client, headers, url="/mcp"):
    return _rpc(
        client,
        headers,
        "initialize",
        {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "1"},
        },
        url=url,
    )


def _call(client, headers, name, arguments):
    result = _rpc(client, headers, "tools/call", {"name": name, "arguments": arguments})["result"]
    return result


# ---------------------------------------------------------------- drift checks


def test_every_operation_is_a_tool_or_excluded_with_a_reason():
    """New routes become tools automatically; exclusions must name real operations."""
    spec = app.openapi()
    operation_ids = {op["operationId"] for item in spec["paths"].values() for op in item.values()}
    assert set(EXCLUDED) <= operation_ids, f"stale EXCLUDED: {set(EXCLUDED) - operation_ids}"
    assert all(reason.strip() for reason in EXCLUDED.values())
    assert {t.name for t in mcp.tools()} == operation_ids - set(EXCLUDED)


def test_tools_keep_the_hand_written_servers_names_and_arguments():
    """AI clients set up against the old hand-written server keep working."""
    tools = {t.name: t for t in mcp.tools()}
    assert {
        "build_info",
        "whoami",
        "list_candidates",
        "get_candidate",
        "get_base_resume",
        "get_job_options",
        "list_jobs",
        "get_job",
        "create_job",
        "update_job",
        "upload_optimized_resume",
        "get_optimized_resume",
    } <= set(tools)
    create = tools["create_job"].input_schema
    assert set(create["required"]) == {"candidate_id", "title", "apply_url"}
    assert {"fit_score", "notes", "employment_type", "work_mode"} <= set(create["properties"])
    assert set(tools["list_jobs"].input_schema["properties"]) == {"candidate_id", "status", "q"}
    upload = tools["upload_optimized_resume"].input_schema["properties"]
    assert {"job_id", "filename", "content_text", "content_base64"} <= set(upload)
    assert "include_file" in tools["get_base_resume"].input_schema["properties"]
    assert tools["list_jobs"].annotations.read_only_hint is True
    assert tools["update_job"].annotations.destructive_hint is False
    # Descriptions come from the route docstrings.
    assert "fit_score is 1 (poor) to 5 (excellent)" in tools["create_job"].description
    assert "text_content" in tools["get_base_resume"].description
    assert "only the fields sent are updated" in tools["update_job"].description


def test_published_tool_list_is_current():
    """docs/mcp-tools.json must match what the server serves (CI regenerates it too)."""
    published = Path(__file__).resolve().parents[2] / "docs" / "mcp-tools.json"
    expected = json.loads(json.dumps(tools_document(mcp)))
    assert json.loads(published.read_text()) == expected, (
        "docs/mcp-tools.json is stale: run `make openapi`"
    )


def test_build_operations_rejects_operations_without_ids():
    spec = {"paths": {"/api/x": {"get": {"responses": {}}}}}
    with pytest.raises(ValueError, match="operation_id"):
        build_operations(spec)


# ---------------------------------------------------------------- endpoint


def test_mcp_requires_headhunter_key(client, candidate):
    _, cand_headers = candidate
    assert client.post("/mcp", headers=MCP_HEADERS, content="{}").status_code == 401
    resp = client.post("/mcp", headers={**MCP_HEADERS, **cand_headers}, content="{}")
    assert resp.status_code == 401
    assert resp.headers["www-authenticate"] == "Bearer"
    bad = {**MCP_HEADERS, "Authorization": "Bearer trove_nope"}
    assert client.post("/mcp", headers=bad, content="{}").status_code == 401


def test_mcp_tools_list(client, hh):
    headers = _key(client, hh)
    init = _initialize(client, headers)
    assert init["result"]["serverInfo"]["name"] == "trove"
    assert "list_candidates" in init["result"]["instructions"]
    tools = _rpc(client, headers, "tools/list", {}, id_=2)["result"]["tools"]
    names = {t["name"] for t in tools}
    assert {"list_candidates", "get_candidate", "create_job", "upload_optimized_resume"} <= names
    assert not names & {"login", "create_api_key", "create_login_link", "update_user"}
    assert not any(n.startswith("delete_") for n in names)


def test_key_in_the_url(client, hh):
    """For clients that only take a URL (claude.ai connectors)."""
    url = f"/mcp?key={_api_key(client, hh)}"
    _initialize(client, MCP_HEADERS, url=url)
    result = _rpc(
        client,
        MCP_HEADERS,
        "tools/call",
        {"name": "whoami", "arguments": {}},
        id_=2,
        url=url,
    )["result"]
    assert result["structuredContent"]["email"] == "hh@example.com"


def test_mcp_headhunter_workflow(client, hh, candidate):
    cid, cand_headers = candidate
    client.put(
        "/api/candidates/me/resume",
        files={"file": ("base.md", io.BytesIO(b"# Base resume\nKubernetes, Go"), "text/markdown")},
        headers=cand_headers,
    )
    headers = _key(client, hh)
    _initialize(client, headers)

    listed = _call(client, headers, "list_candidates", {})
    assert listed["structuredContent"]["result"][0]["id"] == cid

    resume = _call(client, headers, "get_base_resume", {"candidate_id": cid})
    assert "Kubernetes" in resume["structuredContent"]["text_content"]

    created = _call(
        client,
        headers,
        "create_job",
        {
            "candidate_id": cid,
            "title": "Staff SRE",
            "apply_url": "https://jobs.example.com/sre",
            "company": "Globex",
            "employment_type": "contract",
            "fit_score": 5,
        },
    )
    assert not created.get("isError"), created
    job_id = created["structuredContent"]["id"]

    dup = _call(
        client,
        headers,
        "create_job",
        {"candidate_id": cid, "title": "Staff SRE", "apply_url": "https://jobs.example.com/sre"},
    )
    assert dup["isError"] is True
    assert "already has a job" in dup["content"][0]["text"]

    bad = _call(
        client,
        headers,
        "create_job",
        {"candidate_id": cid, "title": "x", "apply_url": "https://x.example", "fit_score": 9},
    )
    assert bad["isError"] is True

    uploaded = _call(
        client,
        headers,
        "upload_optimized_resume",
        {"job_id": job_id, "filename": "globex", "content_text": "# Tailored"},
    )
    assert uploaded["structuredContent"]["filename"] == "globex.md"

    # Models often send null for every optional argument: those mean "leave it alone".
    updated = _call(
        client,
        headers,
        "update_job",
        {"job_id": job_id, "status": "unavailable", "title": None, "company": None},
    )
    assert not updated.get("isError"), updated
    assert updated["structuredContent"]["title"] == "Staff SRE"
    assert updated["structuredContent"]["status"] == "unavailable"

    # The candidate sees the posting and its tailored resume in the REST API.
    job = client.get(f"/api/jobs/{job_id}", headers=cand_headers).json()
    assert job["status"] == "unavailable"
    assert client.get(f"/api/jobs/{job_id}/resume", headers=cand_headers).content == b"# Tailored"
