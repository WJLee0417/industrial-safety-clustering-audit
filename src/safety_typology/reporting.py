"""Create and write the deliberately aggregate-only public report."""

from __future__ import annotations

import json
from pathlib import Path

from safety_typology.configuration import PipelineConfig

PUBLIC_REPORT_KEYS = frozenset(
    {
        "record_count",
        "feature_count",
        "candidate_metrics",
        "selected_clusters",
        "methods",
        "split",
        "holdout_diagnostics",
        "warning",
        "robustness_audit",
    }
)


def build_aggregate_report(
    record_count: int,
    feature_count: int,
    candidate_metrics: list[dict[str, float | int]],
    selected_clusters: int,
    train_rows: int,
    holdout_rows: int,
    holdout_fraction: float,
    holdout_cluster_counts: dict[str, int],
    preprocessor_description: str,
    config: PipelineConfig,
) -> dict[str, object]:
    """Build the sole public return shape: aggregates, methods, and a warning."""
    proportions = {
        cluster: round(count / holdout_rows, 6) for cluster, count in holdout_cluster_counts.items()
    }
    return {
        "record_count": record_count,
        "feature_count": feature_count,
        "candidate_metrics": candidate_metrics,
        "selected_clusters": selected_clusters,
        "methods": {
            "algorithm": config.algorithm.name,
            "random_seed": config.random_seed,
            "candidate_clusters": list(config.candidate_clusters),
            "n_init": config.algorithm.n_init,
            "stability_resamples": config.algorithm.stability_resamples,
            "sample_fraction": config.algorithm.sample_fraction,
            "selection_scope": "development/train-only internal diagnostic",
            "selection_criterion": "train silhouette, then train resampling ARI",
            "preprocessor": preprocessor_description,
            "fit_scope": "development/train partition only",
            "rejected_columns": [],
        },
        "split": {
            "train_rows": train_rows,
            "holdout_rows": holdout_rows,
            "holdout_fraction": holdout_fraction,
            "seed": config.random_seed,
        },
        "holdout_diagnostics": {
            "cluster_counts": holdout_cluster_counts,
            "assignment_proportions": proportions,
            "purpose": "out-of-sample consistency diagnostic only",
        },
        "warning": (
            "Candidate selection is train-only and internal. The holdout partition assesses "
            "out-of-sample consistency only; it does not evaluate future accidents or "
            "incident outcomes."
        ),
    }


def write_aggregate_report(report: dict[str, object], destination: Path) -> None:
    """Persist only the curated public report shape to the requested public location."""
    required = PUBLIC_REPORT_KEYS.difference({"robustness_audit"})
    if not required.issubset(report) or not set(report).issubset(PUBLIC_REPORT_KEYS):
        raise ValueError("public report contains undeclared output fields")
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
