"""Orchestrate the clean-room public pipeline without exposing row-level state."""

from __future__ import annotations

import pandas as pd

from safety_typology.clustering import run_candidate_diagnostics
from safety_typology.configuration import PipelineConfig
from safety_typology.input_validation import validate_public_input
from safety_typology.preprocessing import standardize_features
from safety_typology.reporting import build_aggregate_report


def analyze(frame: pd.DataFrame, config: PipelineConfig) -> dict[str, object]:
    """Return only aggregate diagnostics, method metadata, and interpretation warnings.

    The standardized matrix and record-level cluster labels exist only inside this
    function's collaborators. They are never returned or written to public output.
    """
    features = validate_public_input(frame, config.input_schema, config.feature_columns)
    matrix = standardize_features(frame, features)
    candidate_metrics = run_candidate_diagnostics(
        matrix,
        config.candidate_clusters,
        config.random_seed,
        config.algorithm.n_init,
        config.algorithm.stability_resamples,
        config.algorithm.sample_fraction,
    )
    return build_aggregate_report(
        record_count=len(frame),
        feature_count=len(features),
        candidate_metrics=candidate_metrics,
        config=config,
    )
