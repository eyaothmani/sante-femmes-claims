import csv
import json
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from top10 import annoter

XML = b"""<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>1</PMID><Article>
<Journal><JournalIssue><PubDate><MedlineDate>2019 Jan-Feb</MedlineDate></PubDate></JournalIssue>
<ISOAbbreviation>J Test</ISOAbbreviation></Journal><ArticleTitle>Un <i>titre</i> simple.</ArticleTitle>
<Abstract><AbstractText Label="METHODS">CO<sub>2</sub> ok.</AbstractText></Abstract>
</Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""


def test_echantillon():
    pmids = annoter.lire_echantillon()
    assert len(pmids) == len(set(pmids)) == 200
    with open(RACINE / "data/top10/tirage.csv", encoding="utf-8", newline="") as f:
        tirage = list(csv.DictReader(f))
    assert {t["pmid"] for t in tirage} == set(pmids)
    assert sum(t["strate"] == "hasard" for t in tirage) == 100


def test_xml_balises_et_date():
    a = annoter.lire_xml(XML)["1"]
    assert a["titre"] == "Un titre simple." and a["annee"] == "2019"
    assert a["resume"] == [{"titre": "Methods", "texte": "CO2 ok."}]


@pytest.mark.parametrize("questions", [[], None, [0, 3], [11], ["4"], [True]])
def test_reponses_refusees(questions):
    with pytest.raises(ValueError):
        annoter.valider({"pmid": "1", "questions": questions}, {"1"}, "eya")


def test_serveur_enregistre_et_remplace(tmp_path):
    chemin = tmp_path / "annotations" / "eya.csv"
    resumes = annoter.lire_xml(XML)
    serveur = annoter.creer_serveur("eya", ["1"], resumes, chemin, port=0)
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{serveur.server_port}"

    def poster(corps, genre="application/json"):
        demande = urllib.request.Request(
            base + "/api/annotations", json.dumps(corps).encode(), {"Content-Type": genre}
        )
        return urllib.request.urlopen(demande)

    try:
        poster({"pmid": "1", "questions": [6, 4], "note": 'dit "oui", é'})
        poster({"pmid": "1", "questions": [6, 4], "doute": True, "note": 'dit "oui", é'})
        with pytest.raises(urllib.error.HTTPError):
            poster({"pmid": "1", "questions": [2]}, "text/plain")
        lignes = annoter.lire_annotations(chemin)
        assert len(lignes) == 1
        assert lignes["1"]["questions"] == "4|6" and lignes["1"]["doute"] == "oui"
        assert lignes["1"]["note"] == 'dit "oui", é'
        with urllib.request.urlopen(base + "/api/donnees") as r:
            assert len(json.load(r)["questions"]) == 10
    finally:
        serveur.shutdown()
        serveur.server_close()


def test_reponses_ia_et_verification():
    pmids = annoter.lire_echantillon()
    ia = annoter.lire_annotations(annoter.DONNEES / "annotations" / "ia.csv")
    assert set(ia) == set(pmids)
    for p, ligne in ia.items():
        assert ligne["annotateur"] == "ia"
        questions = [int(q) for q in ligne["questions"].split("|")]
        annoter.valider({"pmid": p, "questions": questions}, {p}, "ia")
    a_verifier = annoter.lire_echantillon("verification.csv")
    with open(annoter.DONNEES / "tirage.csv", encoding="utf-8", newline="") as f:
        hasard = {t["pmid"] for t in csv.DictReader(f) if t["strate"] == "hasard"}
    assert len(set(a_verifier)) == 40 and set(a_verifier) <= hasard
    assert all(ia[p]["note"] for p in a_verifier)


def test_complement_sans_doublon():
    dossier = annoter.DONNEES / "annotations"
    ia = annoter.lire_annotations(dossier / "ia.csv")
    plus = annoter.lire_annotations(dossier / "ia_complement.csv")
    assert len(plus) == 54 and not set(plus) & set(ia)
    reponses = [set(x["questions"].split("|")) for x in [*ia.values(), *plus.values()]]
    # Moins de 10 exemples : la question ne peut pas être évaluée en 5 parts.
    assert all(sum(str(q) in r for r in reponses) >= 10 for q in range(1, 11))
