import csv
import json
import re

import pytest
from fastapi.testclient import TestClient

from top10 import api, argent, etudes, financement, ignorance, promesses, regards, veille

XML = b"""<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>1</PMID><Article>
<ArticleTitle>Endometriosis at work</ArticleTitle><AuthorList><Author><AffiliationInfo>
<Affiliation>Hopital, Tunis, Tunisia.</Affiliation></AffiliationInfo></Author></AuthorList>
<PublicationTypeList><PublicationType>Case Reports</PublicationType></PublicationTypeList></Article>
<MeshHeadingList><MeshHeading><DescriptorName>Animals</DescriptorName></MeshHeading></MeshHeadingList>
</MedlineCitation></PubmedArticle></PubmedArticleSet>"""


@pytest.fixture(scope="module")
def client():
    with TestClient(api.app) as c:
        yield c


def test_fiche_et_comptages():
    fiches = regards.lire_fiches(XML)
    article = {"pmid": "1", "essai": "0", **{f"q{q}": "0.9" if q == 1 else "0" for q in range(1, 11)}}
    assert regards.animaux([article], fiches, [1])[0] == {"id": 1, "articles": 1, "part": 100.0, "seuls": 100.0}
    tunisie = next(p for p in regards.pays([article], fiches) if p["nom"] == "Tunisie")
    assert (tunisie["articles"], tunisie["cas_isoles"], tunisie["questions"][1]) == (1, 1, 1)
    assert next(a for a in regards.absentes([article], fiches) if a["cle"] == "travail")["articles"] == 1


@pytest.mark.parametrize(
    ("cle", "titre"),
    [
        ("noires", "black tea and endometriosis"),
        ("noires", "the black cloud of endometriosis"),
        ("trans", "trans-vaginal sonography"),
        ("trans", "all-trans retinoic acid"),
        ("travail", "does antioxidant work?"),
    ],
)
def test_pieges_des_mots(cle, titre):
    assert not re.search(regards.ABSENTES[cle][1], titre)


def test_les_etudes_affichees_sont_celles_comptees(client):
    r = client.get("/api/resultats").json()
    for q in r["questions"]:
        assert len(client.get(f"/api/questions/{q['id']}/suite").json()["etudes"]) == q["etudes_en_cours"]
    assert client.get("/api/questions/11/suite").status_code == 422
    assert r["regards"]["recents"] == r["meta"]["apres"]


def test_une_etude_nouvelle_attend_sa_lecture(tmp_path):
    (tmp_path / "annotations").mkdir()
    (tmp_path / "annotations" / "essais_ia.csv").write_text("nct,questions\nA,3|7\n", encoding="utf-8")
    champs = ["nct", "titre", "statut", "debut", "lien", "pays", "tirage_au_sort"]
    with open(tmp_path / "essais.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(champs)
        for nct, statut in (("A", "RECRUITING"), ("B", "RECRUITING"), ("C", "COMPLETED")):
            w.writerow([nct, "t", statut, "2026", "", "", "False"])
    e = etudes.charger(tmp_path)
    assert (e["total"], e["a_lire"], len(e["par_question"][3]), len(e["par_question"][7])) == (1, 1, 1, 1)


def test_annotations_signees_ia():
    for nom in ("essais_ia.csv", "participation_ia.csv", "pistes_ia.csv", "financements_ia.csv"):
        assert {r["annotateur"] for r in etudes.lire_csv(etudes.DONNEES / "annotations" / nom)} == {"ia"}


def test_veille_ne_garde_que_les_inconnus(monkeypatch):
    monkeypatch.setattr(veille, "demander", lambda *_: json.dumps({"esearchresult": {"idlist": ["1", "2"]}}))
    from datetime import date

    assert veille.nouveaux_pmids({"1"}, date(2026, 12, 31)) == ["2"]
    assert veille.classer(None, {}) == []


@pytest.mark.parametrize(
    ("resume", "attendu"),
    [
        ("We tested X. X may be a novel therapeutic option for endometriosis.", True),
        ("X is a new therapy. We counted cells. The mean age was 30 years.", False),
        ("Pain was common. Women reported fatigue.", False),
    ],
)
def test_promesse_seulement_en_conclusion(resume, attendu):
    assert promesses.promet(resume) is attendu


def test_pistes_un_essai_doit_exister(client):
    pistes = client.get("/api/resultats").json()["regards"]["pistes"]
    connus = {e["nct"] for e in etudes.lire_csv(etudes.DONNEES / "essais.csv")}
    assert pistes and len({p["nom"] for p in pistes}) == len(pistes)
    assert {e for p in pistes for e in p["essais"]} <= connus


def test_filtre_gratuit_egal_a_la_part_publiee(client):
    r = client.get("/api/resultats").json()["regards"]
    for g in r["gratuits"]:
        n = client.get(f"/api/questions/{g['id']}/articles", params={"periode": "apres", "gratuits": True}).json()["total"]
        assert round(100 * n / g["articles"], 1) == g["part"]


@pytest.mark.parametrize(
    ("phrase", "attendu"),
    [
        ("The etiology of endometriosis remains unclear.", ["cause"]),
        ("The causes of endometriosis-associated infertility are poorly understood.", ["fertilite"]),
        ("Pain is a common symptom.", []),
    ],
)
def test_ce_que_les_auteurs_ne_savent_pas(phrase, attendu):
    assert ignorance.sujets(phrase) == attendu


def test_projet_nih_incomplet():
    ligne = financement.aplatir({"appl_id": 1, "project_title": "A\n B", "organization": None})
    assert ligne["titre"] == "A B" and set(ligne) == set(financement.CHAMPS)


def test_argent_ne_compte_pas_un_volet_deux_fois(tmp_path):
    (tmp_path / "annotations").mkdir()
    (tmp_path / "annotations" / "financements_ia.csv").write_text("projet,questions\nP1,2|4\n", encoding="utf-8")
    (tmp_path / "financements.csv").write_text(
        "projet,sous_projet,annee,montant\nP1,,2020,3000000\nP1,77,2020,1000000\nP1,,2010,9000000\nP2,,2021,5\n", encoding="utf-8")
    a = argent.charger(tmp_path)
    assert (a["projets"], a["millions"], a["a_lire"]) == (1, 3, 1)
    assert [q["id"] for q in a["questions"] if q["projets"]] == [2, 4]
