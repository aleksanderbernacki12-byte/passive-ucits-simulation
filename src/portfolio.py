"""Fixed-weight portfolio simulation. Decisions depend only on the calendar and today's close."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

INITIAL_CAPITAL = 10_000.0
DEFAULT_COST = 0.001
WEIGHT_TOLERANCE = 1e-9


@dataclass(frozen=True)
class Rebalance:
    time: pd.Timestamp
    weights_before: dict[str, float]
    max_deviation: float
    turnover: float
    cost: float


@dataclass
class SimulationResult:
    equity: pd.Series
    rebalances: list[Rebalance]
    final_weights: dict[str, float]


def rebalance_dates(calendar: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Last trading day of each year, except the final day of the data."""
    return calendar[:-1][calendar.year[:-1] != calendar.year[1:]]


def simulate(
    prices: pd.DataFrame,
    weights: dict[str, float],
    cost: float = DEFAULT_COST,
    rebalance: bool = True,
    initial: float = INITIAL_CAPITAL,
) -> SimulationResult:
    if abs(sum(weights.values()) - 1.0) > WEIGHT_TOLERANCE:
        raise ValueError("weights must sum to one")
    assets = list(weights)
    if not set(assets) <= {str(column) for column in prices.columns}:
        raise ValueError("every weight needs a price column")
    frame = prices[assets]
    if frame.iloc[0].isna().any():
        raise ValueError("every asset needs a price on the first day")

    calendar = pd.DatetimeIndex(frame.index)
    observed = frame.to_numpy(float)
    marks = frame.ffill().to_numpy(float)
    targets = np.array([weights[asset] for asset in assets])
    due = set(rebalance_dates(calendar)) if rebalance else set[pd.Timestamp]()

    quantities = np.zeros(len(assets))
    events: list[Rebalance] = []
    path = np.empty(len(calendar))

    def trade(row: int, equity: float) -> float:
        nonlocal quantities
        values = quantities * marks[row]
        current = values / equity
        traded = float(np.abs(targets * equity - values).sum())
        fee = traded * cost
        after = equity - fee
        quantities = targets * after / marks[row]
        events.append(
            Rebalance(
                time=pd.Timestamp(calendar[row]),
                weights_before=dict(zip(assets, current.tolist(), strict=True)),
                max_deviation=float(np.abs(current - targets).max()),
                turnover=traded / equity / 2.0,
                cost=fee,
            )
        )
        return after

    path[0] = trade(0, initial)
    # The first purchase has no opposite side, so it is one whole account of turnover.
    first = events[0]
    events[0] = Rebalance(first.time, first.weights_before, first.max_deviation, 1.0, first.cost)

    waiting = False
    for row in range(1, len(calendar)):
        equity = float(quantities @ marks[row])
        waiting = waiting or pd.Timestamp(calendar[row]) in due
        if waiting and not np.isnan(observed[row]).any():
            equity = trade(row, equity)
            waiting = False
        path[row] = equity

    final = quantities * marks[-1]
    return SimulationResult(
        equity=pd.Series(path, index=calendar),
        rebalances=events,
        final_weights=dict(zip(assets, (final / final.sum()).tolist(), strict=True)),
    )
