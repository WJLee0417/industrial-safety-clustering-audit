"""Parse the intentionally narrow public clean-room pipeline configuration."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AlgorithmSettings:
    """K-means and internal-diagnostic settings; this is not a deployment configuration."""

    name: str
    n_init: int
    stability_resamples: int
    sample_fraction: float
    holdout_fraction: float


@dataclass(frozen=True)
class PipelineConfig:
    """The complete allowed configuration surface for the public pipeline."""

    input_schema: dict[str, dict[str, object]]
    feature_columns: tuple[str, ...]
    random_seed: int
    candidate_clusters: tuple[int, ...]
    algorithm: AlgorithmSettings


CONFIG_KEYS = frozenset(
    {"input_schema", "feature_columns", "random_seed", "candidate_clusters", "algorithm"}
)
ALGORITHM_KEYS = frozenset(
    {"name", "n_init", "stability_resamples", "sample_fraction", "holdout_fraction"}
)


def load_pipeline_config(path: Path) -> PipelineConfig:
    """Load a config containing only input schema, features, seed, candidates, and settings."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("public pipeline configuration must be a JSON object")
    unexpected = sorted(set(raw).difference(CONFIG_KEYS))
    missing = sorted(CONFIG_KEYS.difference(raw))
    if unexpected or missing:
        details = []
        if missing:
            details.append(f"missing keys: {', '.join(missing)}")
        if unexpected:
            details.append(f"unsupported keys: {', '.join(unexpected)}")
        raise ValueError(f"invalid public pipeline configuration ({'; '.join(details)})")

    input_schema = raw["input_schema"]
    features = raw["feature_columns"]
    candidates = raw["candidate_clusters"]
    algorithm = raw["algorithm"]
    if not isinstance(input_schema, dict) or not isinstance(input_schema.get("columns"), dict):
        raise ValueError("input_schema must define a columns object")
    if not isinstance(features, list) or not all(isinstance(item, str) for item in features):
        raise ValueError("feature_columns must be a list of column names")
    if not isinstance(candidates, list) or not all(isinstance(item, int) for item in candidates):
        raise ValueError("candidate_clusters must be a list of integers")
    if not isinstance(algorithm, dict):
        raise ValueError("algorithm must be an object")
    if set(algorithm) != ALGORITHM_KEYS:
        raise ValueError(
            "algorithm must define only name, n_init, stability_resamples, sample_fraction, "
            "holdout_fraction"
        )
    if algorithm["name"] != "kmeans":
        raise ValueError("the public clean-room pipeline supports only kmeans")
    if not isinstance(raw["random_seed"], int):
        raise ValueError("random_seed must be an integer")
    if not isinstance(algorithm["n_init"], int) or algorithm["n_init"] < 1:
        raise ValueError("algorithm n_init must be a positive integer")
    if (
        not isinstance(algorithm["stability_resamples"], int)
        or algorithm["stability_resamples"] < 1
    ):
        raise ValueError("algorithm stability_resamples must be a positive integer")
    if not isinstance(algorithm["sample_fraction"], (int, float)) or not 0 < algorithm[
        "sample_fraction"
    ] <= 1:
        raise ValueError("algorithm sample_fraction must be in (0, 1]")
    if not isinstance(algorithm["holdout_fraction"], (int, float)) or not 0 < algorithm[
        "holdout_fraction"
    ] < 1:
        raise ValueError("algorithm holdout_fraction must be in (0, 1)")

    columns = input_schema["columns"]
    if not set(features).issubset(columns):
        raise ValueError("each feature column must be declared in input_schema")
    if not candidates or min(candidates) < 2:
        raise ValueError("candidate_clusters must contain integers of at least 2")
    return PipelineConfig(
        input_schema=columns,
        feature_columns=tuple(features),
        random_seed=raw["random_seed"],
        candidate_clusters=tuple(candidates),
        algorithm=AlgorithmSettings(
            name=algorithm["name"],
            n_init=algorithm["n_init"],
            stability_resamples=algorithm["stability_resamples"],
            sample_fraction=float(algorithm["sample_fraction"]),
            holdout_fraction=float(algorithm["holdout_fraction"]),
        ),
    )
