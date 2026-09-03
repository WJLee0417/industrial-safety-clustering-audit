"""Fail if public-tracked files look like prohibited data or secrets."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOCKED_SUFFIXES = {".xlsx", ".xls", ".parquet", ".feather", ".pkl", ".pickle", ".joblib", ".pptx"}
BLOCKED_PARTS = {"raw", "private", "restricted", "secrets", "credentials"}
SECRET_PATTERN = re.compile(
    r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{12,}"
)
CSV_FORBIDDEN_COLUMNS = {
    "id",
    "identifier",
    "workplace_id",
    "respondent_id",
    "cluster_label",
    "incident",
}


def tracked_or_present_files() -> list[Path]:
    try:
        result = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        return [ROOT / item for item in result.stdout.splitlines()]
    except (OSError, subprocess.CalledProcessError):
        return [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.parts]


def main() -> int:
    violations: list[str] = []
    for path in tracked_or_present_files():
        relative = path.relative_to(ROOT)
        lowered_parts = {part.lower() for part in relative.parts}
        if path.suffix.lower() in BLOCKED_SUFFIXES or lowered_parts.intersection(BLOCKED_PARTS):
            violations.append(f"prohibited file location/type: {relative}")
            continue
        if path.suffix.lower() == ".csv":
            header = set(path.read_text(encoding="utf-8").splitlines()[0].lower().split(","))
            overlap = sorted(header.intersection(CSV_FORBIDDEN_COLUMNS))
            if overlap:
                violations.append(f"prohibited CSV columns ({', '.join(overlap)}): {relative}")
        if path.suffix.lower() in {".py", ".json", ".toml", ".yaml", ".yml", ".env"}:
            if SECRET_PATTERN.search(path.read_text(encoding="utf-8")):
                violations.append(f"possible secret: {relative}")
    if violations:
        print("PUBLIC SAFETY CHECK FAILED", *violations, sep="\n- ")
        return 1
    print("public safety check passed: no prohibited files, CSV columns, or obvious secrets found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
