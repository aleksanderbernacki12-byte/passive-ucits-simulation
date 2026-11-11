"""E12 cost and power review. Fee schedules, the first-come slot record and synthetic residual returns. Holds no E12 return."""

import math
from collections.abc import Sequence
from typing import Any

import numpy as np
import pandas as pd


def ibkr_fixed_commission(shares: int, value_usd: float, per_share: float = 0.005, minimum: float = 1.0, cap: float = 0.01) -> float:
    return min(max(minimum, per_share * shares), cap * value_usd)  # The 1 % cap binds before the minimum on tiny orders


def ibkr_tiered_commission(shares: int, value_usd: float, per_share: float, minimum: float, pass_through: float) -> float:
    return min(max(minimum, per_share * shares), 0.01 * value_usd) + pass_through * shares


def percent_fee(value: float, rate: float, minimum: float) -> float:
    return max(minimum, rate * value)


def regulatory_on_sale(shares: int, value_usd: float, sec_rate: float, taf_rate: float, taf_cap: float) -> float:
    return sec_rate * value_usd + min(taf_rate * shares, taf_cap)


def slot_trades(days: Sequence[pd.Timestamp], prices: Sequence[float], slots: int, hold_days: int) -> list[dict[str, Any]]:
    """The same first-come rule as slots_taken, keeping each trade so fees can follow the real share counts."""
    order = sorted(range(len(days)), key=lambda index: pd.Timestamp(days[index]))
    hold = pd.Timedelta(days=hold_days)
    releases: list[pd.Timestamp] = []
    trades = []
    for index in order:
        day = pd.Timestamp(days[index])
        releases = [release for release in releases if release > day]
        if len(releases) < slots:
            releases.append(day + hold)
            trades.append({"buy": day, "sell": day + hold, "price": float(prices[index])})
    return trades


def monthly_holdings(days: Sequence[pd.Timestamp], hold_days: int, first: pd.Period, last: pd.Period) -> np.ndarray:
    """Positions open at some point in each month, entry the day after the signal."""
    months = pd.period_range(first, last, freq="M")
    counts = np.zeros(len(months), dtype=int)
    for day in days:
        start = (pd.Timestamp(day) + pd.Timedelta(days=1)).to_period("M")
        end = (pd.Timestamp(day) + pd.Timedelta(days=hold_days)).to_period("M")
        low = max(0, (start - first).n)
        high = min(len(months) - 1, (end - first).n)
        if low <= high:
            counts[low : high + 1] += 1
    return counts


def structural_monthly_sd(idiosyncratic: float, pair_correlation: float, inverse_count: float) -> float:
    """Equal weights: a shared part that no number of names removes, plus the idiosyncratic part divided by the count."""
    return idiosyncratic * math.sqrt(pair_correlation + (1.0 - pair_correlation) * inverse_count)


def analytic_minimum_effect(monthly_sd: float, months: int, critical: float, autocorrelation: float, power_z: float = 0.8416) -> float:
    """Yearly alpha found with the given power. AR(1) dependence widens the long-run variance by (1+r)/(1-r)."""
    inflation = math.sqrt((1.0 + autocorrelation) / (1.0 - autocorrelation))
    return (critical + power_z) * monthly_sd * inflation / math.sqrt(months) * 12.0


def newey_west_t(series: np.ndarray, lags: int) -> float:
    values = np.asarray(series, dtype=float)
    count = len(values)
    centred = values - values.mean()
    variance = float(centred @ centred) / count
    for lag in range(1, lags + 1):
        weight = 1.0 - lag / (lags + 1)
        variance += 2.0 * weight * float(centred[lag:] @ centred[:-lag]) / count
    return float(values.mean() / math.sqrt(max(variance, 1e-18) / count))


def simulated_power(
    counts: np.ndarray, monthly_alpha: float, idiosyncratic: float, pair_correlation: float, autocorrelation: float,
    critical: float, lags: int, simulations: int, rng: np.random.Generator,
) -> float:
    """Synthetic residual months built on real position counts: a shared AR(1) shock plus an idiosyncratic mean. One-sided test."""
    held = counts[counts > 0].astype(float)
    months = len(held)
    shared_sd = idiosyncratic * math.sqrt(pair_correlation)
    idio_sd = idiosyncratic * np.sqrt((1.0 - pair_correlation) / held)
    shocks = rng.normal(0.0, shared_sd * math.sqrt(1.0 - autocorrelation**2), (simulations, months))
    shared = np.empty((simulations, months))
    shared[:, 0] = rng.normal(0.0, shared_sd, simulations)
    for month in range(1, months):
        shared[:, month] = autocorrelation * shared[:, month - 1] + shocks[:, month]
    series = monthly_alpha + shared + rng.normal(0.0, 1.0, (simulations, months)) * idio_sd
    centred = series - series.mean(axis=1, keepdims=True)
    variance = (centred * centred).sum(axis=1) / months
    for lag in range(1, lags + 1):
        variance += 2.0 * (1.0 - lag / (lags + 1)) * (centred[:, lag:] * centred[:, :-lag]).sum(axis=1) / months
    if not lags:
        variance = (centred * centred).sum(axis=1) / (months - 1)
    statistics = series.mean(axis=1) / np.sqrt(variance / months)
    return float((statistics > critical).mean())
