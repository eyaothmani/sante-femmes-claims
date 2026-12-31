"""Fait lire les études enregistrées au modèle : python src/top10/preparer_essais.py

Écrit data/top10/resultats/essais_moteur.npz et essais_classes.csv. Quelques minutes.
"""

import csv
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from top10.api import RESULTATS, lire_articles
from top10.etudes import EN_COURS
from top10.idee import IndisponibleError, Moteur

ESSAIS = RESULTATS.parent / "essais.csv"


def texte(e):
    morceaux = [e["titre"], e["objectif_principal"].replace("|", ". "), e["interventions"].replace("|", ", ")]
    return ". ".join(m for m in morceaux if m)[:2000]


def verifier(moteur, titres, positions):
    """Le modèle de ce PC doit retrouver un article à partir de son titre, comme sur Kaggle."""
    V = moteur.encodeur(titres)
    S = V @ moteur.X.T
    trouves = np.mean([i in np.argsort(-s)[:10] for s, i in zip(S, positions, strict=True)])
    sans_soi = S.copy()
    sans_soi[np.arange(len(positions)), positions] = -1
    moyennes = np.sort(sans_soi, axis=1)[:, -10:].mean(1)
    return float(trouves), [float(x) for x in np.percentile(moyennes, [20, 80])]


def main():
    articles = lire_articles()
    moteur = Moteur(RESULTATS, articles)
    print("Chargement du modèle (la première fois, il se télécharge)...")
    positions = random.Random(2017).sample(range(len(articles)), 400)
    trouves, reperes = verifier(moteur, [articles[i]["titre"] for i in positions], positions)
    print(f"Contrôle : {trouves:.0%} des articles retrouvés à partir de leur titre")
    if trouves < 0.8:
        sys.exit("ERREUR : ce modèle ne correspond pas aux vecteurs. Copie ces lignes et envoie-les.")
    with open(ESSAIS, encoding="utf-8", newline="") as f:
        essais = list(csv.DictReader(f))
    lots = [moteur.encodeur([texte(e) for e in essais[i:i + 64]]) for i in range(0, len(essais), 64) if not print(f"Études : {i} / {len(essais)}")]
    V = np.vstack(lots)
    notes = moteur.classer(V)
    fiches = [{c: e[c] for c in ("nct", "titre", "statut", "debut", "pays", "lien")} for e in essais]
    np.savez_compressed(RESULTATS / "essais_moteur.npz", vecteurs=V.astype("float16"),
                        essais=json.dumps(fiches, ensure_ascii=False), reperes=np.array(reperes))
    with open(RESULTATS / "essais_classes.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["nct", "en_cours", *[f"q{q}" for q in moteur.questions]])
        for e, n in zip(essais, notes, strict=True):
            w.writerow([e["nct"], int(e["statut"] in EN_COURS), *[f"{x:.3f}" for x in n]])
    en_cours = np.array([e["statut"] in EN_COURS for e in essais])
    print("\nÉtudes en cours par question :", int(en_cours.sum()), "au total")
    for q, n in zip(moteur.questions, (notes[en_cours] >= 0.5).sum(0), strict=True):
        print(f"  question {q:2d} : {n}")
    print("\nOK, l'outil est prêt. Lance demarrer.bat.")


if __name__ == "__main__":
    try:
        main()
    except IndisponibleError as e:
        sys.exit(f"ERREUR : {e}")
