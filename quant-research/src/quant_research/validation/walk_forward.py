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
