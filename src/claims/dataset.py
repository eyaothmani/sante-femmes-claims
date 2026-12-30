"""Lecture et validation des trois tables : sources, affirmations, annotations."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from pydantic import BaseModel, ValidationError

from .schemas import Annotation, Claim, Source


class DataError(ValueError):
    """Une table ne respecte pas le contrat."""


@dataclass(frozen=True)
class Dataset:
    sources: pd.DataFrame
    claims: pd.DataFrame
    annotations: pd.DataFrame


def _read(path: Path, model: type[BaseModel], skip_if_empty: str | None = None) -> pd.DataFrame:
    if not path.exists():
        raise DataError(f"Fichier manquant : {path}")
    raw = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    # Les colonnes « aide_ » servent à lire confortablement dans le tableur, pas aux données.
    raw = raw[[column for column in raw.columns if not column.startswith("aide_")]]
    expected = list(model.model_fields)
    if list(raw.columns) != expected:
        raise DataError(f"{path.name} : colonnes attendues {expected}, trouvées {list(raw.columns)}")
    rows, errors = [], []
    for line, record in enumerate(raw.to_dict("records"), start=2):
        cleaned = {key: (value if value.strip() else None) for key, value in record.items()}
        if skip_if_empty and cleaned[skip_if_empty] is None:
            continue
        try:
            rows.append(model.model_validate(cleaned).model_dump(mode="json"))
        except ValidationError as error:
            for item in error.errors():
                field = ".".join(map(str, item["loc"]))
                errors.append(f"{path.name} ligne {line}, {field} : {item['msg']}")
    if errors:
        raise DataError("\n".join(errors))
    return pd.DataFrame(rows, columns=expected)


def _read_annotations(folder: Path) -> pd.DataFrame:
    """Un fichier par personne. Une ligne sans étiquette n'est pas encore annotée."""
    files = sorted(folder.glob("*.csv"))
    if not files:
        raise DataError(f"Aucun fichier d'annotation dans {folder}")
    frames = [_read(path, Annotation, skip_if_empty="label") for path in files]
    filled = [frame for frame in frames if len(frame)]
    return pd.concat(filled, ignore_index=True) if filled else frames[0]


def load(data_dir: Path) -> Dataset:
    sources = _read(data_dir / "sources.csv", Source)
    claims = _read(data_dir / "claims.csv", Claim)
    annotations = _read_annotations(data_dir / "annotations")
    problems: list[str] = []

    for name, frame, keys in (
        ("sources.csv", sources, ["source_id"]),
        ("sources.csv", sources, ["url"]),
        ("claims.csv", claims, ["claim_id"]),
        ("annotations", annotations, ["claim_id", "annotator"]),
    ):
        repeated = frame[frame.duplicated(keys, keep=False)]
        if len(repeated):
            problems.append(f"{name} : doublons sur {keys} : {repeated[keys[0]].unique().tolist()}")

    claimable = set(sources.loc[sources.source_type.isin(["video", "article"]), "source_id"])
    unknown = sorted(set(claims.source_id) - claimable)
    if unknown:
        problems.append(f"claims.csv : sources inconnues ou non annotables : {unknown}")

    unknown = sorted(set(annotations.claim_id) - set(claims.claim_id))
    if unknown:
        problems.append(f"annotations : affirmations inconnues : {unknown}")

    references = set(sources.loc[sources.source_type == "reference", "source_id"])
    unknown = sorted(set(annotations.reference_id.dropna()) - references)
    if unknown:
        problems.append(f"annotations : références inconnues : {unknown}")

    # Un jugement sans preuve n'est pas vérifiable par quelqu'un d'autre.
    judged = annotations[annotations.label != "non_verifiable"]
    unproven = judged[judged.reference_id.isna() | judged.reference_location.isna()]
    if len(unproven):
        problems.append(
            "annotations : référence ou page manquante : "
            f"{sorted(unproven.claim_id.unique().tolist())}"
        )

    # On ne juge pas une affirmation que personne n'a relue dans la source.
    unchecked = set(claims.loc[~claims.checked_against_source.astype(bool), "claim_id"])
    early = sorted(unchecked & set(annotations.claim_id))
    if early:
        problems.append(f"annotations : affirmations pas encore relues dans la source : {early}")

    if problems:
        raise DataError("\n".join(problems))
    return Dataset(sources, claims, annotations)
