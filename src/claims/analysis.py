"""Exécute les requêtes de sql/ sur les tables, avec DuckDB."""

from pathlib import Path

import duckdb
import pandas as pd

from .agreement import final_labels
from .dataset import Dataset


def run(dataset: Dataset, sql_dir: Path) -> dict[str, pd.DataFrame]:
    labels = final_labels(dataset.annotations).reset_index()
    with duckdb.connect(":memory:") as db:
        db.register("sources", dataset.sources)
        db.register("claims", dataset.claims)
        db.execute("CREATE TABLE final_labels (claim_id VARCHAR, label VARCHAR)")
        if len(labels):
            db.executemany("INSERT INTO final_labels VALUES (?, ?)", labels.values.tolist())
        return {
            path.stem: db.execute(path.read_text(encoding="utf-8")).df()
            for path in sorted(sql_dir.glob("*.sql"))
        }
