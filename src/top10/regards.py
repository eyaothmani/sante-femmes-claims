"""Ce que les dix pourcentages ne montrent pas : l'animal, la participation, les absentes, les pays,
les promesses, les articles gratuits et les articles retirés.

Usage : python src/top10/regards.py
Lit articles.csv.gz, télécharge les fiches PubMed, écrit data/top10/resultats/regards.json.
Ce sont des comptages de mots-clés et de titres, pas des prédictions du modèle.
"""

import csv
import gzip
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from top10 import ignorance, promesses
from top10.annoter import CACHE, DONNEES, EFETCH, ecrire_atomique, texte

RESULTATS = DONNEES / "resultats"
FICHES = CACHE.with_name("fiches.json")
APRES = 2018
# Cherché dans le titre seulement : un mot perdu dans un résumé ne fait pas un sujet.
ABSENTES = {
    "adolescentes": ("Les adolescentes", r"adolescen|teen|young women|young adult"),
    "travail": ("Le travail", (r"\bworkplaces?\b|\bat work\b|\bwork(?:ing)? (?:ability|life|loss|productivity|performance|disability)\b"
                              r"|social lives, work|endometriosis and work\b|\bemploy(?:ment|ees?|ers?)\b|\bfemale workers\b"
                              r"|absenteeism|professional life|return to work|\bcareers?\b|sick leave")),
    "trans": ("Les personnes trans et non binaires", r"transgender|transmasculine|\btrans (?:men|people|and)\b|non-?binary|gender[- ]divers"),
    "noires": ("Les femmes noires", r"\bblack (?:african )?(?:women|woman|patients|people)\b|african[- ]american"),
}
PAYS = {
    "Tunisie": r"tunisi", "Algérie": r"alg[ée]ria?\b|alg[ée]rie", "Maroc": r"morocco|\bmaroc\b",
    "Égypte": r"\begypt\b", "Liban": r"\blebanon\b|\bliban\b", "Arabie saoudite": r"saudi arabia",
    "Turquie": r"\bturkey\b|t[uü]rkiye", "Nigéria": r"\bnigeria\b", "Afrique du Sud": r"south africa",
    "France": r"\bfrance\b", "Italie": r"\bital(?:y|ia)\b",
    "Royaume-Uni": r"united kingdom|\bu\.?k\.?\b|\bengland\b|\bscotland\b|\bwales\b(?<!new south wales)",
    "États-Unis": r"\busa\b|united states|\bu\.s\.a", "Chine": r"\bchina\b(?!, taiwan)",
}


def lire_fiches(contenu):
    """XML de PubMed -> {pmid: {titre, mesh, types, adresses, promesse, ignore}}. Le résumé n'est pas gardé."""
    fiches = {}
    for a in ET.fromstring(contenu).iter("PubmedArticle"):
        c = a.find("MedlineCitation")
        resume = " ".join(texte(x) for x in c.findall("Article/Abstract/AbstractText"))
        fiches[c.findtext("PMID")] = {
            "titre": texte(c.find("Article/ArticleTitle")),
            "mesh": [texte(m) for m in c.findall("MeshHeadingList/MeshHeading/DescriptorName")],
            "types": [texte(t) for t in c.findall("Article/PublicationTypeList/PublicationType")],
            "adresses": sorted({texte(x) for x in c.iter("Affiliation")}),
            "promesse": promesses.promet(resume),
            "ignore": ignorance.sujets(resume),
        }
    return fiches


def telecharger(pmids):
    fiches = json.loads(FICHES.read_text(encoding="utf-8")) if FICHES.exists() else {}
    # Une fiche gardée avant l'ajout d'une mesure est retéléchargée.
    manquants = [p for p in pmids if "ignore" not in fiches.get(p, {})]
    for i in range(0, len(manquants), 200):
        corps = urllib.parse.urlencode(
            {"db": "pubmed", "id": ",".join(manquants[i : i + 200]), "retmode": "xml"}
        ).encode()
        for essai in range(5):
            try:
                with urllib.request.urlopen(EFETCH, corps, timeout=90) as r:
                    fiches |= lire_fiches(r.read())
                break
            except (OSError, HTTPException, SyntaxError):
                time.sleep(3 * (essai + 1))
        else:
            raise RuntimeError("PubMed ne répond pas, relance plus tard")
        time.sleep(0.4)
        if i % 4000 == 0:
            print("fiches", i, "/", len(manquants))
    if manquants:
        ecrire_atomique(FICHES, json.dumps(fiches, ensure_ascii=False))
    return fiches


def lire_gratuits(annees):
    """Les articles que PubMed signale comme lisibles gratuitement, année par année."""
    trouves = set()
    for annee in annees:
        corps = urllib.parse.urlencode({
            "db": "pubmed", "term": f"endometriosis[ti] AND free full text[sb] AND {annee}[dp]",
            "retmode": "json", "retmax": 9999,
        }).encode()
        for essai in range(5):
            try:
                with urllib.request.urlopen(EFETCH.replace("efetch", "esearch"), corps, timeout=90) as r:
                    trouves |= set(json.load(r)["esearchresult"]["idlist"])
                break
            except (OSError, HTTPException, KeyError, json.JSONDecodeError):
                time.sleep(3 * (essai + 1))
        else:
            raise RuntimeError("PubMed ne répond pas, relance plus tard")
        time.sleep(0.4)
    return trouves


def gratuits(articles, libres, questions):
    sortie = []
    for q in questions:
        ici = [a["pmid"] in libres for a in articles if float(a[f"q{q}"]) >= 0.5]
        sortie.append({"id": q, "articles": len(ici), "part": part(sum(ici), len(ici))})
    return sortie


def lire_annotations(nom):
    with open(DONNEES / "annotations" / nom, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def part(n, total):
    return round(100 * n / total, 1) if total else 0.0


def animaux(articles, fiches, questions):
    """Seulement les articles déjà indexés par PubMed : les autres n'ont pas de mots-clés."""
    sortie = []
    for q in questions:
        mots = [set(fiches[a["pmid"]]["mesh"]) for a in articles if float(a[f"q{q}"]) >= 0.5]
        mots = [m for m in mots if m]
        avec = sum("Animals" in m for m in mots)
        seuls = sum("Animals" in m and "Humans" not in m for m in mots)
        sortie.append({"id": q, "articles": len(mots), "part": part(avec, len(mots)), "seuls": part(seuls, len(mots))})
    return sorted(sortie, key=lambda x: -x["part"])


def absentes(articles, fiches):
    sortie = []
    for cle, (nom, motif) in ABSENTES.items():
        n = sum(bool(re.search(motif, fiches[a["pmid"]]["titre"].lower())) for a in articles)
        sortie.append({"cle": cle, "nom": nom, "articles": n, "part": round(100 * n / len(articles), 2)})
    return sortie


def pays(articles, fiches):
    sortie = []
    for nom, motif in PAYS.items():
        ici = [a for a in articles if re.search(motif, " ; ".join(fiches[a["pmid"]]["adresses"]).lower())]
        cas = sum("Case Reports" in fiches[a["pmid"]]["types"] for a in ici)
        sortie.append({
            "nom": nom, "articles": len(ici), "cas_isoles": cas, "essais": sum(a["essai"] == "1" for a in ici),
            "questions": {q: sum(float(a[f"q{q}"]) >= 0.5 for a in ici) for q in range(1, 11)},
        })
    return sorted(sortie, key=lambda x: -x["articles"])


def main():
    with gzip.open(RESULTATS / "articles.csv.gz", "rt", encoding="utf-8", newline="") as f:
        tous = list(csv.DictReader(f))
    fiches = telecharger([a["pmid"] for a in tous])
    tous = [a for a in tous if a["pmid"] in fiches]
    recents = [a for a in tous if int(a["annee"]) >= APRES]
    lus = [r["pmid"] for r in lire_annotations("participation_ia.csv") if r["participation"] == "oui"]
    # Un article daté 2020 peut être sorti en ligne fin 2019 : on élargit d'un an de chaque côté.
    annees = [int(a["annee"]) for a in tous]
    libres = lire_gratuits(range(min(annees) - 1, max(annees) + 2))
    retires = {a["pmid"] for a in tous if "Retracted Publication" in fiches[a["pmid"]]["types"]}
    connus = {a["pmid"]: a for a in recents}
    cas = sum("Case Reports" in fiches[a["pmid"]]["types"] for a in tous)
    regards = {
        "date": datetime.now(timezone.utc).date().isoformat(),
        "recents": len(recents),
        "animaux": animaux(recents, fiches, range(1, 11)),
        "participation": [{"pmid": p, "annee": int(connus[p]["annee"]), "titre": connus[p]["titre"]} for p in lus],
        "absentes": absentes(recents, fiches),
        "pays": pays(tous, fiches),
        "cas_isoles": part(cas, len(tous)),
        "promesses": promesses.par_annee(tous, fiches),
        "pistes": promesses.pistes(lire_annotations("pistes_ia.csv"), tous, fiches),
        "gratuits": gratuits(recents, libres, range(1, 11)),
        "gratuits_total": part(sum(a["pmid"] in libres for a in recents), len(recents)),
        "retires": len(retires),
        "ignorance": ignorance.resumer(tous, fiches),
    }
    with gzip.GzipFile(RESULTATS / "drapeaux.csv.gz", "wb", mtime=0) as f:
        lignes = [f"{a['pmid']},{int(a['pmid'] in libres)},{int(a['pmid'] in retires)}" for a in tous]
        f.write(("pmid,gratuit,retire\n" + "\n".join(lignes) + "\n").encode())
    ecrire_atomique(RESULTATS / "regards.json", json.dumps(regards, ensure_ascii=False, indent=1) + "\n")
    print("Écrit :", RESULTATS / "regards.json")


if __name__ == "__main__":
    main()
