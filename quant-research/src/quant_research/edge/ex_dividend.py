"""Event study for hypothesis E1: buy the close before the ex-date, sell the close on the ex-date."""

import math
from collections import Counter
from dataclasses import dataclass

import numpy as np
import pandas as pd

from quant_research.data.model import InstrumentHistory


@dataclass(frozen=True)
class ExDividendSettings:
    first_event: pd.Timestamp
    last_event: pd.Timestamp
    minimum_yield: float
    maximum_yield: float
    minimum_median_turnover: float
    turnover_window: int
    placebo_shift_days: int
    price_grid: float | None = None
    grid_window: int = 20
    grid_share: float = 0.95


@dataclass(frozen=True)
class CostCase:
    position: float
    courtage_rate: float
    courtage_minimum: float
    slippage: float


@dataclass(frozen=True)
class CapitalResult:
    trades: pd.DataFrame
    total_profit: float
    annual_profit: float
    drawdown: float


def round_trip_cost(cost: CostCase) -> float:
    courtage = max(cost.position * cost.courtage_rate, cost.courtage_minimum) / cost.position
    return 2.0 * (courtage + cost.slippage)


def net_return(gross: float, cost: CostCase) -> float:
    return gross - round_trip_cost(cost)


def drop_off_ratio(close_before: float, close_ex: float, dividend: float, market: float) -> float:
    return (close_before * (1.0 + market) - close_ex) / dividend


def on_price_grid(closes: np.ndarray, grid: float, tolerance: float = 2e-5) -> np.ndarray:
    """Real trades sit on a tick grid. A history Yahoo has rescaled for a spin-off or rights issue does not."""
    return np.abs(closes / grid - np.round(closes / grid)) * grid < tolerance


def market_returns(histories: dict[str, InstrumentHistory]) -> pd.Series:
    """Equal-weighted total return of the shares that do not go ex-dividend that day."""
    columns: dict[str, pd.Series] = {}
    for name, item in histories.items():
        close = item.bars["close"]
        paid = item.dividends.reindex(close.index).fillna(0.0)
        total = (close + paid) / close.shift(1) - 1.0
        total[paid > 0.0] = np.nan
        columns[name] = total
    return pd.DataFrame(columns).mean(axis=1, skipna=True)


def build_events(histories: dict[str, InstrumentHistory], settings: ExDividendSettings) -> tuple[pd.DataFrame, Counter[str]]:
    market = market_returns(histories)
    rows: list[dict[str, object]] = []
    dropped: Counter[str] = Counter()
    for ticker, item in histories.items():
        bars = item.bars
        turnover = bars["close"] * bars["volume"]
        for raw_date, raw_amount in item.dividends.items():
            ex_date = pd.Timestamp(str(raw_date))
            dividend = float(raw_amount)
            if not settings.first_event <= ex_date <= settings.last_event:
                dropped["outside_period"] += 1
                continue
            if ex_date not in bars.index:
                dropped["not_a_trading_day"] += 1
                continue
            position = int(bars.index.searchsorted(ex_date))
            if position < settings.turnover_window + 1:
                dropped["insufficient_history"] += 1
                continue
            buy_date = bars.index[position - 1]
            split_days = {ex_date, buy_date}
            if any(pd.Timestamp(str(day)) in split_days for day in item.splits.index):
                dropped["split_near_event"] += 1
                continue
            if turnover.iloc[position] <= 0.0 or turnover.iloc[position - 1] <= 0.0:
                dropped["not_traded"] += 1
                continue
            if settings.price_grid is not None:
                window_closes = bars["close"].iloc[max(0, position - 1 - settings.grid_window) : position - 1].to_numpy(float)
                if float(on_price_grid(window_closes, settings.price_grid).mean()) < settings.grid_share:
                    dropped["rescaled_price"] += 1
                    continue
            yield_signal = dividend / float(bars["close"].iloc[position - 2])
            if yield_signal > settings.maximum_yield:
                dropped["yield_above_maximum"] += 1
                continue
            if yield_signal < settings.minimum_yield:
                dropped["yield_below_minimum"] += 1
                continue
            window = turnover.iloc[position - 1 - settings.turnover_window : position - 1]
            turnover_signal = float(window.median())
            if turnover_signal < settings.minimum_median_turnover:
                dropped["turnover_below_minimum"] += 1
                continue
            market_return = float(market.loc[ex_date])
            if math.isnan(market_return):
                dropped["no_market_return"] += 1
                continue
            close_before = float(bars["close"].iloc[position - 1])
            close_ex = float(bars["close"].iloc[position])
            gross = (close_ex + dividend - close_before) / close_before
            rows.append(
                {
                    "ticker": ticker,
                    "ex_date": ex_date,
                    "buy_date": buy_date,
                    "year": ex_date.year,
                    "dividend": dividend,
                    "close_before": close_before,
                    "close_ex": close_ex,
                    "open_ex": float(bars["open"].iloc[position]),
                    "gross": gross,
                    "market": market_return,
                    "abnormal": gross - market_return,
                    "yield_signal": yield_signal,
                    "turnover_signal": turnover_signal,
                    "drop_off": drop_off_ratio(close_before, close_ex, dividend, market_return),
                }
            )
    events = pd.DataFrame(rows)
    if not events.empty:
        events = events.sort_values(["ex_date", "ticker"]).reset_index(drop=True)
    return events, dropped


def build_placebo(histories: dict[str, InstrumentHistory], events: pd.DataFrame, shift: int) -> pd.DataFrame:
    """Same shares, moved `shift` trading days either way, skipping dates beside a real ex-date."""
    market = market_returns(histories)
    rows: list[dict[str, object]] = []
    for event in events.itertuples():
        item = histories[str(event.ticker)]
        close = item.bars["close"]
        position = int(close.index.searchsorted(pd.Timestamp(str(event.ex_date))))
        real = {int(close.index.searchsorted(day)) for day in item.dividends.index if day in close.index}
        for candidate in (position - shift, position + shift):
            if candidate < 1 or candidate >= len(close) or {candidate - 1, candidate, candidate + 1} & real:
                continue
            day = close.index[candidate]
            market_return = float(market.loc[day])
            if math.isnan(market_return):
                continue
            raw = float(close.iloc[candidate]) / float(close.iloc[candidate - 1]) - 1.0
            rows.append({"ticker": event.ticker, "date": day, "year": day.year, "abnormal": raw - market_return})
    return pd.DataFrame(rows)


def year_clustered_t(frame: pd.DataFrame, column: str) -> float:
    means = frame.groupby("year")[column].mean().to_numpy(float)
    if len(means) < 2:
        return float("nan")
    deviation = float(means.std(ddof=1))
    if deviation == 0.0:
        return float("nan")
    return float(means.mean() / (deviation / math.sqrt(len(means))))


def yearly_slope(events: pd.DataFrame, value: str = "abnormal", signal: str = "yield_signal") -> tuple[float, float]:
    """Mean of yearly OLS slopes and its t-value across years."""
    slopes: list[float] = []
    for _, group in events.groupby("year"):
        if len(group) >= 3 and float(group[signal].std()) > 0.0:
            slopes.append(float(np.polyfit(group[signal].to_numpy(float), group[value].to_numpy(float), 1)[0]))
    if len(slopes) < 2:
        return float("nan"), float("nan")
    values = np.array(slopes)
    return float(values.mean()), float(values.mean() / (values.std(ddof=1) / math.sqrt(len(values))))


def simulate_capital(
    events: pd.DataFrame,
    cost: CostCase,
    maximum_positions: int,
    capital: float = 100_000.0,
    years: list[int] | None = None,
) -> CapitalResult:
    """A slot stays busy through the sale day, since sale proceeds are not known when the same auction runs."""
    chosen: list[int] = []
    busy_until: list[pd.Timestamp] = []
    for buy_date, group in events.sort_values("buy_date").groupby("buy_date", sort=True):
        day = pd.Timestamp(str(buy_date))
        busy_until = [until for until in busy_until if until >= day]
        for index, row in group.sort_values("yield_signal", ascending=False).iterrows():
            if len(busy_until) >= maximum_positions:
                break
            chosen.append(int(str(index)))
            busy_until.append(pd.Timestamp(str(row["ex_date"])))
    trades = events.loc[chosen].copy()
    trades["profit"] = cost.position * (trades["gross"] - round_trip_cost(cost))
    trades = trades.sort_values("ex_date")
    total = float(trades["profit"].sum())
    equity = capital + trades["profit"].cumsum().to_numpy(float)
    peak = np.maximum.accumulate(np.concatenate(([capital], equity)))
    drawdown = float((1.0 - np.concatenate(([capital], equity)) / peak).max())
    if years is None:
        years = sorted({pd.Timestamp(str(day)).year for day in trades["ex_date"]})
    annual = total / len(years) if years else 0.0
    return CapitalResult(trades, total, annual, drawdown)


def evaluate_gates(metrics: dict[str, float], limits: dict[str, float], capital: dict[str, float]) -> dict[str, bool]:
    return {
        "D1_enough_data": metrics["tickers"] >= limits["minimum_tickers"] and metrics["events"] >= limits["minimum_events"],
        "D2_dates_verified": metrics["date_share"] >= limits["date_check_share"],
        "G1_gross_positive_t": metrics["gross_mean"] > 0.0 and metrics["gross_t"] >= limits["gross_t"],
        "G2_net_positive_t": metrics["net_mean"] > 0.0 and metrics["net_t"] >= limits["net_t"],
        "G3_stress_positive": metrics["stress_mean"] > 0.0,
        "G4_both_periods": metrics["net_first"] > 0.0 and metrics["net_second"] > 0.0,
        "G5_positive_years": metrics["positive_year_share"] >= limits["positive_year_share"],
        "G6_rises_with_yield": metrics["slope"] > 0.0 and metrics["slope_t"] >= limits["slope_t"],
        "G7_drop_off_below_one": metrics["median_drop_off"] < 1.0,
        "G8_placebo_clean": abs(metrics["placebo_t"]) < limits["placebo_t"]
        and abs(metrics["placebo_mean"]) <= limits["placebo_share"] * metrics["gross_mean"],
        "G9_not_concentrated": metrics["net_trimmed"] > 0.0 and metrics["net_without_best_ticker"] > 0.0,
        "G10_worth_trading": metrics["annual_profit"] >= capital["minimum_annual_profit_sek"]
        and metrics["drawdown"] <= capital["maximum_drawdown"],
    }


def compute_metrics(
    events: pd.DataFrame,
    placebo: pd.DataFrame,
    base: CostCase,
    stress: CostCase,
    split_year: int,
    trim_share: float,
    years: list[int],
    capital: float,
    maximum_positions: int,
    date_share: float,
) -> dict[str, float]:
    frame = events.copy()
    frame["net"] = frame["abnormal"] - round_trip_cost(base)
    frame["stress"] = frame["abnormal"] - round_trip_cost(stress)
    yearly = frame.groupby("year")["net"].mean()
    slope, slope_t = yearly_slope(frame)
    removed = max(1, math.ceil(len(frame) * trim_share))
    best_ticker = frame.groupby("ticker")["net"].sum().idxmax()
    simulated = simulate_capital(frame, base, maximum_positions, capital, years)
    return {
        "tickers": float(frame["ticker"].nunique()),
        "events": float(len(frame)),
        "date_share": date_share,
        "gross_mean": float(frame["abnormal"].mean()),
        "gross_t": year_clustered_t(frame, "abnormal"),
        "raw_mean": float(frame["gross"].mean()),
        "net_mean": float(frame["net"].mean()),
        "net_t": year_clustered_t(frame, "net"),
        "stress_mean": float(frame["stress"].mean()),
        "net_first": float(frame.loc[frame["year"] < split_year, "net"].mean()),
        "net_second": float(frame.loc[frame["year"] >= split_year, "net"].mean()),
        "positive_year_share": float((yearly > 0.0).mean()),
        "slope": slope,
        "slope_t": slope_t,
        "median_drop_off": float(frame["drop_off"].median()),
        "placebo_mean": float(placebo["abnormal"].mean()),
        "placebo_t": year_clustered_t(placebo, "abnormal"),
        "placebo_count": float(len(placebo)),
        "net_trimmed": float(frame.sort_values("net").iloc[:-removed]["net"].mean()),
        "net_without_best_ticker": float(frame.loc[frame["ticker"] != best_ticker, "net"].mean()),
        "annual_profit": simulated.annual_profit,
        "drawdown": simulated.drawdown,
        "capital_trades": float(len(simulated.trades)),
    }
