"""Validate public synthetic input before any preprocessing or clustering."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping

import pandas as pd

FORBIDDEN_INPUT_FIELDS = {
    "outcome variables": ("incident", "accident", "injury", "outcome"),
    "identifier fields": (
        "id",
        "identifier",
        "workplace_id",
        "respondent_id",
        "employee_id",
        "record_id",
    ),
    "existing cluster labels": ("cluster_label", "cluster", "label"),
}


def _normalized_column(name: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")


def _forbidden_columns(columns: Iterable[object]) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    normalized = {_normalized_column(column): str(column) for column in columns}
    for category, blocked_names in FORBIDDEN_INPUT_FIELDS.items():
        matches = [normalized[name] for name in blocked_names if name in normalized]
        if matches:
            found[category] = matches
    return found


def validate_public_input(
    frame: pd.DataFrame,
    input_schema: Mapping[str, Mapping[str, object]],
    features: Iterable[str],
) -> tuple[str, ...]:
    """Validate a declared synthetic schema and reject outcomes, IDs, and prior labels."""
    forbidden = _forbidden_columns(frame.columns)
    if forbidden:
        details = "; ".join(
            f"{category}: {', '.join(columns)}" for category, columns in forbidden.items()
        )
        raise ValueError(f"public pipeline rejects forbidden {details}")

    expected_columns = set(input_schema)
    observed_columns = set(frame.columns)
    missing = sorted(expected_columns.difference(observed_columns))
    unexpected = sorted(observed_columns.difference(expected_columns))
    if missing or unexpected:
        details = []
        if missing:
            details.append(f"missing schema columns: {', '.join(missing)}")
        if unexpected:
            details.append(f"undeclared columns: {', '.join(unexpected)}")
        raise ValueError(f"public input does not match the declared schema ({'; '.join(details)})")

    feature_columns = tuple(features)
    if len(frame) < 20:
        raise ValueError("public pipeline requires at least 20 synthetic rows")
    for column, specification in input_schema.items():
        if not specification.get("missing_allowed", False) and frame[column].isna().any():
            raise ValueError(f"missing values are not allowed for {column}")
        expected_type = specification.get("type")
        if expected_type == "float":
            if not pd.api.types.is_float_dtype(frame[column]):
                raise ValueError(f"{column} must be a float according to the input schema")
            minimum = specification.get("minimum")
            maximum = specification.get("maximum")
            if minimum is not None and not frame[column].ge(minimum).all():
                raise ValueError(f"{column} is below the declared minimum")
            if maximum is not None and not frame[column].le(maximum).all():
                raise ValueError(f"{column} is above the declared maximum")
        elif expected_type == "string":
            if not pd.api.types.is_string_dtype(frame[column]):
                raise ValueError(f"{column} must be a string according to the input schema")
            allowed = specification.get("allowed_values")
            if allowed is not None and not set(frame[column]).issubset(allowed):
                raise ValueError(f"{column} contains a value outside the declared input schema")
        else:
            raise ValueError(f"{column} has an unsupported declared input type")
    return feature_columns
