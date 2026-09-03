"""Orchestrate train-only fitting and aggregate-only holdout diagnostics."""

from __future__ import annotations

import pandas as pd

from safety_typology.configuration import PipelineConfig
from safety_typology.input_validation import validate_public_input
from safety_typology.reporting import build_aggregate_report
from safety_typology.robustness import run_robustness_audit
from safety_typology.train_only import aggregate_cluster_counts, fit_train_only


def analyze(frame: pd.DataFrame, config: PipelineConfig) -> dict[str, object]:
    """Return only aggregate diagnostics after fitting all learned state on train data.

    Holdout rows are transformed and assigned with frozen train-fitted state. They
    cannot affect preprocessing, candidate selection, final clustering fit, or output
    selection. Row-level labels and matrices remain local to this function.
    """
    features = validate_public_input(frame, config.input_schema, config.feature_columns)
    train_only_fit = fit_train_only(frame, config)
    holdout_matrix = train_only_fit.preprocessor.transform(train_only_fit.split.holdout)
    holdout_labels = train_only_fit.final_model.predict(holdout_matrix)
    return build_aggregate_report(
        record_count=len(frame),
        feature_count=len(features),
        candidate_metrics=train_only_fit.candidate_metrics,
        selected_clusters=train_only_fit.selected_clusters,
        train_rows=len(train_only_fit.split.train),
        holdout_rows=len(train_only_fit.split.holdout),
        holdout_fraction=train_only_fit.split.holdout_fraction,
        holdout_cluster_counts=aggregate_cluster_counts(holdout_labels),
        preprocessor_description=train_only_fit.preprocessor.description,
        config=config,
    )


def analyze_with_robustness(frame: pd.DataFrame, config: PipelineConfig) -> dict[str, object]:
    """Attach a predefined train-only aggregate audit without changing the selected model."""
    report = analyze(frame, config)
    train_only_fit = fit_train_only(frame, config)
    report["robustness_audit"] = run_robustness_audit(train_only_fit.split.train, config)
    return report
