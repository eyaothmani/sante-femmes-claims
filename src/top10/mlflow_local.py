"""Ouvre les 22 essais de Kaggle dans l'interface MLflow, sur ce PC.

Usage : python src/top10/mlflow_local.py resultats_top10_v2.zip   (le zip la première fois seulement)
"""

import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path

DOSSIER = Path(__file__).resolve().parents[2] / "data" / "private" / "mlflow"
BASE = DOSSIER / "mlflow.db"
COLONNES = [("experiments", "artifact_location"), ("runs", "artifact_uri"), ("logged_models", "artifact_location"),
            ("model_versions", "source"), ("model_versions", "storage_location")]


def importer(chemin):
    with zipfile.ZipFile(chemin) as z:
        for nom in z.namelist():
            if nom == "mlflow.db" or nom.startswith("mlartifacts/"):
                z.extract(nom, DOSSIER)


def corriger_chemins():
    # Les chemins enregistrés sont ceux de Kaggle : on les remplace par ceux de ce PC.
    with sqlite3.connect(BASE) as base:
        for table, colonne in COLONNES:
            existe = [c[1] for c in base.execute(f"PRAGMA table_info({table})")]
            if colonne in existe:
                base.execute(f"UPDATE {table} SET {colonne} = replace({colonne}, 'file:///kaggle/working', ?)", [DOSSIER.as_uri()])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        importer(sys.argv[1])
    if not BASE.exists():
        sys.exit("Donne le zip de Kaggle : python src/top10/mlflow_local.py resultats_top10_v2.zip")
    corriger_chemins()
    print("MLflow : http://127.0.0.1:5000   Garde cette fenêtre ouverte.")
    subprocess.run([sys.executable, "-m", "mlflow", "ui", "--backend-store-uri", f"sqlite:///{BASE.as_posix()}", "--port", "5000"], check=False)
