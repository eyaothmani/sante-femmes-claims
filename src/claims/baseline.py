"""Premier modèle : TF-IDF + régression logistique, comparé à la classe majoritaire.

Le découpage se fait par source : deux affirmations du même article ne peuvent pas
se trouver l'une dans l'entraînement et l'autre dans le test.
"""

from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline

from .agreement import final_labels
from .dataset import Dataset

MIN_CLAIMS = 200
MIN_PER_LABEL = 20
FOLDS = 5


class NotEnoughData(RuntimeError):
    """Un score calculé maintenant ne voudrait rien dire."""


def evaluate(dataset: Dataset) -> dict[str, float | int]:
    labels = final_labels(dataset.annotations)
    table = dataset.claims.merge(labels, left_on="claim_id", right_index=True)
    counts = table.label.value_counts()
    if len(table) < MIN_CLAIMS or len(counts) < 2 or counts.min() < MIN_PER_LABEL:
        raise NotEnoughData(
            f"{len(table)} affirmations étiquetées {counts.to_dict()}. "
            f"Il en faut au moins {MIN_CLAIMS}, dont {MIN_PER_LABEL} par étiquette."
        )
    if table.source_id.nunique() < FOLDS:
        raise NotEnoughData(f"Il faut au moins {FOLDS} sources différentes.")

    model = make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True),
        LogisticRegression(max_iter=2000, class_weight="balanced"),
    )
    folds = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=42)

    def score(estimator) -> float:
        predicted = cross_val_predict(
            estimator, table.claim_fr, table.label, groups=table.source_id, cv=folds
        )
        return float(f1_score(table.label, predicted, average="macro", zero_division=0))

    return {
        "n_claims": len(table),
        "n_sources": int(table.source_id.nunique()),
        "macro_f1_majoritaire": score(DummyClassifier(strategy="most_frequent")),
        "macro_f1_tfidf_logreg": score(model),
    }
