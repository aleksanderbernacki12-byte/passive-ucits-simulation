"""E9-G1 pure helpers: payment-day rule, sampling, power. No function here reads a return in a signal month."""

import hashlib
import math
from collections.abc import Sequence

import numpy as np
import pandas as pd


def _beta_continued_fraction(a: float, b: float, x: float) -> float:
    tiny, qab, qap, qam = 1e-300, a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c if abs(1.0 + aa / c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c if abs(1.0 + aa / c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return h


def _regularized_beta(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _beta_continued_fraction(a, b, x) / a
    return 1.0 - front * _beta_continued_fraction(b, a, 1.0 - x) / b


def t_cdf(value: float, df: float) -> float:
    tail = 0.5 * _regularized_beta(df / 2.0, 0.5, df / (df + value * value))
    return 1.0 - tail if value >= 0 else tail


def t_quantile(probability: float, df: float) -> float:
    low, high = -50.0, 50.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if t_cdf(middle, df) < probability:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def payment_by_rule(record_date: pd.Timestamp, sessions: pd.DatetimeIndex, lag: int = 3) -> pd.Timestamp:
    """Euroclear practice: payment on the third Stockholm session after the record date."""
    later = sessions[sessions > record_date]
    return pd.Timestamp(later[lag - 1])


def seeded_order(keys: Sequence[str], seed: str) -> list[str]:
    return sorted(keys, key=lambda key: hashlib.sha256(f"{seed}|{key}".encode()).hexdigest())


def draw_per_year(events: pd.DataFrame, seed: str, per_year: int, first_year: int, last_year: int) -> pd.DataFrame:
    """Events need columns ticker and ex_date. Draws `per_year` per calendar year of the ex-date, by hashed order."""
    rows = []
    for year in range(first_year, last_year + 1):
        pool = events[events["ex_date"].dt.year == year]
        keys = [f"{ticker}|{date.date()}" for ticker, date in zip(pool["ticker"], pool["ex_date"])]
        chosen = set(seeded_order(keys, seed)[:per_year])
        rows.append(pool[[f"{ticker}|{date.date()}" in chosen for ticker, date in zip(pool["ticker"], pool["ex_date"])]])
    drawn: pd.DataFrame = pd.concat(rows).sort_values(["ex_date", "ticker"]).reset_index(drop=True)
    return drawn


def control_returns(close: pd.Series, months: Sequence[int]) -> pd.Series:
    """Daily log returns whose date falls in a control month. Returns in other months are never computed."""
    returns = np.log(close).diff().dropna()
    selected: pd.Series = returns[pd.DatetimeIndex(returns.index).month.isin(list(months))]
    return selected


def autocorrelation(values: np.ndarray, lag: int) -> float:
    centred = values - values.mean()
    return float(np.dot(centred[lag:], centred[:-lag]) / np.dot(centred, centred))


def variance_ratio(values: np.ndarray, lags: int = 10) -> float:
    """Bartlett-weighted long-run variance over the plain variance."""
    return 1.0 + 2.0 * sum((1.0 - lag / (lags + 1.0)) * autocorrelation(values, lag) for lag in range(1, lags + 1))


def analytic_mde(sigma: float, k: int, window: int, years: int, ratio: float, alpha: float = 0.05, power: float = 0.80) -> float:
    df = years - 1
    multiplier = t_quantile(1.0 - alpha / 2.0, df) + t_quantile(power, df)
    return multiplier * sigma * math.sqrt(1.0 / k + 1.0 / (window - k)) * math.sqrt(max(ratio, 1.0)) / math.sqrt(years)


def bootstrap_statistic_sd(values: np.ndarray, k: int, window: int, years: int, block: int, draws: int, seed: int) -> float:
    """Standard deviation of the yearly-mean signal-minus-other statistic under the null, from moving blocks of control returns."""
    generator = np.random.default_rng(seed)
    pattern = np.linspace(window * 0.35, window * 0.65, k).astype(int)
    mask = np.zeros(window, dtype=bool)
    mask[pattern] = True
    statistics = np.empty(draws)
    starts_max = len(values) - block
    for draw in range(draws):
        yearly = np.empty(years)
        for year in range(years):
            starts = generator.integers(0, starts_max, size=math.ceil(window / block))
            season = np.concatenate([values[start:start + block] for start in starts])[:window]
            yearly[year] = season[mask].mean() - season[~mask].mean()
        statistics[draw] = yearly.mean()
    return float(statistics.std(ddof=1))


def bootstrap_mde(statistic_sd: float, years: int, alpha: float = 0.05, power: float = 0.80) -> float:
    df = years - 1
    return (t_quantile(1.0 - alpha / 2.0, df) + t_quantile(power, df)) * statistic_sd


def plausible_effect(beta: float, annual_yield: float, share: float, k: int) -> float:
    """Return per signal day, in the same units as the yield (fraction), from beta in percent per unit of yield."""
    return beta * annual_yield * share / k / 100.0


def net_alpha(effect_per_day: float, k: int, round_trips: int, cost_per_round_trip: float) -> float:
    return k * effect_per_day - round_trips * cost_per_round_trip
