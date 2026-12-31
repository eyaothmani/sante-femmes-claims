"""Les projets sur l'endométriose payés par les NIH (États-Unis) : python src/top10/financement.py

Écrit data/top10/financements.csv : une ligne par projet et par année.
"""

import csv
import json
import ssl
import sys
import time
import urllib.request
from http.client import HTTPException
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "data" / "top10" / "financements.csv"
API = "https://api.reporter.nih.gov/v2/projects/search"
PAGE = 500
CHAMPS = ["appl_id", "projet", "sous_projet", "annee", "titre", "montant", "organisme", "pays", "institut"]


def contexte():
    """Vérifie le certificat avec Windows ou macOS, qui connaissent plus d'autorités que Python."""
    try:
        import truststore
    except ImportError:
        return ssl.create_default_context()
    return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)


def demander(debut):
    corps = json.dumps({
        "criteria": {"advanced_text_search": {
            "operator": "and", "search_field": "projecttitle", "search_text": "endometriosis"}},
        "offset": debut, "limit": PAGE, "sort_field": "appl_id", "sort_order": "asc",
    }).encode()
    erreur = None
    for essai in range(5):
        try:
            demande = urllib.request.Request(API, corps, {"Content-Type": "application/json", "Accept": "application/json"})
            with urllib.request.urlopen(demande, timeout=90, context=contexte()) as r:
                return json.load(r)
        except (OSError, HTTPException, json.JSONDecodeError) as e:
            if "CERTIFICATE_VERIFY_FAILED" in str(e):
                raise RuntimeError(f"certificat refusé, copie cette ligne : {e}") from None
            erreur = e
            time.sleep(3 * (essai + 1))
    raise RuntimeError(f"NIH RePORTER ne répond pas : {erreur}")


def aplatir(p):
    organisme = p.get("organization") or {}
    return {
        "appl_id": p["appl_id"],
        "projet": p.get("core_project_num") or p.get("project_num") or "",
        "sous_projet": p.get("subproject_id") or "",
        "annee": p.get("fiscal_year") or "",
        "titre": " ".join((p.get("project_title") or "").split()),
        "montant": p.get("award_amount") or "",
        "organisme": organisme.get("org_name") or "",
        "pays": organisme.get("org_country") or "",
        "institut": (p.get("agency_ic_admin") or {}).get("abbreviation") or "",
    }


def main():
    lignes, total = {}, None
    while total is None or len(lignes) < total:
        page = demander(len(lignes))
        total = page["meta"]["total"]
        avant = len(lignes)
        for p in page["results"]:
            lignes[p["appl_id"]] = aplatir(p)
        if len(lignes) == avant:
            break
        print(len(lignes), "/", total)
        time.sleep(1)  # les NIH demandent une requête par seconde au maximum
    if not lignes or len(lignes) != total:
        raise RuntimeError(f"{len(lignes)} projets reçus, {total} annoncés : relance")
    with open(SORTIE, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, CHAMPS, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes[i] for i in sorted(lignes))
    print("\nOK :", len(lignes), "lignes dans data/top10/financements.csv")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:
        sys.exit(f"ERREUR : {e}")
