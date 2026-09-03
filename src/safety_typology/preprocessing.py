"""Train-fitted preprocessing with frozen holdout transformation behavior."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import RobustScaler, StandardScaler

UNKNOWN_CATEGORY_POLICY = "all-zero encoded vector; do not expand the train vocabulary"


@dataclass(frozen=True)
class FittedPreprocessor:
    """Internal train-fitted state. It must not be written into public artifacts."""

    features: tuple[str, ...]
    numeric_features: tuple[str, ...]
    categorical_features: tuple[str, ...]
    numeric_imputer: SimpleImputer | None
    scaler: StandardScaler | RobustScaler | None
    category_vocabulary: dict[str, tuple[str, ...]]

    def transform(self, frame: pd.DataFrame) -> np.ndarray:
        """Transform a partition using train-fitted parameters only."""
        matrices: list[np.ndarray] = []
        if self.numeric_features:
            if self.numeric_imputer is None or self.scaler is None:
                raise RuntimeError("numeric preprocessor state is incomplete")
            imputed = self.numeric_imputer.transform(frame.loc[:, self.numeric_features])
            matrices.append(self.scaler.transform(imputed))
        for column in self.categorical_features:
            vocabulary = self.category_vocabulary[column]
            values = frame[column].astype("string").fillna("__missing__")
            matrices.append(
                np.column_stack(
                    [(values == category).to_numpy(dtype=float) for category in vocabulary]
                )
            )
        if not matrices:
            raise ValueError("at least one configured feature is required")
        return np.hstack(matrices)

    @property
    def description(self) -> str:
        """Return non-sensitive method metadata suitable for a public audit report."""
        if self.categorical_features:
            return "train-only median imputer, predefined scaler, and fixed category vocabulary"
        return "train-only median imputer and predefined scaler"


def fit_preprocessor(
    train_frame: pd.DataFrame,
    features: Iterable[str],
    input_schema: Mapping[str, Mapping[str, object]],
    scaler_name: str = "standard",
) -> FittedPreprocessor:
    """Fit every learned preprocessing parameter exclusively on the train partition."""
    feature_columns = tuple(features)
    numeric_features = tuple(
        column for column in feature_columns if input_schema[column].get("type") == "float"
    )
    categorical_features = tuple(
        column for column in feature_columns if input_schema[column].get("type") == "string"
    )
    if len(numeric_features) + len(categorical_features) != len(feature_columns):
        raise ValueError("configured features must use a supported public input type")

    numeric_imputer: SimpleImputer | None = None
    scaler: StandardScaler | RobustScaler | None = None
    if numeric_features:
        numeric_imputer = SimpleImputer(strategy="median")
        imputed_train = numeric_imputer.fit_transform(train_frame.loc[:, numeric_features])
        if scaler_name == "standard":
            scaler = StandardScaler().fit(imputed_train)
        elif scaler_name == "robust":
            scaler = RobustScaler().fit(imputed_train)
        else:
            raise ValueError(f"unsupported predefined scaler: {scaler_name}")

    category_vocabulary = {
        column: tuple(sorted(train_frame[column].astype("string").fillna("__missing__").unique()))
        for column in categorical_features
    }
    return FittedPreprocessor(
        features=feature_columns,
        numeric_features=numeric_features,
        categorical_features=categorical_features,
        numeric_imputer=numeric_imputer,
        scaler=scaler,
        category_vocabulary=category_vocabulary,
    )
