"""Run the public synthetic example and write aggregate-only diagnostics."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from safety_typology.pipeline import analyze  # noqa: E402


def main() -> None:
    config = json.loads((ROOT / "configs" / "public_example.json").read_text(encoding="utf-8"))
    source = ROOT / "data" / "synthetic" / "survey_example.csv"
    if not source.exists():
        raise FileNotFoundError(
            "synthetic input is missing; run scripts/generate_synthetic_data.py first"
        )
    summary = analyze(
        pd.read_csv(source),
        config["feature_columns"],
        config["candidate_clusters"],
        config["random_seed"],
        config["stability_resamples"],
        config["sample_fraction"],
    )
    destination = ROOT / "artifacts" / "public" / "summary.json"
    destination.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"wrote aggregate summary: {destination.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
