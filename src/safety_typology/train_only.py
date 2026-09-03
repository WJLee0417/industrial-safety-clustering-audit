"""Coordinate split, train-only fitting, and frozen holdout assignment internally."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

from safety_typology.clustering import (
    fit_final_cluster_model,
    run_candidate_diagnostics,
    select_candidate,
)
from safety_typology.configuration import PipelineConfig
from safety_typology.preprocessing import FittedPreprocessor, fit_preprocessor
from safety_typology.splitting import TrainHoldoutSplit, split_train_holdout


@dataclass(frozen=True)
class TrainOnlyFit:
    """Internal audit state; it contains no public row-level output serializer."""

    split: TrainHoldoutSplit
    preprocessor: FittedPreprocessor
    candidate_metrics: list[dict[str, float | int]]
    selected_clusters: int
    final_model: KMeans


def fit_train_only(frame: pd.DataFrame, config: PipelineConfig) -> TrainOnlyFit:
    """Split first, then fit preprocessing, candidate selection, and final model on train only."""
    split = split_train_holdout(
        frame,
        seed=config.random_seed,
        holdout_fraction=config.algorithm.holdout_fraction,
    )
    preprocessor = fit_preprocessor(split.train, config.feature_columns, config.input_schema)
    train_matrix = preprocessor.transform(split.train)
    candidate_metrics = run_candidate_diagnostics(
        train_matrix,
        config.candidate_clusters,
        config.random_seed,
        config.algorithm.n_init,
        config.algorithm.stability_resamples,
        config.algorithm.sample_fraction,
    )
    selected_clusters = select_candidate(candidate_metrics)
    final_model = fit_final_cluster_model(
        train_matrix,
        selected_clusters,
        config.random_seed,
        config.algorithm.n_init,
    )
    return TrainOnlyFit(
        split=split,
        preprocessor=preprocessor,
        candidate_metrics=candidate_metrics,
        selected_clusters=selected_clusters,
        final_model=final_model,
    )


def aggregate_cluster_counts(labels: np.ndarray) -> dict[str, int]:
    """Return aggregate counts only; labels must remain inside the pipeline process."""
    values, counts = np.unique(labels, return_counts=True)
    return {str(int(value)): int(count) for value, count in zip(values, counts, strict=True)}
