#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

PY="../.venv/bin/python"
if [ ! -x "$PY" ]; then PY=".venv/bin/python"; fi
if [ ! -x "$PY" ]; then PY="python3"; fi

"$PY" -m daymark init
echo "Dashboard: http://127.0.0.1:${PORT:-7861}"
exec "$PY" -m daymark serve --port "${PORT:-7861}"
