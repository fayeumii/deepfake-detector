@echo off
cd /d "%~dp0"
if not exist .venv (echo Run setup.bat first. & exit /b 1)
call .venv\Scripts\activate.bat
echo Open http://localhost:8000
uvicorn app:app --host 127.0.0.1 --port 8000
