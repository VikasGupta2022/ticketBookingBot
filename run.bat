@echo off
title District Timed Drop Assistant
cd /d "%~dp0"

if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

python main.py
echo.
pause
