"""Ce que les auteurs disent ne pas savoir, phrase par phrase.

On cherche les phrases qui avouent une ignorance (« remains unclear », « poorly understood »...),
puis leur sujet. Ce sont des règles de mots, écrites après avoir regroupé les phrases par
ressemblance (TF-IDF, SVD, k-means) pour voir quels sujets reviennent. Seuls des nombres et des
numéros PubMed sont gardés, jamais les phrases.
"""

import re

AVEU = re.compile(
    r"(?:remains?|is|are|still|yet)\s+(?:[\w-]+\s+){0,3}(?:unclear|unknown|unidentified|elusive|controversial"
    r"|poorly understood|not (?:\w+\s+)?(?:understood|known|clear|elucidated|established))"
    r"|little is known|(?:poorly|incompletely) understood|no consensus"
    r"|has not (?:yet )?been (?:\w+\s+)?(?:elucidated|established|clarified)"
)
# Dans cet ordre : une phrase sur la cause de l'infertilité parle d'infertilité, pas de la cause.
SUJETS = {
    "cancer": ("Le lien avec le cancer", r"cancer|carcino|malignan"),
    "fertilite": ("Pourquoi elle gêne la fertilité", r"infertil|subfertil|fertility|fecundity|implantation"),
    "douleur": ("D'où vient la douleur", r"\bpain|dysmenorrh"),
    "cause": ("La cause de la maladie", r"etiolog|aetiolog|pathogene|pathophysiolog|\bcauses?\b|\borigins?\b"),
}
# Le sujet doit être juste avant l'aveu : plus loin dans la phrase, il parle souvent d'autre chose.
PROCHE = 90


def sujets(resume):
    trouves = set()
    for phrase in re.split(r"(?<=[.;])\s+", resume.lower()):
        for aveu in AVEU.finditer(phrase):
            avant = phrase[max(0, aveu.start() - PROCHE) : aveu.end()]
            trouves.add(next((c for c, (_, m) in SUJETS.items() if re.search(m, avant)), "autre"))
    return sorted(trouves)


def resumer(articles, fiches):
    annees = sorted({int(a["annee"]) for a in articles})
    sortie = []
    for cle, (nom, _) in SUJETS.items():
        lignes = []
        for annee in annees:
            ici = [a for a in articles if int(a["annee"]) == annee]
            n = sum(cle in fiches[a["pmid"]]["ignore"] for a in ici)
            lignes.append({"annee": annee, "articles": n, "part": round(100 * n / len(ici), 1)})
        sortie.append({"cle": cle, "nom": nom, "articles": sum(x["articles"] for x in lignes), "annees": lignes})
    total = sum(bool(fiches[a["pmid"]]["ignore"]) for a in articles)
    return {"articles": total, "sujets": sorted(sortie, key=lambda x: -x["articles"])}
