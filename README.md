<p align="center">
  <img src="frontend/public/icons/logo-256.png" alt="Trove logo" width="128" height="128">
</p>

<h1 align="center">Trove</h1>

<p align="center">
  <strong>Your job search, organised with your headhunter.</strong><br>
  Self-hosted, open source, and yours.
</p>

<p align="center">
  <a href="https://github.com/zollo/trove/actions/workflows/ci.yml"><img src="https://github.com/zollo/trove/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/zollo/trove/releases"><img src="https://img.shields.io/github/v/release/zollo/trove" alt="Latest release"></a>
</p>

---

Trove is a job-search portal shared by **candidates** and the **headhunters**
working for them. A candidate uploads one detailed resume and says what they're
looking for. A headhunter, usually an AI assistant talking to Trove over MCP or
the REST API, finds matching openings, scores how well each one fits, and
attaches a resume rewritten for that posting. The candidate then tracks every
job through to an offer. You run it yourself, so the resumes and the search stay
on your server.

<p align="center">
  <img src="docs/images/candidate-jobs.png" alt="A candidate's jobs, each with its fit score and application status" width="720">
</p>

## Features

**For candidates**
- One detailed *base* resume (PDF, DOCX, DOC, ODT, RTF, TXT, Markdown or
  HTML). Its text is extracted on upload so an AI headhunter can read it.
- Search preferences: desired titles, job categories, employment types,
  locations, work mode (on-site, hybrid, remote), relocation, a salary range
  and free-form notes.
- Every job the headhunter finds, with its company, apply link, location,
  compensation and a 1–5 fit score. Filter by status, search, and sort.
- Track each job from `new` to `interested`, `applied`, `interviewing` and
  `offer` (or `rejected` / `not interested`), with your own notes.
- Download the resume tailored to each job as it was uploaded, or converted to
  PDF or Word (DOCX).

**For headhunters**
- See and act for **every** candidate: read their preferences and resume, post
  jobs, and attach an optimized resume to each one.
- A posting that closes is marked `expired` or `unavailable`, and a repeated
  apply link is refused, so the same job isn't posted twice.
- Manage accounts and API keys under **Settings**.

<p align="center">
  <img src="docs/images/headhunter-jobs.png" alt="The headhunter's view of every job across candidates, in dark mode" width="720">
</p>

**Works with your AI assistant**
- Create an API key under **Settings → API keys** and connect Claude (Code,
  desktop or claude.ai), ChatGPT, Cursor or any MCP client. Then ask it to find
  jobs for a candidate: it reads their preferences and resume, posts the best
  matches with a fit score and its reasoning, and uploads a tailored resume for
  each.
- The MCP server is generated from the REST API, so every new API feature shows
  up as a tool automatically.

**Sign in your way**
- Email and password, with self-service sign-up for candidates (or turn it off
  and add them yourself).
- **Sign in with Google**, once a Google OAuth client is configured (see
  [Google sign-in](#google-sign-in)).
- **Magic login links**: a headhunter creates a link that signs a candidate in
  without a password. It works once and expires after 24 hours.

**Built for phones**
- A mobile-first layout with a bottom tab bar, large touch targets and no
  zooming into form fields, plus a light and a dark theme.

<p align="center">
  <img src="docs/images/sign-in-mobile.png" alt="The Trove sign-in page on a phone" width="300">
</p>

**Safe by default**
- API keys and login links are stored only as SHA-256 hashes and shown once.
  A login link's token sits in the URL fragment, so it never reaches server or
  proxy logs, and link previews can't use it up.
- Accounts are matched to Google by Google's account ID, never by email alone,
  so nobody can take over an account with a Google address that matches it.
- Release images are signed with cosign and ship with a build-provenance
  attestation and an SBOM.

## Self-hosting

Trove is a FastAPI backend, a React app served by nginx, and Postgres. Resumes
are stored in Postgres, so there is no file volume to manage or back up
separately. Images are published to GHCR as `ghcr.io/zollo/trove-backend` and
`ghcr.io/zollo/trove-frontend` for every release.

### Docker Compose

Configure first, then start. Postgres takes its password from `.env` on the
very first start only, so set it before you bring the stack up.

```bash
git clone https://github.com/zollo/trove.git && cd trove
cp .env.example .env        # then edit .env (see the table below)
docker compose -f docker-compose.yml up -d --build
```

Open http://localhost:8080 and sign in as the bootstrap headhunter from `.env`
(`headhunter@example.com` / `change-me-please` unless you changed it, so change
it). If `BOOTSTRAP_HEADHUNTER_PASSWORD` is empty, Trove generates a password on
first start and prints it in the backend log. Candidates can then register
themselves, or you add them under **Settings → People**.

Pass `-f docker-compose.yml` for a real deployment: plain `docker compose up`
(and `make up`) also loads `docker-compose.override.yml`, a development setup
with hot reload whose frontend calls the API on `http://localhost:8000` and won't
work behind a public hostname.

Settings to review in `.env`:

| Setting | What it does |
|---|---|
| `SECRET_KEY` | Signs sign-in sessions. Use a long random string (`openssl rand -hex 32`). With `TROVE_ENV=production` the backend refuses to start on a placeholder. |
| `POSTGRES_PASSWORD` | Database password. Set it before the first start; changing it later doesn't change the existing database's password. |
| `TROVE_PUBLIC_URL` | The address people use, e.g. `https://trove.example.com`. Shown on the Settings page for MCP and API setup, and used for Google sign-in and login links. |
| `CORS_ORIGINS` | Browser origins allowed to call the API from another origin. |
| `BOOTSTRAP_HEADHUNTER_EMAIL`, `BOOTSTRAP_HEADHUNTER_PASSWORD` | The first headhunter, created on startup if it doesn't exist. |
| `ALLOW_CANDIDATE_REGISTRATION` | `false` hides self-service sign-up for candidates. |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Turn on Google sign-in (off unless both are set). |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Web session lifetime. API keys don't expire; revoke them instead. |
| `MAX_UPLOAD_MB` | Resume size limit. |

Every option is documented in [`.env.example`](.env.example). The frontend
proxies `/api` and `/mcp` to the backend, so only one port needs to be
published; put your own HTTPS reverse proxy in front of it.

### Kubernetes (Helm)

The chart needs `SECRET_KEY` and `POSTGRES_PASSWORD`, either from a Secret you
create or from `secrets` in your values. `BOOTSTRAP_HEADHUNTER_PASSWORD` and
`GOOGLE_CLIENT_SECRET` can go in the same Secret:

```bash
kubectl create namespace trove
kubectl -n trove create secret generic trove-secrets \
  --from-literal=SECRET_KEY="$(openssl rand -hex 32)" \
  --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 16)" \
  --from-literal=BOOTSTRAP_HEADHUNTER_PASSWORD="$(openssl rand -hex 12)"

helm install trove oci://ghcr.io/zollo/charts/trove -n trove --version <release> \
  --set existingSecret=trove-secrets \
  --set ingress.enabled=true --set ingress.hosts[0]=trove.example.com \
  --set config.CORS_ORIGINS=https://trove.example.com \
  --set config.TROVE_PUBLIC_URL=https://trove.example.com
```

The chart runs database migrations on start and scales the backend
horizontally. Its Ingress sends `/api`, `/mcp`, `/docs`, `/redoc` and
`/openapi.json` to the backend. It can also run Postgres for you or point at
your own, `postgresql.backup` adds a nightly `pg_dump` CronJob, and
`metrics.serviceMonitor` scrapes the backend's Prometheus `/metrics`. See
[`charts/trove/values.yaml`](charts/trove/values.yaml) for every option.

Our own dev and prod instances are deployed by Argo CD; their configuration
lives in [zollo/homelab-k8s](https://github.com/zollo/homelab-k8s) under
`gitops/apps/trove/`.

### Google sign-in

With a Google OAuth client configured, the sign-in and sign-up pages show
**Sign in with Google**, and every user can link or unlink their Google account
(on **Profile** for candidates, **Settings** for headhunters).

1. In the [Google Cloud console](https://console.cloud.google.com/), create or
   pick a project.
2. **Google Auth Platform → Branding**: set the app name, a support email and,
   under *Authorized domains*, your Trove domain.
3. **Audience**: choose *External* (any Google account) or *Internal* (only your
   Google Workspace). An External app in *Testing* only lets listed test users
   sign in; click **Publish app** to open it up. Trove asks only for `openid`,
   `email` and `profile`, which need no Google verification.
4. **Clients → Create client → Web application**, with your `TROVE_PUBLIC_URL`
   as an authorized JavaScript origin and `TROVE_PUBLIC_URL` +
   `/auth/google/callback` as the authorized redirect URI, exactly.
5. Put the client ID and secret in `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`
   and restart the backend.

How accounts are matched:

- A **linked** Google account signs straight into its Trove account.
- An unlinked Google account with a **new** email creates a candidate account,
  if `ALLOW_CANDIDATE_REGISTRATION` is on and Google has verified the email.
  These accounts have no password.
- If the email **already belongs** to a Trove account, sign-in is refused: the
  owner signs in with their password once and links Google from there.
- Unlinking needs a password, so nobody locks themselves out. A headhunter can
  set one for a Google-only user under **Settings → People**.

Google only accepts `https://` redirect URIs on a public domain, plus
`http://localhost` for development, so a LAN address like
`http://nas.local:8080` won't work. For local development add
`http://localhost:8080/auth/google/callback`.

### Magic login links

A headhunter creates one from **Settings → People → Login link** next to a
candidate. The link works once, expires 24 hours after it's created, and stops
working if the candidate is deactivated. **Revoke** cancels every unused link
for that candidate.

### Verifying images

```bash
IMAGE=ghcr.io/zollo/trove-backend:latest

cosign verify "$IMAGE" \
  --certificate-identity-regexp "https://github.com/zollo/trove/.github/workflows/ci.yml@.*" \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com

gh attestation verify "oci://$IMAGE" --repo zollo/trove
```

## API and MCP

Everything the web app does goes through a REST API under `/api`. Interactive
docs are served at `/docs`, and the OpenAPI spec is in
[`docs/openapi.json`](docs/openapi.json) and attached to each release.
Anywhere a `candidate_id` is expected, `me` means the signed-in candidate.

The headhunter's operations are also an [MCP](https://modelcontextprotocol.io)
server at `/mcp` (streamable HTTP). Each tool is a REST operation, named after
its `operationId`, generated from the OpenAPI schema at startup, and calling it
runs that route with your permissions. The server also tells the assistant the
intended workflow: read a candidate's preferences and resume, post matching
jobs with a fit score, then upload a tailored resume for each. The tool list is
published in [`docs/mcp-tools.json`](docs/mcp-tools.json); CI fails if it's out
of date.

Only headhunters can use the MCP server. Create an API key (`trove_…`) under
**Settings → API keys** and send `Authorization: Bearer <key>`. Clients that
only take a URL, like claude.ai connectors, can use `/mcp?key=<key>` instead.
Keys are stored hashed and shown once.

```bash
claude mcp add --transport http trove https://trove.example.com/mcp \
  --header "Authorization: Bearer trove_…"
```

The same key works for scripts:

```bash
curl -H "Authorization: Bearer $KEY" https://trove.example.com/api/candidates
```

## Development

```bash
make up                     # full stack with hot reload: app on :8080, API on :8000
(cd backend && pip install ".[dev]" && ruff check . && pytest -q)
(cd frontend && npm install && npm run build && npm test)
```

The backend tests run the real app on SQLite with no services needed, including
an MCP session that plays the AI-headhunter workflow. Set
`TROVE_TEST_DATABASE_URL` to run the same suite on Postgres.

See [CLAUDE.md](CLAUDE.md) for commands and architecture notes, and
[CONTRIBUTING.md](CONTRIBUTING.md) for branching and PR-title rules (squash
merges, Conventional Commits drive the release version). The logo, colours and
icons are in [`docs/brand/`](docs/brand/README.md).

**Stack:** FastAPI · SQLAlchemy 2 (async) · Alembic · Postgres · React + Vite +
TypeScript · nginx · Docker Compose · Helm
