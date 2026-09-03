"""Apply automated public-release guardrails; manual disclosure review remains required."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOCKED_SUFFIXES = {
    ".xlsx",
    ".xls",
    ".parquet",
    ".feather",
    ".pkl",
    ".pickle",
    ".joblib",
    ".pptx",
    ".docx",
    ".pdf",
}
BLOCKED_PARTS = {
    "raw",
    "private",
    "restricted",
    "secrets",
    "credentials",
    "team-only",
    "internal",
}
SECRET_PATTERN = re.compile(
    r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{12,}"
)
CSV_FORBIDDEN_COLUMNS = {
    "id",
    "identifier",
    "workplace_id",
    "respondent_id",
    "employee_id",
    "record_id",
    "name",
    "email",
    "phone",
    "cluster_label",
    "incident",
    "accident",
    "injury",
    "outcome",
    "raw_survey",
    "raw_response",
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


def normalized_csv_column(name: str) -> str:
    """Normalize simple header spelling variants before comparing prohibited fields."""
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def main() -> int:
    violations: list[str] = []
    for path in tracked_or_present_files():
        relative = path.relative_to(ROOT)
        lowered_parts = {part.lower() for part in relative.parts}
        if path.suffix.lower() in BLOCKED_SUFFIXES or lowered_parts.intersection(BLOCKED_PARTS):
            violations.append(f"prohibited file location/type: {relative}")
            continue
        if path.suffix.lower() == ".csv":
            header = {
                normalized_csv_column(column)
                for column in path.read_text(encoding="utf-8").splitlines()[0].split(",")
            }
            overlap = sorted(header.intersection(CSV_FORBIDDEN_COLUMNS))
            if overlap:
                violations.append(f"prohibited CSV columns ({', '.join(overlap)}): {relative}")
        if path.suffix.lower() in {".py", ".json", ".toml", ".yaml", ".yml", ".env"}:
            if SECRET_PATTERN.search(path.read_text(encoding="utf-8")):
                violations.append(f"possible secret: {relative}")
    if violations:
        print("PUBLIC SAFETY CHECK FAILED", *violations, sep="\n- ")
        return 1
    print(
        "automated public safety guardrails passed: no blocked files, CSV columns, or obvious "
        "secrets found; a human privacy, disclosure, and rights review is still required"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
