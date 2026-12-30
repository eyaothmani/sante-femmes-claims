@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [1/3] Creation de .venv ...
python -m venv --clear .venv || goto erreur
echo [2/3] Installation, quelques minutes ...
.venv\Scripts\python.exe -m pip install -e ".[dev]" || goto erreur
echo [3/3] Verification ...
.venv\Scripts\claims.exe validate || goto erreur
echo.
echo OK, tout est pret.
pause
exit /b 0
:erreur
echo.
echo ERREUR : copie les lignes au-dessus et envoie-les.
pause
exit /b 1
