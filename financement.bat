@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
.venv\Scripts\python.exe -c "import truststore" 2>nul || .venv\Scripts\python.exe -m pip install -q "truststore>=0.9"
.venv\Scripts\python.exe src\top10\financement.py
pause
