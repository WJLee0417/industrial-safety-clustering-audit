"""Internal K-means diagnostics that expose aggregate metrics only."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score


def _stability_score(
    matrix: np.ndarray,
    clusters: int,
    seed: int,
    n_init: int,
    repeats: int,
    fraction: float,
) -> float:
    generator = np.random.default_rng(seed)
    reference_labels = KMeans(
        n_clusters=clusters, n_init=n_init, random_state=seed
    ).fit_predict(matrix)
    scores: list[float] = []
    sample_size = max(clusters * 4, int(len(matrix) * fraction))
    for repetition in range(repeats):
        indexes = generator.choice(len(matrix), size=sample_size, replace=False)
        model = KMeans(n_clusters=clusters, n_init=n_init, random_state=seed + repetition + 1)
        resampled_labels = model.fit_predict(matrix[indexes])
        scores.append(float(adjusted_rand_score(reference_labels[indexes], resampled_labels)))
    return float(np.mean(scores))


def run_candidate_diagnostics(
    matrix: np.ndarray,
    candidate_clusters: Iterable[int],
    seed: int,
    n_init: int,
    stability_resamples: int,
    sample_fraction: float,
) -> list[dict[str, float | int]]:
    """Return aggregate metrics, never labels, distances, profiles, or matrices.

    Candidate selection is a discovery-stage internal diagnostic. It cannot establish
    that a substantive typology exists or prove accident risk.
    """
    candidates = sorted(set(candidate_clusters))
    if not candidates or candidates[0] < 2 or candidates[-1] >= len(matrix):
        raise ValueError("candidate cluster counts must be between 2 and rows - 1")

    summary: list[dict[str, float | int]] = []
    for clusters in candidates:
        labels = KMeans(n_clusters=clusters, n_init=n_init, random_state=seed).fit_predict(matrix)
        summary.append(
            {
                "clusters": clusters,
                "silhouette": round(float(silhouette_score(matrix, labels)), 6),
                "stability_ari": round(
                    _stability_score(
                        matrix, clusters, seed, n_init, stability_resamples, sample_fraction
                    ),
                    6,
                ),
            }
        )
    return summary


def select_candidate(candidate_metrics: list[dict[str, float | int]]) -> int:
    """Select a candidate from train-only internal diagnostics and freeze that choice."""
    if not candidate_metrics:
        raise ValueError("at least one train-only candidate metric is required")
    selected = max(candidate_metrics, key=lambda item: (item["silhouette"], item["stability_ari"]))
    return int(selected["clusters"])


def fit_final_cluster_model(matrix: np.ndarray, clusters: int, seed: int, n_init: int) -> KMeans:
    """Fit the final clustering model on the development/train matrix only."""
    return KMeans(n_clusters=clusters, n_init=n_init, random_state=seed).fit(matrix)
