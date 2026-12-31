"""Outil local pour classer les résumés PubMed dans les 10 questions de 2017.

Usage : python src/top10/annoter.py eya              classer les 200 seul
        python src/top10/annoter.py eya --verifier   contrôler 40 réponses de l'IA
Python seul suffit, rien à installer. Les résumés sont téléchargés depuis PubMed
et gardés dans data/private/, un dossier qui n'est jamais publié.
"""

import csv
import json
import os
import re
import sys
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
import xml.etree.ElementTree as ET
from datetime import datetime
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
DONNEES = RACINE / "data" / "top10"
CACHE = RACINE / "data" / "private" / "resumes.json"
PAGE = Path(__file__).with_name("annoter.html")
EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
CHAMPS = ["pmid", "annotateur", "questions", "doute", "note", "date"]
PORT = 8765
VERROU = threading.Lock()


def lire_echantillon(nom="echantillon.csv"):
    with open(DONNEES / nom, encoding="utf-8", newline="") as f:
        return [ligne["pmid"] for ligne in csv.DictReader(f)]


def texte(noeud):
    return re.sub(r"\s+", " ", "".join(noeud.itertext())).strip() if noeud is not None else ""


def lire_xml(contenu):
    """XML de PubMed -> {pmid: {titre, revue, annee, resume}}."""
    articles = {}
    for a in ET.fromstring(contenu).iter("PubmedArticle"):
        parties = [
            {"titre": (p.get("Label") or "").capitalize(), "texte": texte(p)}
            for p in a.findall("MedlineCitation/Article/Abstract/AbstractText")
        ]
        date = a.find("MedlineCitation/Article/Journal/JournalIssue/PubDate")
        annee = re.search(r"\d{4}", texte(date))
        articles[a.findtext("MedlineCitation/PMID")] = {
            "titre": texte(a.find("MedlineCitation/Article/ArticleTitle")),
            "revue": texte(a.find("MedlineCitation/Article/Journal/ISOAbbreviation")),
            "annee": annee.group() if annee else "",
            "resume": parties,
        }
    return articles


def charger_resumes(pmids):
    """Télécharge seulement ce qui manque, par paquets de 100."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    manquants = [p for p in pmids if p not in cache]
    for i in range(0, len(manquants), 100):
        print(f"Téléchargement PubMed : {i} / {len(manquants)}")
        corps = urllib.parse.urlencode(
            {"db": "pubmed", "id": ",".join(manquants[i : i + 100]), "retmode": "xml"}
        ).encode()
        with urllib.request.urlopen(EFETCH, corps, timeout=60) as reponse:
            cache.update(lire_xml(reponse.read()))
        time.sleep(0.4)  # PubMed demande 3 requêtes par seconde au maximum
    if manquants:
        ecrire_atomique(CACHE, json.dumps(cache, ensure_ascii=False))
    return cache


def ecrire_atomique(chemin, contenu):
    """Un arrêt au mauvais moment ne doit jamais abîmer le fichier."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    temporaire = chemin.with_suffix(".tmp")
    temporaire.write_text(contenu, encoding="utf-8", newline="")
    os.replace(temporaire, chemin)


def lire_annotations(chemin):
    if not chemin.exists():
        return {}
    with open(chemin, encoding="utf-8", newline="") as f:
        return {ligne["pmid"]: ligne for ligne in csv.DictReader(f)}


def valider(donnees, pmids, annotateur):
    """Renvoie une ligne propre, ou lève ValueError."""
    pmid = str(donnees.get("pmid"))
    questions = donnees.get("questions")
    if pmid not in pmids:
        raise ValueError("article inconnu")
    if not isinstance(questions, list) or not questions:
        raise ValueError("choisis au moins une réponse")
    if any(type(q) is not int or not 0 <= q <= 10 for q in questions):
        raise ValueError("question inconnue")
    if 0 in questions and len(set(questions)) > 1:
        raise ValueError("« aucune » ne va pas avec une autre réponse")
    return {
        "pmid": pmid,
        "annotateur": annotateur,
        "questions": "|".join(str(q) for q in sorted(set(questions))),
        "doute": "oui" if donnees.get("doute") else "non",
        "note": re.sub(r"\s+", " ", str(donnees.get("note") or "")).strip()[:300],
        "date": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def enregistrer(chemin, ligne, pmids):
    with VERROU:
        lignes = lire_annotations(chemin)
        lignes[ligne["pmid"]] = ligne
        sortie = [",".join(CHAMPS)]
        for p in pmids:
            if p in lignes:
                valeurs = [str(lignes[p][c]) for c in CHAMPS]
                sortie.append(",".join('"' + v.replace('"', '""') + '"' for v in valeurs))
        ecrire_atomique(chemin, "\n".join(sortie) + "\n")


def creer_serveur(annotateur, pmids, resumes, chemin, port=PORT, propositions=None):
    class Reponses(BaseHTTPRequestHandler):
        def envoyer(self, code, corps, genre="application/json"):
            octets = corps if isinstance(corps, bytes) else json.dumps(corps).encode()
            self.send_response(code)
            self.send_header("Content-Type", f"{genre}; charset=utf-8")
            self.send_header("Content-Length", str(len(octets)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(octets)

        def do_GET(self):
            if self.path == "/":
                self.envoyer(200, PAGE.read_bytes(), "text/html")
            elif self.path == "/api/donnees":
                grille = json.loads((DONNEES / "questions.json").read_text(encoding="utf-8"))
                self.envoyer(200, {
                    "annotateur": annotateur,
                    "questions": grille["questions"],
                    "articles": [{"pmid": p, **resumes[p]} for p in pmids],
                    "annotations": lire_annotations(chemin),
                    "propositions": propositions or {},
                })
            else:
                self.envoyer(404, {"erreur": "page inconnue"})

        def do_POST(self):
            # Le type JSON empêche un autre site d'écrire ici depuis le navigateur.
            if self.path != "/api/annotations" or "json" not in self.headers.get("Content-Type", ""):
                return self.envoyer(404, {"erreur": "page inconnue"})
            try:
                taille = min(int(self.headers.get("Content-Length", 0)), 10_000)
                donnees = json.loads(self.rfile.read(taille))
                ligne = valider(donnees, set(pmids), annotateur)
                enregistrer(chemin, ligne, pmids)
            except (ValueError, AttributeError) as e:
                return self.envoyer(400, {"erreur": str(e)})
            except OSError:
                return self.envoyer(500, {"erreur": "fichier bloqué : ferme-le dans Excel"})
            self.envoyer(200, ligne)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Reponses)


def main():
    noms = [a for a in sys.argv[1:] if a != "--verifier"]
    verifier = "--verifier" in sys.argv
    annotateur = noms[0] if noms else "eya"
    if not re.fullmatch(r"[a-z0-9_-]{2,20}", annotateur):
        sys.exit("Nom simple attendu, en minuscules : eya, amie1 ...")
    if annotateur == "ia":
        sys.exit("« ia » est réservé aux réponses de l'IA.")
    pmids = lire_echantillon("verification.csv" if verifier else "echantillon.csv")
    try:
        resumes = charger_resumes(pmids)
    except (OSError, HTTPException) as e:
        sys.exit(f"PubMed ne répond pas ({e}). Vérifie Internet et relance.")
    perdus = [p for p in pmids if p not in resumes]
    if perdus:
        print("Introuvables sur PubMed, ignorés :", ", ".join(perdus))
    pmids = [p for p in pmids if p in resumes]
    # Une réponse donnée en voyant l'IA ne se mélange jamais avec une réponse donnée seul.
    suffixe = "_verification" if verifier else ""
    chemin = DONNEES / "annotations" / f"{annotateur}{suffixe}.csv"
    propositions = lire_annotations(DONNEES / "annotations" / "ia.csv") if verifier else {}
    propositions = {p: propositions[p] for p in pmids if p in propositions}
    try:
        serveur = creer_serveur(annotateur, pmids, resumes, chemin, propositions=propositions)
    except OSError:
        sys.exit("L'outil est déjà ouvert dans une autre fenêtre. Ferme-la et relance.")
    adresse = f"http://127.0.0.1:{PORT}"
    print(f"Prêt : {adresse}\nGarde cette fenêtre ouverte. Ferme-la quand tu as fini.")
    webbrowser.open(adresse)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
