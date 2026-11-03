"""Cost gate for hypothesis E2: what a long-only switch between share classes must earn."""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd

from quant_research.edge.ex_dividend import on_price_grid


@dataclass(frozen=True)
class FeePlan:
    name: str
    rate: float
    minimum: float


@dataclass(frozen=True)
class LegMarket:
    half_spread: float
    daily_turnover: float


@dataclass(frozen=True)
class CostScenario:
    name: str
    plan: FeePlan
    spread_multiplier: float
    slippage: float
    impact_coefficient: float
    daily_volatility: float


def courtage(order: float, plan: FeePlan) -> float:
    return max(order * plan.rate, plan.minimum)


def best_plan_for_order(order: float, plans: Sequence[FeePlan]) -> FeePlan:
    return min(plans, key=lambda plan: courtage(order, plan))


def _leg_cost(order: float, market: LegMarket, scenario: CostScenario) -> float:
    fee = courtage(order, scenario.plan) / order
    impact = scenario.impact_coefficient * scenario.daily_volatility * math.sqrt(order / market.daily_turnover)
    return fee + scenario.spread_multiplier * market.half_spread + scenario.slippage + impact


def single_switch_cost(order: float, sold: LegMarket, bought: LegMarket, scenario: CostScenario) -> float:
    return _leg_cost(order, sold, scenario) + _leg_cost(order, bought, scenario)


def round_trip_cost(order: float, first: LegMarket, second: LegMarket, scenario: CostScenario) -> float:
    """Out of one class, into the other, and back: four legs."""
    return 2.0 * single_switch_cost(order, first, second, scenario)


def entry_exit_cost(order: float, market: LegMarket, scenario: CostScenario) -> float:
    """Extra cost when the company is not already held and the capital comes from cash."""
    return 2.0 * _leg_cost(order, market, scenario)


def required_deviation(cost: float, closure_share: float) -> float:
    if closure_share <= 0.0:
        raise ValueError("closure share must be positive")
    return cost / closure_share


def break_even_closure(cost: float, deviation: float) -> float:
    """Share of the gap that must close to cover the cost. Above 1 means even a full close loses."""
    return cost / deviation


def annual_profit(
    deviations: Sequence[float], years: float, capital: float, cost: float, closure_share: float, maximum_cycles_per_year: int
) -> float:
    """Upper-bound style estimate: best episodes first, each assumed to close by `closure_share`."""
    gains = sorted((closure_share * abs(value) - cost for value in deviations), reverse=True)
    allowed = int(maximum_cycles_per_year * years)
    return capital * sum(gain for gain in gains[:allowed] if gain > 0.0) / years


def capacity_limited_profit(gains_by_year: Mapping[int, Sequence[float]], capital: float, cycles_per_year: int, years: int) -> float:
    """Best net gains each year, up to what one position at a time allows."""
    total = 0.0
    for gains in gains_by_year.values():
        total += sum(gain for gain in sorted(gains, reverse=True)[:cycles_per_year] if gain > 0.0)
    return capital * total / years


def gate_decision(optimistic_passes: bool, base_passes: bool) -> str:
    if base_passes:
        return "GO"
    return "DATA-BLOCKED" if optimistic_passes else "NO-GO"


def measure_deviation(ratio: pd.Series, window: int) -> pd.Series:
    """log(ratio) against its own median over the `window` observations before each day."""
    logged = pd.Series(np.log(ratio.to_numpy(float)), index=ratio.index)
    return logged - logged.shift(1).rolling(window, min_periods=window).median()


def usable_days(
    first: pd.DataFrame, second: pd.DataFrame, minimum_turnover: float, grid: float, grid_window: int, grid_share: float
) -> pd.Series:
    days = first.index.intersection(second.index)
    result = pd.Series(True, index=days)
    for frame in (first, second):
        rows = frame.reindex(days)
        turnover = rows["close"] * rows["volume"]
        clean = pd.Series(on_price_grid(rows["close"].to_numpy(float), grid), index=days).astype(float)
        share = clean.rolling(grid_window, min_periods=grid_window).mean()
        result &= (turnover >= minimum_turnover) & (share >= grid_share)
    return result


def spread_from_ohlc(frame: pd.DataFrame) -> float:
    """Abdi and Ranaldo's close-high-low estimate of the full spread, monthly and floored at zero."""
    close = np.log(frame["close"])
    mid = (np.log(frame["high"]) + np.log(frame["low"])) / 2.0
    product = (close - mid) * (close - mid.shift(-1))
    months = pd.DatetimeIndex(frame.index).to_period("M")
    monthly = product.groupby(months).mean().clip(lower=0.0)
    return float(np.sqrt(4.0 * monthly).dropna().mean())
