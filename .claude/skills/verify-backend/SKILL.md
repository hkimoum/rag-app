---
name: verify-backend
description: Drive the rag-app backend HTTP API (FastAPI + Postgres, apps/backend) against a throwaway database and capture proof that a change works. Use after changing anything under apps/backend (routes, services, repos, models, migrations, config), or when asked to prove API behavior end to end rather than by unit test.
---

# Verify the rag-app backend

The user-facing surface today is the JSON API at `/api/v1/conversations/` served by `apps/backend/main.py`. `apps/frontend` is still the stock Next.js starter and calls no API, so it is not driven here. When the frontend starts calling the backend, extend this skill with a browser recipe.

Everything goes through one helper, run from the repo root in bash (Git Bash on Windows):

```bash
V=.claude/skills/verify-backend/scripts/verify.sh
```

Requirements: `docker` (daemon running, image `postgres:17`), `uv`, `curl`. The helper runs `uv sync` itself.

## Launch

```bash
$V up
```

It does the following:

1. Runs `uv sync` in `apps/backend`.
2. Starts a private Postgres container `rag-verify-pg-<run-id>` on a random `127.0.0.1` port, with database `rag_app`.
3. Waits until Postgres answers queries over TCP. `pg_isready` alone can pass while the init scripts are still running.
4. Runs `alembic upgrade head`.
5. Starts `python -m uvicorn main:app` on a free port, with `DATABASE_URL` pointing at that container. A real env var overrides `apps/backend/.env`.
6. Waits until `GET /api/v1/conversations/` returns 200, which proves the app, the DB connection and the migrated table all work.

It is ready when it prints `ready: http://127.0.0.1:<port> db=127.0.0.1:<port> evidence=<dir>`.

Isolation: the user's own dev Postgres (on `localhost:5432` per `.env`) and any `fastapi dev` they run are never touched. Only one verify instance per checkout at a time, since state lives in `apps/backend/.verify/run/state.env`. `up` refuses if that file exists.

## Doctor

```bash
$V doctor
```

This is a read-only check. It checks that the server PID is alive, that the DB container is running, that the port serves this app's OpenAPI (it lists `/api/v1/conversations/`), that the list endpoint returns 200, and that the DB is at the alembic head. It also prints the git rev the instance was started at next to the current HEAD. If they differ, `down` and `up` again before proving anything. Run doctor first whenever something looks off. A `FAIL` line means don't drive this instance.

## Drive

```bash
$V call <label> <METHOD> <path> [json-body]   # HTTP through the real API, saved to evidence/<label>.txt
$V sql  <label> "<SQL>"                       # read Postgres directly, the second view for any mutation
$V logs                                       # last 50 lines of the uvicorn log (tracebacks for 500s)
```

Paths are `/api/v1/conversations/` (note the trailing slash on the collection) and `/api/v1/conversations/<uuid>`. Bodies follow `ConversationCreate`: `title` (1–255 chars, required) and `description` (≤255, optional). The per-feature recipes are in [`features/README.md`](features/README.md). Pick the feature you changed and run all of its entry points.

## Evidence

Everything goes to `apps/backend/.verify/evidence/<run-id>/` (gitignored): one `<label>.txt` per `call` or `sql` with the request, status and body, plus `alembic.log` and `server.log`.

Proof standards:

- Go through the real HTTP route, never by calling services or repos in Python.
- Every mutation (POST/PUT/DELETE) needs a second view. Read the row back with `$V sql` and with a fresh GET. The API response alone is not proof. This codebase has already returned success for writes that were never committed.
- A 500 is a finding. Include the traceback from `$V logs` and do not retry around it.
- Seeding a row with `$V sql "insert ..."` is fine as a precondition, but it is never the action being proved.

## Cleanup

```bash
$V down
```

This kills the uvicorn PID that `up` recorded and removes the run's container. It never kills by process name. Evidence is kept. Run `down` after every run, including failed `up` attempts, because state is written before the first fallible step. To clear old evidence, delete the old `apps/backend/.verify/evidence/<run-id>/` folders by hand.

## Helpers

- `scripts/verify.sh`: subcommands `up | doctor | call | sql | logs | down`, as above. Run with no arguments for usage.
