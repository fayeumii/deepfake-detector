@echo off
rem Adds PyTorch, timm, scikit-learn and JupyterLab to .venv and registers a Jupyter kernel.
cd /d "%~dp0"
py -3 --version >nul 2>&1 && (set PY=py -3) || (set PY=python)
%PY% -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)"
if errorlevel 1 (echo Python 3.10 to 3.13 is required, 3.11 recommended. & exit /b 1)
if not exist .venv (%PY% -m venv .venv || exit /b 1)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip || exit /b 1
pip install -r requirements-dl.txt || exit /b 1
python -m ipykernel install --user --name deepfake-dl --display-name "Deepfake DL (Python)" || exit /b 1
python check_dl.py || exit /b 1
echo.
echo Done. Start JupyterLab with:  lab.bat   (pick the kernel "Deepfake DL (Python)")
