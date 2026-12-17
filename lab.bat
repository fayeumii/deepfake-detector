@echo off
cd /d "%~dp0"
if not exist .venv (echo Run setup-dl.bat first. & exit /b 1)
call .venv\Scripts\activate.bat
jupyter lab notebooks
