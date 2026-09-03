from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest
from safety_typology.configuration import CONFIG_KEYS, load_pipeline_config
from safety_typology.input_validation import validate_public_input
from safety_typology.pipeline import analyze
from safety_typology.reporting import PUBLIC_REPORT_KEYS, write_aggregate_report
from safety_typology.synthetic import make_synthetic_survey

ROOT = Path(__file__).resolve().parents[1]


def _config():
    return load_pipeline_config(ROOT / "configs" / "public_example.json")


def _all_keys(value: object) -> set[str]:
    if isinstance(value, dict):
        return set(value).union(*( _all_keys(item) for item in value.values()))
    if isinstance(value, list):
        return set().union(*(_all_keys(item) for item in value))
    return set()


def test_synthetic_input_runs_end_to_end_and_writes_only_aggregate_report(tmp_path: Path) -> None:
    report = analyze(make_synthetic_survey(rows=40, seed=17), _config())
    destination = tmp_path / "public-summary.json"
    write_aggregate_report(report, destination)

    persisted = json.loads(destination.read_text(encoding="utf-8"))
    assert persisted == report
    assert set(report).issubset(PUBLIC_REPORT_KEYS)
    assert report["record_count"] == 40
    assert report["methods"]["selection_scope"] == "development/train-only internal diagnostic"


def test_public_report_has_no_row_level_outputs() -> None:
    report = analyze(make_synthetic_survey(rows=40, seed=19), _config())

    prohibited_keys = {
        "assignments",
        "cluster_labels",
        "distances",
        "profiles",
        "identifiers",
        "intermediate_matrix",
    }
    assert prohibited_keys.isdisjoint(_all_keys(report))
    assert "does not evaluate future accidents" in report["warning"].lower()


@pytest.mark.parametrize(
    ("column", "expected_category"),
    [
        ("incident", "outcome variables"),
        ("respondent_id", "identifier fields"),
        ("cluster_label", "existing cluster labels"),
    ],
)
def test_forbidden_outcome_identifier_and_existing_label_columns_are_explicitly_rejected(
    column: str, expected_category: str
) -> None:
    frame = make_synthetic_survey(rows=30)
    frame[column] = 0

    with pytest.raises(ValueError, match=expected_category):
        validate_public_input(frame, _config().input_schema, _config().feature_columns)


def test_configuration_declares_only_the_allowed_public_settings() -> None:
    raw = json.loads((ROOT / "configs" / "public_example.json").read_text(encoding="utf-8"))

    assert set(raw) == CONFIG_KEYS
    assert set(raw["input_schema"]) == {"columns"}
    assert "train_only" not in raw


def test_public_report_writer_rejects_undeclared_fields(tmp_path: Path) -> None:
    report = analyze(make_synthetic_survey(rows=40), _config())
    report["assignments"] = pd.DataFrame()

    with pytest.raises(ValueError, match="undeclared output fields"):
        write_aggregate_report(report, tmp_path / "not-public.json")
