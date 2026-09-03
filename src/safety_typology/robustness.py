"""Aggregate-only robustness, sensitivity, and missingness audits on train rows only."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.mixture import GaussianMixture

from safety_typology.configuration import PipelineConfig
from safety_typology.preprocessing import fit_preprocessor


@dataclass(frozen=True)
class _InternalRun:
    configuration: dict[str, object]
    indexes: np.ndarray
    labels: np.ndarray
    silhouette: float
    cluster_counts: dict[str, int | str]


def _sample_indexes(rows: int, fraction: float, method: str, seed: int) -> np.ndarray:
    size = max(2, round(rows * fraction))
    generator = np.random.default_rng(seed)
    if method == "subsample_without_replacement":
        return np.sort(generator.choice(rows, size=size, replace=False))
    if method == "bootstrap":
        return np.sort(generator.choice(rows, size=size, replace=True))
    raise ValueError(f"unsupported resampling method: {method}")


def _cluster(matrix: np.ndarray, algorithm: str, clusters: int, seed: int) -> np.ndarray:
    if algorithm == "kmeans":
        return KMeans(n_clusters=clusters, n_init=20, random_state=seed).fit_predict(matrix)
    if algorithm == "gaussian_mixture":
        return GaussianMixture(
            n_components=clusters, random_state=seed, n_init=1
        ).fit_predict(matrix)
    if algorithm == "agglomerative":
        return AgglomerativeClustering(n_clusters=clusters).fit_predict(matrix)
    raise ValueError(f"unsupported clustering algorithm: {algorithm}")


def _suppressed_counts(labels: np.ndarray, minimum_group_size: int) -> dict[str, int | str]:
    values, counts = np.unique(labels, return_counts=True)
    return {
        str(int(value)): int(count) if count >= minimum_group_size else f"<{minimum_group_size}"
        for value, count in zip(values, counts, strict=True)
    }


def _run_configuration(
    train: pd.DataFrame,
    config: PipelineConfig,
    *,
    clusters: int,
    seed: int,
    fraction: float,
    resampling_method: str,
    scaler: str,
    algorithm: str,
    missing_strategy: str,
) -> _InternalRun:
    candidate = train
    if missing_strategy == "complete_case":
        candidate = candidate.dropna(subset=list(config.feature_columns))
    elif missing_strategy != "median_imputation":
        raise ValueError(f"unsupported missing-data strategy: {missing_strategy}")
    indexes = _sample_indexes(len(candidate), fraction, resampling_method, seed)
    sampled = candidate.iloc[indexes]
    if len(sampled) <= clusters:
        raise ValueError("insufficient train rows for requested candidate k")
    preprocessor = fit_preprocessor(
        sampled, config.feature_columns, config.input_schema, scaler_name=scaler
    )
    matrix = preprocessor.transform(sampled)
    labels = _cluster(matrix, algorithm, clusters, seed)
    if len(np.unique(labels)) < 2:
        raise ValueError("clustering produced fewer than two partitions")
    return _InternalRun(
        configuration={
            "k": clusters,
            "seed": seed,
            "sampling_fraction": fraction,
            "resampling_method": resampling_method,
            "scaler": scaler,
            "algorithm": algorithm,
            "missing_strategy": missing_strategy,
            "effective_rows": int(len(sampled)),
        },
        indexes=sampled.index.to_numpy(),
        labels=labels,
        silhouette=float(silhouette_score(matrix, labels)),
        cluster_counts=_suppressed_counts(labels, config.robustness_audit.minimum_group_size),
    )


def _agreement_summary(runs: list[_InternalRun]) -> dict[str, object]:
    agreements: list[float] = []
    for left, right in combinations(runs, 2):
        left_has_duplicates = len(np.unique(left.indexes)) != len(left.indexes)
        right_has_duplicates = len(np.unique(right.indexes)) != len(right.indexes)
        if left_has_duplicates or right_has_duplicates:
            continue
        common = np.intersect1d(left.indexes, right.indexes)
        if len(common) < 2:
            continue
        left_labels = left.labels[np.isin(left.indexes, common)]
        right_labels = right.labels[np.isin(right.indexes, common)]
        agreements.append(float(adjusted_rand_score(left_labels, right_labels)))
    if not agreements:
        return {"status": "NOT_COMPARABLE", "pair_count": 0}
    return {
        "status": "COMPARABLE",
        "pair_count": len(agreements),
        "ari_mean": round(float(np.mean(agreements)), 6),
        "ari_std": round(float(np.std(agreements)), 6),
        "interpretation": "cluster partition agreement / resampling stability diagnostic only",
    }


def _summarize_runs(
    runs: list[_InternalRun], failures: list[dict[str, object]]
) -> dict[str, object]:
    by_k: dict[int, list[_InternalRun]] = defaultdict(list)
    for run in runs:
        by_k[int(run.configuration["k"])].append(run)
    summaries = []
    for clusters, grouped in sorted(by_k.items()):
        values = [run.silhouette for run in grouped]
        summaries.append(
            {
                "k": clusters,
                "run_count": len(grouped),
                "silhouette_mean": round(float(np.mean(values)), 6),
                "silhouette_std": round(float(np.std(values)), 6),
                "silhouette_min": round(float(np.min(values)), 6),
                "silhouette_max": round(float(np.max(values)), 6),
                "partition_agreement": _agreement_summary(grouped),
                "failed_run_count": sum(
                    1 for failure in failures if failure.get("k") == clusters
                ),
            }
        )
    return {"by_k": summaries, "failed_run_count": len(failures)}


def audit_missingness(
    frame: pd.DataFrame, features: tuple[str, ...], minimum_group_size: int
) -> dict[str, object]:
    """Return aggregate missingness rates and suppressed pattern frequencies only."""
    missing = frame.loc[:, list(features)].isna()
    patterns = missing.apply(
        lambda row: "+".join(column for column, value in row.items() if value) or "complete",
        axis=1,
    )
    counts = patterns.value_counts()
    return {
        "overall_missing_rate": round(float(missing.to_numpy().mean()), 6),
        "feature_missing_rates": {
            column: round(float(rate), 6) for column, rate in missing.mean().items()
        },
        "row_missing_count_distribution": {
            str(int(count)): int(total)
            for count, total in missing.sum(axis=1).value_counts().items()
        },
        "pattern_frequencies": {
            pattern: int(count) if count >= minimum_group_size else f"<{minimum_group_size}"
            for pattern, count in counts.items()
        },
        "complete_case_rows": int((~missing.any(axis=1)).sum()),
        "complete_case_proportion": round(float((~missing.any(axis=1)).mean()), 6),
    }


def sample_selection_limitations() -> dict[str, str]:
    """State unavailable selection information without estimating or correcting bias."""
    return {
        "population_frame": "NOT ESTIMABLE",
        "invitation_response_flow": "NOT ESTIMABLE",
        "exclusion_reasons": "NOT ESTIMABLE",
        "selection_probabilities": "NOT ESTIMABLE",
        "valid_weights": "NOT ESTIMABLE",
        "limitation": (
            "Actual sample-selection bias is not estimable or correctable from the available "
            "synthetic public information."
        ),
    }


def run_robustness_audit(train: pd.DataFrame, config: PipelineConfig) -> dict[str, object]:
    """Run a predefined train-only audit grid and preserve failures as aggregate findings."""
    settings = config.robustness_audit
    runs: list[_InternalRun] = []
    failures: list[dict[str, object]] = []
    baseline_scaler = settings.scalers[0]
    baseline_algorithm = settings.algorithms[0]
    baseline_missing = settings.missing_strategies[0]
    grid: set[tuple[int, int, float, str, str, str, str]] = set()
    for k in settings.candidate_clusters:
        for seed in settings.seeds:
            grid.add(
                (
                    k,
                    seed,
                    1.0,
                    "subsample_without_replacement",
                    baseline_scaler,
                    baseline_algorithm,
                    baseline_missing,
                )
            )
        for fraction in settings.sampling_fractions:
            grid.add(
                (
                    k,
                    settings.seeds[0],
                    fraction,
                    "subsample_without_replacement",
                    baseline_scaler,
                    baseline_algorithm,
                    baseline_missing,
                )
            )
        for method in settings.resampling_methods:
            grid.add(
                (
                    k,
                    settings.seeds[0],
                    1.0,
                    method,
                    baseline_scaler,
                    baseline_algorithm,
                    baseline_missing,
                )
            )
    grid.update(
        (k, settings.seeds[0], 1.0, "subsample_without_replacement", scaler, algorithm, missing)
        for k in settings.candidate_clusters
        for scaler in settings.scalers
        for algorithm in settings.algorithms
        for missing in settings.missing_strategies
    )
    for k, seed, fraction, method, scaler, algorithm, missing in sorted(grid):
        try:
            runs.append(
                _run_configuration(
                    train,
                    config,
                    clusters=k,
                    seed=seed,
                    fraction=fraction,
                    resampling_method=method,
                    scaler=scaler,
                    algorithm=algorithm,
                    missing_strategy=missing,
                )
            )
        except (ValueError, np.linalg.LinAlgError) as error:
            failures.append(
                {
                    "k": k,
                    "algorithm": algorithm,
                    "scaler": scaler,
                    "missing_strategy": missing,
                    "failure_category": type(error).__name__,
                }
            )
    return {
        "metadata": {
            "audit_version": "1",
            "seeds": list(settings.seeds),
            "candidate_k": list(settings.candidate_clusters),
            "sampling_fractions": list(settings.sampling_fractions),
            "resampling_methods": list(settings.resampling_methods),
            "scalers": list(settings.scalers),
            "algorithms": list(settings.algorithms),
            "missing_data_strategies": list(settings.missing_strategies),
            "fit_scope": "development/train partition only",
            "data_type": "synthetic",
            "holdout_purpose": "out-of-sample consistency only; not outcome evaluation",
        },
        "robustness_summary": _summarize_runs(runs, failures),
        "sensitivity_runs": [
            {
                **run.configuration,
                "silhouette": round(run.silhouette, 6),
                "cluster_counts": run.cluster_counts,
            }
            for run in runs
        ],
        "failed_configurations": failures,
        "missingness": audit_missingness(
            train, config.feature_columns, settings.minimum_group_size
        ),
        "sample_selection_limitations": sample_selection_limitations(),
        "historical_k6_status": (
            "The historical k=6 silhouette claim was not reproduced in the current audit. "
            "Synthetic-data results do not validate or replace that historical claim."
        ),
    }
