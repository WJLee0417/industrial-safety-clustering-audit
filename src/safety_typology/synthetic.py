"""Generate entirely synthetic survey-like feature data for public testing."""

from __future__ import annotations

import numpy as np
import pandas as pd

DEFAULT_SYNTHETIC_SEED = 20260903
FEATURE_COLUMNS = (
    "safety_climate",
    "supervisor_support",
    "hazard_awareness",
    "training_access",
    "participation",
)
SYNTHETIC_COLUMNS = ("sector", *FEATURE_COLUMNS)
FORBIDDEN_PUBLIC_COLUMNS = frozenset(
    {
        "id",
        "identifier",
        "workplace_id",
        "respondent_id",
        "employee_id",
        "record_id",
        "cluster_label",
        "incident",
        "accident",
        "injury",
        "outcome",
        "raw_survey",
        "raw_response",
    }
)

# These are constructed demonstration constants. They are not fitted to, loaded from,
# or calibrated against a real survey, identifiers, or any restricted-data source.
CONSTRUCTED_PROFILE_CENTERS = np.array(
    [[3.8, 3.7, 2.2, 3.6, 3.5], [2.3, 2.4, 4.0, 2.2, 2.4]], dtype=float
)

SYNTHETIC_SCHEMA_CONTRACT = {
    "columns": {
        "sector": {
            "type": "string",
            "allowed_values": ("manufacturing", "service"),
            "missing_allowed": False,
        },
        **{
            column: {"type": "float", "minimum": 1.0, "maximum": 5.0, "missing_allowed": False}
            for column in FEATURE_COLUMNS
        },
    },
    "random_seed": DEFAULT_SYNTHETIC_SEED,
    "forbidden_columns": tuple(sorted(FORBIDDEN_PUBLIC_COLUMNS)),
    "generation_responsibility": "The public synthetic generator in this repository.",
}


def validate_synthetic_schema(frame: pd.DataFrame) -> None:
    """Raise ValueError unless a frame conforms to the public synthetic contract."""
    forbidden = sorted(set(frame.columns).intersection(FORBIDDEN_PUBLIC_COLUMNS))
    if forbidden:
        raise ValueError(f"synthetic schema contains forbidden columns: {', '.join(forbidden)}")
    if tuple(frame.columns) != SYNTHETIC_COLUMNS:
        raise ValueError("synthetic schema must contain only the contracted columns in order")
    if frame.isna().any().any():
        raise ValueError("synthetic schema does not allow missing values")

    sector_contract = SYNTHETIC_SCHEMA_CONTRACT["columns"]["sector"]
    if not pd.api.types.is_object_dtype(frame["sector"]):
        raise ValueError("sector must use the contracted string representation")
    if not set(frame["sector"]).issubset(sector_contract["allowed_values"]):
        raise ValueError("sector contains a value outside the synthetic contract")

    for column in FEATURE_COLUMNS:
        contract = SYNTHETIC_SCHEMA_CONTRACT["columns"][column]
        if not pd.api.types.is_float_dtype(frame[column]):
            raise ValueError(f"{column} must be a float")
        if not frame[column].between(contract["minimum"], contract["maximum"]).all():
            raise ValueError(f"{column} is outside the synthetic contract range")


def make_synthetic_survey(rows: int = 240, seed: int = DEFAULT_SYNTHETIC_SEED) -> pd.DataFrame:
    """Return constructed data without real rows, identifiers, or fitted parameters."""
    if rows < 20:
        raise ValueError("rows must be at least 20 for a meaningful synthetic example")

    generator = np.random.default_rng(seed)
    profile = generator.integers(0, 2, size=rows)
    responses = CONSTRUCTED_PROFILE_CENTERS[profile] + generator.normal(
        0.0, 0.42, size=(rows, len(FEATURE_COLUMNS))
    )
    responses = np.clip(responses, 1.0, 5.0)
    sectors = np.where(generator.random(rows) < 0.55, "manufacturing", "service")

    frame = pd.DataFrame(responses, columns=FEATURE_COLUMNS)
    frame.insert(0, "sector", sectors)
    frame = frame.round(3)
    validate_synthetic_schema(frame)
    return frame
