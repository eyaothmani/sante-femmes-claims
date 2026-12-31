"""Démarre le site et l'ouvre dans le navigateur : python src/top10/lancer.py"""

import sys
import threading
import webbrowser
from pathlib import Path

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from top10.api import SITE, app

ADRESSE = "http://127.0.0.1:8000"

if __name__ == "__main__":
    if not SITE.exists():
        print("Le site n'est pas construit : cd web, puis npm install et npm run build.")
        print(f"L'API marche quand même : {ADRESSE}/docs")
        ouvrir = f"{ADRESSE}/docs"
    else:
        ouvrir = ADRESSE
    threading.Timer(2, webbrowser.open, [ouvrir]).start()
    print(f"Prêt : {ouvrir}\nGarde cette fenêtre ouverte. Ferme-la quand tu as fini.")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")
