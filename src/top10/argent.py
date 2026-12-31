"""Où va l'argent des NIH (États-Unis) pour les projets dont le titre parle d'endométriose.

Le registre compte un grand centre et ses volets séparément. On ne garde que le centre, pour ne pas
compter le même argent deux fois. Le classement vient d'une lecture des titres faite par une IA
(annotations/financements_ia.csv), avec les mêmes règles que pour les articles.
"""

from collections import defaultdict

from top10.annoter import DONNEES
from top10.etudes import lire_csv

DEPUIS, JUSQUA = 2018, 2026


def charger(dossier=DONNEES):
    lus = {r["projet"]: {int(q) for q in r["questions"].split("|")} for r in lire_csv(dossier / "annotations" / "financements_ia.csv")}
    montants, a_lire = defaultdict(float), set()
    for r in lire_csv(dossier / "financements.csv"):
        if r["sous_projet"] or not DEPUIS <= int(r["annee"] or 0) <= JUSQUA:
            continue
        if r["projet"] in lus:
            montants[r["projet"]] += float(r["montant"] or 0)
        else:
            a_lire.add(r["projet"])
    if not montants:
        return None
    total = sum(montants.values())
    questions = []
    for q in range(1, 11):
        ici = [m for p, m in montants.items() if q in lus[p]]
        questions.append({"id": q, "projets": len(ici), "millions": round(sum(ici) / 1e6, 1), "part": round(100 * sum(ici) / total, 1)})
    return {"depuis": DEPUIS, "projets": len(montants), "a_lire": len(a_lire), "millions": round(total / 1e6), "questions": questions}
