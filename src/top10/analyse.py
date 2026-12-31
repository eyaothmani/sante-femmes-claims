"""Du zip de Kaggle aux résultats publiés.

Usage : python src/top10/analyse.py resultats_top10.zip
Écrit data/top10/resultats/resultats.json (les chiffres) et articles.csv.gz (la liste).
"""

import io
import json
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from http.client import HTTPException
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from top10 import controle
from top10.annoter import CACHE, DONNEES, EFETCH, ecrire_atomique, lire_annotations, lire_xml

SORTIE = DONNEES / "resultats"
AVANT, APRES = (2008, 2016), (2018, 2026)
SEUIL = 0.5
SCORE_MIN = 0.5  # en dessous, le modèle se trompe trop pour publier une tendance
TIRAGES = 300
# Mots-clés posés par PubMed, sans lien avec nos exemples : ils servent de second avis.
MESH = {
    2: r"Gene Expression|Polymorphism|MicroRNAs|Stromal Cells|Genetic Predisposition|Risk Factors",
    3: r"Education, Medical|Clinical Competence|Health Knowledge, Attitudes|Education, Nursing",
    4: r"Ultrasonography|Magnetic Resonance Imaging|Biomarkers|Sensitivity and Specificity",
    5: r"Infertility|Fertiliz|Pregnancy Rate|Fertility",
    6: r"Delayed Diagnosis|Diagnostic Errors",
    7: r"Depress|Anxiety|Stress, Psychological|Fatigue|Mental Health|Adaptation, Psychological",
    8: r"Treatment Outcome|Gynecologic Surgical|Laparoscopy",
    9: r"Recurrence|Disease Progression|Secondary Prevention",
    10: r"Progestins|Contraceptives, Oral|Pain Management|Exercise|Acupuncture|Analges|Nandrolone",
}


def charger(chemin):
    """Lit les deux formats de zip et les ramène à la même forme."""
    with zipfile.ZipFile(chemin) as z:
        noms = z.namelist()
        infos = json.loads(z.read("infos.json"))
        table = pd.read_csv(z.open("predictions.csv"), dtype={"pmid": str})
        vecteurs = None
        if "vecteurs.npy" in noms:
            vecteurs = np.load(io.BytesIO(z.read("vecteurs.npy"))).astype("float32")
        if "comparaison.csv" in noms:
            comparaison = pd.read_csv(z.open("comparaison.csv"))
            gagnant = comparaison[comparaison.candidat == infos["gagnant"]].iloc[0]
            scores = {q: float(gagnant[f"q{q}"]) for q in range(1, 11)}
            colonnes = {q: f"q{q}" for q in scores}
            fichiers = ["ia", "ia_complement"]
            classeur = infos["gagnant"].split("+")[1]
            infos["modele"] = infos["gagnant"]
            infos["candidats"] = len(comparaison)
        else:
            mesures = pd.read_csv(z.open("mesures.csv"))
            scores = dict(zip(mesures.question, mesures.bert, strict=True))
            colonnes = {q: f"q{q}_bert" for q in scores}
            fichiers, classeur = ["ia"], "logreg_c10"
            infos["candidats"] = 2
    exemples = {}
    for f in fichiers:
        for p, a in lire_annotations(DONNEES / "annotations" / f"{f}.csv").items():
            exemples[p] = a["questions"].split("|")
    proba = pd.DataFrame({q: table[c] for q, c in colonnes.items()})
    if vecteurs is not None and len(vecteurs) != len(table):
        raise ValueError("vecteurs et prédictions n'ont pas la même longueur")
    return table, proba, scores, vecteurs, exemples, classeur, infos


def nouveau(classeur):
    if classeur == "svm":
        return LinearSVC(class_weight="balanced", C=1, max_iter=20000)
    c = {"logreg_c1": 1, "logreg_c10": 10}[classeur]
    return LogisticRegression(class_weight="balanced", C=c, max_iter=5000)


def rapport(oui, avant, apres):
    a = oui[avant].mean()
    return oui[apres].mean() / a if a else float("nan")


def incertitude(X, y, positions, classeur, avant, apres, graine=0):
    """Intervalle à 95 % : on retire les exemples et les articles au sort, et on recommence."""
    hasard = np.random.default_rng(graine)
    oui_ex, non_ex = np.where(y == 1)[0], np.where(y == 0)[0]
    i_av, i_ap = np.where(avant)[0], np.where(apres)[0]
    rapports = []
    for _ in range(TIRAGES):
        s = np.r_[hasard.choice(oui_ex, len(oui_ex)), hasard.choice(non_ex, len(non_ex))]
        oui = nouveau(classeur).fit(X[positions[s]], y[s]).decision_function(X) > 0
        a = oui[hasard.choice(i_av, len(i_av))].mean()
        if a:
            rapports.append(oui[hasard.choice(i_ap, len(i_ap))].mean() / a)
    return [round(float(v), 2) for v in np.percentile(rapports, [2.5, 97.5])]


def verdict(score, intervalle, mesh):
    """Une hausse n'est dite « nette » que si le second avis (MeSH) la voit aussi."""
    if score is None:
        return "non_mesuree"
    if score < SCORE_MIN or intervalle is None:
        return "trop_faible"
    bas, haut = intervalle
    if bas > 1:
        return "progresse" if mesh is not None and mesh >= 1.2 else "peut_etre"
    if haut < 1:
        return "recule" if mesh is None or mesh <= 0.9 else "stable"
    return "stable"


def calculer(table, proba, scores, vecteurs, exemples, classeur):
    annee = table.annee.to_numpy()
    avant, apres = (annee >= AVANT[0]) & (annee <= AVANT[1]), (annee >= APRES[0]) & (annee <= APRES[1])
    essai = table.types.fillna("").str.contains("Randomized Controlled Trial").to_numpy()
    mesh = table.mesh.fillna("")
    indexe = (mesh != "").to_numpy()
    place = pd.Series(table.index, index=table.pmid)
    connus = [p for p in exemples if p in place.index]
    positions = place[connus].to_numpy()
    grille = json.loads((DONNEES / "questions.json").read_text(encoding="utf-8"))["questions"]
    sorties = []
    for q in grille:
        n = q["id"]
        ligne = {**q, "score": None, "avant": None, "apres": None, "rapport": None,
                 "intervalle": None, "mesh": None, "essais_avant": None, "essais_apres": None,
                 "annees": None}
        if n in proba:
            oui = (proba[n] >= SEUIL).to_numpy()
            y = np.array([int(str(n) in exemples[p]) for p in connus])
            if n in MESH:
                m = mesh.str.contains(MESH[n]).to_numpy()
                r = rapport(m, avant & indexe, apres & indexe)
                ligne["mesh"] = round(float(r), 2) if np.isfinite(r) else None
            if vecteurs is not None:
                ligne["intervalle"] = incertitude(vecteurs, y, positions, classeur, avant, apres)
            ligne |= {
                "score": round(float(scores[n]), 2),
                "avant": {"articles": int(oui[avant].sum()), "part": round(100 * oui[avant].mean(), 1)},
                "apres": {"articles": int(oui[apres].sum()), "part": round(100 * oui[apres].mean(), 1)},
                "rapport": round(float(rapport(oui, avant, apres)), 2),
                "essais_avant": int((oui & avant & essai).sum()),
                "essais_apres": int((oui & apres & essai).sum()),
                "annees": [{"annee": int(a), "part": round(100 * oui[annee == a].mean(), 1),
                            "articles": int(oui[annee == a].sum())} for a in sorted(set(annee))],
            }
        ligne["verdict"] = verdict(ligne["score"], ligne["intervalle"], ligne["mesh"])
        sorties.append(ligne)
        print(n, q["court"], ligne["verdict"], ligne["rapport"], ligne["intervalle"], ligne["mesh"])
    return sorties, int(avant.sum()), int(apres.sum())


def telecharger_titres(pmids):
    """Titre et revue seulement. Les résumés ne sont ni gardés ni publiés."""
    fichier = CACHE.with_name("titres.json")
    titres = json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else {}
    manquants = [p for p in pmids if p not in titres]
    for i in range(0, len(manquants), 200):
        corps = urllib.parse.urlencode(
            {"db": "pubmed", "id": ",".join(manquants[i : i + 200]), "retmode": "xml"}
        ).encode()
        for essai in range(5):
            try:
                with urllib.request.urlopen(EFETCH, corps, timeout=90) as r:
                    recus = lire_xml(r.read())
                break
            except (OSError, HTTPException, SyntaxError):
                time.sleep(3 * (essai + 1))
        else:
            raise RuntimeError("PubMed ne répond pas, relance plus tard")
        titres |= {p: [a["titre"], a["revue"]] for p, a in recus.items()}
        time.sleep(0.4)
        if i % 4000 == 0:
            print("titres", i, "/", len(manquants))
    ecrire_atomique(fichier, json.dumps(titres, ensure_ascii=False))
    return titres


def enregistrer_moteur(X, proba, X_tout, exemples, table, classeur, infos):
    """Vecteurs compressés et poids du classeur, pour que l'outil n'ait rien à réapprendre."""
    place = pd.Series(table.index, index=table.pmid)
    connus = [p for p in exemples if p in place.index]
    positions = place[connus].to_numpy()
    poids, biais = [], []
    for q in proba:
        y = np.array([int(str(q) in exemples[p]) for p in connus])
        m = nouveau(classeur).fit(X_tout[positions], y)
        poids.append(m.coef_[0])
        biais.append(m.intercept_[0])
    echelle = float(np.abs(X).max()) / 127
    np.savez_compressed(
        SORTIE / "moteur.npz", vecteurs=np.round(X / echelle).astype("int8"), echelle=echelle,
        poids=np.array(poids, "float32"), biais=np.array(biais, "float32"),
        questions=np.array(list(proba)), modele=infos["modele"],
    )


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage : python src/top10/analyse.py resultats_top10.zip")
    table, proba, scores, vecteurs, exemples, classeur, infos = charger(sys.argv[1])
    questions, n_avant, n_apres = calculer(table, proba, scores, vecteurs, exemples, classeur)
    titres = telecharger_titres(table.pmid.tolist())
    liste = pd.DataFrame({
        "pmid": table.pmid, "annee": table.annee,
        "titre": [titres.get(p, ["", ""])[0] for p in table.pmid],
        "revue": [titres.get(p, ["", ""])[1] for p in table.pmid],
        "essai": table.types.fillna("").str.contains("Randomized Controlled Trial").astype(int),
    })
    for q in proba:
        # Arrondi vers le bas : 0,496 ne doit pas devenir 0,50 et passer le seuil.
        liste[f"q{q}"] = np.floor(proba[q] * 100 + 1e-9) / 100
    garde = (liste.titre != "").to_numpy()
    liste = liste[garde]
    SORTIE.mkdir(parents=True, exist_ok=True)
    if vecteurs is not None:
        enregistrer_moteur(vecteurs[garde], proba[garde], vecteurs, exemples, table, classeur, infos)
    liste.to_csv(SORTIE / "articles.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    source = json.loads((DONNEES / "questions.json").read_text(encoding="utf-8"))
    resultats = {
        "meta": {
            "articles": len(table), "avant": n_avant, "apres": n_apres,
            "periodes": {"avant": AVANT, "apres": APRES}, "exemples": len(exemples),
            "annotateur": "ia", "modele": infos["modele"], "candidats": infos["candidats"],
            # Le score corrigé tient compte du fait qu'on a choisi le meilleur parmi plusieurs.
            "score_moyen": round(float(infos.get("score_corrige", np.mean(list(scores.values())))), 2),
            "date": infos["date"], "source": source["source"], "publication": source["publication"],
        },
        "questions": questions,
    }
    resultats = controle.appliquer(resultats)
    ecrire_atomique(SORTIE / "resultats.json", json.dumps(resultats, ensure_ascii=False, indent=1) + "\n")
    print("Écrit dans", SORTIE)


if __name__ == "__main__":
    main()
