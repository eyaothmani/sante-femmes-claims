@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
.venv\Scripts\python.exe -c "import fastapi, uvicorn" 2>nul || .venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe src\top10\lancer.py
pause
