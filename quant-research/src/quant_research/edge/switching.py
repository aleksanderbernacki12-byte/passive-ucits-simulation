"""E2-T1: what switching between share classes adds, kept apart from what the shares themselves do."""

import math
from collections import Counter
from dataclasses import dataclass

import numpy as np
import pandas as pd

from quant_research.data.model import InstrumentHistory
from quant_research.edge.dual_class import CostScenario, LegMarket, entry_exit_cost, measure_deviation, round_trip_cost, usable_days

Pair = tuple[InstrumentHistory, InstrumentHistory]


@dataclass(frozen=True)
class EpisodeSettings:
    median_window: int
    threshold: float
    exit_share: float
    maximum_holding_days: int
    execution_delay_days: int
    minimum_turnover: float
    price_grid: float
    grid_window: int
    grid_share: float
    maximum_days_waiting: int
    first_signal: pd.Timestamp
    last: pd.Timestamp


@dataclass(frozen=True)
class Attribution:
    absolute: float
    relative: float
    convergence: float
    market: float
    company_beyond_market: float


@dataclass(frozen=True)
class PairCosts:
    home: LegMarket
    other: LegMarket

    def owner_cycle(self, capital: float, scenario: CostScenario) -> float:
        return round_trip_cost(capital, self.home, self.other, scenario)

    def cash_cycle_in_other(self, capital: float, scenario: CostScenario) -> float:
        return entry_exit_cost(capital, self.other, scenario)

    def cash_cycle_in_home(self, capital: float, scenario: CostScenario) -> float:
        return entry_exit_cost(capital, self.home, scenario)


@dataclass(frozen=True)
class CashResult:
    episodes: pd.DataFrame
    drawdown: float
    utilization: float
    final_equity: float
    years: float


def _common_days(home: InstrumentHistory, other: InstrumentHistory, last: pd.Timestamp) -> pd.DatetimeIndex:
    days = pd.DatetimeIndex(home.bars.index.intersection(other.bars.index))
    return pd.DatetimeIndex(days[days <= last])


def total_return(item: InstrumentHistory, entry: pd.Timestamp, exit_day: pd.Timestamp) -> float:
    """Bought at the entry close, so a dividend going ex that day went to the seller."""
    close = item.bars["close"]
    paid = item.dividends[(item.dividends.index > entry) & (item.dividends.index <= exit_day)]
    return (float(close.loc[exit_day]) + float(paid.sum())) / float(close.loc[entry]) - 1.0


def attribute_episode(home: InstrumentHistory, other: InstrumentHistory, entry: pd.Timestamp, exit_day: pd.Timestamp, market_return: float) -> Attribution:
    """Holding `other` in place of `home`. The relative part is untouched by any move both classes share."""
    in_other = total_return(other, entry, exit_day)
    in_home = total_return(home, entry, exit_day)
    ratio_in = float(home.bars["close"].loc[entry]) / float(other.bars["close"].loc[entry])
    ratio_out = float(home.bars["close"].loc[exit_day]) / float(other.bars["close"].loc[exit_day])
    return Attribution(in_other, in_other - in_home, math.log(ratio_in) - math.log(ratio_out), market_return, in_home - market_return)


def _median_on_usable(home: InstrumentHistory, other: InstrumentHistory, settings: EpisodeSettings) -> tuple[pd.Series, pd.Series]:
    mask = usable_days(home.bars, other.bars, settings.minimum_turnover, settings.price_grid, settings.grid_window, settings.grid_share)
    days = mask.index[mask]
    ratio = home.bars.loc[days, "close"] / other.bars.loc[days, "close"]
    deviation = measure_deviation(ratio, settings.median_window)
    median = pd.Series(np.log(ratio.to_numpy(float)), index=days) - deviation
    return deviation.dropna(), median.dropna()


def pair_deviation(home: InstrumentHistory, other: InstrumentHistory, settings: EpisodeSettings) -> pd.Series:
    """Positive when `home` is dear against `other`, compared with its own past."""
    return _median_on_usable(home, other, settings)[0]


def _find_trading_day(calendar: pd.DatetimeIndex, position: int, home: InstrumentHistory, other: InstrumentHistory, settings: EpisodeSettings) -> int | None:
    for candidate in range(position, min(position + settings.maximum_days_waiting + 1, len(calendar))):
        day = calendar[candidate]
        if day > settings.last:
            return None
        if float(home.bars["volume"].loc[day]) > 0.0 and float(other.bars["volume"].loc[day]) > 0.0:
            return candidate
    return None


def find_owner_episodes(home: InstrumentHistory, other: InstrumentHistory, settings: EpisodeSettings, name: str) -> tuple[pd.DataFrame, Counter[str]]:
    """The owner of `home` switches only when `home` is dear. When it is cheap there is nothing to do."""
    deviation, median = _median_on_usable(home, other, settings)
    calendar = _common_days(home, other, settings.last)
    all_log = pd.Series(np.log((home.bars.loc[calendar, "close"] / other.bars.loc[calendar, "close"]).to_numpy(float)), index=calendar)
    all_deviation = all_log - median.reindex(calendar).ffill()
    usable_set = set(deviation.index)
    counts: Counter[str] = Counter()
    rows: list[dict[str, object]] = []
    armed = True
    position = 0
    while position < len(calendar):
        day = calendar[position]
        if day not in usable_set or day < settings.first_signal:
            position += 1
            continue
        value = float(deviation.loc[day])
        if value < settings.threshold:
            armed = True
            position += 1
            continue
        if not armed:
            position += 1
            continue
        armed = False
        entry_position = _find_trading_day(calendar, position + settings.execution_delay_days, home, other, settings)
        if entry_position is None:
            counts["cancelled_no_trade"] += 1
            position += 1
            continue
        entry_day = calendar[entry_position]
        entry_value = float(all_deviation.loc[entry_day])
        level = settings.exit_share * max(entry_value, 0.0)
        exit_position, exit_signal, ended_by = _find_exit(calendar, entry_position, all_deviation, usable_set, level, home, other, settings)
        exit_day = calendar[exit_position]
        result = attribute_episode(home, other, entry_day, exit_day, 0.0)
        exit_value = float(all_deviation.loc[exit_day])
        rows.append(
            {
                "pair": name,
                "signal_date": day,
                "entry_date": entry_day,
                "exit_signal_date": exit_signal,
                "exit_date": exit_day,
                "ended_by": ended_by,
                "holding_days": exit_position - entry_position,
                "year": entry_day.year,
                "signal_deviation": value,
                "entry_deviation": entry_value,
                "exit_deviation": exit_value,
                "closure": (entry_value - exit_value) / entry_value if entry_value > 0.0 else float("nan"),
                "snapback": (value - entry_value) / value,
                "absolute": result.absolute,
                "home_return": result.absolute - result.relative,
                "relative": result.relative,
                "convergence": result.convergence,
            }
        )
        position = exit_position + 1
    return pd.DataFrame(rows), counts


def _find_exit(
    calendar: pd.DatetimeIndex, entry: int, deviation: pd.Series, usable: set[pd.Timestamp], level: float,
    home: InstrumentHistory, other: InstrumentHistory, settings: EpisodeSettings,
) -> tuple[int, pd.Timestamp, str]:
    last_allowed = min(entry + settings.maximum_holding_days, len(calendar) - 1)
    for position in range(entry + 1, last_allowed + 1):
        day = calendar[position]
        if day in usable and float(deviation.loc[day]) <= level:
            found = _find_trading_day(calendar, position + settings.execution_delay_days, home, other, settings)
            if found is not None:
                return found, day, "closure"
            break
    final = last_allowed
    while final > entry and (float(home.bars["volume"].loc[calendar[final]]) <= 0.0 or float(other.bars["volume"].loc[calendar[final]]) <= 0.0):
        final -= 1
    ended = "time" if entry + settings.maximum_holding_days <= len(calendar) - 1 else "end_of_period"
    return final, calendar[final], ended


def simulate_cash_case(
    pairs: dict[str, Pair], costs: dict[str, PairCosts], scenario: CostScenario, capital: float, settings: EpisodeSettings, thresholds: dict[str, float]
) -> CashResult:
    """Starts in cash, buys the cheap class of whichever pair signals, one position at a time. Holds market risk."""
    signals: dict[str, pd.Series] = {}
    medians: dict[str, pd.Series] = {}
    calendar = pd.DatetimeIndex([])
    for name, (home, other) in pairs.items():
        signals[name], medians[name] = _median_on_usable(home, other, settings)
        calendar = pd.DatetimeIndex(calendar.union(_common_days(home, other, settings.last)))
    calendar = calendar[(calendar >= settings.first_signal) & (calendar <= settings.last)]
    armed = dict.fromkeys(pairs, True)
    rows: list[dict[str, object]] = []
    equity = pd.Series(capital, index=calendar, dtype=float)
    balance = capital
    held_days = 0
    position = 0
    while position < len(calendar):
        day = calendar[position]
        best: tuple[float, str, float] | None = None
        for name, series in signals.items():
            if day not in series.index:
                continue
            value = float(series.loc[day])
            if abs(value) < thresholds[name]:
                armed[name] = True
            elif armed[name] and (best is None or abs(value) / thresholds[name] > best[0]):
                best = (abs(value) / thresholds[name], name, value)
        if best is None or position + settings.execution_delay_days >= len(calendar):
            equity.iloc[position] = balance
            position += 1
            continue
        _, name, value = best
        armed[name] = False
        home, other = pairs[name]
        bought, matched = (other, home) if value > 0.0 else (home, other)
        pair_calendar = _common_days(home, other, settings.last)
        start = int(pair_calendar.searchsorted(day))
        entry_position = _find_trading_day(pair_calendar, start + settings.execution_delay_days, home, other, settings)
        if entry_position is None:
            equity.iloc[position] = balance
            position += 1
            continue
        entry_day = pair_calendar[entry_position]
        logged = pd.Series(np.log((home.bars.loc[pair_calendar, "close"] / other.bars.loc[pair_calendar, "close"]).to_numpy(float)), index=pair_calendar)
        gap = (logged - medians[name].reindex(pair_calendar).ffill()) * (1.0 if value > 0.0 else -1.0)
        entry_gap = float(gap.loc[entry_day])
        exit_position, _, ended_by = _find_exit(pair_calendar, entry_position, gap, set(signals[name].index), settings.exit_share * max(entry_gap, 0.0), home, other, settings)
        exit_day = pair_calendar[exit_position]
        absolute = total_return(bought, entry_day, exit_day)
        cycle = costs[name].cash_cycle_in_other(capital, scenario) if value > 0.0 else costs[name].cash_cycle_in_home(capital, scenario)
        start_balance = balance
        hold_days = calendar[(calendar >= entry_day) & (calendar <= exit_day)]
        for mark in hold_days:
            equity.iloc[int(calendar.searchsorted(mark))] = start_balance + capital * (total_return(bought, entry_day, mark) if mark in bought.bars.index else 0.0) - capital * cycle / 2.0
        equity.iloc[position : int(calendar.searchsorted(entry_day))] = start_balance
        balance = start_balance + capital * (absolute - cycle)
        equity.iloc[int(calendar.searchsorted(exit_day))] = balance
        held_days += len(hold_days)
        rows.append(
            {
                "pair": name, "bought": bought.ticker, "entry_date": entry_day, "exit_date": exit_day, "ended_by": ended_by, "year": entry_day.year,
                "holding_days": exit_position - entry_position, "absolute": absolute, "versus_matched": absolute - total_return(matched, entry_day, exit_day), "cost": cycle,
                "net": absolute - cycle,
            }
        )
        position = int(calendar.searchsorted(exit_day)) + 1
    values = equity.to_numpy(float)
    peak = np.maximum.accumulate(values)
    years = len(calendar) / 252.0
    return CashResult(pd.DataFrame(rows), float((1.0 - values / peak).max()), held_days / max(1, len(calendar)), balance, years)


def year_t(frame: pd.DataFrame, column: str) -> float:
    means = frame.groupby("year")[column].mean().to_numpy(float)
    if len(means) < 2 or float(means.std(ddof=1)) == 0.0:
        return float("nan")
    return float(means.mean() / (means.std(ddof=1) / math.sqrt(len(means))))


def independent_clusters(frame: pd.DataFrame) -> int:
    """Episodes that overlap in calendar time are not separate draws, even across companies."""
    if frame.empty:
        return 0
    ordered = frame.sort_values("entry_date")
    clusters = 0
    reach: pd.Timestamp | None = None
    for row in ordered.itertuples():
        entry, leaving = pd.Timestamp(str(row.entry_date)), pd.Timestamp(str(row.exit_date))
        if reach is None or entry > reach:
            clusters += 1
            reach = leaving
        else:
            reach = max(reach, leaving)
    return clusters


def placebo_means(pairs: dict[str, Pair], episodes: pd.DataFrame, settings: EpisodeSettings, draws: int, seed: int) -> np.ndarray:
    """Same pairs, same number and length of holdings, random start. Catches a steady drift between the classes."""
    generator = np.random.default_rng(seed)
    prepared: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
    for name in episodes["pair"].unique():
        home, other = pairs[str(name)]
        calendar = _common_days(home, other, settings.last)
        cumulative = []
        for item in (home, other):
            paid = item.dividends.reindex(calendar).fillna(0.0).to_numpy(float)
            cumulative.append(np.cumsum(paid))
        usable = pair_deviation(home, other, settings)
        usable = usable[usable.index >= settings.first_signal]
        starts = np.asarray(calendar.searchsorted(usable.index), dtype=int)
        prepared[str(name)] = (home.bars.loc[calendar, "close"].to_numpy(float), other.bars.loc[calendar, "close"].to_numpy(float), cumulative[0], cumulative[1], starts)
    results = np.zeros(draws)
    pairs_column = episodes["pair"].astype(str).to_numpy()
    lengths = episodes["holding_days"].to_numpy(int)
    for draw in range(draws):
        values = np.zeros(len(episodes))
        for index, (name, length) in enumerate(zip(pairs_column, lengths)):
            home_close, other_close, home_paid, other_paid, starts = prepared[name]
            allowed = starts[starts + length < len(home_close)]
            start = int(generator.choice(allowed))
            stop = start + int(length)
            in_home = (home_close[stop] + home_paid[stop] - home_paid[start]) / home_close[start]
            in_other = (other_close[stop] + other_paid[stop] - other_paid[start]) / other_close[start]
            values[index] = in_other - in_home
        results[draw] = values.mean()
    return results


def decide_t1(passed: dict[str, bool]) -> str:
    if not passed["R1"]:
        return "insufficient"
    return "provisionally_supported" if all(passed.values()) else "rejected"
