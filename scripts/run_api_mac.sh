#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../apps/api"
if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found. On macOS: brew install python@3.11"; exit 1
fi
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
