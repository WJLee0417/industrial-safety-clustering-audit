"""Aggregate-only clustering diagnostics for the public synthetic example."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

FORBIDDEN_TOKENS = ("incident", "accident", "injury", "outcome", "label", "id", "identifier")


def validate_public_input(frame: pd.DataFrame, features: Iterable[str]) -> list[str]:
    """Validate that a public analysis has numeric features and no forbidden columns."""
    feature_list = list(features)
    normalized = [column.lower() for column in frame.columns]
    forbidden = [
        column for column in normalized if any(token in column for token in FORBIDDEN_TOKENS)
    ]
    if forbidden:
        raise ValueError(f"public pipeline rejects forbidden columns: {', '.join(forbidden)}")
    missing = sorted(set(feature_list).difference(frame.columns))
    if missing:
        raise ValueError(f"missing configured features: {', '.join(missing)}")
    if len(frame) < 20:
        raise ValueError("at least 20 rows are required")
    if frame[feature_list].isna().any().any():
        raise ValueError("missing feature values are not accepted by this minimal public pipeline")
    if not all(pd.api.types.is_numeric_dtype(frame[column]) for column in feature_list):
        raise ValueError("configured features must be numeric")
    return feature_list


def _stability_score(
    matrix: np.ndarray, clusters: int, seed: int, repeats: int, fraction: float
) -> float:
    generator = np.random.default_rng(seed)
    reference = KMeans(n_clusters=clusters, n_init=20, random_state=seed).fit_predict(matrix)
    scores: list[float] = []
    sample_size = max(clusters * 4, int(len(matrix) * fraction))
    for repetition in range(repeats):
        indexes = generator.choice(len(matrix), size=sample_size, replace=False)
        subset_model = KMeans(n_clusters=clusters, n_init=20, random_state=seed + repetition + 1)
        subset_model.fit(matrix[indexes])
        transferred = subset_model.predict(matrix[indexes])
        scores.append(float(adjusted_rand_score(reference[indexes], transferred)))
    return float(np.mean(scores))


def analyze(
    frame: pd.DataFrame,
    features: Iterable[str],
    candidate_clusters: Iterable[int] = (2, 3, 4),
    seed: int = 20260903,
    stability_resamples: int = 8,
    sample_fraction: float = 0.8,
) -> dict[str, object]:
    """Return aggregate diagnostics only; never emit record-level cluster assignments."""
    feature_list = validate_public_input(frame, features)
    matrix = StandardScaler().fit_transform(frame[feature_list])
    candidates = sorted(set(candidate_clusters))
    if not candidates or candidates[0] < 2 or candidates[-1] >= len(frame):
        raise ValueError("candidate cluster counts must be between 2 and rows - 1")

    candidates_summary: list[dict[str, float | int]] = []
    for clusters in candidates:
        labels = KMeans(n_clusters=clusters, n_init=20, random_state=seed).fit_predict(matrix)
        candidates_summary.append(
            {
                "clusters": clusters,
                "silhouette": round(float(silhouette_score(matrix, labels)), 6),
                "stability_ari": round(
                    _stability_score(matrix, clusters, seed, stability_resamples, sample_fraction),
                    6,
                ),
            }
        )
    selected = max(candidates_summary, key=lambda item: (item["silhouette"], item["stability_ari"]))
    return {
        "record_count": int(len(frame)),
        "feature_count": len(feature_list),
        "candidate_metrics": candidates_summary,
        "selected_clusters": selected["clusters"],
        "interpretation_notice": (
            "Internal survey-characteristic typology only; "
            "not an accident prediction or risk ranking."
        ),
    }
