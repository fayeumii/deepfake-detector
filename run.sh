#!/usr/bin/env bash
cd "$(dirname "$0")"
[ -d .venv ] || { echo "Run ./setup.sh first."; exit 1; }
. .venv/bin/activate
echo "Open http://localhost:8000"
uvicorn app:app --host 127.0.0.1 --port 8000
