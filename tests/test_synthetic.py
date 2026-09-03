from __future__ import annotations

import inspect
from pathlib import Path

import pandas as pd
import pytest
import safety_typology.synthetic as synthetic_module
from safety_typology.configuration import load_pipeline_config
from safety_typology.input_validation import validate_public_input
from safety_typology.pipeline import analyze
from safety_typology.synthetic import (
    DEFAULT_SYNTHETIC_SEED,
    FEATURE_COLUMNS,
    FORBIDDEN_PUBLIC_COLUMNS,
    SYNTHETIC_COLUMNS,
    SYNTHETIC_SCHEMA_CONTRACT,
    make_synthetic_survey,
    validate_synthetic_schema,
)

ROOT = Path(__file__).resolve().parents[1]
PIPELINE_CONFIG = load_pipeline_config(ROOT / "configs" / "public_example.json")


def test_synthetic_generator_has_no_identifier_or_outcome_columns() -> None:
    frame = make_synthetic_survey(rows=40, seed=7)
    assert len(frame) == 40
    assert set(FEATURE_COLUMNS).issubset(frame.columns)
    assert not {"id", "incident", "accident", "cluster_label"}.intersection(frame.columns)


def test_synthetic_generator_meets_the_public_schema_contract() -> None:
    frame = make_synthetic_survey(rows=40, seed=DEFAULT_SYNTHETIC_SEED)

    assert tuple(frame.columns) == SYNTHETIC_COLUMNS
    assert SYNTHETIC_SCHEMA_CONTRACT["random_seed"] == DEFAULT_SYNTHETIC_SEED
    assert not set(frame.columns).intersection(FORBIDDEN_PUBLIC_COLUMNS)
    assert frame.isna().sum().sum() == 0
    assert set(frame["sector"]).issubset({"manufacturing", "service"})
    for column in FEATURE_COLUMNS:
        assert pd.api.types.is_float_dtype(frame[column])
        assert frame[column].between(1.0, 5.0).all()
    validate_synthetic_schema(frame)


def test_synthetic_schema_rejects_forbidden_columns() -> None:
    frame = make_synthetic_survey(rows=30)
    frame["respondent_id"] = "not-permitted"

    with pytest.raises(ValueError, match="forbidden columns"):
        validate_synthetic_schema(frame)


def test_versioned_synthetic_csv_meets_the_public_schema_contract() -> None:
    frame = pd.read_csv(ROOT / "data" / "synthetic" / "survey_example.csv")

    validate_synthetic_schema(frame)


def test_generator_accepts_no_source_data_and_has_no_data_loading_api() -> None:
    assert tuple(inspect.signature(make_synthetic_survey).parameters) == ("rows", "seed")
    generator_source = inspect.getsource(synthetic_module)
    for loader in ("read_csv(", "read_excel(", "read_parquet(", "read_pickle("):
        assert loader not in generator_source


def test_analysis_returns_aggregate_metrics_only() -> None:
    result = analyze(make_synthetic_survey(seed=9), PIPELINE_CONFIG)
    assert result["record_count"] == 240
    assert result["selected_clusters"] in {2, 3, 4}
    assert len(result["candidate_metrics"]) == 3
    assert "assignments" not in result
    assert "does not evaluate future accidents" in result["warning"].lower()


def test_forbidden_columns_are_rejected() -> None:
    frame = make_synthetic_survey(rows=30)
    frame["incident"] = 0
    with pytest.raises(ValueError, match="forbidden"):
        validate_public_input(frame, PIPELINE_CONFIG.input_schema, PIPELINE_CONFIG.feature_columns)


def test_missing_values_are_rejected() -> None:
    frame = make_synthetic_survey(rows=30)
    frame.loc[0, "participation"] = pd.NA
    with pytest.raises(ValueError, match="missing"):
        validate_public_input(frame, PIPELINE_CONFIG.input_schema, PIPELINE_CONFIG.feature_columns)
