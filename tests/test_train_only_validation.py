from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from safety_typology.configuration import load_pipeline_config
from safety_typology.input_validation import validate_public_input
from safety_typology.pipeline import analyze
from safety_typology.preprocessing import UNKNOWN_CATEGORY_POLICY, fit_preprocessor
from safety_typology.splitting import split_train_holdout
from safety_typology.synthetic import FEATURE_COLUMNS, make_synthetic_survey
from safety_typology.train_only import fit_train_only

ROOT = Path(__file__).resolve().parents[1]


def _config():
    config = load_pipeline_config(ROOT / "configs" / "public_example.json")
    return replace(
        config,
        candidate_clusters=(2, 3),
        algorithm=replace(config.algorithm, stability_resamples=1),
    )


@pytest.mark.parametrize(
    ("column", "category"),
    [
        ("accident_result", "outcome variables"),
        ("injury", "outcome variables"),
        ("incident_id", "identifier fields"),
        ("existing_label", "existing cluster labels"),
    ],
)
def test_forbidden_outcome_and_existing_label_aliases_fail_closed(
    column: str, category: str
) -> None:
    frame = make_synthetic_survey(rows=30)
    frame[column] = 0

    with pytest.raises(ValueError, match=category) as error:
        validate_public_input(frame, _config().input_schema, _config().feature_columns)
    assert "forbidden columns detected" in str(error.value)
    assert column in str(error.value)


@pytest.mark.parametrize("column", ["record_id", "person_uuid", "site_persistent_key"])
def test_identifier_and_persistent_key_aliases_fail_closed(column: str) -> None:
    frame = make_synthetic_survey(rows=30)
    frame[column] = "synthetic-test-key"

    with pytest.raises(ValueError, match="identifier fields"):
        validate_public_input(frame, _config().input_schema, _config().feature_columns)


def test_imputer_is_fit_on_train_median_only() -> None:
    train = pd.DataFrame({"feature": [10.0, 10.0, np.nan, 12.0]})
    holdout = pd.DataFrame({"feature": [999.0, np.nan]})
    schema = {"feature": {"type": "float", "missing_allowed": True}}

    preprocessor = fit_preprocessor(train, ("feature",), schema)

    assert preprocessor.numeric_imputer is not None
    assert preprocessor.numeric_imputer.statistics_[0] == 10.0
    assert preprocessor.scaler is not None
    transformed = preprocessor.transform(holdout)
    assert transformed[1, 0] == pytest.approx(
        (10.0 - preprocessor.scaler.mean_[0]) / preprocessor.scaler.scale_[0]
    )


def test_scaler_is_fit_on_train_statistics_only() -> None:
    train = pd.DataFrame({"feature": [-1.0, 0.0, 1.0]})
    holdout = pd.DataFrame({"feature": [10_000.0]})
    schema = {"feature": {"type": "float", "missing_allowed": False}}

    preprocessor = fit_preprocessor(train, ("feature",), schema)

    assert preprocessor.scaler is not None
    assert preprocessor.scaler.mean_[0] == pytest.approx(0.0)
    assert preprocessor.scaler.scale_[0] == pytest.approx(np.sqrt(2 / 3))
    assert preprocessor.transform(holdout)[0, 0] > 10_000


def test_holdout_only_category_does_not_expand_train_vocabulary() -> None:
    train = pd.DataFrame({"sector": ["manufacturing", "service", "manufacturing"]})
    holdout = pd.DataFrame({"sector": ["unseen-sector"]})
    schema = {"sector": {"type": "string", "missing_allowed": False}}

    preprocessor = fit_preprocessor(train, ("sector",), schema)
    transformed = preprocessor.transform(holdout)

    assert preprocessor.category_vocabulary["sector"] == ("manufacturing", "service")
    assert transformed.shape == (1, 2)
    assert transformed.sum() == 0
    assert UNKNOWN_CATEGORY_POLICY == "all-zero encoded vector; do not expand the train vocabulary"


def test_candidate_selection_and_fitted_state_ignore_holdout_mutation() -> None:
    frame = make_synthetic_survey(rows=40, seed=31)
    config = _config()
    split = split_train_holdout(
        frame, seed=config.random_seed, holdout_fraction=config.algorithm.holdout_fraction
    )
    mutated = frame.copy()
    mutated.loc[split.holdout.index, list(FEATURE_COLUMNS)] = 5.0

    original_fit = fit_train_only(frame, config)
    mutated_fit = fit_train_only(mutated, config)

    assert original_fit.selected_clusters == mutated_fit.selected_clusters
    assert original_fit.candidate_metrics == mutated_fit.candidate_metrics
    assert original_fit.preprocessor.numeric_imputer is not None
    assert mutated_fit.preprocessor.numeric_imputer is not None
    np.testing.assert_allclose(
        original_fit.preprocessor.numeric_imputer.statistics_,
        mutated_fit.preprocessor.numeric_imputer.statistics_,
    )
    assert original_fit.preprocessor.scaler is not None
    assert mutated_fit.preprocessor.scaler is not None
    np.testing.assert_allclose(
        original_fit.preprocessor.scaler.mean_, mutated_fit.preprocessor.scaler.mean_
    )
    np.testing.assert_allclose(
        original_fit.preprocessor.scaler.scale_, mutated_fit.preprocessor.scaler.scale_
    )
    np.testing.assert_allclose(
        original_fit.final_model.cluster_centers_, mutated_fit.final_model.cluster_centers_
    )


def test_same_seed_reproduces_split_fit_and_public_aggregate_diagnostics() -> None:
    frame = make_synthetic_survey(rows=40, seed=37)
    config = _config()
    first_fit = fit_train_only(frame, config)
    second_fit = fit_train_only(frame, config)

    assert first_fit.split.train.index.equals(second_fit.split.train.index)
    assert first_fit.split.holdout.index.equals(second_fit.split.holdout.index)
    assert first_fit.selected_clusters == second_fit.selected_clusters
    np.testing.assert_allclose(
        first_fit.final_model.cluster_centers_, second_fit.final_model.cluster_centers_
    )
    assert analyze(frame, config) == analyze(frame, config)


def test_different_seed_changes_the_internal_partition() -> None:
    frame = make_synthetic_survey(rows=40, seed=41)
    config = _config()
    changed_seed_config = replace(config, random_seed=config.random_seed + 1)

    first = fit_train_only(frame, config)
    second = fit_train_only(frame, changed_seed_config)

    assert not first.split.holdout.index.equals(second.split.holdout.index)


def test_public_artifact_contains_no_row_level_split_or_assignment_fields() -> None:
    report = analyze(make_synthetic_survey(rows=40, seed=43), _config())
    serialized = json.dumps(report).lower()

    for prohibited in (
        "row_id",
        "record_id",
        "train_index",
        "holdout_index",
        "split_assignment",
        "cluster_assignment",
        "persistent_key",
    ):
        assert prohibited not in serialized
    assert report["split"]["train_rows"] + report["split"]["holdout_rows"] == 40


def test_public_terminology_uses_consistency_not_accuracy() -> None:
    report = analyze(make_synthetic_survey(rows=40, seed=47), _config())
    serialized = json.dumps(report).lower()

    assert "ari accuracy" not in serialized
    assert "prediction accuracy" not in serialized
    assert "out-of-sample consistency" in serialized
