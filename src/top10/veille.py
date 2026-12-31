"""Les nouveaux articles du mois, classés par le modèle : python src/top10/veille.py

Écrit data/top10/resultats/nouveautes.json et met à jour essais.csv. Les pourcentages publiés
ne changent pas : ils restent ceux du calcul daté dans resultats.json.
"""

import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from http.client import HTTPException
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from top10 import essais
from top10.annoter import EFETCH, ecrire_atomique, lire_xml
from top10.api import RESULTATS, lire_articles
from top10.idee import IndisponibleError, Moteur

JOURS = 31
ESEARCH = EFETCH.replace("efetch", "esearch")
LOT = 200


def demander(url, champs):
    corps = urllib.parse.urlencode(champs).encode()
    for essai in range(5):
        try:
            with urllib.request.urlopen(url, corps, timeout=90) as r:
                return r.read()
        except (OSError, HTTPException):
            time.sleep(3 * (essai + 1))
    raise RuntimeError("PubMed ne répond pas, relance plus tard")


def nouveaux_pmids(connus, aujourdhui):
    debut = aujourdhui - timedelta(days=JOURS)
    recherche = f'endometriosis[ti] AND hasabstract AND ("{debut:%Y/%m/%d}"[crdt] : "{aujourdhui:%Y/%m/%d}"[crdt])'
    r = json.loads(demander(ESEARCH, {"db": "pubmed", "term": recherche, "retmode": "json", "retmax": 5000}))
    return [p for p in r["esearchresult"]["idlist"] if p not in connus]


def classer(moteur, fiches):
    """Même texte que pendant l'entraînement : titre, puis résumé."""
    if not fiches:
        return []
    textes = [f"{a['titre']} {' '.join(x['texte'] for x in a['resume'])}" for a in fiches.values()]
    notes = moteur.classer(moteur.encodeur(textes))
    return [
        {"pmid": p, "titre": a["titre"], "revue": a["revue"],
         "questions": [int(q) for q, x in zip(moteur.questions, n, strict=True) if x >= 0.5]}
        for (p, a), n in zip(fiches.items(), notes, strict=True)
    ]


def main():
    aujourdhui = datetime.now(timezone.utc).date()
    articles = lire_articles()
    pmids = nouveaux_pmids({a["pmid"] for a in articles}, aujourdhui)
    fiches = {}
    for i in range(0, len(pmids), LOT):
        fiches |= lire_xml(demander(EFETCH, {"db": "pubmed", "id": ",".join(pmids[i : i + LOT]), "retmode": "xml"}))
        time.sleep(0.4)
    # Même filtre que pour l'entraînement : un résumé trop court ne se classe pas.
    fiches = {p: a for p, a in fiches.items() if len(" ".join(x["texte"] for x in a["resume"])) > 200}
    sortie = {"date": aujourdhui.isoformat(), "jours": JOURS, "articles": classer(Moteur(RESULTATS, articles), fiches)}
    essais.main()
    ecrire_atomique(RESULTATS / "nouveautes.json", json.dumps(sortie, ensure_ascii=False, indent=1) + "\n")
    print(len(sortie["articles"]), "nouveaux articles")


if __name__ == "__main__":
    try:
        main()
    except IndisponibleError as e:
        sys.exit(f"ERREUR : {e}")
