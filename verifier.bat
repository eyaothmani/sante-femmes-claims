@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
set NOM=%1
if "%NOM%"=="" set NOM=eya
.venv\Scripts\python.exe src\top10\annoter.py %NOM% --verifier
pause
