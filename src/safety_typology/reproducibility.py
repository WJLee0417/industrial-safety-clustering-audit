"""Create and verify deterministic manifests for the public synthetic workflow."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

MANIFEST_RELATIVE_PATH = Path("artifacts/public/reproducibility_manifest.json")
# v2 hashes LF text. v1 recorded the checkout's platform-dependent bytes.
MANIFEST_SCHEMA_VERSION = "public-reproducibility-manifest/v2"
PUBLIC_WORKFLOW_FILES = {
    "synthetic_input": Path("data/synthetic/survey_example.csv"),
    "configuration": Path("configs/public_example.json"),
    "public_artifact": Path("artifacts/public/summary.json"),
}
# ``.gitkeep`` is a repository scaffold, not a generated public artifact or hashed input.
PUBLIC_ARTIFACT_FILES = frozenset(
    {
        PUBLIC_WORKFLOW_FILES["public_artifact"],
        MANIFEST_RELATIVE_PATH,
        Path("artifacts/public/.gitkeep"),
    }
)
_SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")
_RUNTIME_PATTERN = re.compile(r"\d+\.\d+(?:\.\d+)?")
_FORBIDDEN_METADATA_KEYS = frozenset(
    {
        "actual_data_path",
        "actual_data_hash",
        "real_data_path",
        "real_data_hash",
        "private_data_path",
        "private_data_hash",
        "timestamp",
        "generated_at",
        "run_id",
        "git_commit",
    }
)


def canonical_json_text(payload: dict[str, Any]) -> str:
    """Return stable JSON suitable for a committed public manifest."""
    return json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _repository_path(root: Path, relative_path: Path) -> Path:
    if relative_path.is_absolute() or ".." in relative_path.parts:
        raise ValueError(
            f"manifest path must be a repository-relative public path: {relative_path}"
        )

    root_resolved = root.resolve()
    candidate = root / relative_path
    if candidate.is_symlink():
        raise ValueError(f"manifest path must not be a symlink: {relative_path}")
    try:
        candidate.resolve().relative_to(root_resolved)
    except ValueError as error:
        raise ValueError(f"manifest path escapes repository root: {relative_path}") from error
    return candidate


def _declared_public_path(role: str, value: object) -> Path:
    expected = PUBLIC_WORKFLOW_FILES[role]
    if not isinstance(value, str):
        raise ValueError(f"manifest {role} path must be a string")
    candidate = Path(value)
    if candidate != expected:
        raise ValueError(f"manifest {role} path is not allowed: {value}")
    return candidate


def _sha256(root: Path, relative_path: Path) -> str:
    path = _repository_path(root, relative_path)
    if not path.is_file():
        raise ValueError(f"required public workflow file is missing: {relative_path}")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        # Binary iteration preserves the final newline and never splits a CRLF pair.
        for line in handle:
            if line.endswith(b"\r\n"):
                line = line[:-2] + b"\n"
            if b"\r" in line:
                raise ValueError(f"unexpected bare CR in public text file: {relative_path}")
            digest.update(line)
    return digest.hexdigest()


def hash_public_workflow_file(root: Path, relative_path: Path) -> str:
    """Hash one allowlisted public workflow file and reject every other path."""
    candidate = Path(relative_path)
    if candidate not in set(PUBLIC_WORKFLOW_FILES.values()):
        raise ValueError(f"path is not an allowlisted public workflow file: {relative_path}")
    return _sha256(root, candidate)


def _runtime_version(root: Path) -> str:
    runtime_file = root / ".python-version"
    if runtime_file.is_symlink():
        raise ValueError(".python-version must not be a symlink")
    if not runtime_file.is_file():
        raise ValueError(".python-version is required as the runtime source of truth")
    version = runtime_file.read_text(encoding="utf-8").strip()
    if not _RUNTIME_PATTERN.fullmatch(version):
        raise ValueError(".python-version must contain only a Python version")
    return version


def _public_file_entry(root: Path, role: str) -> dict[str, str]:
    relative_path = PUBLIC_WORKFLOW_FILES[role]
    return {
        "path": relative_path.as_posix(),
        "sha256": hash_public_workflow_file(root, relative_path),
    }


def build_manifest(root: Path) -> dict[str, object]:
    """Build a deterministic manifest with hashes limited to public workflow files."""
    config_path = _repository_path(root, PUBLIC_WORKFLOW_FILES["configuration"])
    try:
        random_seed = json.loads(config_path.read_text(encoding="utf-8"))["random_seed"]
    except (json.JSONDecodeError, KeyError) as error:
        raise ValueError("public configuration must declare random_seed") from error
    if not isinstance(random_seed, int):
        raise ValueError("public configuration random_seed must be an integer")

    return {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "runtime": {"python_version": _runtime_version(root)},
        "random_seed": random_seed,
        "synthetic_input": _public_file_entry(root, "synthetic_input"),
        "configuration": _public_file_entry(root, "configuration"),
        "public_artifact": _public_file_entry(root, "public_artifact"),
    }


def write_manifest(root: Path) -> Path:
    """Write the canonical manifest after public generation and pipeline execution."""
    destination = _repository_path(root, MANIFEST_RELATIVE_PATH)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        canonical_json_text(build_manifest(root)), encoding="utf-8", newline="\n"
    )
    return destination


def _load_manifest(root: Path) -> dict[str, object]:
    path = _repository_path(root, MANIFEST_RELATIVE_PATH)
    if not path.is_file():
        raise ValueError(
            f"reproducibility manifest is missing: {MANIFEST_RELATIVE_PATH.as_posix()}"
        )
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError("reproducibility manifest is not valid JSON") from error
    if not isinstance(manifest, dict):
        raise ValueError("reproducibility manifest must be a JSON object")
    return manifest


def _verify_no_unexpected_public_artifacts(root: Path) -> None:
    artifact_root = root / "artifacts" / "public"
    if not artifact_root.is_dir():
        raise ValueError("public artifact directory is missing")
    unexpected = sorted(
        path.relative_to(root).as_posix()
        for path in artifact_root.rglob("*")
        if path.is_file() and path.relative_to(root) not in PUBLIC_ARTIFACT_FILES
    )
    if unexpected:
        raise ValueError(f"unexpected public artifact: {', '.join(unexpected)}")


def verify_manifest(root: Path) -> dict[str, object]:
    """Fail closed when manifest shape, paths, or public-file hashes differ."""
    manifest = _load_manifest(root)
    forbidden = sorted(set(manifest).intersection(_FORBIDDEN_METADATA_KEYS))
    if forbidden:
        raise ValueError(f"manifest contains forbidden metadata: {', '.join(forbidden)}")
    expected_keys = {
        "schema_version",
        "runtime",
        "random_seed",
        "synthetic_input",
        "configuration",
        "public_artifact",
    }
    if set(manifest) != expected_keys:
        raise ValueError("manifest schema keys do not match the public reproducibility contract")
    if manifest["schema_version"] != MANIFEST_SCHEMA_VERSION:
        raise ValueError("manifest schema version does not match the verifier")

    runtime = manifest["runtime"]
    if runtime != {"python_version": _runtime_version(root)}:
        raise ValueError("manifest runtime does not match .python-version")

    config_path = _repository_path(root, PUBLIC_WORKFLOW_FILES["configuration"])
    config_seed = json.loads(config_path.read_text(encoding="utf-8")).get("random_seed")
    if manifest["random_seed"] != config_seed:
        raise ValueError("manifest random_seed does not match public configuration")

    for role in PUBLIC_WORKFLOW_FILES:
        entry = manifest[role]
        if not isinstance(entry, dict) or set(entry) != {"path", "sha256"}:
            raise ValueError(f"manifest {role} entry must contain only path and sha256")
        relative_path = _declared_public_path(role, entry["path"])
        expected_hash = entry["sha256"]
        if not isinstance(expected_hash, str) or not _SHA256_PATTERN.fullmatch(expected_hash):
            raise ValueError(f"manifest {role} sha256 must be a lowercase SHA-256 digest")
        actual_hash = hash_public_workflow_file(root, relative_path)
        if actual_hash != expected_hash:
            raise ValueError(
                f"hash mismatch for {role}: expected {expected_hash}, got {actual_hash}"
            )

    _verify_no_unexpected_public_artifacts(root)
    return manifest
