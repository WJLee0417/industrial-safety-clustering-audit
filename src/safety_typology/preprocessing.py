"""Internal-only feature standardization for the public clean-room pipeline."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler


def standardize_features(frame: pd.DataFrame, features: Iterable[str]) -> np.ndarray:
    """Create an internal matrix; callers must not return or persist it publicly."""
    return StandardScaler().fit_transform(frame.loc[:, list(features)])
