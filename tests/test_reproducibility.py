from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from safety_typology.configuration import load_pipeline_config
from safety_typology.pipeline import analyze
from safety_typology.reporting import write_aggregate_report
from safety_typology.reproducibility import (
    MANIFEST_RELATIVE_PATH,
    PUBLIC_WORKFLOW_FILES,
    build_manifest,
    canonical_json_text,
    hash_public_workflow_file,
    verify_manifest,
    write_manifest,
)
from safety_typology.synthetic import make_synthetic_survey

ROOT = Path(__file__).resolve().parents[1]


def _write_clean_public_workflow(root: Path, seed: int = 20260903) -> dict[str, object]:
    (root / "data/synthetic").mkdir(parents=True)
    (root / "configs").mkdir()
    (root / "artifacts/public").mkdir(parents=True)
    (root / ".python-version").write_text("3.12\n", encoding="utf-8")
    config_source = ROOT / "configs/public_example.json"
    config_destination = root / "configs/public_example.json"
    config_destination.write_text(config_source.read_text(encoding="utf-8"), encoding="utf-8")
    input_path = root / "data/synthetic/survey_example.csv"
    frame = make_synthetic_survey(rows=40, seed=seed)
    frame.to_csv(input_path, index=False)
    report = analyze(frame, load_pipeline_config(config_destination))
    write_aggregate_report(report, root / "artifacts/public/summary.json")
    write_manifest(root)
    return json.loads((root / MANIFEST_RELATIVE_PATH).read_text(encoding="utf-8"))


def test_clean_public_workflow_reproduces_identical_manifest_and_aggregate_hashes(
    tmp_path: Path,
) -> None:
    first = _write_clean_public_workflow(tmp_path / "first")
    second = _write_clean_public_workflow(tmp_path / "second")

    assert first == second
    assert verify_manifest(tmp_path / "first") == first
    assert verify_manifest(tmp_path / "second") == second


def test_synthetic_generation_is_seed_deterministic_and_seed_sensitive() -> None:
    assert make_synthetic_survey(rows=40, seed=3).equals(make_synthetic_survey(rows=40, seed=3))
    assert not make_synthetic_survey(rows=40, seed=3).equals(make_synthetic_survey(rows=40, seed=4))


@pytest.mark.parametrize(
    "relative_path",
    [
        Path("data/synthetic/survey_example.csv"),
        Path("configs/public_example.json"),
        Path("artifacts/public/summary.json"),
    ],
)
def test_verifier_detects_public_input_config_and_artifact_mutation(
    tmp_path: Path, relative_path: Path
) -> None:
    root = tmp_path / "workflow"
    _write_clean_public_workflow(root)
    path = root / relative_path
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")

    with pytest.raises(ValueError, match="hash mismatch"):
        verify_manifest(root)


def test_verifier_rejects_actual_data_and_volatile_metadata(tmp_path: Path) -> None:
    root = tmp_path / "workflow"
    manifest = _write_clean_public_workflow(root)
    manifest["actual_data_hash"] = "not-permitted"
    (root / MANIFEST_RELATIVE_PATH).write_text(canonical_json_text(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="forbidden metadata"):
        verify_manifest(root)


def test_verifier_rejects_absolute_and_unexpected_public_paths(tmp_path: Path) -> None:
    root = tmp_path / "workflow"
    manifest = _write_clean_public_workflow(root)
    manifest["synthetic_input"]["path"] = str((root / "outside.csv").resolve())
    (root / MANIFEST_RELATIVE_PATH).write_text(canonical_json_text(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="not allowed"):
        verify_manifest(root)

    write_manifest(root)
    (root / "artifacts/public/unreviewed.json").write_text("{}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unexpected public artifact"):
        verify_manifest(root)


def test_manifest_is_canonical_and_has_only_declared_public_hashes(tmp_path: Path) -> None:
    root = tmp_path / "workflow"
    manifest = _write_clean_public_workflow(root)

    assert canonical_json_text({"b": 1, "a": 2}) == '{\n  "a": 2,\n  "b": 1\n}\n'
    assert build_manifest(root) == manifest
    hashed_paths = {
        entry["path"]
        for key, entry in manifest.items()
        if key.endswith(("input", "configuration", "artifact"))
    }
    assert hashed_paths == {
        "data/synthetic/survey_example.csv",
        "configs/public_example.json",
        "artifacts/public/summary.json",
    }


def test_public_hash_api_rejects_generic_or_outside_paths(tmp_path: Path) -> None:
    root = tmp_path / "workflow"
    _write_clean_public_workflow(root)

    with pytest.raises(ValueError, match="allowlisted"):
        hash_public_workflow_file(root, Path("README.md"))
    with pytest.raises(ValueError, match="allowlisted"):
        hash_public_workflow_file(root, Path("../outside.csv"))


@pytest.mark.parametrize("style", ["lf", "crlf", "mixed"])
def test_line_endings_against_committed_reference(tmp_path: Path, style: str) -> None:
    for relative in (Path(".python-version"), MANIFEST_RELATIVE_PATH):
        (tmp_path / relative).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / relative).write_bytes((ROOT / relative).read_bytes())
    reference = json.loads((ROOT / MANIFEST_RELATIVE_PATH).read_bytes())
    assert reference["schema_version"] == "public-reproducibility-manifest/v2"
    for role, relative in PUBLIC_WORKFLOW_FILES.items():
        lf = (ROOT / relative).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(lf).hexdigest() == reference[role]["sha256"]
        count = {"lf": 0, "crlf": -1, "mixed": 1}[style]
        (tmp_path / relative).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / relative).write_bytes(lf.replace(b"\n", b"\r\n", count))
    assert verify_manifest(tmp_path) == reference
    assert build_manifest(tmp_path) == reference


@pytest.mark.parametrize("relative", list(PUBLIC_WORKFLOW_FILES.values()))
def test_crlf_does_not_hide_whitespace_or_content_changes(tmp_path: Path, relative: Path) -> None:
    _write_clean_public_workflow(tmp_path)
    path = tmp_path / relative
    data = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    assert data.endswith(b"\r\n")
    for changed in (data[:-2], data + b" ", data.replace(b"\r\n", b" \r\n", 1)):
        path.write_bytes(changed)
        with pytest.raises(ValueError, match="hash mismatch"):
            verify_manifest(tmp_path)
    path.write_bytes(data.replace(b"\r\n", b"\r\r\n", 1))
    with pytest.raises(ValueError, match="bare CR"):
        verify_manifest(tmp_path)


def test_generated_summary_and_manifest_use_lf(tmp_path: Path) -> None:
    _write_clean_public_workflow(tmp_path)
    for relative in (PUBLIC_WORKFLOW_FILES["public_artifact"], MANIFEST_RELATIVE_PATH):
        raw = (tmp_path / relative).read_bytes()
        assert b"\r" not in raw
        assert raw.endswith(b"\n")


def test_legacy_manifest_is_not_silently_reinterpreted(tmp_path: Path) -> None:
    manifest = _write_clean_public_workflow(tmp_path)
    manifest["schema_version"] = "public-reproducibility-manifest/v1"
    (tmp_path / MANIFEST_RELATIVE_PATH).write_text(canonical_json_text(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="schema version"):
        verify_manifest(tmp_path)
