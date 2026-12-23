# GİRVAK Website

Public site of GİRVAK - Türkiye Entrepreneurship Foundation. Content lives in
Airtable; the site shows it on the next page load — no build, no deploy.

## What it is for

Thirteen pages — home, about, fellow program, investing, build together, reports & publications, programs, founders & ventures, fellows,
alumni, challengers, board of trustees, apply — plus a newsletter form. Editors work in Airtable and never touch
this repo.

## Architecture in a few lines

```
Airtable → FastAPI (snapshot cache + /media mirror) → Astro SSR → nginx
```

FastAPI reads Airtable at most once per TTL and can be told to re-read now.
Astro renders each page per request from that API, so an edit appears on reload.
Details: [docs/architecture/overview.md](docs/architecture/overview.md) ·
[docs/data-model.md](docs/data-model.md).

## Stack

- **backend/** — Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 + Alembic, PostgreSQL
- **frontend/** — Astro 5 SSR (`@astrojs/node`), TypeScript strict, no UI framework
- **.claude/rules/** — the architecture, backend, frontend and design rules the code follows

## Requirements

- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- Node.js 20.9+
- PostgreSQL 13+ (only the newsletter form needs it)
- An Airtable personal access token with read access to the content base

## Local setup

Full instructions: [docs/development/setup.md](docs/development/setup.md).

```bash
cp .env.example .env   # one file for API + site + compose; fill ADMIN_API_KEY, etc.

# backend
cd backend && uv sync
uv run alembic upgrade head
uv run uvicorn girvak.main:create_app --factory --app-dir src --port 8000

# frontend
cd frontend && npm install
npm run dev            # http://localhost:4321 — reads ../.env
```

## How to run the tests

```bash
cd backend && uv run pytest            # add -m "not db" to skip the ones needing PostgreSQL
cd backend && uv run ruff check src tests && uv run mypy
cd frontend && npm run check
```

More: [docs/development/testing.md](docs/development/testing.md) once it exists.

## Repository layout

```
backend/     FastAPI: content API, newsletter, Airtable adapter, media mirror
frontend/    Astro SSR: twelve pages, layouts, styles, browser behaviour
docs/        architecture, data model, setup, API
.claude/    rules/ (coding + design rules), agents/ (frontend-designer)
```

## Deploy

DNS is Cloudflare (Proxied). On the VPS, one script installs origin TLS, nginx,
and Docker Compose (db + API + site):

```bash
# once: Origin CA → deploy/ssl/origin.{pem,key}, fill repo-root .env
sudo ./deploy/deploy.sh
```

Details: [docs/operations/deployment.md](docs/operations/deployment.md) ·
[deploy/ssl/README.md](deploy/ssl/README.md).

## The previous implementation

The static Astro + SQLite version this replaced is in git history, at commit
`a927f30` and earlier. To read or run it without disturbing the working tree:

```bash
git worktree add ../girvak-old a927f30
```

## Documentation

- [docs/architecture/overview.md](docs/architecture/overview.md) — how the system works
- [docs/operations/deployment.md](docs/operations/deployment.md) — building, deploying, rolling back
- [docs/data-model.md](docs/data-model.md) — the nouns and who owns them
- [docs/api.md](docs/api.md) — the HTTP contract
- [docs/development/setup.md](docs/development/setup.md) — running it locally

## Who to ask

GİRVAK — enes@girisimcilikvakfi.org
