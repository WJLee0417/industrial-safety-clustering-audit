"""Run the public synthetic example and write aggregate-only diagnostics."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from safety_typology.configuration import load_pipeline_config  # noqa: E402
from safety_typology.pipeline import analyze_with_robustness  # noqa: E402
from safety_typology.reporting import write_aggregate_report  # noqa: E402


def main() -> None:
    config = load_pipeline_config(ROOT / "configs" / "public_example.json")
    source = ROOT / "data" / "synthetic" / "survey_example.csv"
    if not source.exists():
        raise FileNotFoundError(
            "synthetic input is missing; run scripts/generate_synthetic_data.py first"
        )
    summary = analyze_with_robustness(
        pd.read_csv(source),
        config,
    )
    destination = ROOT / "artifacts" / "public" / "summary.json"
    write_aggregate_report(summary, destination)
    print(
        "wrote aggregate train-only holdout-consistency summary: "
        f"{destination.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    main()
