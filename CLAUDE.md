# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Trove is a job-search portal. **Candidates** upload a detailed base resume and their search preferences; **headhunters** (people in the web UI, or AI tools over the REST API / MCP) post job openings for them, score the fit 1–5, and attach a resume optimized for each posting. Candidates track their applications through each job's status.

## Commands

Full stack (Docker; `docker-compose.override.yml` is auto-merged for hot reload):
```bash
make up                      # creates .env from .env.example if missing, then compose up --build
docker compose -f docker-compose.yml up --build   # prod-like, no dev override
```

Backend (`cd backend`):
```bash
pip install ".[dev]"
ruff check .
pytest -q                                        # SQLite; no services needed
TROVE_TEST_DATABASE_URL=postgresql+asyncpg://trove:trove@localhost:5432/trove pytest -q   # same suite on Postgres
pytest tests/test_mcp.py::test_mcp_headhunter_workflow
alembic upgrade head && alembic check            # migrations apply and match the models
python -m app.openapi_export ../docs/openapi.json --mcp-tools ../docs/mcp-tools.json   # or `make openapi`
uvicorn app.main:app --reload
```

Frontend (`cd frontend`):
```bash
npm install
npm run dev          # Vite on :5173; set VITE_API_BASE_URL=http://localhost:8000
npm run build        # tsc (strict, noUnused*) + vite build
npm test             # vitest
```

## Architecture

**Services:** `backend` (FastAPI: REST at `/api`, MCP at `/mcp`), `frontend` (React/Vite SPA served by nginx), Postgres. No queue/worker: everything is request/response.

**Shared code** comes from the `zollo-platform` package (zollo/platform `python/`, installed from its GitHub release wheel): errors, the DB session, model helpers, passwords/JWT/API keys, the bearer-auth dependencies, health routes, JSON logging with request ids + Prometheus `/metrics` (`install_observability`), the OpenAPI-generated MCP server (`OpenAPIMCP`) and the OpenAPI export CLI. Trove's modules (`core/errors.py`, `db.py`, `core/security.py`, `api/deps.py`, `mcp_server.py`, `openapi_export.py`) are thin wrappers that keep the old names; fix shared behaviour in zollo/platform and bump the wheel version here.

**Service layer.** `app/services/*` hold all logic and permission checks and raise `core/errors.TroveError` subclasses; routes (`app/api/routes/*`) stay thin and the platform's error handler maps errors to HTTP. `docs/openapi.json` and `docs/mcp-tools.json` are the published contract (CI fails if stale; `make openapi`).

**Permissions:** two roles. Headhunters see and act for **every** candidate (no assignment table). Candidates see only their own data; on their jobs they may change only `status` and `notes` (`job_service.CANDIDATE_EDITABLE`). Anywhere a `candidate_id` is accepted, `me` means the caller (`candidate_service.resolve_candidate`).

**Auth:** `Authorization: Bearer` with either a session JWT (`/api/auth/login`, stored in localStorage by the SPA) or a headhunter API key (`trove_…`, SHA-256 hashed in `api_keys`, shown once). `user_service.resolve_token` handles both. **Google sign-in** (`services/google_auth.py`, on only when `GOOGLE_CLIENT_ID`/`_SECRET` are set) is a stateless OIDC code flow with PKCE: `POST /api/auth/google/authorize` returns Google's URL plus a signed `state` JWT and the verifier, the SPA keeps them in sessionStorage, Google redirects to the SPA route `/auth/google/callback`, which posts the code to `google_login` or `google_link`. Accounts match on `users.google_sub` only, never by email; Google-only users have `hashed_password = NULL`. **Magic login links** (`services/login_link_service.py`, `login_links` table): headhunters mint a single-use, 24h link for a candidate (`POST /api/users/{id}/login-links`); only the token's SHA-256 is stored, the token rides in the URL fragment of the SPA route `/auth/link`, and `POST /api/auth/login-link` claims it with a conditional `UPDATE … WHERE used_at IS NULL AND expires_at > now` so concurrent redemptions can't both win. Deliberately not an MCP tool. Candidates can self-register (`ALLOW_CANDIDATE_REGISTRATION`); a bootstrap headhunter is created on startup from `BOOTSTRAP_HEADHUNTER_*`; headhunters add other accounts in Settings.

**MCP** (`app/mcp_server.py`, mounted at `/mcp`, streamable HTTP, stateless JSON): tools are **generated from `app.openapi()`**, one per `operationId` (path/query params + the JSON body's fields flattened into arguments), and a call runs the real route in-process with the caller's bearer, so a new route is a new tool with no extra code; give it an `operation_id` and a docstring (the tool description). Anything that shouldn't be a tool goes in `EXCLUDED` with a reason (sign-in flows, API-key and login-link management, account management, raw file downloads, multipart uploads typed by file name). The generator itself is `zollo_platform.mcp`; `mcp_server.py` only holds Trove's instructions, exclusions and options. Only headhunters can use it: the endpoint answers anyone else with 401 + `WWW-Authenticate`; `?key=` is accepted for URL-only clients. `docs/mcp-tools.json` is the published tool list (`tests/test_mcp.py` fails if stale).

**Resumes** (`models/document.py`, `services/document_service.py`): bytes live in Postgres (`documents.data`, deferred column) so the API is stateless — no shared volume. One `base_resume` per candidate; one `optimized_resume` per job (`job_id` unique). Text is extracted on upload (`core/resume_text.py`: PDF via pypdf, DOCX via python-docx, TXT/MD/HTML) so AI tools can read and rewrite it. JSON uploads (`content_text` → saved as `.md`, or `content_base64`) exist for AI clients; the UI uses multipart. `GET /api/jobs/{id}/resume?format=pdf|docx` converts on the fly (`core/resume_export.py`: source → headings/paragraphs/bullets → python-docx or fpdf2); PDF output uses DejaVu from `fonts-dejavu-core` in the image, falling back to Latin-1 Helvetica.

**Enums** are stored as VARCHAR (`models/base.str_enum`, `native_enum=False`), so adding a status or employment type needs no migration — just update the enum and the frontend's `lib/format.ts` labels.

**Frontend ↔ API is same-origin:** the SPA calls relative `/api`; nginx proxies `/api`, `/mcp` (unbuffered), `/docs`, `/redoc`, `/openapi.json` to `backend:8000` via Docker's resolver so nginx boots even when the backend is down. In k8s the ingress routes those paths to the backend instead. Mobile-first CSS: a bottom tab bar under 760px, 44px touch targets, 16px inputs (prevents iOS zoom).

**Build info:** `APP_VERSION`/`GIT_COMMIT`/`BUILD_TIME` build-args are baked into both images (backend `TROVE_*` env, frontend `VITE_*`), surfaced by `GET /api/build-info` and the About page. Keep these ARGs late in the Dockerfiles.

## Gotchas

- **Tests** run the real app on SQLite with `NullPool` (`DB_NULL_POOL`): async DB connections are bound to the loop that opened them, and `TestClient` runs the app on its own loop. Set `TROVE_TEST_DATABASE_URL` to run the same suite on Postgres (CI does).
- After `commit()`, `await db.refresh(obj)` before returning ORM rows: `updated_at` is server-side and would otherwise lazy-load outside the async greenlet.
- Don't annotate 204 routes with `-> None`; return `Response(status_code=204)`.
- bcrypt ≥ 5 raises on passwords > 72 bytes; `zollo_platform.security` truncates explicitly.
- SQLAlchemy relationship forward refs stay quoted with `TYPE_CHECKING` imports; ruff `UP037` is intentionally ignored.
- **TypeScript:** import `type FormEvent` / `type ReactNode` from `react`; don't use the `React.*` namespace.
- **Healthchecks:** frontend checks must hit `127.0.0.1`, not `localhost` (busybox wget tries `::1`; nginx listens IPv4-only).

## CI, releases & conventions

`.github/workflows/ci.yml` is assembled from the zollo/platform reusable workflows (`@main`): backend (`python-ci`: ruff, pytest on SQLite, the `docs/` drift check, pip-audit, plus a Postgres job with migrations + `alembic check` + pytest), frontend (`frontend-ci`: build, vitest, npm audit), smoke (`compose-smoke`: the base compose boots the whole stack; trove's checks cover health, the nginx proxy, SPA fallback for the sign-in routes, `/openapi.json`, MCP 401), chart-lint and security (gitleaks, CodeQL; a release needs it green). Audits are advisory for now. **Only on push to `main`:** `version` (`release`) computes the next semver and creates a GitHub release; `api-spec` (trove's own job) attaches the versioned OpenAPI spec and MCP tool list; `images` builds `ghcr.io/zollo/trove-backend`/`-frontend`, scans them with Grype, signs them with cosign, attests provenance and attaches SBOMs, then tags `latest`/`X.Y.Z`/`X.Y` (`sha-<short>` first); `chart` (`chart-publish`) publishes the Helm chart. Change shared CI behaviour in zollo/platform, not here.

The repo is **squash-merge only**, with the squash commit title = PR title. The PR title drives the version bump and must be a Conventional Commit (enforced by `.github/workflows/pr-title.yml`): `feat:` → minor, `fix:`/other types → patch, `!` or a `BREAKING CHANGE` footer → major. See `CONTRIBUTING.md`.

## Deployments

- `docker-compose.yml` (+ dev override) — local/dev; builds images from source.
- `deploy/truenas/` — TrueNAS SCALE compose using the published GHCR images; only the frontend port (default 30081) is published.
- `charts/trove/` — Helm chart, published by CI to `oci://ghcr.io/zollo/charts/trove` (version = release). Names, labels, Services, PodDisruptionBudgets and the optional `metrics.serviceMonitor` come from the `zollo-app` library chart (zollo/platform `charts/zollo-app`); the Postgres pod uses `stablePodLabels`, so a release doesn't restart the database. Run `helm dependency build charts/trove` before `helm lint` or `helm template`. The backend runs `alembic upgrade head` in an init container and can scale horizontally.
- Documentation lives in this repo (README, this file, `docs/`).

<!-- zollo-platform:begin (managed by zollo/platform tools/bootstrap; edit there) -->
## Zollo Platform

This repo is one of the Zollo Platform apps; shared patterns, workflows and Claude skills live in
[zollo/platform](https://github.com/zollo/platform). Long-form docs are in Notion (Homelab →
Zollo Platform). Write new code in Python unless this repo is already another language.

- **Before opening a PR, run the `zollo-pr-ready` skill**: repo checks → two-axis code review
  (`mattpocock-skills:code-review`, standards + spec, against `origin/main`) plus the built-in
  bug-focused `/code-review` → fix every reasonable finding and re-commit until clean → open the
  PR with a "Review" section listing what was fixed or skipped. Copilot review is not used.
- The `claude-review` check re-runs the review on every PR and posts one comment; address its
  reasonable findings the same way.
- PR titles are Conventional Commits (squash merge; the title drives the release version).
- Dependency updates come from Renovate (`renovate.json` extends the platform preset).
- Files marked "Managed by zollo/platform tools/bootstrap" are regenerated by that script; change
  them in zollo/platform.

## Agent skills

### Issue tracker

GitHub Issues for this repo, through `gh`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default roles (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`,
`wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root, created when needed. See
`docs/agents/domain.md`.
<!-- zollo-platform:end -->
