"""Commandes : claims validate | agreement | report | baseline"""

import argparse
import sys
from pathlib import Path

from . import agreement, analysis, baseline
from .dataset import DataError, load


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")  # accents sous Windows

    parser = argparse.ArgumentParser(prog="claims", description=__doc__)
    parser.add_argument("command", choices=["validate", "agreement", "report", "baseline"])
    parser.add_argument("--root", type=Path, default=Path("."), help="racine du dépôt")
    args = parser.parse_args(argv)

    try:
        dataset = load(args.root / "data")
    except DataError as error:
        print(f"Données refusées :\n{error}", file=sys.stderr)
        return 1

    if args.command == "validate":
        checked = int(dataset.claims.checked_against_source.astype(bool).sum())
        print(
            f"Données valides : {len(dataset.sources)} sources, {len(dataset.claims)} affirmations "
            f"({checked} relues dans la source), {len(dataset.annotations)} annotations."
        )
    elif args.command == "agreement":
        result = agreement.measure(dataset.annotations)
        if not result.n_pairs:
            print("Aucune affirmation annotée par deux personnes pour le moment.")
        else:
            kappa = "non défini" if result.kappa is None else f"{result.kappa:.2f}"
            print(f"{result.n_pairs} affirmations doubles, accord {result.observed:.0%}, kappa {kappa}")
            print(f"À arbitrer : {', '.join(result.disagreements) or 'aucune'}")
    elif args.command == "report":
        output = args.root / "reports"
        output.mkdir(exist_ok=True)
        for name, table in analysis.run(dataset, args.root / "sql").items():
            table.to_csv(output / f"{name}.csv", index=False, encoding="utf-8-sig")
            print(f"\n{name}\n{table.to_string(index=False) if len(table) else '(vide)'}")
    else:
        try:
            for name, value in baseline.evaluate(dataset).items():
                print(f"{name}: {value:.3f}" if isinstance(value, float) else f"{name}: {value}")
        except baseline.NotEnoughData as error:
            print(f"Pas assez de données : {error}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
