@echo off
rem Creates .venv and installs everything the web app needs.
cd /d "%~dp0"
py -3 --version >nul 2>&1 && (set PY=py -3) || (set PY=python)
%PY% -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)"
if errorlevel 1 (echo Python 3.10 to 3.13 is required, 3.11 recommended. Install it from python.org and tick "Add to PATH". & exit /b 1)
%PY% -m venv .venv || exit /b 1
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip || exit /b 1
pip install -r requirements.txt || exit /b 1
python check_env.py || exit /b 1
echo.
echo Done. Start the app with:  run.bat
