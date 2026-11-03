"""What the size of the capital implies. Plain arithmetic with stated inputs, and no market view."""

import pandas as pd

DAYS_PER_YEAR = 365.25


def whole_share_error(capital: float, targets: dict[str, float], share_values: dict[str, float]) -> dict[str, float]:
    """How far whole shares land from the target weights, with shares rounded down."""
    weights = {name: int(capital * target // share_values[name]) * share_values[name] / capital for name, target in targets.items()}
    return {
        "cash_share": 1.0 - sum(weights.values()),
        "largest_weight_error": max(abs(weights[name] - target) for name, target in targets.items()),
    }


def contribution_cost(monthly: float, months_between: int, orders: int, commission_per_order: float, variable_share: float) -> float:
    """Share of each invested sum lost, where each purchase is split into `orders` orders."""
    return orders * commission_per_order / (monthly * months_between) + variable_share


def money_weighted_return(flows: dict[pd.Timestamp, float], end_value: float, end: pd.Timestamp) -> float:
    """The yearly rate that makes the money paid in grow to the final value, found by bisection."""

    def value_at(rate: float) -> float:
        return float(sum(amount * (1.0 + rate) ** ((end - day).days / DAYS_PER_YEAR) for day, amount in flows.items())) - end_value

    low, high = -0.99, 1.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if value_at(middle) > 0.0:
            high = middle
        else:
            low = middle
    return (low + high) / 2.0


def savings_against_edge(start: float, monthly: float, annual_return: float, edge: float, years: int) -> dict[str, float]:
    """Separates three gains over time: market return, money saved, and an assumed extra return."""

    def grown(rate: float, paid_monthly: float) -> float:
        value = start
        step = (1.0 + rate) ** (1.0 / 12.0) - 1.0
        for _ in range(years * 12):
            value = value * (1.0 + step) + paid_monthly
        return value

    base = grown(annual_return, monthly)
    return {
        "end_value": base,
        "saving_gain": monthly * 12.0 * years,
        "market_gain": base - start - monthly * 12.0 * years,
        "edge_gain": grown(annual_return + edge, monthly) - base,
    }
