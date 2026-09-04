"""Generate the deterministic manifest for the public synthetic workflow."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from safety_typology.reproducibility import write_manifest  # noqa: E402


def main() -> None:
    destination = write_manifest(ROOT)
    print(f"wrote public reproducibility manifest: {destination.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
