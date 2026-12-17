#!/usr/bin/env bash
# Creates .venv and installs everything the web app needs.
set -e
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
"$PY" -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)" || {
  echo "Python 3.10 to 3.13 is required (3.11 recommended). Found: $("$PY" --version)"; exit 1; }
"$PY" -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python check_env.py
echo
echo "Done. Start the app with:  ./run.sh"
