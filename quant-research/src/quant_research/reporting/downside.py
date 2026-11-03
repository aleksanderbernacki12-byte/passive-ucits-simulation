"""Calendar returns and downside measures from a daily account value."""

import math

import numpy as np
import pandas as pd

TAIL_SHARE = 0.05


def monthly_returns(equity: pd.Series) -> pd.Series:
    closes = equity.groupby(pd.DatetimeIndex(equity.index).to_period("M")).last()
    return closes.pct_change().dropna()


def yearly_returns(equity: pd.Series) -> dict[int, float]:
    closes = equity.groupby(pd.DatetimeIndex(equity.index).year).last()
    changes = closes.pct_change().dropna()
    return dict(zip(changes.index.astype(int).tolist(), changes.astype(float).tolist()))


def without_best_years(years: dict[int, float], removed: int) -> float:
    """Yearly growth with the strongest years left out."""
    kept = sorted(years.values())[: len(years) - removed]
    return float(np.prod([1.0 + value for value in kept]) ** (1.0 / len(kept)) - 1.0)


def downside_measures(equity: pd.Series, other: pd.Series) -> dict[str, float]:
    months = monthly_returns(equity)
    compared = monthly_returns(other).reindex(months.index)
    worst = months.sort_values().iloc[: max(1, math.floor(len(months) * TAIL_SHARE))]
    rolling = (1.0 + months).rolling(12).apply(np.prod, raw=True).dropna() - 1.0
    falling = compared < 0.0
    return {
        "worst_month": float(months.min()),
        "monthly_cvar_5": float(worst.mean()),
        "worst_12_months": float(rolling.min()) if len(rolling) else 0.0,
        "share_of_losing_months": float((months < 0.0).mean()),
        "downside_capture": float(months[falling].mean() / compared[falling].mean()) if bool(falling.any()) else 0.0,
    }
