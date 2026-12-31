@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist .venv-mlflow (
  echo Installation de MLflow, quelques minutes, une seule fois ...
  python -m venv .venv-mlflow
  .venv-mlflow\Scripts\python.exe -m pip install "mlflow>=3,<4" || goto erreur
)
.venv-mlflow\Scripts\python.exe src\top10\mlflow_local.py
pause
exit /b 0
:erreur
echo ERREUR : copie les lignes au-dessus et envoie-les.
pause
