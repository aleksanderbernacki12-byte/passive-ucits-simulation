"""Return and risk measures for a daily equity curve."""

from dataclasses import dataclass
from typing import cast

import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252.0
DAYS_PER_YEAR = 365.25
MONTHS_PER_YEAR = 12.0


@dataclass(frozen=True)
class Measures:
    total_return: float
    cagr: float
    volatility: float
    sharpe: float
    max_drawdown: float
    max_drawdown_end: pd.Timestamp
    longest_underwater_days: int


def excess_returns(equity: pd.Series, rates: pd.Series) -> pd.Series:
    """Daily return minus the T-bill return for the day, using the rate known the day before."""
    returns = equity.pct_change().iloc[1:]
    known = rates.reindex(equity.index).shift(1).iloc[1:] / TRADING_DAYS_PER_YEAR
    return returns - known


def _longest_underwater_days(equity: pd.Series) -> int:
    peak_time = pd.Timestamp(equity.index[0])
    peak = float(equity.iloc[0])
    longest = 0
    was_underwater = False
    for raw_time, raw_value in equity.items():
        time = pd.Timestamp(str(raw_time))
        value = float(raw_value)
        underwater = value < peak
        if underwater or was_underwater:
            longest = max(longest, (time - peak_time).days)
        if not underwater:
            peak, peak_time = value, time
        was_underwater = underwater
    return longest


def measure(equity: pd.Series, rates: pd.Series, initial: float) -> Measures:
    days = (pd.Timestamp(equity.index[-1]) - pd.Timestamp(equity.index[0])).days
    excess = excess_returns(equity, rates)
    deviation = float(excess.std())
    sharpe = float(excess.mean()) / deviation * float(np.sqrt(TRADING_DAYS_PER_YEAR)) if deviation > 0.0 else 0.0
    drawdown = 1.0 - equity / equity.cummax()
    growth = float(equity.iloc[-1]) / initial
    return Measures(
        total_return=growth - 1.0,
        cagr=growth ** (DAYS_PER_YEAR / days) - 1.0,
        volatility=float(equity.pct_change().std()) * float(np.sqrt(TRADING_DAYS_PER_YEAR)),
        sharpe=sharpe,
        max_drawdown=float(drawdown.max()),
        max_drawdown_end=pd.Timestamp(cast(pd.Timestamp, drawdown.idxmax())),
        longest_underwater_days=_longest_underwater_days(equity),
    )


def calendar_returns(equity: pd.Series, initial: float | None = None) -> pd.Series:
    """Return per calendar year, chained from the previous year's last value or the start."""
    year_ends = equity.groupby(pd.DatetimeIndex(equity.index).year).last()
    previous = year_ends.shift(1)
    if initial is not None:
        previous.iloc[0] = initial
    return (year_ends / previous - 1.0).dropna()


def _month_ends(equity: pd.Series) -> pd.Series:
    """The first value and the last value of each month, so funds with different holidays compare fairly."""
    index = pd.DatetimeIndex(equity.index)
    last_in_month = index.to_series().groupby(index.to_period("M")).max().to_numpy()
    return equity.loc[index[:1].append(pd.DatetimeIndex(last_in_month)).unique()]


def monthly_sharpe(equity: pd.Series, rates: pd.Series) -> float:
    """Annualised Sharpe on monthly excess returns. T-bills compound daily at the prior day's rate."""
    points = _month_ends(equity)
    index = pd.DatetimeIndex(points.index)
    calendar = pd.date_range(index[0], index[-1])
    known = rates.reindex(rates.index.union(calendar)).ffill().shift(1).reindex(calendar).fillna(0.0)
    growth = (1.0 + known.to_numpy(float) / 365.0).cumprod()
    cash = pd.Series(growth, index=calendar).reindex(index).to_numpy(float)
    account = points.to_numpy(float)
    excess = account[1:] / account[:-1] - cash[1:] / cash[:-1]
    deviation = float(excess.std(ddof=1))
    return float(excess.mean()) / deviation * float(np.sqrt(MONTHS_PER_YEAR)) if deviation > 0.0 else 0.0


def monthly_volatility(equity: pd.Series) -> float:
    return float(_month_ends(equity).pct_change().std()) * float(np.sqrt(MONTHS_PER_YEAR))
