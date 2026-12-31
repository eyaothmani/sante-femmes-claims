import json

import pytest
from fastapi.testclient import TestClient

from top10 import analyse, api, controle


@pytest.fixture(scope="module")
def client():
    with TestClient(api.app) as c:
        yield c


def test_sante_et_resultats(client):
    assert client.get("/api/sante").json()["etat"] == "ok"
    r = client.get("/api/resultats").json()
    assert [q["id"] for q in r["questions"]] == list(range(1, 11))
    assert r["meta"]["annotateur"] == "ia"


def test_total_egal_au_chiffre_publie(client):
    """La liste et le chiffre affiché au-dessus doivent toujours raconter la même chose."""
    for q in client.get("/api/resultats").json()["questions"]:
        for periode in ("avant", "apres"):
            r = client.get(f"/api/questions/{q['id']}/articles", params={"periode": periode})
            if q["avant"] is None:
                assert r.status_code == 404
            else:
                assert r.json()["total"] == q[periode]["articles"]


def test_filtres_et_pages(client):
    url = "/api/questions/7/articles"
    essais = client.get(url, params={"essais": True}).json()
    assert essais["total"] and all(a["essai"] for a in essais["articles"])
    page1, page2 = (client.get(url, params={"page": p}).json()["articles"] for p in (1, 2))
    assert not {a["pmid"] for a in page1} & {a["pmid"] for a in page2}
    trouve = client.get(url, params={"recherche": "fatigue"}).json()
    assert trouve["total"] and all("fatigue" in a["titre"].lower() for a in trouve["articles"])
    assert client.get(url, params={"recherche": "' OR 1=1 --"}).json()["total"] == 0
    assert client.get(url, params={"page": 0}).status_code == 422


def test_csv_pour_excel(client):
    lignes = client.get("/api/resultats.csv").text.lstrip("\ufeff").splitlines()
    assert len(lignes) == 11 and lignes[7].startswith("7;")


@pytest.mark.parametrize(
    ("score", "intervalle", "mesh", "attendu"),
    [
        (None, None, None, "non_mesuree"),
        (0.4, [2, 3], 3, "trop_faible"),
        (0.8, [1.2, 2], 1.5, "progresse"),
        (0.8, [1.2, 2], 1.0, "peut_etre"),
        (0.8, [0.6, 0.9], 0.8, "recule"),
        (0.8, [0.6, 0.9], 1.1, "stable"),
        (0.8, [0.9, 1.2], 3, "stable"),
    ],
)
def test_verdict(score, intervalle, mesh, attendu):
    assert analyse.verdict(score, intervalle, mesh) == attendu


def test_resultats_coherents_avec_les_regles():
    r = json.loads((analyse.SORTIE / "resultats.json").read_text(encoding="utf-8"))
    for q in r["questions"]:
        attendu = analyse.verdict(q["score"], q["intervalle"], q["mesh"])
        c = q["controle"]
        assert q["verdict"] == ("surestime" if c and c["precision"] < controle.PRECISION_MIN else attendu)
        if c:  # la relecture porte bien sur tous les articles repérés
            assert (c["avant"]["reperes"], c["apres"]["reperes"]) == (q["avant"]["articles"], q["apres"]["articles"])
