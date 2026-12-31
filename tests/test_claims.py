import shutil
from pathlib import Path

import pandas as pd
import pytest

from claims import agreement, analysis, baseline
from claims.cli import main
from claims.dataset import DataError, Dataset, load

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ["claim_id", "annotator", "label", "reference_id", "reference_location", "comment"]


def votes(*rows):
    return pd.DataFrame([[c, a, lab, "R01", "p. 1", None] for c, a, lab in rows], columns=COLUMNS)


@pytest.fixture
def data(tmp_path):
    """Copie des vraies données, sans annotations et avec les affirmations relues."""
    folder = tmp_path / "data"
    shutil.copytree(ROOT / "data", folder)
    claims = pd.read_csv(folder / "claims.csv")
    claims["checked_against_source"] = True
    claims.to_csv(folder / "claims.csv", index=False)
    for path in (folder / "annotations").glob("*.csv"):
        path.unlink()
    votes().to_csv(folder / "annotations" / "eya.csv", index=False)
    return folder


def test_repository_data_is_valid():
    dataset = load(ROOT / "data")
    assert len(dataset.sources) == 31


def test_empty_label_means_not_annotated_yet(data):
    frame = votes(("C0001", "eya", "correcte"), ("C0002", "eya", ""))
    frame.to_csv(data / "annotations" / "eya.csv", index=False)
    assert load(data).annotations.claim_id.tolist() == ["C0001"]


def test_spreadsheet_export_is_accepted(data):
    frame = votes(("C0001", "eya", "correcte"))
    frame.insert(1, "aide_affirmation", "texte")
    frame.to_csv(data / "annotations" / "eya.csv", index=False)
    claims = pd.read_csv(data / "claims.csv", dtype=str)
    claims["checked_against_source"] = "TRUE"
    claims.to_csv(data / "claims.csv", index=False)
    assert len(load(data).annotations) == 1


def test_annotation_files_are_merged(data):
    votes(("C0001", "eya", "correcte")).to_csv(data / "annotations" / "eya.csv", index=False)
    votes(("C0001", "sara", "trompeuse")).to_csv(data / "annotations" / "sara.csv", index=False)
    assert len(load(data).annotations) == 2


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("label", "vrai", "label"),
        ("claim_id", "C9999", "affirmations inconnues"),
        ("reference_id", "R10", "références inconnues"),
        ("reference_location", "", "page manquante"),
    ],
)
def test_bad_annotation_is_refused(data, column, value, message):
    frame = votes(("C0001", "eya", "correcte"))
    frame[column] = value
    frame.to_csv(data / "annotations" / "eya.csv", index=False)
    with pytest.raises(DataError, match=message):
        load(data)


def test_claim_must_be_checked_before_it_is_judged(data):
    claims = pd.read_csv(data / "claims.csv")
    claims["checked_against_source"] = False
    claims.to_csv(data / "claims.csv", index=False)
    votes(("C0001", "eya", "correcte")).to_csv(data / "annotations" / "eya.csv", index=False)
    with pytest.raises(DataError, match="pas encore relues"):
        load(data)


def test_kappa_on_a_known_example():
    result = agreement.measure(
        votes(
            ("C0001", "eya", "correcte"), ("C0001", "sara", "correcte"),
            ("C0002", "eya", "correcte"), ("C0002", "sara", "incorrecte"),
            ("C0003", "eya", "incorrecte"), ("C0003", "sara", "incorrecte"),
            ("C0004", "eya", "incorrecte"), ("C0004", "sara", "incorrecte"),
        )
    )
    # accord observé 0,75 ; accord attendu 0,5*0,25 + 0,5*0,75 = 0,5 ; kappa 0,5
    assert result.observed == pytest.approx(0.75)
    assert result.kappa == pytest.approx(0.5)
    assert result.disagreements == ["C0002"]


def test_final_label_needs_agreement_or_arbiter():
    labels = agreement.final_labels(
        votes(
            ("C0001", "eya", "correcte"), ("C0001", "sara", "correcte"),
            ("C0002", "eya", "correcte"), ("C0002", "sara", "incorrecte"),
            ("C0003", "eya", "correcte"), ("C0003", "sara", "incorrecte"),
            ("C0003", "arbitre", "trompeuse"),
            ("C0004", "eya", "correcte"),
        )
    )
    assert labels.to_dict() == {"C0001": "correcte", "C0003": "trompeuse"}


def test_machine_proposal_never_counts_as_a_vote():
    rows = votes(("C0001", "eya", "correcte"), ("C0001", "ia", "correcte"))
    assert agreement.measure(rows).n_pairs == 0
    assert agreement.final_labels(rows).empty


def test_error_rate_ignores_unverifiable_claims(data):
    base = load(data)
    ids = base.claims[base.claims.source_id == "A01"].claim_id.tolist()[:4]
    chosen = ["correcte", "incorrecte", "trompeuse", "non_verifiable"]
    rows = [(c, who, lab) for c, lab in zip(ids, chosen) for who in ("eya", "sara")]
    result = analysis.run(Dataset(base.sources, base.claims, votes(*rows)), ROOT / "sql")
    row = result["02_erreurs_par_langue"].iloc[0]
    assert (row.n_jugees, row.n_problemes, row.pct_problemes) == (3, 2, 66.7)


def test_baseline_refuses_small_data(data):
    with pytest.raises(baseline.NotEnoughData):
        baseline.evaluate(load(data))


def test_baseline_beats_majority_when_there_is_a_signal():
    words = {"correcte": "douleur pelvienne", "incorrecte": "guérison miracle"}
    rows = [(f"C{i:04d}", f"A{i % 10:02d}", lab, f"{words[lab]} {i}")
            for i, lab in enumerate(["correcte", "incorrecte"] * 100 + ["correcte"] * 10)]
    # chaque source contient les deux étiquettes
    rows = [(c, f"A{(i // 2) % 10:02d}", lab, text) for i, (c, _, lab, text) in enumerate(rows)]
    claims = pd.DataFrame(rows, columns=["claim_id", "source_id", "label", "claim_fr"])
    pairs = votes(*[(r[0], who, r[2]) for r in rows for who in ("eya", "sara")])
    scores = baseline.evaluate(Dataset(pd.DataFrame(), claims.drop(columns="label"), pairs))
    assert scores["macro_f1_tfidf_logreg"] > 0.95 > scores["macro_f1_majoritaire"]


def test_commands_run_on_the_repository(tmp_path, capsys):
    shutil.copytree(ROOT / "data", tmp_path / "data")
    shutil.copytree(ROOT / "sql", tmp_path / "sql")
    root = ["--root", str(tmp_path)]
    assert main(["validate", *root]) == 0
    assert main(["agreement", *root]) == 0
    assert main(["report", *root]) == 0
    assert (tmp_path / "reports" / "01_couverture.csv").exists()
    assert "Données valides" in capsys.readouterr().out
