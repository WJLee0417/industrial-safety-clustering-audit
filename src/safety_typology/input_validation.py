"""Validate public synthetic input before any preprocessing or clustering."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping

import pandas as pd

FORBIDDEN_INPUT_FIELDS = {
    "outcome variables": (
        "incident",
        "accident",
        "injury",
        "outcome",
        "result",
        "severity",
        "fatality",
        "damage",
        "claim",
        "compensation",
    ),
    "identifier fields": (
        "id",
        "identifier",
        "workplace_id",
        "respondent_id",
        "employee_id",
        "record_id",
        "event_id",
        "accident_id",
        "incident_id",
        "uuid",
        "person_uuid",
        "persistent_key",
        "site_persistent_key",
        "external_id",
        "join_key",
    ),
    "existing cluster labels": (
        "cluster_label",
        "cluster",
        "label",
        "existing_label",
        "expert_label",
        "target",
        "class",
        "risk_class",
        "prior_type",
        "segmentation",
    ),
}


def _normalized_column(name: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")


def _forbidden_columns(columns: Iterable[object]) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    normalized = {_normalized_column(column): str(column) for column in columns}
    for category, blocked_names in FORBIDDEN_INPUT_FIELDS.items():
        matches = [
            original
            for name, original in normalized.items()
            if any(
                name == blocked_name
                or name.startswith(f"{blocked_name}_")
                or name.endswith(f"_{blocked_name}")
                for blocked_name in blocked_names
            )
        ]
        if matches:
            found[category] = matches
    return found


def _configured_identifier_columns(
    input_schema: Mapping[str, Mapping[str, object]]
) -> list[str]:
    return [
        column for column, specification in input_schema.items() if specification.get("identifier")
    ]


def validate_public_input(
    frame: pd.DataFrame,
    input_schema: Mapping[str, Mapping[str, object]],
    features: Iterable[str],
) -> tuple[str, ...]:
    """Validate a declared synthetic schema and reject outcomes, IDs, and prior labels."""
    forbidden = _forbidden_columns(frame.columns)
    configured_identifiers = _configured_identifier_columns(input_schema)
    if configured_identifiers:
        forbidden["configured identifier fields"] = configured_identifiers
    if forbidden:
        details = "; ".join(
            f"{category}: {', '.join(columns)}" for category, columns in forbidden.items()
        )
        raise ValueError(f"forbidden columns detected; public pipeline rejects {details}")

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
            observed = frame[column].dropna()
            if minimum is not None and not observed.ge(minimum).all():
                raise ValueError(f"{column} is below the declared minimum")
            if maximum is not None and not observed.le(maximum).all():
                raise ValueError(f"{column} is above the declared maximum")
        elif expected_type == "string":
            if not pd.api.types.is_string_dtype(frame[column]):
                raise ValueError(f"{column} must be a string according to the input schema")
            allowed = specification.get("allowed_values")
            observed = frame[column].dropna()
            if allowed is not None and not set(observed).issubset(allowed):
                raise ValueError(f"{column} contains a value outside the declared input schema")
        else:
            raise ValueError(f"{column} has an unsupported declared input type")
    return feature_columns
