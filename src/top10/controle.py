"""Relecture des articles que le modèle attribue à une question rare.

Le score du modèle est mesuré sur des exemples choisis, où chaque question revient souvent. Dans la
vraie liste, une question rare attire surtout des faux positifs. On relit donc tout ce que le modèle
a repéré, plus des articles qu'il a pu rater, trouvés par mots du titre (controle_q3_ia.csv).
"""

from top10.annoter import DONNEES
from top10.etudes import lire_csv

PRECISION_MIN = 0.5


def charger(question, dossier=DONNEES):
    lignes = lire_csv(dossier / "annotations" / f"controle_q{question}_ia.csv")
    if not lignes:
        return None
    sortie = {}
    for periode in ("avant", "apres"):
        ici = [r for r in lignes if r["periode"] == periode]
        reperes = [r for r in ici if r["repere_par_le_modele"] == "1"]
        sortie[periode] = {
            "reperes": len(reperes),
            "justes": sum(r["forme_des_soignants"] == "oui" for r in reperes),
            "rates": sum(r["forme_des_soignants"] == "oui" for r in ici if r not in reperes),
        }
    justes, reperes = (sum(p[c] for p in sortie.values()) for c in ("justes", "reperes"))
    return {**sortie, "precision": round(justes / reperes, 2)}


def appliquer(resultats, dossier=DONNEES):
    """Ajoute la relecture à chaque question, et retire une conclusion qu'elle contredit."""
    for q in resultats["questions"]:
        q["controle"] = c = charger(q["id"], dossier)
        if not c:
            continue
        for periode in ("avant", "apres"):
            n = c[periode]["justes"] + c[periode]["rates"]
            c[periode] |= {"articles": n, "part": round(100 * n / resultats["meta"][periode], 1)}
        if c["precision"] < PRECISION_MIN:
            q["verdict"] = "surestime"
    return resultats
