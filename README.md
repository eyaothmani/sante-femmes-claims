# Santé des femmes : ce qu'on lit est-il vrai ?

Que disent YouTube et les articles en ligne sur l'**endométriose** et le **SOPK**, et est-ce que cela correspond aux guides médicaux ? Ce projet construit un dataset d'affirmations en plusieurs langues (derja, arabe, français, anglais), vérifiées une par une contre des références.

> **État : pilote.** 31 sources, 95 affirmations extraites de 9 articles. L'IA en a relu 85 dans la source et proposé une étiquette ; les 10 de `A09` restent à relire à la main ; aucune étiquette humaine pour le moment, donc aucun résultat n'est publié.

## Architecture

```mermaid
flowchart LR
    S[31 sources<br/>sources.csv] --> C[Affirmations<br/>claims.csv]
    C --> R{Relue dans<br/>la source ?}
    R -->|oui| A[Annotation par<br/>deux personnes]
    G[Guides médicaux<br/>R01 à R09, R11] --> A
    A --> K[Accord et kappa]
    K --> F[Arbitrage par une<br/>professionnelle de santé]
    F --> Q[Analyse SQL]
    F --> M[Modèle de référence]
```

```text
data/            sources, affirmations, annotations (un fichier par personne)
docs/            guide d'annotation et fiche du dataset
sql/             une question = une requête DuckDB
src/claims/
  schemas.py     le contrat des données (Pydantic)
  dataset.py     lecture, validation, règles entre tables
  agreement.py   accord, kappa de Cohen, étiquette finale
  analysis.py    exécution des requêtes SQL
  baseline.py    TF-IDF + régression logistique
  cli.py         les commandes
tests/           tests automatiques, lancés aussi par GitHub Actions
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows ; sinon : source .venv/bin/activate
pip install -e ".[dev]"
```

## Commandes

```bash
claims validate     # les données respectent-elles le contrat ?
claims agreement    # accord entre les deux annotatrices
claims report       # tableaux par langue, type de source et thème
claims baseline     # premier modèle, quand il y a assez d'étiquettes
pytest
```

## Choix techniques

- **Pas de preuve, pas d'étiquette.** `correcte`, `incorrecte` et `trompeuse` exigent une référence et une page.
- **Une affirmation extraite par IA doit être relue** dans sa source avant d'être jugée. La validation bloque le contraire.
- **L'étiquette finale demande un accord** entre deux personnes, ou une arbitre.
- **Le découpage du modèle se fait par source**, pour éviter que deux phrases du même article se retrouvent dans l'entraînement et le test.
- **Le modèle refuse de tourner sous 200 affirmations** étiquetées : un score plus tôt ne voudrait rien dire.
- **CSV et DuckDB plutôt qu'un serveur** : les données sont petites, et Git montre chaque changement.

## Limites

Les sources ont été choisies à la main, ce n'est pas un échantillon représentatif. Voir [la fiche du dataset](docs/datasheet.md) et [le guide d'annotation](docs/guide_annotation.md).

Ce projet ne donne pas d'avis médical.
