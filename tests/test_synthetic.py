from __future__ import annotations

import pandas as pd
import pytest
from safety_typology.pipeline import analyze, validate_public_input
from safety_typology.synthetic import FEATURE_COLUMNS, make_synthetic_survey


def test_synthetic_generator_has_no_identifier_or_outcome_columns() -> None:
    frame = make_synthetic_survey(rows=40, seed=7)
    assert len(frame) == 40
    assert set(FEATURE_COLUMNS).issubset(frame.columns)
    assert not {"id", "incident", "accident", "cluster_label"}.intersection(frame.columns)


def test_analysis_returns_aggregate_metrics_only() -> None:
    result = analyze(
        make_synthetic_survey(seed=9),
        FEATURE_COLUMNS,
        candidate_clusters=(2, 3),
        stability_resamples=3,
    )
    assert result["record_count"] == 240
    assert result["selected_clusters"] in {2, 3}
    assert len(result["candidate_metrics"]) == 2
    assert "assignments" not in result
    assert "not an accident prediction" in result["interpretation_notice"].lower()


def test_forbidden_columns_are_rejected() -> None:
    frame = make_synthetic_survey(rows=30)
    frame["incident"] = 0
    with pytest.raises(ValueError, match="forbidden"):
        validate_public_input(frame, FEATURE_COLUMNS)


def test_missing_values_are_rejected() -> None:
    frame = make_synthetic_survey(rows=30)
    frame.loc[0, "participation"] = pd.NA
    with pytest.raises(ValueError, match="missing"):
        validate_public_input(frame, FEATURE_COLUMNS)
