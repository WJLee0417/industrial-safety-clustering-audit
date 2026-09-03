"""Deterministic internal train/holdout partitioning with no public row-level output."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class TrainHoldoutSplit:
    """Internal frames for fitting and holdout transformation; never serialize these rows."""

    train: pd.DataFrame
    holdout: pd.DataFrame
    seed: int
    holdout_fraction: float


def split_train_holdout(
    frame: pd.DataFrame, *, seed: int, holdout_fraction: float
) -> TrainHoldoutSplit:
    """Return a deterministic shuffled partition without exposing row membership publicly."""
    holdout_rows = max(1, round(len(frame) * holdout_fraction))
    if holdout_rows >= len(frame):
        raise ValueError("holdout split must leave at least one development/train row")
    positions = np.random.default_rng(seed).permutation(len(frame))
    holdout = frame.iloc[positions[:holdout_rows]].copy()
    train = frame.iloc[positions[holdout_rows:]].copy()
    return TrainHoldoutSplit(
        train=train,
        holdout=holdout,
        seed=seed,
        holdout_fraction=holdout_fraction,
    )
