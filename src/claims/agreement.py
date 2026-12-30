"""Accord entre deux annotatrices, et étiquette finale."""

from dataclasses import dataclass

import pandas as pd
from sklearn.metrics import cohen_kappa_score

from .schemas import LABELS

ARBITER = "arbitre"
MACHINE = "ia"  # une proposition, jamais un vote


@dataclass(frozen=True)
class Agreement:
    n_pairs: int
    observed: float | None
    kappa: float | None
    disagreements: list[str]


def _wide(annotations: pd.DataFrame) -> pd.DataFrame:
    people = annotations[~annotations.annotator.isin([ARBITER, MACHINE])]
    names = sorted(people.annotator.unique())
    if len(names) > 2:
        raise ValueError(f"Deux annotatrices au maximum, trouvées : {names}")
    return people.pivot(index="claim_id", columns="annotator", values="label")


def measure(annotations: pd.DataFrame) -> Agreement:
    wide = _wide(annotations)
    if wide.shape[1] < 2:
        return Agreement(0, None, None, [])
    pairs = wide.dropna()
    if pairs.empty:
        return Agreement(0, None, None, [])
    first, second = pairs.iloc[:, 0], pairs.iloc[:, 1]
    same = first == second
    # Kappa n'est pas défini si tout le monde a mis une seule et même étiquette.
    varied = len(set(first) | set(second)) > 1
    kappa = float(cohen_kappa_score(first, second, labels=list(LABELS))) if varied else None
    return Agreement(len(pairs), float(same.mean()), kappa, pairs.index[~same].tolist())


def final_labels(annotations: pd.DataFrame) -> pd.Series:
    """Accord des deux annotatrices, sinon décision de l'arbitre, sinon rien."""
    wide = _wide(annotations)
    agreed = pd.Series(dtype=object)
    if wide.shape[1] == 2:
        pairs = wide.dropna()
        agreed = pairs.loc[pairs.iloc[:, 0] == pairs.iloc[:, 1]].iloc[:, 0]
    arbiter = annotations[annotations.annotator == ARBITER].set_index("claim_id")["label"]
    result = pd.concat([arbiter, agreed[~agreed.index.isin(arbiter.index)]]).astype(object)
    return result.rename("label").rename_axis("claim_id").sort_index()
