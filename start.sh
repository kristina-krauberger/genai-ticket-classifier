#!/usr/bin/env bash
# Starts the three local services. Press Ctrl+C to stop all of them.
#
# Does not install anything and does not write to backend/.env.
# Override a port by exporting it first, e.g. FRONTEND_PORT=8015 ./start.sh

set -u

cd "$(dirname "$0")" || exit 1

BACKEND_PORT="${BACKEND_PORT:-8001}"
FRONTEND_PORT="${FRONTEND_PORT:-8000}"
STREAMLIT_PORT="${STREAMLIT_PORT:-8501}"

fail() { printf '\n  %s\n\n' "$1" >&2; exit 1; }

# --- prerequisites -------------------------------------------------
[ -d .venv ] || fail "No .venv found. Create it with: python3 -m venv .venv"
# shellcheck source=/dev/null
. .venv/bin/activate

python -c 'import flask, streamlit' 2>/dev/null ||
  fail "Dependencies are missing. Run: python -m pip install -r backend/requirements.txt"

[ -f backend/.env ] ||
  fail "backend/.env is missing. Copy it with: cp backend/.env.example backend/.env"

grep -qE '^(GEMINI|OPENAI)_API_KEY=.+' backend/.env ||
  printf '  Note: no cloud API key in backend/.env. Only the local model will work.\n'

# --- ports ---------------------------------------------------------
port_free() {
  python - "$1" <<'PY'
import socket, sys
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    s.bind(("127.0.0.1", int(sys.argv[1])))
except OSError:
    sys.exit(1)
finally:
    s.close()
PY
}

check_port() {
  port_free "$1" ||
    fail "Port $1 is already in use ($2). Stop that process, or start with ${3}=<other port>."
}

check_port "$BACKEND_PORT"   "backend API"          BACKEND_PORT
check_port "$FRONTEND_PORT"  "Shoply frontend"      FRONTEND_PORT
check_port "$STREAMLIT_PORT" "Streamlit dashboards" STREAMLIT_PORT

# --- start ---------------------------------------------------------
mkdir -p .run
PIDS=()

cleanup() {
  trap - INT TERM EXIT
  printf '\n  Stopping services...\n'
  for pid in ${PIDS[@]+"${PIDS[@]}"}; do
    kill "$pid" 2>/dev/null
  done
  wait 2>/dev/null
  printf '  Stopped.\n'
}
trap cleanup INT TERM EXIT

BACKEND_PORT="$BACKEND_PORT" python backend/app.py >.run/backend.log 2>&1 &
PIDS+=($!)

( cd frontend && exec python -m http.server "$FRONTEND_PORT" --bind 127.0.0.1 ) \
  >.run/frontend.log 2>&1 &
PIDS+=($!)

python -m streamlit run backend/ui/app.py \
  --server.port "$STREAMLIT_PORT" \
  --server.address 127.0.0.1 \
  --server.headless true \
  >.run/streamlit.log 2>&1 &
PIDS+=($!)

cat <<EOF

  Shoply frontend       http://127.0.0.1:$FRONTEND_PORT
  Streamlit dashboards  http://127.0.0.1:$STREAMLIT_PORT
  Backend API           http://127.0.0.1:$BACKEND_PORT/health

  Logs: .run/backend.log, .run/frontend.log, .run/streamlit.log
  Press Ctrl+C to stop all three.

EOF

wait
