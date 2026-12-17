#!/usr/bin/env bash
cd "$(dirname "$0")"
[ -d .venv ] || { echo "Run ./setup-dl.sh first."; exit 1; }
. .venv/bin/activate
jupyter lab notebooks
