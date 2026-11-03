"""Daily, strictly time-ordered simulation in SEK.

Each day: interest on the overnight cash, dividends for shares held overnight, then pending orders at that
session's open, then marking at the close. A month-end decision uses that day's close and can trade from the
next session, so a signal never meets the price that produced it.
"""

import math
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np
import pandas as pd

from quant_research.backtesting.costs import CostModel
from quant_research.data.market import BASE_CURRENCY, Market, MarketView
from quant_research.strategies.base import Strategy

WEIGHT_TOLERANCE = 1e-9
DAYS_PER_YEAR = 365.0


class AccountFlows(Protocol):
    def flow(self, time: pd.Timestamp, prior_equity: float) -> float:
        """Net money in (positive) or out (negative) at this session's open, given the previous close."""
        ...


@dataclass(frozen=True)
class BacktestConfig:
    initial_capital: float
    costs: CostModel
    rebalance_band: float = 0.25
    min_order_value: float = 0.0
    max_volume_share: float = 1.0
    cash_earns_rate: bool = False
    liquidate_at_end: bool = True
    start: pd.Timestamp | None = None
    decision_months: frozenset[int] | None = None
    account_flows: AccountFlows | None = None


@dataclass(frozen=True)
class Fill:
    time: pd.Timestamp
    instrument_id: str
    quantity: float
    price: float
    notional: float
    commission: float
    fx_fee: float
    implicit_cost: float = 0.0


@dataclass(frozen=True)
class Rejection:
    time: pd.Timestamp
    instrument_id: str
    reason: str


@dataclass(frozen=True)
class RoundTrip:
    instrument_id: str
    opened: pd.Timestamp
    closed: pd.Timestamp
    cost_basis: float
    proceeds: float

    @property
    def profit(self) -> float:
        return self.proceeds - self.cost_basis

    @property
    def return_on_cost(self) -> float:
        return self.profit / self.cost_basis


@dataclass
class BacktestResult:
    equity: pd.Series
    cash: pd.Series
    positions: pd.DataFrame
    exposure: pd.Series
    fills: list[Fill] = field(default_factory=list)
    rejections: list[Rejection] = field(default_factory=list)
    round_trips: list[RoundTrip] = field(default_factory=list)
    dividends_received: float = 0.0
    flows: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))
    unpaid_withdrawals: float = 0.0
    initial_capital: float = 0.0

    @property
    def total_costs(self) -> float:
        return sum(fill.commission + fill.fx_fee for fill in self.fills)

    @property
    def total_implicit_costs(self) -> float:
        return sum(fill.implicit_cost for fill in self.fills)


def _validated(weights: dict[str, float], known: set[str]) -> dict[str, float]:
    for instrument_id, weight in weights.items():
        if instrument_id not in known:
            raise ValueError(f"unknown instrument {instrument_id}")
        if weight < 0.0:
            raise ValueError(f"short position requested in {instrument_id}")
    if sum(weights.values()) > 1.0 + WEIGHT_TOLERANCE:
        raise ValueError("target exposure above 100 % would need leverage")
    return weights


def run_backtest(market: Market, strategy: Strategy, config: BacktestConfig) -> BacktestResult:
    calendar = market.calendar
    instruments = market.instruments
    ids = [instrument.instrument_id for instrument in instruments]
    known = set(ids)
    marks = pd.DataFrame(market.close).ffill().to_numpy(float)
    mark_fx = pd.DataFrame(market.fx).ffill().to_numpy(float)
    tradable = market.tradable
    costs = config.costs
    first = 0 if config.start is None else int(calendar.searchsorted(config.start))
    last = len(calendar) - 1

    cash = config.initial_capital
    quantities = np.zeros(len(ids))
    basis = np.zeros(len(ids))
    proceeds = np.zeros(len(ids))
    opened: dict[int, pd.Timestamp] = {}
    fills: list[Fill] = []
    rejections: list[Rejection] = []
    trips: list[RoundTrip] = []
    received = 0.0
    pending: dict[int, float] = {}
    rows = range(first, last + 1)
    equity_path = np.empty(len(rows))
    cash_path = np.empty(len(rows))
    exposure_path = np.empty(len(rows))
    position_path = np.empty((len(rows), len(ids)))
    flow_path = np.zeros(len(rows))
    owed = 0.0
    prior_equity = config.initial_capital

    def execute(row: int, column: int, quantity: float, reference: float, closing: bool) -> None:
        nonlocal cash
        instrument = instruments[column]
        time = pd.Timestamp(calendar[row])
        fx = float(market.fx[row, column]) if not np.isnan(market.fx[row, column]) else float(mark_fx[row, column])
        impact = costs.price_impact(instrument.spread_bps)
        price = reference * (1.0 + impact if quantity > 0.0 else 1.0 - impact)
        foreign = instrument.currency != BASE_CURRENCY

        def charges(amount: float) -> tuple[float, float]:
            value = amount * price * fx
            return costs.commission(value, fx), value * costs.fx_rate_fee if foreign else 0.0

        if quantity > 0.0:
            size = quantity
            step = 0.0 if instrument.fractional else 1.0
            commission, fx_fee = charges(size)
            while size * price * fx + commission + fx_fee > cash and size > 0.0:
                if instrument.fractional:
                    rate = 1.0 + (costs.fx_rate_fee if foreign else 0.0) + costs.commission_rate
                    floor = max(costs.commission_minimum, costs.commission_minimum_listing * fx)
                    size = max((cash - floor) / (price * fx * rate), 0.0)
                    commission, fx_fee = charges(size)
                    break
                size -= step
                commission, fx_fee = charges(size)
            if size <= 0.0:
                rejections.append(Rejection(time, ids[column], "insufficient_cash"))
                return
            quantity = size
        commission, fx_fee = charges(abs(quantity))
        notional = abs(quantity) * price * fx
        implicit = abs(quantity) * abs(price - reference) * fx
        fills.append(Fill(time, ids[column], quantity, price, notional, commission, fx_fee, implicit))
        if quantity > 0.0:
            cash -= notional + commission + fx_fee
            if quantities[column] == 0.0:
                opened[column] = time
            basis[column] += notional + commission + fx_fee
            quantities[column] += quantity
        else:
            cash += notional - commission - fx_fee
            proceeds[column] += notional - commission - fx_fee
            quantities[column] = 0.0 if closing else quantities[column] + quantity
            if quantities[column] == 0.0:
                trips.append(RoundTrip(ids[column], opened.pop(column), time, float(basis[column]), float(proceeds[column])))
                basis[column] = 0.0
                proceeds[column] = 0.0

    def decide(row: int, equity: float) -> dict[int, float]:
        time = pd.Timestamp(calendar[row])
        weights = _validated(strategy.target_weights(MarketView(market, time)), known)
        orders: dict[int, float] = {}
        for column, instrument_id in enumerate(ids):
            target = weights.get(instrument_id, 0.0)
            held = quantities[column] > 0.0
            if held and np.isnan(market.close[row, column]):
                continue
            if target == 0.0:
                if held:
                    orders[column] = 0.0
            elif not held:
                orders[column] = target * equity
            else:
                current = quantities[column] * marks[row, column] * mark_fx[row, column] / equity
                if abs(current - target) / target > config.rebalance_band:
                    orders[column] = target * equity
        return orders

    def settle_withdrawals(row: int) -> None:
        """Pays from cash first, then sells whole shares of the largest holding that can trade today."""
        nonlocal cash, owed
        paid = min(cash, owed)
        cash -= paid
        owed -= paid
        while owed > 1e-9:
            values = quantities * marks[row] * mark_fx[row]
            candidates = [int(column) for column in np.flatnonzero(quantities > 0.0) if tradable[row, column]]
            if not candidates:
                return
            column = max(candidates, key=lambda item: float(values[item]))
            instrument = instruments[column]
            quote = float(market.open[row, column])
            fx = float(market.fx[row, column])
            price = quote * (1.0 - costs.price_impact(instrument.spread_bps))
            fee = costs.fx_rate_fee if instrument.currency != BASE_CURRENCY else 0.0
            shares = 1.0
            while True:
                value = shares * price * fx
                if value * (1.0 - fee) - costs.commission(value, fx) >= owed or shares >= quantities[column]:
                    break
                shares += 1.0
            limit = math.floor(config.max_volume_share * float(market.volume[row, column]))
            shares = min(shares, float(limit))
            if shares < 1.0:
                return
            execute(row, column, -shares, quote, shares == quantities[column])
            paid = min(max(cash, 0.0), owed)
            cash -= paid
            owed -= paid
            if shares == limit:
                return

    if first > 0:
        pending = decide(first - 1, cash)

    for position, row in enumerate(rows):
        time = pd.Timestamp(calendar[row])
        if config.cash_earns_rate and position > 0 and cash > 0.0:
            days = (time - pd.Timestamp(calendar[row - 1])).days
            cash *= 1.0 + float(market.rates[row - 1]) * days / DAYS_PER_YEAR

        for paying in np.flatnonzero((market.dividends[row] != 0.0) & (quantities > 0.0)):
            fx = float(mark_fx[row, paying])
            fee = costs.fx_rate_fee if instruments[paying].currency != BASE_CURRENCY else 0.0
            payment = float(quantities[paying] * market.dividends[row, paying] * fx * (1.0 - fee))
            cash += payment
            received += payment

        if config.account_flows is not None:
            net_flow = config.account_flows.flow(time, prior_equity)
            flow_path[position] = net_flow
            if net_flow >= 0.0:
                cash += net_flow
            else:
                owed -= net_flow
            if owed > 0.0:
                settle_withdrawals(row)

        planned: list[tuple[int, float, bool]] = []
        for column, target_value in list(pending.items()):
            if not tradable[row, column]:
                continue
            quote = float(market.open[row, column])
            value_per_share = quote * float(market.fx[row, column])
            closing = target_value == 0.0
            if closing:
                wanted = 0.0
            elif instruments[column].fractional:
                wanted = target_value / value_per_share
            else:
                wanted = math.floor(target_value / value_per_share)
            del pending[column]
            change = wanted - float(quantities[column])
            if change == 0.0:
                if wanted == 0.0 and not closing:
                    rejections.append(Rejection(time, ids[column], "below_one_share"))
                continue
            if not closing and abs(change) * value_per_share < config.min_order_value:
                rejections.append(Rejection(time, ids[column], "below_minimum_order"))
                continue
            limit = config.max_volume_share * float(market.volume[row, column])
            if not instruments[column].fractional:
                limit = math.floor(limit)
            if abs(change) > limit:
                # The rest of the order stays open, because a thin day should delay it, not cancel it.
                pending[column] = target_value
                if limit == 0.0:
                    continue
                change = math.copysign(limit, change)
                closing = False
            planned.append((column, change, closing))
        # Sales come first so that their proceeds can pay for the purchases of the same session.
        for column, change, closing in sorted(planned, key=lambda item: item[1]):
            execute(row, column, change, float(market.open[row, column]), closing)

        if row == last and config.liquidate_at_end:
            pending = {}
            for held in np.flatnonzero(quantities > 0.0):
                execute(row, int(held), -float(quantities[held]), float(marks[row, held]), True)

        values = quantities * marks[row] * mark_fx[row]
        invested = float(np.nansum(values))
        equity = cash + invested
        equity_path[position] = equity
        cash_path[position] = cash
        exposure_path[position] = invested / equity if equity > 0.0 else 0.0
        position_path[position] = quantities
        prior_equity = equity

        if row < last and pd.Timestamp(calendar[row + 1]).month != time.month:
            if config.decision_months is None or time.month in config.decision_months:
                pending = decide(row, equity)

    days_index = calendar[first : last + 1]
    return BacktestResult(
        equity=pd.Series(equity_path, index=days_index),
        cash=pd.Series(cash_path, index=days_index),
        positions=pd.DataFrame(position_path, index=days_index, columns=ids),
        exposure=pd.Series(exposure_path, index=days_index),
        fills=fills,
        rejections=rejections,
        round_trips=trips,
        dividends_received=received,
        flows=pd.Series(flow_path, index=days_index),
        unpaid_withdrawals=owed,
        initial_capital=config.initial_capital,
    )
