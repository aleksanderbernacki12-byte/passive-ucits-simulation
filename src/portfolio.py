"""Fixed-weight portfolio simulation. Decisions depend only on the calendar and today's close."""

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.isk import IskTax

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


@dataclass(frozen=True)
class TaxPayment:
    year: int
    capital_base: float
    rate: float
    amount: float


@dataclass
class SimulationResult:
    equity: pd.Series
    rebalances: list[Rebalance]
    final_weights: dict[str, float]
    taxes: list[TaxPayment] = field(default_factory=list)


def rebalance_dates(calendar: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Last trading day of each year, except the final day of the data."""
    return calendar[:-1][calendar.year[:-1] != calendar.year[1:]]


def simulate(
    prices: pd.DataFrame,
    weights: dict[str, float],
    cost: float = DEFAULT_COST,
    rebalance: bool = True,
    initial: float = INITIAL_CAPITAL,
    tax: IskTax | None = None,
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
    if tax is not None:
        for year in sorted(set(calendar.year.tolist())):
            if year not in tax.rates:
                raise ValueError(f"no tax rate for {year}")
    observed = frame.to_numpy(float)
    marks = frame.ffill().to_numpy(float)
    targets = np.array([weights[asset] for asset in assets])
    year_ends = set(rebalance_dates(calendar))
    due = year_ends if rebalance else set[pd.Timestamp]()
    # The first deposit counts in full, and later values are added as each quarter starts.
    quarter_values = [initial]
    payments: list[TaxPayment] = []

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

    def pay_tax(year: int, equity: float) -> float:
        nonlocal quantities
        if tax is None:
            return equity
        capital_base = sum(quarter_values) / 4.0
        taxable = max(capital_base - tax.free_amounts.get(year, 0.0), 0.0)
        amount = taxable * tax.rates[year]
        payments.append(TaxPayment(year, capital_base, tax.rates[year], amount))
        quantities = quantities * (equity - amount) / equity
        return equity - amount

    path[0] = trade(0, initial)
    # The first purchase has no opposite side, so it is one whole account of turnover.
    first = events[0]
    events[0] = Rebalance(first.time, first.weights_before, first.max_deviation, 1.0, first.cost)

    waiting = False
    for row in range(1, len(calendar)):
        time = pd.Timestamp(calendar[row])
        before = pd.Timestamp(calendar[row - 1])
        if time.year != before.year:
            quarter_values = []
        if time.quarter != before.quarter:
            quarter_values.append(float(path[row - 1]))
        equity = float(quantities @ marks[row])
        if time in year_ends or row == len(calendar) - 1:
            equity = pay_tax(time.year, equity)
        waiting = waiting or time in due
        if waiting and not np.isnan(observed[row]).any():
            equity = trade(row, equity)
            waiting = False
        path[row] = equity

    final = quantities * marks[-1]
    return SimulationResult(
        equity=pd.Series(path, index=calendar),
        rebalances=events,
        final_weights=dict(zip(assets, (final / final.sum()).tolist(), strict=True)),
        taxes=payments,
    )
