"""Second implementation of the portfolio ledger, written against the rules and not against the engine.

It reads the raw snapshot CSV files with the standard library and imports nothing from quant_research or
from numpy and pandas. The same author wrote both, so it catches coding errors and not misread rules.
"""

import csv
import math
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from statistics import stdev
from typing import Callable

MAX_FX_AGE = 7
MAX_PRICE_AGE = 5
Weights = Callable[["Book", date], dict[str, float]]


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open() as handle:
        return list(csv.DictReader(handle))


def _number(text: str) -> float | None:
    if text == "":
        return None
    value = float(text)
    return None if math.isnan(value) else value


@dataclass(frozen=True)
class Costs:
    rate: float
    minimum_sek: float
    minimum_listing: float
    fx_fee: float
    slippage_bps: float


@dataclass(frozen=True)
class Listing:
    name: str
    currency: str
    spread_bps: float


class Book:
    """Raw data by day and instrument, and what can be known about it on a given day."""

    def __init__(self, folder: Path, listings: list[Listing], end: date) -> None:
        self.listings = {item.name: item for item in listings}
        self.bars: dict[str, dict[date, dict[str, float | None]]] = {}
        self.dividends: dict[str, dict[date, float]] = {}
        for item in listings:
            self.bars[item.name] = {}
            for row in _rows(folder / f"{item.name}.csv"):
                day = date.fromisoformat(row["date"])
                if day <= end:
                    self.bars[item.name][day] = {key: _number(row[key]) for key in ("open", "close", "adj_close", "volume")}
            self.dividends[item.name] = {
                date.fromisoformat(row["date"]): float(row["value"]) for row in _rows(folder / f"{item.name}.dividends.csv")
            }
        self.sessions = sorted({day for bars in self.bars.values() for day in bars})
        self.session_row = {day: row for row, day in enumerate(self.sessions)}
        fixings = {date.fromisoformat(row["date"]): _number(row["value"]) for row in _rows(folder / "series_EURSEK.csv")}
        self.fixings = {day: value for day, value in fixings.items() if value is not None}
        rates = {date.fromisoformat(row["date"]): _number(row["value"]) for row in _rows(folder / "series_T_BILL.csv")}
        self.rate_days = sorted(day for day, value in rates.items() if value is not None)
        self.rates = {day: float(rates[day] or 0.0) for day in self.rate_days}
        self._rate_cache: dict[date, float] = {}
        running = 0.0
        known = iter(self.rate_days)
        pending = next(known, None)
        for day in self.sessions:
            while pending is not None and pending <= day:
                running = self.rates[pending]
                pending = next(known, None)
            self._rate_cache[day] = running

    def fx(self, name: str, day: date) -> float | None:
        """SEK per listing unit, carrying a fixing for at most seven calendar days."""
        if self.listings[name].currency == "SEK":
            return 1.0
        for back in range(MAX_FX_AGE + 1):
            value = self.fixings.get(day - timedelta(days=back))
            if value is not None:
                return value
        return None

    def rate(self, day: date) -> float:
        return self._rate_cache[day]

    def price_history(self, name: str, day: date) -> list[tuple[date, float]]:
        """Total-return price in SEK for every session up to `day` that has both a price and a rate."""
        known: list[tuple[date, float]] = []
        for session in self.sessions[: self.session_row[day] + 1]:
            bar = self.bars[name].get(session)
            adjusted = bar["adj_close"] if bar else None
            rate = self.fx(name, session)
            if adjusted is not None and adjusted > 0.0 and rate is not None:
                known.append((session, adjusted * rate))
        return known

    def cash_growth(self, first: date, last: date) -> float:
        growth = 1.0
        for row in range(self.session_row[first], self.session_row[last]):
            start, stop = self.sessions[row], self.sessions[row + 1]
            growth *= 1.0 + self.rate(start) * (stop - start).days / 365.0
        return growth


def trend_weights(lookback: int, vol_days: int, risk: float, cap: float, names: list[str] | None = None) -> Weights:
    """Strategy A: beat cash over the lookback, then size by recent volatility."""

    def weights(book: Book, day: date) -> dict[str, float]:
        chosen: dict[str, float] = {}
        for name in names or book.listings:
            history = book.price_history(name, day)
            if len(history) <= lookback or (day - history[-1][0]).days > MAX_PRICE_AGE:
                continue
            base_day, base = history[-1 - lookback]
            if history[-1][1] / base - 1.0 <= book.cash_growth(base_day, day) - 1.0:
                continue
            prices = [price for _, price in history[-1 - vol_days :]]
            moves = [math.log(after / before) for before, after in zip(prices, prices[1:])]
            if len(moves) < 0.9 * vol_days or stdev(moves) == 0.0:
                continue
            chosen[name] = min(cap, risk / (stdev(moves) * math.sqrt(252.0)))
        total = sum(chosen.values())
        return {name: value / total for name, value in chosen.items()} if total > 1.0 else chosen

    return weights


def scheduled_weights(schedule: list[tuple[date, Weights]]) -> Weights:
    """The latest activated rule for each decision day, as in walk-forward."""

    def weights(book: Book, day: date) -> dict[str, float]:
        current = [rule for start, rule in schedule if start <= day]
        return current[-1](book, day)

    return weights


def fixed_weights(targets: dict[str, float]) -> Weights:
    return lambda book, day: dict(targets)


def ranked_weights(lookback: int, skip: int, top: int, names: list[str]) -> Weights:
    """Strategy B: equal weight in the `top` strongest over the lookback, leaving out the latest `skip` sessions."""

    def weights(book: Book, day: date) -> dict[str, float]:
        strengths: list[tuple[float, str]] = []
        for name in names:
            history = book.price_history(name, day)
            if len(history) <= lookback + skip or (day - history[-1][0]).days > MAX_PRICE_AGE:
                continue
            strengths.append((history[-1 - skip][1] / history[-1 - skip - lookback][1] - 1.0, name))
        best = sorted(strengths, key=lambda item: (-item[0], item[1]))[:top]
        return {name: 1.0 / top for _, name in best}

    return weights


def equal_available_weights(lookback: int, skip: int, names: list[str]) -> Weights:
    """Strategy B's universe without the ranking: everything that has enough history, in equal parts."""

    def weights(book: Book, day: date) -> dict[str, float]:
        ready = [
            name
            for name in names
            if len(history := book.price_history(name, day)) > lookback + skip and (day - history[-1][0]).days <= MAX_PRICE_AGE
        ]
        return {name: 1.0 / len(ready) for name in ready}

    return weights


@dataclass
class LedgerResult:
    days: list[date]
    equity: list[float]
    cash: list[float]
    commission: float
    fx_fees: float
    implicit: float
    dividends: float
    fills: list[tuple[date, str, float]]
    tax_by_year: dict[int, float] = field(default_factory=dict)
    quarter_values: dict[tuple[int, int], float] = field(default_factory=dict)


def simulate(
    book: Book,
    weights: Weights,
    capital: float,
    costs: Costs,
    band: float,
    minimum_order: float,
    volume_share: float,
    start: date,
    months: set[int] | None = None,
    cash_interest: bool = False,
    tax_rates: dict[int, float] | None = None,
    deduct_tax: bool = False,
    fixed_fx: bool = False,
) -> LedgerResult:
    first = next(row for row, day in enumerate(book.sessions) if day >= start)
    cash = capital
    shares = {name: 0 for name in book.listings}
    last_close: dict[str, float] = {}
    last_fx: dict[str, float] = {}
    orders: dict[str, float] = {}
    result = LedgerResult([], [], [], 0.0, 0.0, 0.0, 0.0, [])

    quarter_values: dict[tuple[int, int], float] = {}
    tax_owed = 0.0
    frozen_rate = book.fx(next(iter(book.listings)), book.sessions[first - 1])

    def rate_of(name: str, day: date) -> float | None:
        return frozen_rate if fixed_fx else book.fx(name, day)

    def remember(row: int) -> None:
        """Marks are the last known close and rate, seen from `row`."""
        day = book.sessions[row]
        for name in book.listings:
            bar = book.bars[name].get(day)
            if bar and bar["close"] is not None and bar["close"] > 0.0:
                last_close[name] = bar["close"]
            rate = rate_of(name, day)
            if rate is not None:
                last_fx[name] = rate

    def decide(row: int, equity: float) -> dict[str, float]:
        day = book.sessions[row]
        wanted = weights(book, day)
        new: dict[str, float] = {}
        for name in book.listings:
            target = wanted.get(name, 0.0)
            bar = book.bars[name].get(day)
            if shares[name] > 0 and (not bar or bar["close"] is None or bar["close"] <= 0.0):
                continue
            if target == 0.0:
                if shares[name] > 0:
                    new[name] = 0.0
            elif shares[name] == 0:
                new[name] = target * equity
            elif abs(shares[name] * last_close[name] * last_fx[name] / equity - target) / target > band:
                new[name] = target * equity
        return new

    def trade(day: date, name: str, count: int, quote: float, rate: float) -> None:
        nonlocal cash
        listing = book.listings[name]
        impact = (listing.spread_bps / 2.0 + costs.slippage_bps) / 10_000.0
        price = quote * (1.0 + impact) if count > 0 else quote * (1.0 - impact)
        foreign = listing.currency != "SEK"

        def charges(amount: int) -> tuple[float, float, float]:
            value = amount * price * rate
            commission = max(value * costs.rate, costs.minimum_sek, costs.minimum_listing * rate)
            return value, commission, value * costs.fx_fee if foreign else 0.0

        if count > 0:
            while count > 0 and sum(charges(count)) > cash:
                count -= 1
            if count == 0:
                return
        value, commission, fee = charges(abs(count))
        cash += -(value + commission + fee) if count > 0 else value - commission - fee
        shares[name] += count
        result.commission += commission
        result.fx_fees += fee
        result.implicit += abs(count) * abs(price - quote) * rate
        result.fills.append((day, name, float(count)))

    for row in range(first):
        remember(row)
    if first > 0:
        orders = decide(first - 1, cash)

    equity = cash
    for row in range(first, len(book.sessions)):
        day = book.sessions[row]
        remember(row)
        earlier = book.sessions[row - 1]
        if cash_interest and row > first and cash > 0.0:
            cash *= 1.0 + book.rate(earlier) * (day - earlier).days / 365.0
        for quarter in (1, 4, 7, 10):
            if earlier < date(day.year, quarter, 1) <= day and row > first:
                quarter_values[(day.year, quarter)] = equity
        for name in book.listings:
            paid = book.dividends[name].get(day, 0.0)
            if paid != 0.0 and shares[name] > 0:
                fee = costs.fx_fee if book.listings[name].currency != "SEK" else 0.0
                payment = shares[name] * paid * last_fx[name] * (1.0 - fee)
                cash += payment
                result.dividends += payment

        if tax_rates is not None and row > first and earlier < date(day.year, 5, 3) <= day and day.year - 1 in tax_rates:
            base = sum(quarter_values.get((day.year - 1, quarter), 0.0) for quarter in (1, 4, 7, 10)) / 4.0
            amount = base * tax_rates[day.year - 1] * 0.30
            result.tax_by_year[day.year - 1] = amount
            if deduct_tax:
                tax_owed += amount
        while tax_owed > 1e-9:
            paid_now = min(cash, tax_owed)
            cash -= paid_now
            tax_owed -= paid_now
            if tax_owed <= 1e-9:
                break
            priced = {name: shares[name] * last_close[name] * last_fx[name] for name in book.listings if shares[name] > 0}
            ready = [name for name in priced if (bar := book.bars[name].get(day)) and bar["open"] and bar["open"] > 0.0 and bar["volume"] and bar["volume"] > 0.0 and book.fx(name, day) is not None]
            if not ready:
                break
            largest = max(ready, key=lambda name: priced[name])
            quote = float(book.bars[largest][day]["open"] or 0.0)
            rate = float(rate_of(largest, day) or 0.0)
            impact = (book.listings[largest].spread_bps / 2.0 + costs.slippage_bps) / 10_000.0
            unit = quote * (1.0 - impact) * rate
            count = 1
            while count < shares[largest]:
                value = count * unit
                if value * (1.0 - costs.fx_fee) - max(value * costs.rate, costs.minimum_sek, costs.minimum_listing * rate) >= tax_owed:
                    break
                count += 1
            cap = math.floor(volume_share * float(book.bars[largest][day]["volume"] or 0.0))
            count = min(count, cap)
            if count < 1:
                break
            trade(day, largest, -count, quote, rate)
            if count == cap:
                paid_now = min(max(cash, 0.0), tax_owed)
                cash -= paid_now
                tax_owed -= paid_now
                break

        today: list[tuple[str, int, float, float]] = []
        for name, target in list(orders.items()):
            bar = book.bars[name].get(day)
            rate = rate_of(name, day) if book.fx(name, day) is not None else None
            quote = bar["open"] if bar else None
            volume = bar["volume"] if bar else None
            if quote is None or quote <= 0.0 or volume is None or volume <= 0.0 or rate is None:
                continue
            del orders[name]
            want = 0 if target == 0.0 else math.floor(target / (quote * rate))
            change = want - shares[name]
            if change == 0:
                continue
            if target != 0.0 and abs(change) * quote * rate < minimum_order:
                continue
            allowed = math.floor(volume_share * volume)
            if abs(change) > allowed:
                orders[name] = target
                if allowed == 0:
                    continue
                change = allowed if change > 0 else -allowed
            today.append((name, change, quote, rate))
        for name, change, quote, rate in sorted(today, key=lambda item: item[1]):
            trade(day, name, change, quote, rate)

        if row == len(book.sessions) - 1:
            for name in book.listings:
                if shares[name] > 0:
                    trade(day, name, -shares[name], last_close[name], last_fx[name])

        equity = cash + sum(shares[name] * last_close[name] * last_fx[name] for name in book.listings if shares[name] > 0)
        result.days.append(day)
        result.equity.append(equity)
        result.cash.append(cash)

        if row + 1 < len(book.sessions) and book.sessions[row + 1].month != day.month:
            if months is None or day.month in months:
                orders = decide(row, equity)
    result.quarter_values = quarter_values
    return result
