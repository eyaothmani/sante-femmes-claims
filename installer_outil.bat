@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
echo [1/2] Installation ...
.venv\Scripts\python.exe -m pip install -e ".[dev,outil]" || goto erreur
echo [2/2] Le modele lit les essais, quelques minutes ...
.venv\Scripts\python.exe src\top10\preparer_essais.py || goto erreur
pause
exit /b 0
:erreur
echo.
echo ERREUR : copie les lignes au-dessus et envoie-les.
pause
exit /b 1
