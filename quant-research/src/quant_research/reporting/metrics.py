"""Portfolio and trade measures. Portfolio figures use daily account values; trade figures use round trips.

Annualisation: volatility, Sharpe and Sortino use `periods_per_year` (252 by default) and CAGR uses actual
calendar days over 365.25. Cash for Sharpe compounds the previous day's annual rate over actual days / 365.
"""

import math

import numpy as np
import pandas as pd

from quant_research.backtesting.engine import Fill, RoundTrip

DAYS_PER_YEAR = 365.25
CASH_DAYS_PER_YEAR = 365.0
MIN_ALPHA_MONTHS = 24


def _longest_drawdown_days(equity: pd.Series) -> int:
    longest = 0
    peak = float(equity.iloc[0])
    peak_time = pd.Timestamp(str(equity.index[0]))
    below = False
    for raw_time, raw_value in equity.items():
        time, value = pd.Timestamp(str(raw_time)), float(raw_value)
        now_below = value < peak
        if now_below or below:
            longest = max(longest, (time - peak_time).days)
        if not now_below:
            peak, peak_time = value, time
        below = now_below
    return longest


def excess_daily_returns(equity: pd.Series, rates: pd.Series) -> pd.Series:
    values = equity.to_numpy(float)
    days = np.diff(pd.DatetimeIndex(equity.index).to_numpy()).astype("timedelta64[D]").astype(float)
    known = np.nan_to_num(rates.reindex(equity.index).to_numpy(float)[:-1])
    returns = values[1:] / values[:-1] - 1.0 - known * days / CASH_DAYS_PER_YEAR
    return pd.Series(returns, index=equity.index[1:])


def _alpha_beta(equity: pd.Series, benchmark: pd.Series, rates: pd.Series) -> dict[str, float]:
    joined = pd.DataFrame(
        {"own": excess_daily_returns(equity, rates), "other": excess_daily_returns(benchmark, rates)}
    ).dropna()
    monthly = joined.groupby(pd.DatetimeIndex(joined.index).to_period("M")).sum()
    if len(monthly) < MIN_ALPHA_MONTHS:
        return {"alpha_annual": 0.0, "alpha_t_value": 0.0, "beta": 0.0, "information_ratio": 0.0}
    design = np.column_stack((np.ones(len(monthly)), monthly["other"].to_numpy(float)))
    target = monthly["own"].to_numpy(float)
    coefficients = np.linalg.lstsq(design, target, rcond=None)[0]
    residuals = target - design @ coefficients
    variance = float(residuals @ residuals) / (len(target) - 2)
    error = math.sqrt(variance * float(np.linalg.pinv(design.T @ design)[0, 0]))
    active = target - monthly["other"].to_numpy(float)
    deviation = float(active.std(ddof=1))
    return {
        "alpha_annual": float(coefficients[0]) * 12.0,
        "alpha_t_value": float(coefficients[0]) / error if error > 0.0 else 0.0,
        "beta": float(coefficients[1]),
        "information_ratio": float(active.mean()) / deviation * math.sqrt(12.0) if deviation > 0.0 else 0.0,
    }


def compute_metrics(
    equity: pd.Series,
    rates: pd.Series,
    exposure: pd.Series,
    benchmark: pd.Series | None = None,
    periods_per_year: float = 252.0,
) -> dict[str, float]:
    span_days = (pd.Timestamp(str(equity.index[-1])) - pd.Timestamp(str(equity.index[0]))).days
    growth = float(equity.iloc[-1]) / float(equity.iloc[0])
    cagr = growth ** (DAYS_PER_YEAR / span_days) - 1.0
    excess = excess_daily_returns(equity, rates).to_numpy(float)
    returns = equity.pct_change().dropna().to_numpy(float)
    deviation = float(excess.std(ddof=1))
    scale = math.sqrt(periods_per_year)
    downside = math.sqrt(float(np.mean(np.minimum(excess, 0.0) ** 2)))
    drawdown = float((1.0 - equity / equity.cummax()).max())
    average_exposure = float(exposure.mean())
    metrics: dict[str, float] = {
        "total_return": growth - 1.0,
        "cagr": cagr,
        "annual_volatility": float(returns.std(ddof=1)) * scale,
        "sharpe": float(excess.mean()) / deviation * scale if deviation > 0.0 else 0.0,
        "sortino": float(excess.mean()) * periods_per_year / (downside * scale) if downside > 0.0 else 0.0,
        "max_drawdown": drawdown,
        "calmar": cagr / drawdown if drawdown > 0.0 else 0.0,
        "longest_drawdown_days": float(_longest_drawdown_days(equity)),
        "average_exposure": average_exposure,
        "return_per_exposure": cagr / average_exposure if average_exposure > 0.0 else 0.0,
    }
    if benchmark is not None:
        metrics.update(_alpha_beta(equity, benchmark, rates))
    return metrics


def trade_statistics(
    round_trips: list[RoundTrip], fills: list[Fill], average_equity: float, years: float
) -> dict[str, float]:
    wins = sum(trip.profit for trip in round_trips if trip.profit > 0.0)
    losses = -sum(trip.profit for trip in round_trips if trip.profit < 0.0)
    traded = sum(fill.notional for fill in fills)
    return {
        "round_trips": float(len(round_trips)),
        "orders": float(len(fills)),
        "win_rate": sum(trip.profit > 0.0 for trip in round_trips) / len(round_trips) if round_trips else 0.0,
        "profit_factor": wins / losses if losses > 0.0 else (math.inf if wins > 0.0 else 0.0),
        "average_trade_return": float(np.mean([trip.return_on_cost for trip in round_trips])) if round_trips else 0.0,
        "annual_turnover": traded / average_equity / 2.0 / years,
        "total_costs": sum(fill.commission + fill.fx_fee for fill in fills),
    }


def cagr_from_capital(equity: pd.Series, initial_capital: float) -> float:
    """Growth from the money put in. `compute_metrics` measures from the first close, which leaves out the first day."""
    span_days = (pd.Timestamp(str(equity.index[-1])) - pd.Timestamp(str(equity.index[0]))).days
    return float((float(equity.iloc[-1]) / initial_capital) ** (DAYS_PER_YEAR / span_days) - 1.0)
