"""Generate the versioned, wholly synthetic public example."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from safety_typology.synthetic import make_synthetic_survey  # noqa: E402


def main() -> None:
    destination = ROOT / "data" / "synthetic" / "survey_example.csv"
    make_synthetic_survey().to_csv(destination, index=False, lineterminator="\n")
    print(f"wrote synthetic example: {destination.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
