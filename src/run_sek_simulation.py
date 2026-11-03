"""Runs the portfolio in SEK on UCITS funds and on the USD proxies, and saves every report number."""

import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.data import common_days, load_riksbank, load_ucits_close, parse_rates, to_sek
from src.metrics import calendar_returns, measure, monthly_sharpe, monthly_volatility
from src.portfolio import INITIAL_CAPITAL, SimulationResult, simulate
from src.run_simulation import END, NO_GOLD, PORTFOLIO, EQUITY_ONLY, RESULTS_DIR, DATA_DIR, load_market

UCITS_DIR = DATA_DIR / "ucits"
MAIN_FUNDS = {"EQUITY": ("IQQW.DE", "EURSEK"), "BONDS": ("EXHA.DE", "EURSEK"), "GOLD": ("PHAU.L", "USDSEK")}
CORE_FUNDS = {"EQUITY": ("IWDA.AS", "EURSEK"), "BONDS": ("EUNH.DE", "EURSEK"), "GOLD": ("4GLD.DE", "EURSEK")}
MAIN_START = pd.Timestamp("2008-01-02")
CORE_START = pd.Timestamp("2009-11-13")
LONG_START = pd.Timestamp("2004-12-31")
HIGHER_COST = 0.0035
BEFORE_LATE_RALLY = pd.Timestamp("2023-12-29")


def fund_prices(funds: dict[str, tuple[str, str]], rates: dict[str, pd.Series], start: pd.Timestamp) -> pd.DataFrame:
    frame = pd.DataFrame(
        {asset: to_sek(load_ucits_close(UCITS_DIR / f"{ticker}.csv"), rates[currency]) for asset, (ticker, currency) in funds.items()}
    ).sort_index()
    return common_days(frame.loc[start:END])


def describe(result: SimulationResult, rates: pd.Series) -> dict[str, Any]:
    measures = measure(result.equity, rates, INITIAL_CAPITAL)
    # A run starting on the last day of a year has no return to report for that year.
    starts_at_year_end = pd.Timestamp(result.equity.index[0]).month == 12
    returns = calendar_returns(result.equity, None if starts_at_year_end else INITIAL_CAPITAL)
    by_year = {int(str(year)): float(value) for year, value in returns.items()}
    return {
        "start": pd.Timestamp(result.equity.index[0]).strftime("%Y-%m-%d"),
        "days": len(result.equity),
        "final_equity": float(result.equity.iloc[-1]),
        "total_return": measures.total_return,
        "cagr": measures.cagr,
        "volatility": monthly_volatility(result.equity),
        "sharpe": monthly_sharpe(result.equity, rates),
        "max_drawdown": measures.max_drawdown,
        "max_drawdown_end": measures.max_drawdown_end.strftime("%Y-%m-%d"),
        "longest_underwater_days": measures.longest_underwater_days,
        "negative_years": sum(value < 0.0 for value in by_year.values()),
        "total_cost": sum(event.cost for event in result.rebalances),
        "final_weights": result.final_weights,
        "calendar_returns": {str(year): value for year, value in by_year.items()},
    }


def cagr(series: pd.Series) -> float:
    clean = series.dropna()
    days = (pd.Timestamp(clean.index[-1]) - pd.Timestamp(clean.index[0])).days
    return float((float(clean.iloc[-1]) / float(clean.iloc[0])) ** (365.25 / days) - 1.0)


def main() -> None:
    fx = {name: load_riksbank(UCITS_DIR / f"{name}.csv") for name in ("USDSEK", "EURSEK")}
    sek_rate = load_riksbank(UCITS_DIR / "SSVX3M.csv") / 100.0

    usd_prices, _, _ = load_market()
    usd_rate = parse_rates(pd.read_csv(DATA_DIR / "DTB3.csv"), pd.DatetimeIndex(usd_prices.index))
    proxy_sek = pd.DataFrame({column: to_sek(usd_prices[column], fx["USDSEK"]) for column in usd_prices.columns})
    main_prices = fund_prices(MAIN_FUNDS, fx, MAIN_START)
    core_prices = fund_prices(CORE_FUNDS, fx, CORE_START)

    def proxy_case(prices: pd.DataFrame, rate: pd.Series, start: pd.Timestamp, weights: dict[str, float]) -> dict[str, Any]:
        return describe(simulate(prices.loc[start:], weights), rate)

    cases: dict[str, dict[str, Any]] = {
        "ucits_sek": describe(simulate(main_prices, PORTFOLIO), sek_rate),
        "ucits_sek_equity_only": describe(simulate(main_prices, EQUITY_ONLY), sek_rate),
        "ucits_sek_no_rebalancing": describe(simulate(main_prices, PORTFOLIO, rebalance=False), sek_rate),
        "ucits_sek_no_gold": describe(simulate(main_prices, NO_GOLD), sek_rate),
        "ucits_sek_higher_cost": describe(simulate(main_prices, PORTFOLIO, cost=HIGHER_COST), sek_rate),
        "core_sek": describe(simulate(core_prices, PORTFOLIO), sek_rate),
        "core_sek_equity_only": describe(simulate(core_prices, EQUITY_ONLY), sek_rate),
        "main_funds_from_core_start_sek": describe(simulate(main_prices.loc[CORE_START:], PORTFOLIO), sek_rate),
        "proxy_usd_2005": proxy_case(usd_prices, usd_rate, LONG_START, PORTFOLIO),
        "proxy_usd_2005_equity_only": proxy_case(usd_prices, usd_rate, LONG_START, EQUITY_ONLY),
        "proxy_sek_2005": proxy_case(proxy_sek, sek_rate, LONG_START, PORTFOLIO),
        "proxy_sek_2005_equity_only": proxy_case(proxy_sek, sek_rate, LONG_START, EQUITY_ONLY),
        "proxy_usd_2008": proxy_case(usd_prices, usd_rate, MAIN_START, PORTFOLIO),
        "proxy_usd_2008_equity_only": proxy_case(usd_prices, usd_rate, MAIN_START, EQUITY_ONLY),
        "proxy_sek_2008": proxy_case(proxy_sek, sek_rate, MAIN_START, PORTFOLIO),
    }

    main_result = simulate(main_prices, PORTFOLIO)
    before = main_result.equity.loc[:BEFORE_LATE_RALLY]
    before_measures = measure(before, sek_rate, INITIAL_CAPITAL)
    rebalances = [event for event in main_result.rebalances[1:]]
    summary: dict[str, Any] = {
        "end": END.strftime("%Y-%m-%d"),
        "cases": cases,
        "main_funds": MAIN_FUNDS,
        "core_funds": CORE_FUNDS,
        "ucits_sek_before_2024": {
            "cagr": before_measures.cagr,
            "sharpe": monthly_sharpe(before, sek_rate),
            "max_drawdown": before_measures.max_drawdown,
        },
        "asset_cagr_sek_main": {str(column): cagr(main_prices[column]) for column in main_prices.columns},
        "asset_cagr_sek_core": {str(column): cagr(core_prices[column]) for column in core_prices.columns},
        "currency_cagr": {
            name: {
                "2005": cagr(rate.loc[LONG_START:END]),
                "2008": cagr(rate.loc[MAIN_START:END]),
            }
            for name, rate in fx.items()
        },
        "sek_t_bill_cagr": {
            "2005": cagr((1.0 + sek_rate.loc[LONG_START:END] / 252.0).cumprod()),
            "2008": cagr((1.0 + sek_rate.loc[MAIN_START:END] / 252.0).cumprod()),
        },
        "rebalances": [
            {
                "date": event.time.strftime("%Y-%m-%d"),
                "max_deviation": event.max_deviation,
                "weights_before": event.weights_before,
                "cost": event.cost,
            }
            for event in rebalances
        ],
    }
    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / "sek_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    for name, case in cases.items():
        keys = ("start", "days", "final_equity", "total_return", "cagr", "volatility", "sharpe", "max_drawdown", "max_drawdown_end", "longest_underwater_days", "negative_years", "total_cost")
        print(name.ljust(32), {key: (round(case[key], 4) if isinstance(case[key], float) else case[key]) for key in keys})
        print(" " * 32, "weights", {k: round(v, 3) for k, v in case["final_weights"].items()}, "2008", round(case["calendar_returns"].get("2008", float("nan")), 3), "2022", round(case["calendar_returns"]["2022"], 3))
    print({k: summary[k] for k in ("ucits_sek_before_2024", "asset_cagr_sek_main", "asset_cagr_sek_core", "currency_cagr", "sek_t_bill_cagr")})
    print("rebalance dates", [row["date"] for row in summary["rebalances"]])
    print("deviation", [(row["date"][:4], round(row["max_deviation"], 3)) for row in summary["rebalances"] if row["max_deviation"] > 0.05])
    print({k: round(v, 3) for k, v in cases["ucits_sek"]["calendar_returns"].items()})


if __name__ == "__main__":
    main()
