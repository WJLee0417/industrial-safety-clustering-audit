"""Verify public synthetic input, configuration, and aggregate artifact integrity."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from safety_typology.reproducibility import verify_manifest  # noqa: E402


def main() -> int:
    try:
        verify_manifest(ROOT)
    except ValueError as error:
        print(f"PUBLIC REPRODUCIBILITY CHECK FAILED: {error}")
        return 1
    print("public reproducibility manifest verified: inputs, configuration, and aggregates match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
