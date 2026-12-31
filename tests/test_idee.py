import numpy as np
import pytest
from fastapi.testclient import TestClient

from top10 import api, idee


class FauxEncodeur:
    """Renvoie le vecteur d'un article connu : pas de modèle à télécharger pendant les tests."""

    def __init__(self, moteur, position):
        self.v = moteur.X[position]

    def __call__(self, textes):
        return np.repeat(self.v[None], len(textes), 0)


@pytest.fixture(scope="module")
def client():
    with TestClient(api.app) as c:
        yield c


def test_ordre_des_vecteurs_et_du_classeur(client):
    """Recalculer les notes depuis les vecteurs doit redonner celles du fichier d'articles."""
    m = client.app.state.moteur
    lignes = client.app.state.base.sql("SELECT pmid, " + ", ".join(f"q{q}" for q in m.questions) + " FROM articles").fetchall()
    attendu = {x[0]: x[1:] for x in lignes}
    recalcule = m.classer(m.X[::50])
    for a, n in zip(m.articles[::50], recalcule, strict=True):
        assert np.allclose(attendu[a["pmid"]], n, atol=0.04)


def test_idee(client, monkeypatch):
    m = client.app.state.moteur
    monkeypatch.setattr(m, "encodeur", FauxEncodeur(m, 1234))
    r = client.post("/api/idee", json={"texte": "a saliva test for teenagers with endometriosis"}).json()
    assert r["articles"][0]["pmid"] == m.articles[1234]["pmid"]
    assert len(r["articles"]) == 10 and r["traduit"] is False
    assert 1 <= len(r["questions"]) <= 2


def test_francais_sans_cle(client, monkeypatch):
    monkeypatch.setattr(idee, "cle_gemini", lambda: "")
    r = client.post("/api/idee", json={"texte": "un test de salive pour les adolescentes"})
    assert r.status_code == 503 and "GEMINI_API_KEY" in r.json()["detail"]


@pytest.mark.parametrize("texte", ["court", "x" * 601])
def test_idee_refusee(client, texte):
    assert client.post("/api/idee", json={"texte": texte}).status_code == 422


def test_langue():
    assert idee.est_anglais("a saliva test for adolescents")
    assert not idee.est_anglais("un test de salive pour les adolescentes")
    assert not idee.est_anglais("اختبار اللعاب للمراهقات")


def test_phrases_sans_source_retirees():
    phrases = [{"texte": "a", "sources": [1, 9]}, {"texte": "b", "sources": []}, {"texte": "c"},
               {"texte": "", "sources": [1]}, "x", {"texte": "d", "sources": [True, 2, 2]}]
    assert idee.garder_sourcees(phrases, 3) == [{"texte": "a", "sources": [1]}, {"texte": "d", "sources": [2]}]
    assert idee.garder_sourcees(None, 3) == []


def test_resume(client, monkeypatch):
    pmids = [a["pmid"] for a in client.app.state.moteur.articles[:3]]
    monkeypatch.setattr(idee, "telecharger_resumes", lambda p: {x: {"titre": "t", "resume": [{"texte": "r"}]} for x in p[:2]})
    monkeypatch.setattr(idee, "appeler_gemini", lambda *a: {"connu": [{"texte": "ok", "sources": [2, 3]}], "manque": []})
    r = client.post("/api/idee/resume", json={"texte": "a saliva test for teenagers", "pmids": pmids}).json()
    assert r == {"connu": [{"texte": "ok", "sources": [2]}], "manque": [], "pmids": pmids[:2]}
    assert client.post("/api/idee/resume", json={"texte": "a saliva test", "pmids": ["1"]}).status_code == 422
