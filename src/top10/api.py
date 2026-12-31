"""API en lecture seule sur les résultats publiés, et le site qui va avec.

Lancer : uvicorn top10.api:app --app-dir src
"""

import csv
import io
import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

import duckdb
from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi import Path as Path_
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StringConstraints

from top10 import argent, etudes, idee

RACINE = Path(__file__).resolve().parents[2]
RESULTATS = Path(os.environ.get("TOP10_RESULTATS", RACINE / "data" / "top10" / "resultats"))
SITE = Path(os.environ.get("TOP10_SITE", RACINE / "web" / "dist"))
PAR_PAGE = 20


class Article(BaseModel):
    pmid: str
    annee: int
    titre: str
    revue: str
    essai: bool
    gratuit: bool
    retire: bool
    confiance: float


class PageArticles(BaseModel):
    total: int
    page: int
    pages: int
    articles: list[Article]


class Idee(BaseModel):
    texte: Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=600)]


class DemandeResume(BaseModel):
    texte: Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=600)]
    pmids: Annotated[list[Annotated[str, StringConstraints(pattern=r"^\d{1,9}$")]], Field(min_length=1, max_length=10)]


def lire_articles():
    """Les articles, dans l'ordre exact des vecteurs de moteur.npz."""
    lignes = duckdb.sql(
        f"""SELECT pmid, annee, titre, coalesce(revue, '') AS revue, essai = 1 AS essai
            FROM read_csv('{(RESULTATS / "articles.csv.gz").as_posix()}', types={{'pmid': 'VARCHAR'}}, parallel=false)"""
    ).fetchall()
    return [dict(zip(("pmid", "annee", "titre", "revue", "essai"), x, strict=True)) for x in lignes]


def lire_json(nom):
    fichier = RESULTATS / nom
    return json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else None


@asynccontextmanager
async def vie(app: FastAPI):
    app.state.resultats = lire_json("resultats.json")
    app.state.etudes = etudes.charger()
    app.state.nouveautes = lire_json("nouveautes.json") or {"date": None, "jours": 0, "articles": []}
    app.state.resultats["regards"] = lire_json("regards.json")
    app.state.resultats["maladies"] = lire_json("maladies.json")
    app.state.resultats["argent"] = argent.charger()
    app.state.resultats["etudes"] = {c: app.state.etudes[c] for c in ("total", "a_lire", "sans_question")}
    for q in app.state.resultats["questions"]:
        q["etudes_en_cours"] = len(app.state.etudes["par_question"][q["id"]])
    app.state.mesurees = {q["id"] for q in app.state.resultats["questions"] if q["avant"]}
    base = duckdb.connect()
    base.execute(
        "CREATE TABLE articles AS SELECT * FROM read_csv(?, types={'pmid': 'VARCHAR'})",
        [str(RESULTATS / "articles.csv.gz")],
    )
    drapeaux = RESULTATS / "drapeaux.csv.gz"
    if drapeaux.exists():
        base.execute("CREATE TABLE drapeaux AS SELECT * FROM read_csv(?, types={'pmid': 'VARCHAR'})", [str(drapeaux)])
    else:
        base.execute("CREATE TABLE drapeaux (pmid VARCHAR, gratuit INTEGER, retire INTEGER)")
    base.execute(
        "CREATE VIEW liste AS SELECT a.*, coalesce(d.gratuit, 0) = 1 AS gratuit, coalesce(d.retire, 0) = 1 AS retire "
        "FROM articles a LEFT JOIN drapeaux d USING (pmid)"
    )
    app.state.base = base
    articles = lire_articles()
    app.state.pmids = {a["pmid"] for a in articles}
    app.state.moteur = idee.Moteur(RESULTATS, articles) if (RESULTATS / "moteur.npz").exists() else None
    yield
    base.close()


app = FastAPI(title="Promesse tenue ?", version="0.1.0", lifespan=vie)
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.get("/api/sante")
def sante(request: Request) -> dict:
    n = request.app.state.base.cursor().execute("SELECT count(*) FROM articles").fetchone()[0]
    return {"etat": "ok", "articles": n, "modele": request.app.state.resultats["meta"]["modele"]}


@app.get("/api/resultats")
def resultats(request: Request) -> dict:
    return request.app.state.resultats


@app.get("/api/resultats.csv")
def tableau(request: Request) -> Response:
    """Le tableau des dix questions, à ouvrir dans Excel."""
    sortie = io.StringIO()
    w = csv.writer(sortie, delimiter=";", lineterminator="\r\n")
    w.writerow(["question", "nom", "articles_avant", "part_avant_%", "articles_apres",
                "part_apres_%", "rapport", "rapport_bas", "rapport_haut", "conclusion"])
    for q in request.app.state.resultats["questions"]:
        a, b = q["avant"] or {}, q["apres"] or {}
        bas, haut = q["intervalle"] or ("", "")
        ligne = [q["id"], q["court"], a.get("articles", ""), a.get("part", ""),
                 b.get("articles", ""), b.get("part", ""), q["rapport"] or "", bas, haut]
        # Excel en français attend une virgule dans les nombres.
        w.writerow([str(v).replace(".", ",") for v in ligne] + [q["verdict"]])
    return Response(
        "\ufeff" + sortie.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="promesse-tenue.csv"'},
    )


@app.get("/api/questions/{numero}/articles")
def articles(
    request: Request,
    numero: int,
    periode: Literal["toutes", "avant", "apres"] = "toutes",
    essais: bool = False,
    gratuits: bool = False,
    recherche: Annotated[str, Query(max_length=100)] = "",
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
) -> PageArticles:
    if numero not in request.app.state.mesurees:
        raise HTTPException(404, "Cette question n'est pas mesurée.")
    colonne = f"q{numero}"  # sûr : le numéro vient de la liste des questions mesurées
    ou, valeurs = [f"{colonne} >= 0.5"], []
    if periode != "toutes":
        ou.append("annee BETWEEN ? AND ?")
        valeurs += request.app.state.resultats["meta"]["periodes"][periode]
    if essais:
        ou.append("essai = 1")
    if gratuits:
        ou.append("gratuit")
    for mot in recherche.split():
        ou.append("contains(lower(titre), lower(?))")
        valeurs.append(mot)
    filtre = " AND ".join(ou)
    base = request.app.state.base.cursor()
    total = base.execute(f"SELECT count(*) FROM liste WHERE {filtre}", valeurs).fetchone()[0]
    lignes = base.execute(
        f"""SELECT pmid, annee, titre, coalesce(revue, ''), essai = 1, gratuit, retire, {colonne} FROM liste
            WHERE {filtre} ORDER BY annee DESC, {colonne} DESC, pmid LIMIT ? OFFSET ?""",
        [*valeurs, PAR_PAGE, (page - 1) * PAR_PAGE],
    ).fetchall()
    noms = list(Article.model_fields)
    return PageArticles(
        total=total,
        page=page,
        pages=max(1, -(-total // PAR_PAGE)),
        articles=[Article(**dict(zip(noms, ligne, strict=True))) for ligne in lignes],
    )


@app.get("/api/questions/{numero}/suite")
def suite(request: Request, numero: Annotated[int, Path_(ge=1, le=10)]) -> dict:
    """Ce qui arrive : les études en cours, et les articles du dernier mois."""
    neuf = request.app.state.nouveautes
    return {
        "etudes": request.app.state.etudes["par_question"][numero],
        "nouveautes": {**neuf, "articles": [a for a in neuf["articles"] if numero in a["questions"]]},
    }


@app.post("/api/idee")
def relier(request: Request, demande: Idee) -> dict:
    moteur = request.app.state.moteur
    if moteur is None:
        raise HTTPException(503, "L'outil n'est pas encore installé : lance installer_outil.bat.")
    try:
        anglais = demande.texte if idee.est_anglais(demande.texte) else idee.traduire(demande.texte)
        if len(anglais) < 10:
            raise HTTPException(422, "Cette idée n'a pas pu être traduite. Écris-la autrement, ou en anglais.")
        return {"anglais": anglais, "traduit": anglais != demande.texte, **moteur.chercher(anglais)}
    except idee.IndisponibleError as e:
        raise HTTPException(503, str(e)) from None


@app.post("/api/idee/resume")
def resumer(request: Request, demande: DemandeResume) -> dict:
    pmids = list(dict.fromkeys(demande.pmids))
    if not set(pmids) <= request.app.state.pmids:
        raise HTTPException(422, "Article inconnu.")
    try:
        return idee.resumer(demande.texte, pmids)
    except idee.IndisponibleError as e:
        raise HTTPException(503, str(e)) from None


if SITE.exists():
    app.mount("/", StaticFiles(directory=SITE, html=True), name="site")
