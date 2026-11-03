"""Tools and frozen decision rules for the fixed-portfolio review. See docs/PORTFOLIO_ROBUSTNESS_PLAN.md."""

from dataclasses import replace

import numpy as np
import pandas as pd

from quant_research.data.market import Market


def frozen_fx(market: Market, start: pd.Timestamp) -> Market:
    """The same market with each rate held at its last known value before `start`, to isolate currency effects."""
    row = int(market.calendar.searchsorted(start)) - 1
    fx = np.full_like(market.fx, 1.0)
    for column in range(market.fx.shape[1]):
        known = pd.Series(market.fx[: row + 1, column]).ffill()
        fx[:, column] = float(known.iloc[-1])
    return replace(market, fx=fx)


def static_mix_path(prices: pd.DataFrame, weights: dict[str, float], cost_per_side: float) -> pd.Series:
    """Fractional holdings back to the target at each year's last row, used only for data before the research period."""
    names = list(weights)
    target = np.array([weights[name] for name in names])
    values = prices[names].to_numpy(float)
    holdings = target * (1.0 - cost_per_side)
    path = np.empty(len(values))
    path[0] = float(holdings.sum())
    years = pd.DatetimeIndex(prices.index).year
    for row in range(1, len(values)):
        holdings = holdings * values[row] / values[row - 1]
        total = float(holdings.sum())
        if row + 1 < len(values) and years[row + 1] != years[row]:
            turnover = float(np.abs(holdings - target * total).sum())
            total -= turnover * cost_per_side
            holdings = target * total
        path[row] = total
    return pd.Series(path, index=prices.index)


def gold_dependence(sharpe_drop: float, lost_excess_share: float, max_sharpe_drop: float, max_lost_share: float) -> bool:
    return sharpe_drop > max_sharpe_drop or lost_excess_share > max_lost_share


def presample_passes(candidate: dict[str, float], equity: dict[str, float]) -> bool:
    return candidate["cagr"] > candidate["bill_cagr"] and candidate["max_drawdown"] < equity["max_drawdown"]


def structure_verdict(checks: dict[str, bool], gold_dependent: bool) -> str:
    failures = sum(not passed for passed in checks.values())
    if failures >= 2:
        return "favourable_selection"
    if failures == 1:
        return "partly_robust"
    return "robust_region_but_gold_dependent" if gold_dependent else "robust"


def advantage_verdict(comparisons: dict[str, dict[str, float]], min_alpha_t: float) -> bool:
    """Every comparison must clear every test, otherwise no credible advantage has been shown."""
    return all(
        row["alpha_t"] >= min_alpha_t
        and row["bootstrap_low"] > 0.0
        and row["train_sharpe_difference"] > 0.0
        and row["validation_sharpe_difference"] > 0.0
        for row in comparisons.values()
    )
