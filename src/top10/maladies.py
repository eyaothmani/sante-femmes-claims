"""Les mêmes questions simples posées à d'autres maladies : python src/top10/maladies.py

Seulement des comptages de PubMed et de ClinicalTrials.gov. Notre modèle n'est pas utilisé ici :
il a appris sur l'endométriose et ne sait rien des autres maladies.
"""

import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from top10.annoter import DONNEES, EFETCH, ecrire_atomique
from top10.essais import API
from top10.etudes import EN_COURS

DEPUIS = 2018
MALADIES = {
    "Endométriose": (["endometriosis"], "endometriosis"),
    "Adénomyose": (["adenomyosis"], "adenomyosis"),
    "SOPK": (["polycystic ovary syndrome", "polycystic ovarian syndrome", "PCOS"], "polycystic ovary syndrome"),
    "Fibromes de l'utérus": (["uterine fibroid", "uterine fibroids", "uterine leiomyoma", "uterine leiomyomas"], "uterine fibroids"),
    "Prééclampsie": (["preeclampsia", "pre-eclampsia"], "preeclampsia"),
    "Ménopause": (["menopause", "menopausal", "postmenopausal"], "menopause"),
    "Vulvodynie": (["vulvodynia", "vestibulodynia"], "vulvodynia"),
}


def lire(url):
    for essai in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except (OSError, HTTPException, json.JSONDecodeError):
            time.sleep(3 * (essai + 1))
    raise RuntimeError(f"Pas de réponse : {urllib.parse.urlsplit(url).hostname}")


def compter(recherche):
    p = urllib.parse.urlencode({"db": "pubmed", "term": recherche, "retmode": "json", "retmax": 0})
    time.sleep(0.4)
    r = lire(f"{EFETCH.replace('efetch', 'esearch')}?{p}")["esearchresult"]
    if "count" not in r:
        raise RuntimeError(f"PubMed refuse la recherche : {recherche}")
    return int(r["count"])


def etudes_en_cours(condition):
    p = {"query.cond": condition, "filter.overallStatus": ",".join(sorted(EN_COURS)), "countTotal": "true", "pageSize": 1}
    return int(lire(f"{API}?{urllib.parse.urlencode(p)}")["totalCount"])


def mesurer(nom, mots, condition, fin):
    titre = " OR ".join(f'"{m}"[ti]' for m in mots)
    base = f"({titre}) AND hasabstract AND {DEPUIS}:{fin}[dp]"
    total = compter(base)
    indexes = compter(f"{base} AND medline[sb]")

    def part(filtre, sur):
        return round(100 * compter(f"{base} AND {filtre}") / sur, 1) if sur else 0.0

    return {
        "nom": nom, "articles": total,
        "animal": part('medline[sb] AND "animals"[mh:noexp]', indexes),
        "gratuit": part("free full text[sb]", total),
        "essais": compter(f'{base} AND "randomized controlled trial"[pt]'),
        "tunisie": compter(f"{base} AND (tunisia[ad] OR tunisie[ad])"),
        "etudes": etudes_en_cours(condition),
    }


def main():
    aujourdhui = datetime.now(timezone.utc).date()
    lignes = [mesurer(nom, mots, c, aujourdhui.year) for nom, (mots, c) in MALADIES.items()]
    lignes.sort(key=lambda x: -x["articles"])
    sortie = {"date": aujourdhui.isoformat(), "depuis": DEPUIS, "maladies": lignes}
    ecrire_atomique(DONNEES / "resultats" / "maladies.json", json.dumps(sortie, ensure_ascii=False, indent=1) + "\n")
    for x in lignes:
        print(x)


if __name__ == "__main__":
    main()
