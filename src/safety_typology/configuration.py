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
    robustness_audit: "RobustnessAuditConfig"


@dataclass(frozen=True)
class RobustnessAuditConfig:
    """Predefined audit settings; results never alter the train-only selected model."""

    candidate_clusters: tuple[int, ...]
    seeds: tuple[int, ...]
    sampling_fractions: tuple[float, ...]
    resampling_methods: tuple[str, ...]
    scalers: tuple[str, ...]
    algorithms: tuple[str, ...]
    missing_strategies: tuple[str, ...]
    minimum_group_size: int


CONFIG_KEYS = frozenset(
    {
        "input_schema",
        "feature_columns",
        "random_seed",
        "candidate_clusters",
        "algorithm",
        "robustness_audit",
    }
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
    robustness = raw["robustness_audit"]
    if not isinstance(input_schema, dict) or not isinstance(input_schema.get("columns"), dict):
        raise ValueError("input_schema must define a columns object")
    if not isinstance(features, list) or not all(isinstance(item, str) for item in features):
        raise ValueError("feature_columns must be a list of column names")
    if not isinstance(candidates, list) or not all(isinstance(item, int) for item in candidates):
        raise ValueError("candidate_clusters must be a list of integers")
    if not isinstance(algorithm, dict):
        raise ValueError("algorithm must be an object")
    if not isinstance(robustness, dict):
        raise ValueError("robustness_audit must be an object")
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
    audit_lists = (
        "candidate_clusters",
        "seeds",
        "sampling_fractions",
        "resampling_methods",
        "scalers",
        "algorithms",
        "missing_strategies",
    )
    if any(
        not isinstance(robustness.get(name), list) or not robustness[name] for name in audit_lists
    ):
        raise ValueError("robustness_audit must define each non-empty predefined audit list")
    if not all(isinstance(value, int) and value >= 2 for value in robustness["candidate_clusters"]):
        raise ValueError("robustness candidate_clusters must contain integers of at least 2")
    if not all(isinstance(value, int) for value in robustness["seeds"]):
        raise ValueError("robustness seeds must contain integers")
    if not all(
        isinstance(value, (int, float)) and 0 < value <= 1
        for value in robustness["sampling_fractions"]
    ):
        raise ValueError("robustness sampling_fractions must be in (0, 1]")
    if set(robustness["resampling_methods"]).difference(
        {"subsample_without_replacement", "bootstrap"}
    ):
        raise ValueError("robustness resampling_methods contains an unsupported method")
    if set(robustness["scalers"]).difference({"standard", "robust"}):
        raise ValueError("robustness scalers contains an unsupported scaler")
    if set(robustness["algorithms"]).difference({"kmeans", "gaussian_mixture", "agglomerative"}):
        raise ValueError("robustness algorithms contains an unsupported algorithm")
    if set(robustness["missing_strategies"]).difference({"median_imputation", "complete_case"}):
        raise ValueError("robustness missing_strategies contains an unsupported strategy")
    if (
        not isinstance(robustness.get("minimum_group_size"), int)
        or robustness["minimum_group_size"] < 2
    ):
        raise ValueError("robustness minimum_group_size must be an integer of at least 2")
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
        robustness_audit=RobustnessAuditConfig(
            candidate_clusters=tuple(robustness["candidate_clusters"]),
            seeds=tuple(robustness["seeds"]),
            sampling_fractions=tuple(float(value) for value in robustness["sampling_fractions"]),
            resampling_methods=tuple(robustness["resampling_methods"]),
            scalers=tuple(robustness["scalers"]),
            algorithms=tuple(robustness["algorithms"]),
            missing_strategies=tuple(robustness["missing_strategies"]),
            minimum_group_size=robustness["minimum_group_size"],
        ),
    )
