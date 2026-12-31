"""Télécharge les études enregistrées sur l'endométriose (ClinicalTrials.gov) dans un CSV.

Usage : python src/top10/essais.py
"""

import csv
import json
import time
import urllib.parse
import urllib.request
from http.client import HTTPException
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "data" / "top10" / "essais.csv"
API = "https://clinicaltrials.gov/api/v2/studies"
CHAMPS = ["nct", "titre", "statut", "type", "phase", "tirage_au_sort", "debut", "fin_prevue",
          "participantes", "interventions", "objectif_principal", "pays", "promoteur",
          "type_promoteur", "resultats_publies", "lien"]


def lire(jeton):
    p = {"query.cond": "endometriosis", "pageSize": 200, "countTotal": "true", "format": "json"}
    if jeton:
        p["pageToken"] = jeton
    for essai in range(5):
        try:
            with urllib.request.urlopen(f"{API}?{urllib.parse.urlencode(p)}", timeout=60) as r:
                return json.load(r)
        except (OSError, HTTPException, json.JSONDecodeError) as e:
            erreur = e
            time.sleep(3 * (essai + 1))
    raise RuntimeError(f"ClinicalTrials.gov ne répond pas : {erreur}")


def aplatir(etude):
    p = etude["protocolSection"]
    ident, statut = p["identificationModule"], p["statusModule"]
    plan = p.get("designModule", {})
    promoteur = p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
    lieux = p.get("contactsLocationsModule", {}).get("locations", [])
    nct = ident["nctId"]
    return {
        "nct": nct,
        "titre": ident.get("briefTitle", ""),
        "statut": statut.get("overallStatus", ""),
        "type": plan.get("studyType", ""),
        "phase": "|".join(plan.get("phases", [])),
        "tirage_au_sort": plan.get("designInfo", {}).get("allocation", "") == "RANDOMIZED",
        "debut": statut.get("startDateStruct", {}).get("date", ""),
        "fin_prevue": statut.get("completionDateStruct", {}).get("date", ""),
        "participantes": plan.get("enrollmentInfo", {}).get("count", ""),
        "interventions": "|".join(i.get("name", "") for i in p.get("armsInterventionsModule", {}).get("interventions", [])),
        "objectif_principal": "|".join(o.get("measure", "") for o in p.get("outcomesModule", {}).get("primaryOutcomes", [])),
        "pays": "|".join(sorted({x["country"] for x in lieux if x.get("country")})),
        "promoteur": promoteur.get("name", ""),
        "type_promoteur": promoteur.get("class", ""),
        "resultats_publies": bool(etude.get("hasResults")),
        "lien": f"https://clinicaltrials.gov/study/{nct}",
    }


def main():
    lignes, jeton, total = {}, None, None
    while True:
        page = lire(jeton)
        total = page.get("totalCount", total)
        for e in page["studies"]:
            ligne = aplatir(e)
            lignes[ligne["nct"]] = ligne
        jeton = page.get("nextPageToken")
        if not jeton:
            break
    if len(lignes) != total:
        raise RuntimeError(f"{len(lignes)} études reçues, {total} annoncées : relance")
    with open(SORTIE, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, CHAMPS, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes[n] for n in sorted(lignes))
    print(len(lignes), "études dans", SORTIE)


if __name__ == "__main__":
    main()
