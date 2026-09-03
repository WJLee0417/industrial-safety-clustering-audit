from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pandas as pd
from safety_typology.configuration import RobustnessAuditConfig, load_pipeline_config
from safety_typology.robustness import audit_missingness, run_robustness_audit
from safety_typology.synthetic import FEATURE_COLUMNS, make_synthetic_survey
from safety_typology.train_only import fit_train_only

ROOT = Path(__file__).resolve().parents[1]


def _config():
    config = load_pipeline_config(ROOT / "configs" / "public_example.json")
    return replace(
        config,
        candidate_clusters=(2,),
        algorithm=replace(config.algorithm, stability_resamples=1),
        robustness_audit=RobustnessAuditConfig(
            candidate_clusters=(2,),
            seeds=(11, 23),
            sampling_fractions=(0.8, 1.0),
            resampling_methods=("subsample_without_replacement", "bootstrap"),
            scalers=("standard", "robust"),
            algorithms=("kmeans", "gaussian_mixture"),
            missing_strategies=("median_imputation",),
            minimum_group_size=3,
        ),
    )


def _audit(frame: pd.DataFrame) -> dict[str, object]:
    config = _config()
    return run_robustness_audit(fit_train_only(frame, config).split.train, config)


def _light_config():
    config = _config()
    return replace(
        config,
        robustness_audit=RobustnessAuditConfig(
            candidate_clusters=(2,),
            seeds=(11,),
            sampling_fractions=(1.0,),
            resampling_methods=("subsample_without_replacement",),
            scalers=("standard",),
            algorithms=("kmeans",),
            missing_strategies=("median_imputation", "complete_case"),
            minimum_group_size=3,
        ),
    )


def test_predefined_algorithm_scaler_seed_and_resampling_paths_are_aggregated() -> None:
    audit = _audit(make_synthetic_survey(rows=25, seed=71))
    metadata = audit["metadata"]
    runs = audit["sensitivity_runs"]

    assert metadata["algorithms"] == ["kmeans", "gaussian_mixture"]
    assert metadata["scalers"] == ["standard", "robust"]
    assert metadata["resampling_methods"] == ["subsample_without_replacement", "bootstrap"]
    assert {run["algorithm"] for run in runs} == {"kmeans", "gaussian_mixture"}
    assert {run["scaler"] for run in runs} == {"standard", "robust"}
    assert {run["sampling_fraction"] for run in runs} == {0.8, 1.0}


def test_same_predefined_audit_is_reproducible() -> None:
    frame = make_synthetic_survey(rows=25, seed=73)
    config = _light_config()

    first = run_robustness_audit(fit_train_only(frame, config).split.train, config)
    second = run_robustness_audit(fit_train_only(frame, config).split.train, config)
    assert first == second


def test_missingness_aggregates_and_complete_case_sensitivity_are_reported() -> None:
    frame = make_synthetic_survey(rows=25, seed=79)
    frame.loc[:7, "safety_climate"] = pd.NA
    frame.loc[:3, "participation"] = pd.NA
    config = _light_config()
    audit = run_robustness_audit(fit_train_only(frame, config).split.train, config)
    missingness = audit["missingness"]
    runs = audit["sensitivity_runs"]

    assert missingness["feature_missing_rates"]["safety_climate"] > 0
    assert missingness["complete_case_rows"] < 30
    assert {run["missing_strategy"] for run in runs} == {
        "median_imputation",
        "complete_case",
    }


def test_missing_patterns_are_suppressed_and_never_row_level() -> None:
    frame = make_synthetic_survey(rows=20, seed=83)
    frame.loc[:1, "safety_climate"] = pd.NA
    frame.loc[2:4, "participation"] = pd.NA
    summary = audit_missingness(frame, FEATURE_COLUMNS, minimum_group_size=3)
    serialized = json.dumps(summary).lower()

    assert summary["pattern_frequencies"]["safety_climate"] == "<3"
    assert "row_id" not in serialized
    assert "record_id" not in serialized


def test_audit_preserves_failure_and_historical_k6_limitation() -> None:
    config = _light_config()
    stressed = replace(
        config,
        robustness_audit=replace(config.robustness_audit, candidate_clusters=(50,)),
    )
    train = fit_train_only(make_synthetic_survey(rows=40, seed=89), config).split.train
    audit = run_robustness_audit(train, stressed)
    serialized = json.dumps(audit).lower()

    assert audit["robustness_summary"]["failed_run_count"] > 0
    assert "not reproduced" in audit["historical_k6_status"].lower()
    assert "k=6 confirmed" not in serialized
    assert "ari accuracy" not in serialized
    assert "prediction accuracy" not in serialized
