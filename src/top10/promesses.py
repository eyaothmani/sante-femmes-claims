"""Ce que les articles promettent, et ce qui a été essayé chez des femmes.

Deux mesures simples, sans prédiction du modèle :
- une « promesse » : la fin du résumé parle d'un futur traitement (mots-clés, donc approximatif) ;
- une « piste » : une substance nommée dans le titre d'un article qui promet un traitement.
Les noms viennent des substances indexées par PubMed. Une IA a lu la liste et cherché chaque
piste dans ClinicalTrials.gov et dans nos articles (annotations/pistes_ia.csv).
"""

import re

VERS = r"(?:novel|new|potential|promising|possible|alternative|candidate|effective)"
QUOI = r"(?:therap\w+|treatments?|targets?|drugs?|agents?|candidates?|strateg\w+)"
PROMESSE = re.compile(
    rf"{VERS}\s+(?:[\w-]+\s+){{0,4}}{QUOI}"
    r"|therapeutic (?:target|potential|strateg|agent|option|candidate|value|effect)"
    r"|(?:could|may|might) (?:be|serve|provide|represent|offer)[^.]{0,80}(?:treat|therap)"
)


def promet(resume):
    """Seulement les deux dernières phrases : c'est là que les auteurs concluent."""
    fin = " ".join(re.split(r"(?<=[.])\s+", resume.strip())[-2:]).lower()
    return bool(PROMESSE.search(fin))


def est_revue(fiche):
    return any("Review" in t for t in fiche["types"])


def par_annee(articles, fiches):
    sortie = []
    for annee in sorted({a["annee"] for a in articles}):
        ici = [fiches[a["pmid"]] for a in articles if a["annee"] == annee]
        ici = [f for f in ici if not est_revue(f)]
        n = sum(f["promesse"] for f in ici)
        sortie.append({"annee": int(annee), "articles": n, "part": round(100 * n / len(ici), 1) if ici else 0.0})
    return sortie


def pistes(lues, articles, fiches):
    choisis = [(a, fiches[a["pmid"]]) for a in articles if fiches[a["pmid"]]["promesse"]]
    choisis = [(a, f) for a, f in choisis if not est_revue(f)]
    sortie = []
    for ligne in lues:
        motif = re.compile(ligne["motif"])
        ici = sorted((int(a["annee"]), a["pmid"]) for a, f in choisis if motif.search(f["titre"].lower()))
        if not ici:
            continue
        sortie.append({
            "nom": ligne["nom"], "debut": ici[0][0], "pmid": ici[0][1], "articles": len(ici),
            "essais": [x for x in ligne["essais"].split("|") if x],
            "publies": [x for x in ligne["articles_humains"].split("|") if x],
        })
    return sorted(sortie, key=lambda x: (x["debut"], x["nom"]))
