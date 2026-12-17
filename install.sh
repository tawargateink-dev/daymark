#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
  echo "Creating a local virtual environment..."
  python3 -m venv .venv
fi

echo "Installing dependencies..."
.venv/bin/pip install --quiet -r requirements.txt

echo "Preparing your starter checklist..."
.venv/bin/python -m daymark init

echo ""
echo "Done. Start the dashboard with:"
echo "  .venv/bin/python -m daymark serve"
echo "Then open http://127.0.0.1:7861"
