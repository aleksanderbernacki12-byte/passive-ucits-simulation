"""Parameter choice for walk-forward validation. A choice may only depend on its own training window."""

from typing import TypeVar

import numpy as np
import pandas as pd

from quant_research.reporting.metrics import excess_daily_returns

Key = TypeVar("Key")


def select_by_training_sharpe(equities: dict[Key, pd.Series], rates: pd.Series, first: pd.Timestamp, last: pd.Timestamp) -> Key:
    """Highest Sharpe over T-bill inside the window. The first key wins a tie, so the order must be fixed."""
    best_key = next(iter(equities))
    best = -np.inf
    for key, equity in equities.items():
        excess = excess_daily_returns(equity.loc[first:last], rates).to_numpy(float)
        deviation = float(excess.std(ddof=1))
        sharpe = float(excess.mean()) / deviation if deviation > 0.0 else -np.inf
        if sharpe > best:
            best_key, best = key, sharpe
    return best_key


Window = tuple[pd.Timestamp, pd.Timestamp, pd.Timestamp, pd.Timestamp]


def plan_walk_forward(
    windows: list[Window], calendar: pd.DatetimeIndex, equities: dict[Key, pd.Series], rates: pd.Series
) -> list[tuple[pd.Timestamp, Key]]:
    """For each window, the last session of its training and the parameters chosen from up to that close."""
    plan: list[tuple[pd.Timestamp, Key]] = []
    for train_start, train_end, _, _ in windows:
        activation = pd.Timestamp(calendar[int(calendar.searchsorted(train_end, side="right")) - 1])
        plan.append((activation, select_by_training_sharpe(equities, rates, train_start, activation)))
    return plan
