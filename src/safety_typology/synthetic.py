"""Generate entirely synthetic survey-like feature data for public testing."""

from __future__ import annotations

import numpy as np
import pandas as pd

FEATURE_COLUMNS = (
    "safety_climate",
    "supervisor_support",
    "hazard_awareness",
    "training_access",
    "participation",
)


def make_synthetic_survey(rows: int = 240, seed: int = 20260903) -> pd.DataFrame:
    """Return simulated feature responses with no identifiers or outcome fields."""
    if rows < 20:
        raise ValueError("rows must be at least 20 for a meaningful synthetic example")

    generator = np.random.default_rng(seed)
    profile = generator.integers(0, 2, size=rows)
    centers = np.array([[3.8, 3.7, 2.2, 3.6, 3.5], [2.3, 2.4, 4.0, 2.2, 2.4]], dtype=float)
    responses = centers[profile] + generator.normal(0.0, 0.42, size=(rows, len(FEATURE_COLUMNS)))
    responses = np.clip(responses, 1.0, 5.0)
    sectors = np.where(generator.random(rows) < 0.55, "manufacturing", "service")

    frame = pd.DataFrame(responses, columns=FEATURE_COLUMNS)
    frame.insert(0, "sector", sectors)
    return frame.round(3)
