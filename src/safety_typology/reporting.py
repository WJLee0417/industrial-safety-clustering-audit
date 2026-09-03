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
        "warning",
    }
)


def build_aggregate_report(
    record_count: int,
    feature_count: int,
    candidate_metrics: list[dict[str, float | int]],
    config: PipelineConfig,
) -> dict[str, object]:
    """Build the sole public return shape: aggregates, methods, and a warning."""
    selected = max(candidate_metrics, key=lambda item: (item["silhouette"], item["stability_ari"]))
    return {
        "record_count": record_count,
        "feature_count": feature_count,
        "candidate_metrics": candidate_metrics,
        "selected_clusters": selected["clusters"],
        "methods": {
            "algorithm": config.algorithm.name,
            "random_seed": config.random_seed,
            "candidate_clusters": list(config.candidate_clusters),
            "n_init": config.algorithm.n_init,
            "stability_resamples": config.algorithm.stability_resamples,
            "sample_fraction": config.algorithm.sample_fraction,
            "selection_scope": "discovery-stage internal diagnostic only",
        },
        "warning": (
            "Candidate selection is an internal discovery diagnostic, not evidence that a "
            "substantive typology exists and not an accident prediction or risk ranking."
        ),
    }


def write_aggregate_report(report: dict[str, object], destination: Path) -> None:
    """Persist only the curated public report shape to the requested public location."""
    if set(report) != PUBLIC_REPORT_KEYS:
        raise ValueError("public report contains undeclared output fields")
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
