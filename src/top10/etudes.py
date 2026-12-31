"""Les études en cours (ClinicalTrials.gov), rangées par question.

Le modèle a appris sur des articles publiés : sur ces études, il se trompe une fois sur quatre.
Le classement affiché vient donc d'une lecture du titre et de l'objectif, faite par une IA
(annotations/essais_ia.csv). Une étude arrivée après cette lecture est comptée « à lire ».
"""

import csv

from top10.annoter import DONNEES

EN_COURS = {"RECRUITING", "NOT_YET_RECRUITING", "ACTIVE_NOT_RECRUITING", "ENROLLING_BY_INVITATION"}


def lire_csv(chemin):
    if not chemin.exists():
        return []
    with open(chemin, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def charger(dossier=DONNEES):
    lues = {r["nct"]: {int(q) for q in r["questions"].split("|")} for r in lire_csv(dossier / "annotations" / "essais_ia.csv")}
    en_cours = [e for e in lire_csv(dossier / "essais.csv") if e["statut"] in EN_COURS]
    connues = [e for e in en_cours if e["nct"] in lues]
    par_question = {}
    for q in range(1, 11):
        choisies = [e for e in connues if q in lues[e["nct"]]]
        par_question[q] = [
            {**{c: e[c] for c in ("nct", "titre", "debut", "lien")}, "pays": e["pays"].split("|") if e["pays"] else [],
             "tirage_au_sort": e["tirage_au_sort"] == "True"}
            for e in sorted(choisies, key=lambda e: e["debut"], reverse=True)
        ]
    return {
        "total": len(connues),
        "a_lire": len(en_cours) - len(connues),
        "sans_question": sum(lues[e["nct"]] == {0} for e in connues),
        "par_question": par_question,
    }
