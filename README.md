# Pulse Tracker

A lightweight project & task tracking application (Jira-lite), built as a clean
baseline codebase for testing AI-based PR/code review tools. The intent is to
push this as a real repository, then generate intentional pull requests with
known, manifest-tracked bugs (security, logic, performance, reliability) on
top of it for benchmarking review tools.

## Stack

- **Backend:** FastAPI, SQLAlchemy 2.0 (async), PostgreSQL (SQLite for local
  quick-start), Alembic migrations, Pydantic v2, JWT auth (python-jose +
  passlib/bcrypt), pytest
- **Frontend:** React 18 + TypeScript, Vite, React Router, TanStack Query, axios
- **Infra:** Docker Compose (postgres + api + frontend), GitHub Actions CI
  (lint + test on every push/PR)

## Domain model

```
Organization
 |- Membership (User, role: admin | member)
 \- Project (unique key per org, e.g. "ENG")
     \- Task (status: todo -> in_progress -> in_review -> done, priority, assignee)
         \- Comment (author)
```

All org-scoped resources (`projects`, `tasks`, `comments`) are reached through
`/organizations/{organization_id}/...` routes, and every one of those routes
depends on `require_membership` (or `require_role` for admin-only actions),
defined centrally in `app/core/deps.py`. This is the main authorization
boundary in the app, worth knowing if you're later injecting authz bugs,
since bypassing or weakening this dependency is the most realistic way to
create an IDOR/cross-org-access vulnerability.

## Project layout

```
pulse-tracker/
  backend/
    app/
      core/        # config, security (JWT/password hashing), deps (auth & authz)
      db/          # async engine/session, declarative base
      models/      # SQLAlchemy ORM models
      schemas/     # Pydantic request/response schemas
      api/v1/      # FastAPI routers
      services/    # business logic, separated from routing
      main.py
    alembic/       # DB migrations
    tests/         # pytest suite (21 tests, in-memory SQLite)
    pyproject.toml
    Dockerfile
    .env.example
  frontend/
    src/
      api/         # typed API client functions (axios)
      components/  # NavBar, ProtectedRoute, badges
      pages/       # Login, Register, Organizations, Projects, Task board, Task detail
      hooks/       # useAuth (auth context)
      types/       # shared TS types mirroring backend schemas
    package.json
    Dockerfile
    vite.config.ts
  .github/workflows/ci.yml
  docker-compose.yml
  README.md
```

## Running it - Option A: Docker Compose (recommended)

This brings up Postgres, the API, and the frontend together.

```bash
cd pulse-tracker
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend docs (Swagger UI): http://localhost:8000/docs
- The `api` service runs `alembic upgrade head` automatically before starting.

To stop: `docker compose down` (add `-v` to also wipe the Postgres volume).

By default this uses a placeholder `SECRET_KEY`. For anything beyond local
testing, set a real one:

```bash
export SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
docker compose up --build
```

## Running it - Option B: Local processes (no Docker)

**Backend:**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

cp .env.example .env
# Edit .env and set a real SECRET_KEY:
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
# paste the output into SECRET_KEY= in .env

# Note: passlib 1.7.4 requires bcrypt < 4.0. If `pip install` pulls bcrypt 5.x
# (newer pip resolvers sometimes do, since pyproject.toml only pins a lower
# bound implicitly through passlib's extra), force the compatible version:
pip install "bcrypt==3.2.2" --force-reinstall

alembic upgrade head
uvicorn app.main:app --reload
```

Backend runs at http://localhost:8000 (default `.env.example` uses SQLite,
so no separate database server is needed for local dev).

**Frontend** (in a second terminal):

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at http://localhost:5173 and proxies `/api/*` to
`http://localhost:8000` (configured in `vite.config.ts`).

## Running tests

```bash
# Backend
cd backend
pytest tests/ -v          # 21 tests, run against an isolated in-memory SQLite DB per test
ruff check app/ tests/    # lint

# Frontend
cd frontend
npm run lint
npm run build              # also runs the TypeScript compiler (tsc -b)
```

## Pushing to GitHub

```bash
cd pulse-tracker
git init
git add .
git commit -m "Initial commit: Pulse Tracker baseline (FastAPI + React)"
git branch -M main
git remote add origin https://github.com/<your-username>/pulse-tracker.git
git push -u origin main
```

If you haven't set up a Personal Access Token for HTTPS push auth yet:
GitHub -> Settings -> Developer settings -> Personal access tokens -> generate
one with `repo` scope, and use it as the password when git prompts for
credentials (the username is your GitHub username).

## API overview

| Method | Path | Notes |
|---|---|---|
| POST | `/api/v1/auth/register` | Create a user account |
| POST | `/api/v1/auth/login` | OAuth2 password flow, returns JWT |
| GET | `/api/v1/auth/me` | Current user |
| GET / POST | `/api/v1/organizations` | List / create organizations (creator becomes admin) |
| GET / POST | `/api/v1/organizations/{id}/members` | List / invite members (invite is admin-only) |
| DELETE | `/api/v1/organizations/{id}/members/{membership_id}` | Remove member (admin-only, blocks removing last admin) |
| GET / POST | `/api/v1/organizations/{id}/projects` | List / create projects |
| GET / PATCH / DELETE | `/api/v1/organizations/{id}/projects/{id}` | Project detail/update/delete |
| GET / POST | `.../projects/{id}/tasks` | List (paginated, filterable by status/assignee) / create tasks |
| PATCH | `.../tasks/{id}/status` | Status transition (validated against allowed transitions) |
| GET / POST | `.../tasks/{id}/comments` | List / create comments |
| DELETE | `.../comments/{id}` | Delete own comment only |

Full interactive docs are available at `/docs` once the backend is running.

## Known limitations (intentional, for a v1 baseline)

- No refresh tokens; access tokens are long-lived (24h by default) for
  simplicity. A real production app would add refresh token rotation.
- No email verification or password reset flow.
- `invite_member` requires the invitee to already have an account; there's no
  "invite by email, they sign up later" flow.
- Frontend has no automated test suite yet (backend has 21 pytest tests);
  this is a reasonable next addition before using the frontend as a
  bug-injection target.
- `npm audit` reports a moderate-severity dev-server-only vulnerability in
  esbuild (bundled via Vite 5). It only affects the local Vite dev server
  accepting cross-origin requests, not production builds. Fixing it requires
  a Vite 6 major upgrade; left as-is for this baseline and documented here
  rather than silently ignored.

These are good candidates either to fix as real follow-up work, or to leave
as-is and treat as out-of-scope when defining what counts as a "planted bug"
versus a "known baseline gap" in the eventual PR manifest schema.
