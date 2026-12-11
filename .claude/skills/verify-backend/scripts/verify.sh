#!/usr/bin/env bash
# Drive the rag-app backend (FastAPI + Postgres) against a throwaway database.
# Usage: verify.sh up | doctor | call <label> <METHOD> <path> [json] | sql <label> <query> | logs | down
# Run from anywhere. State lives in apps/backend/.verify/run, evidence in apps/backend/.verify/evidence/<run-id>.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"
BACKEND="$REPO/apps/backend"
VERIFY_DIR="$BACKEND/.verify"
STATE="$VERIFY_DIR/run/state.env"
PG_IMAGE="postgres:17"
PG_PASSWORD="verify-only"

die() { echo "verify: $*" >&2; exit 1; }

venv_python() {
  if [ -x "$BACKEND/.venv/Scripts/python.exe" ]; then echo "$BACKEND/.venv/Scripts/python.exe"
  else echo "$BACKEND/.venv/bin/python"; fi
}

free_port() { "$(venv_python)" -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1])"; }

load_state() { [ -f "$STATE" ] || die "no running instance (run: verify.sh up)"; . "$STATE"; }

db_url() { echo "postgresql://postgres:$PG_PASSWORD@127.0.0.1:$PG_PORT/rag_app"; }

cmd_up() {
  [ -f "$STATE" ] && die "an instance is already recorded in $STATE; run doctor or down first"
  command -v docker >/dev/null || die "docker not on PATH"
  command -v uv >/dev/null || die "uv not on PATH"
  mkdir -p "$VERIFY_DIR/run"

  RUN_ID="$(date +%Y%m%d-%H%M%S)-$$"
  PG_CONTAINER="rag-verify-pg-$RUN_ID"
  EVIDENCE="$VERIFY_DIR/evidence/$RUN_ID"
  mkdir -p "$EVIDENCE"

  (cd "$BACKEND" && uv sync --quiet)

  docker run -d --rm --name "$PG_CONTAINER" -e POSTGRES_PASSWORD="$PG_PASSWORD" -e POSTGRES_DB=rag_app \
    -p 127.0.0.1::5432 "$PG_IMAGE" >/dev/null
  PG_PORT="$(docker port "$PG_CONTAINER" 5432/tcp | head -1 | sed 's/.*://')"
  # Record state now so `down` can clean up even if a later step fails.
  printf 'RUN_ID=%s\nPG_CONTAINER=%s\nPG_PORT=%s\nEVIDENCE=%s\n' "$RUN_ID" "$PG_CONTAINER" "$PG_PORT" "$EVIDENCE" > "$STATE"

  # Ready means TCP accepts queries. During init the entrypoint's temp server listens on the socket only.
  for _ in $(seq 60); do
    docker exec "$PG_CONTAINER" psql -h 127.0.0.1 -U postgres -d rag_app -tAc 'select 1' >/dev/null 2>&1 && break
    sleep 1
  done
  docker exec "$PG_CONTAINER" psql -h 127.0.0.1 -U postgres -d rag_app -tAc 'select 1' >/dev/null 2>&1 \
    || die "postgres did not become ready (verify.sh down to clean up)"

  (cd "$BACKEND" && DATABASE_URL="$(db_url)" "$(venv_python)" -m alembic upgrade head) > "$EVIDENCE/alembic.log" 2>&1 \
    || die "migrations failed, see $EVIDENCE/alembic.log"

  API_PORT="$(free_port)"
  (cd "$BACKEND" && DATABASE_URL="$(db_url)" exec "$(venv_python)" -m uvicorn main:app --host 127.0.0.1 --port "$API_PORT") \
    > "$EVIDENCE/server.log" 2>&1 &
  API_PID=$!
  printf 'API_PORT=%s\nAPI_PID=%s\nGIT_REV=%s\n' "$API_PORT" "$API_PID" "$(git -C "$REPO" rev-parse --short HEAD)" >> "$STATE"

  # Usable = the list endpoint answers 200, which needs the app, the DB connection and the migrated table.
  for _ in $(seq 60); do
    [ "$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$API_PORT/api/v1/conversations/")" = 200 ] && break
    sleep 1
  done
  [ "$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$API_PORT/api/v1/conversations/")" = 200 ] \
    || die "API not usable, see $EVIDENCE/server.log (verify.sh down to clean up)"

  echo "ready: http://127.0.0.1:$API_PORT  db=127.0.0.1:$PG_PORT  evidence=$EVIDENCE"
}

cmd_doctor() {
  load_state
  local ok=1
  check() { if eval "$2" >/dev/null 2>&1; then echo "ok   $1"; else echo "FAIL $1"; ok=0; fi; }
  echo "run=$RUN_ID rev=$GIT_REV (HEAD now $(git -C "$REPO" rev-parse --short HEAD))"
  check "server process $API_PID alive" "kill -0 $API_PID"
  check "db container $PG_CONTAINER running" "[ \"\$(docker inspect -f '{{.State.Running}}' $PG_CONTAINER)\" = true ]"
  check "port $API_PORT serves this app's OpenAPI" "curl -sf http://127.0.0.1:$API_PORT/openapi.json | grep -q '/api/v1/conversations/'"
  check "GET /api/v1/conversations/ returns 200" "[ \"\$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:$API_PORT/api/v1/conversations/)\" = 200 ]"
  check "db at alembic head" "[ \"\$(docker exec $PG_CONTAINER psql -h 127.0.0.1 -U postgres -d rag_app -tAc 'select version_num from alembic_version')\" = \"\$(cd $BACKEND && $(venv_python) -m alembic heads 2>/dev/null | awk '{print \$1}')\" ]"
  [ "$ok" = 1 ] || exit 1
}

# call <label> <METHOD> <path> [json-body]: records request, status and body to $EVIDENCE/<label>.txt
cmd_call() {
  load_state
  [ $# -ge 3 ] || die "usage: call <label> <METHOD> <path> [json-body]"
  local label="$1" method="$2" path="$3" body="${4:-}" out="$EVIDENCE/$1.txt"
  local args=(-s -X "$method" -w '\nHTTP %{http_code}\n' "http://127.0.0.1:$API_PORT$path")
  [ -n "$body" ] && args+=(-H 'Content-Type: application/json' --data "$body")
  { echo "> $method $path"; [ -n "$body" ] && echo "> $body"; echo; curl "${args[@]}"; } | tee "$out"
}

# sql <label> <query>: read the stored state directly, the second view for mutation proofs
cmd_sql() {
  load_state
  [ $# -eq 2 ] || die "usage: sql <label> <query>"
  { echo "> $2"; docker exec "$PG_CONTAINER" psql -h 127.0.0.1 -U postgres -d rag_app -c "$2"; } | tee "$EVIDENCE/$1.txt"
}

cmd_logs() { load_state; tail -n 50 "$EVIDENCE/server.log"; }

cmd_down() {
  load_state
  if [ -n "${API_PID:-}" ]; then kill "$API_PID" 2>/dev/null || true; fi
  docker rm -f "$PG_CONTAINER" >/dev/null 2>&1 || true
  rm -f "$STATE"
  echo "stopped run $RUN_ID; evidence kept at $EVIDENCE"
}

case "${1:-}" in
  up|doctor|call|sql|logs|down) c="$1"; shift; "cmd_$c" "$@" ;;
  *) die "usage: verify.sh up | doctor | call <label> <METHOD> <path> [json] | sql <label> <query> | logs | down" ;;
esac
