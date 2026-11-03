"""Runs the portfolio and its comparisons, and saves every number used in the report."""

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.data import load_closes, parse_rates, stitch_equity
from src.metrics import TRADING_DAYS_PER_YEAR, Measures, calendar_returns, measure
from src.portfolio import INITIAL_CAPITAL, SimulationResult, simulate

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
START = pd.Timestamp("2004-12-31")
END = pd.Timestamp("2026-10-30")
PORTFOLIO = {"EQUITY": 0.50, "BONDS": 0.30, "GOLD": 0.20}
NO_GOLD = {"EQUITY": 0.625, "BONDS": 0.375}
EQUITY_ONLY = {"EQUITY": 1.0}
SUB_PERIODS = (("2005-2015", "2004-12-31", "2015-12-31"), ("2016-2026", "2015-12-31", END.strftime("%Y-%m-%d")))
BEFORE_LATE_RALLY = pd.Timestamp("2023-12-29")


def load_market() -> tuple[pd.DataFrame, pd.Series, dict[str, Any]]:
    closes = {name: load_closes(DATA_DIR / f"{name}.csv") for name in ("SPY", "EFA", "URTH", "IEF", "GLD")}
    equity = stitch_equity(closes["SPY"], closes["EFA"], closes["URTH"])
    prices = pd.DataFrame({"EQUITY": equity, "BONDS": closes["IEF"], "GOLD": closes["GLD"]}).sort_index()
    prices = prices.loc[START:END]
    rates = parse_rates(pd.read_csv(DATA_DIR / "DTB3.csv"), pd.DatetimeIndex(prices.index))

    # URTH often has no trades on a day, so weekly closes compare the two series fairly.
    fund = closes["URTH"].dropna()
    mix = stitch_equity(closes["SPY"], closes["EFA"], pd.Series(np.nan, index=closes["SPY"].index)).reindex(fund.index)
    span_years = (pd.Timestamp(fund.index[-1]) - pd.Timestamp(fund.index[0])).days / 365.25
    weekly = pd.DataFrame({"mix": mix, "fund": fund}).dropna().resample("W-FRI").last().pct_change().dropna()
    stitch_check = {
        "first_fund_day": pd.Timestamp(fund.index[0]).strftime("%Y-%m-%d"),
        "weekly_correlation": float(weekly["mix"].corr(weekly["fund"])),
        "mix_annual_return": float((float(mix.iloc[-1]) / float(mix.iloc[0])) ** (1.0 / span_years) - 1.0),
        "fund_annual_return": float((float(fund.iloc[-1]) / float(fund.iloc[0])) ** (1.0 / span_years) - 1.0),
    }
    return prices, rates, stitch_check


def describe(result: SimulationResult, rates: pd.Series) -> dict[str, Any]:
    measures: Measures = measure(result.equity, rates, INITIAL_CAPITAL)
    summary = asdict(measures)
    summary["max_drawdown_end"] = measures.max_drawdown_end.strftime("%Y-%m-%d")
    returns = calendar_returns(result.equity)
    summary.update(
        final_equity=float(result.equity.iloc[-1]),
        final_weights=result.final_weights,
        total_cost=sum(event.cost for event in result.rebalances),
        rebalance_count=len(result.rebalances) - 1,
        negative_years=int((returns < 0.0).sum()),
        worst_year=int(str(returns.idxmin())),
        worst_year_return=float(returns.min()),
        returns_2008=float(returns[returns.index == 2008].iloc[0]),
        returns_2022=float(returns[returns.index == 2022].iloc[0]),
    )
    return summary


def sub_periods(result: SimulationResult, rates: pd.Series) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for name, first, last in SUB_PERIODS:
        part = result.equity.loc[first:last]
        window = measure(part, rates, float(part.iloc[0]))
        output[name] = {"cagr": window.cagr, "sharpe": window.sharpe, "max_drawdown": window.max_drawdown}
    part = result.equity.loc[:BEFORE_LATE_RALLY]
    window = measure(part, rates, INITIAL_CAPITAL)
    output["2005-2023"] = {"cagr": window.cagr, "sharpe": window.sharpe, "max_drawdown": window.max_drawdown}
    return output


def main() -> None:
    prices, rates, stitch_check = load_market()
    if prices.iloc[0].isna().any():
        raise RuntimeError("an asset has no price on the first day")

    cases = {
        "static_50_30_20": simulate(prices, PORTFOLIO),
        "no_rebalancing": simulate(prices, PORTFOLIO, rebalance=False),
        "equity_only": simulate(prices, EQUITY_ONLY),
        "no_gold_62_5_37_5": simulate(prices, NO_GOLD),
    }
    t_bill = INITIAL_CAPITAL * (1.0 + rates.shift(1).fillna(0.0) / TRADING_DAYS_PER_YEAR).cumprod()
    days = (END - START).days
    assets = prices.ffill()
    static = cases["static_50_30_20"]
    summary: dict[str, Any] = {
        "start": START.strftime("%Y-%m-%d"),
        "end": END.strftime("%Y-%m-%d"),
        "missing_days": {str(k): int(v) for k, v in prices.isna().sum().items()},
        "stitch_check": stitch_check,
        "cases": {name: describe(result, rates) for name, result in cases.items()},
        "sub_periods": {name: sub_periods(result, rates) for name, result in cases.items()},
        "t_bill_cagr": float((t_bill.iloc[-1] / INITIAL_CAPITAL) ** (365.25 / days) - 1.0),
        "asset_cagr": {
            str(asset): float((assets[asset].iloc[-1] / assets[asset].iloc[0]) ** (365.25 / days) - 1.0)
            for asset in assets.columns
        },
        "asset_correlation_daily": assets.pct_change().corr().round(3).to_dict(),
        "calendar_returns": {
            name: {str(k): float(v) for k, v in calendar_returns(result.equity).items()}
            for name, result in cases.items()
        },
        "rebalances": [
            {
                "date": event.time.strftime("%Y-%m-%d"),
                "weights_before": event.weights_before,
                "max_deviation": event.max_deviation,
                "turnover": event.turnover,
                "cost": event.cost,
            }
            for event in static.rebalances[1:]
        ],
    }
    deviations = np.array([event.max_deviation for event in static.rebalances[1:]])
    summary["rebalance_stats"] = {
        "mean_max_deviation": float(deviations.mean()),
        "largest_max_deviation": float(deviations.max()),
        "years_over_5_points": int((deviations > 0.05).sum()),
        "mean_turnover": float(np.mean([event.turnover for event in static.rebalances[1:]])),
    }
    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({k: summary[k] for k in ("start", "end", "missing_days", "stitch_check", "t_bill_cagr", "asset_cagr", "asset_correlation_daily", "rebalance_stats")}, indent=1))
    for name, case in summary["cases"].items():
        print(name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in case.items()})
    print(json.dumps(summary["sub_periods"], indent=0))
    for row in summary["rebalances"]:
        print(row["date"], {k: round(v, 3) for k, v in row["weights_before"].items()}, round(row["max_deviation"], 3), round(row["turnover"], 3), round(row["cost"], 2))
    print({k: round(v, 3) for k, v in summary["calendar_returns"]["static_50_30_20"].items()})


if __name__ == "__main__":
    main()
