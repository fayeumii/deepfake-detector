#!/usr/bin/env bash
# Adds PyTorch, timm, scikit-learn and JupyterLab to .venv and registers a Jupyter kernel.
set -e
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
"$PY" -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)" || {
  echo "Python 3.10 to 3.13 is required (3.11 recommended). Found: $("$PY" --version)"; exit 1; }
[ -d .venv ] || "$PY" -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dl.txt
python -m ipykernel install --user --name deepfake-dl --display-name "Deepfake DL (Python)"
python check_dl.py
echo
echo "Done. Start JupyterLab with:  ./lab.sh   (pick the kernel 'Deepfake DL (Python)')"
