"""Runs the SEK portfolio before and after ISK tax, with the old and the new bond holding."""

import json
from typing import Any

import pandas as pd

from src.bonds import chain_series, synthetic_bond_index
from src.data import common_days, load_riksbank, load_ucits_close, to_sek
from src.fetch_data import DATA_DIR
from src.fetch_netto_data import BOND_FUND, NETTO_DIR
from src.isk import IskTax, isk_rates
from src.metrics import monthly_sharpe
from src.portfolio import SimulationResult, simulate
from src.run_sek_simulation import cagr, describe
from src.run_simulation import END, EQUITY_ONLY, NO_GOLD, PORTFOLIO, RESULTS_DIR

UCITS_DIR = DATA_DIR / "ucits"
MAIN_START = pd.Timestamp("2008-01-02")
ACTUAL_ISK_START = pd.Timestamp("2012-01-02")
CORE_START = pd.Timestamp("2009-11-13")
BOND_FUND_START = pd.Timestamp("2016-09-02")
BOND_MATURITY = 5.0
BOND_FUND_FEE = 0.001
LARGE_ACCOUNT = 1_000_000.0
FREE_AMOUNTS = {2025: 150_000.0, 2026: 300_000.0}
CRISES = {
    "2008": ("2008-01-02", "2009-03-09"),
    "2020": ("2020-02-19", "2020-03-18"),
    "2022": ("2021-12-30", "2022-10-14"),
}


def fund_in_sek(ticker: str, rate: pd.Series) -> pd.Series:
    return to_sek(load_ucits_close(UCITS_DIR / f"{ticker}.csv"), rate)


def period_return(series: pd.Series, first: str, last: str) -> float:
    clean = series.dropna()
    ends = clean.reindex(clean.index.union(pd.to_datetime([first, last]))).ffill()
    return float(ends.loc[pd.Timestamp(last)]) / float(ends.loc[pd.Timestamp(first)]) - 1.0


def monthly_correlation(prices: pd.DataFrame) -> float:
    returns = prices.resample("ME").last().pct_change().dropna()
    return float(returns["EQUITY"].corr(returns["BONDS"]))


def fund_validation(fund: pd.Series, candidate: pd.Series) -> dict[str, float]:
    """How a constructed index compares with the real fund over the months they share."""
    both = pd.DataFrame({"index": candidate, "fund": fund}).dropna()
    months = both.resample("ME").last().pct_change().dropna()
    return {
        "monthly_correlation": float(months["index"].corr(months["fund"])),
        "index_cagr": cagr(both["index"]),
        "fund_cagr": cagr(both["fund"]),
        "index_volatility": float(months["index"].std()) * 12.0**0.5,
        "fund_volatility": float(months["fund"].std()) * 12.0**0.5,
    }


def main() -> None:
    fx = {name: load_riksbank(UCITS_DIR / f"{name}.csv") for name in ("USDSEK", "EURSEK")}
    t_bill = load_riksbank(UCITS_DIR / "SSVX3M.csv") / 100.0
    yields = load_riksbank(NETTO_DIR / "SE5Y.csv") / 100.0
    government = load_riksbank(NETTO_DIR / "SE10Y.csv") / 100.0
    fund = load_ucits_close(NETTO_DIR / f"{BOND_FUND}.csv").dropna()
    fund_series = fund.loc[BOND_FUND_START:]
    constructed = synthetic_bond_index(yields.dropna(), BOND_MATURITY, BOND_FUND_FEE)
    swedish_bonds = chain_series(constructed, fund_series, BOND_FUND_START)

    equity = fund_in_sek("IQQW.DE", fx["EURSEK"])
    old_bonds = fund_in_sek("EXHA.DE", fx["EURSEK"])
    gold = fund_in_sek("PHAU.L", fx["USDSEK"])
    core_equity = fund_in_sek("IWDA.AS", fx["EURSEK"])
    core_gold = fund_in_sek("4GLD.DE", fx["EURSEK"])

    def market(stock: pd.Series, bonds: pd.Series, metal: pd.Series, start: pd.Timestamp) -> pd.DataFrame:
        frame = pd.DataFrame({"EQUITY": stock, "BONDS": bonds, "GOLD": metal}).sort_index()
        return common_days(frame.loc[start:END])

    new_market = market(equity, swedish_bonds, gold, MAIN_START)
    old_market = market(equity, old_bonds, gold, MAIN_START)
    core_market = market(core_equity, swedish_bonds, core_gold, CORE_START)
    fund_market = market(equity, fund_series, gold, BOND_FUND_START)

    tax = IskTax(isk_rates(government, list(range(2008, 2027))))
    large_tax = IskTax(tax.rates, free_amounts=FREE_AMOUNTS)

    def net_case(result: SimulationResult) -> dict[str, Any]:
        summary = describe(result, t_bill)
        summary["total_tax"] = sum(payment.amount for payment in result.taxes)
        return summary

    new_after_2012 = new_market.loc[ACTUAL_ISK_START:]
    cases: dict[str, dict[str, Any]] = {
        "old_bonds_gross": net_case(simulate(old_market, PORTFOLIO)),
        "old_bonds_net": net_case(simulate(old_market, PORTFOLIO, tax=tax)),
        "new_bonds_gross": net_case(simulate(new_market, PORTFOLIO)),
        "new_bonds_net": net_case(simulate(new_market, PORTFOLIO, tax=tax)),
        "equity_only_gross": net_case(simulate(new_market, EQUITY_ONLY)),
        "equity_only_net": net_case(simulate(new_market, EQUITY_ONLY, tax=tax)),
        "new_bonds_no_gold_net": net_case(simulate(new_market, NO_GOLD, tax=tax)),
        "new_bonds_no_rebalancing_net": net_case(simulate(new_market, PORTFOLIO, rebalance=False, tax=tax)),
        "actual_isk_period_gross": net_case(simulate(new_after_2012, PORTFOLIO)),
        "actual_isk_period_net": net_case(simulate(new_after_2012, PORTFOLIO, tax=tax)),
        "equity_only_actual_isk_period_net": net_case(simulate(new_after_2012, EQUITY_ONLY, tax=tax)),
        "real_bond_fund_gross": net_case(simulate(fund_market, PORTFOLIO)),
        "real_bond_fund_net": net_case(simulate(fund_market, PORTFOLIO, tax=tax)),
        "core_funds_gross": net_case(simulate(core_market, PORTFOLIO)),
        "core_funds_net": net_case(simulate(core_market, PORTFOLIO, tax=tax)),
    }
    large = simulate(new_market, PORTFOLIO, tax=large_tax, initial=LARGE_ACCOUNT)
    no_free = simulate(new_market, PORTFOLIO, tax=tax, initial=LARGE_ACCOUNT)
    main_net = simulate(new_market, PORTFOLIO, tax=tax)
    before_2024 = main_net.equity.loc[: pd.Timestamp("2023-12-29")]

    summary: dict[str, Any] = {
        "end": END.strftime("%Y-%m-%d"),
        "cases": cases,
        "tax_by_year": [
            {"year": payment.year, "rate": payment.rate, "capital_base": payment.capital_base, "amount": payment.amount}
            for payment in main_net.taxes
        ],
        "large_account": {
            "final_with_free_amount": float(large.equity.iloc[-1]),
            "final_without_free_amount": float(no_free.equity.iloc[-1]),
            "tax_with_free_amount": sum(payment.amount for payment in large.taxes),
            "tax_without_free_amount": sum(payment.amount for payment in no_free.taxes),
        },
        "bond_cagr": {
            "swedish_chain": cagr(new_market["BONDS"]),
            "old_euro_in_sek": cagr(old_market["BONDS"]),
            "swedish_chain_since_fund": cagr(new_market.loc[BOND_FUND_START:, "BONDS"]),
            "old_euro_since_fund": cagr(old_market.loc[BOND_FUND_START:, "BONDS"]),
        },
        "crises": {
            name: {
                "swedish_bonds": period_return(new_market["BONDS"], first, last),
                "old_bonds": period_return(old_market["BONDS"], first, last),
                "equity": period_return(new_market["EQUITY"], first, last),
                "gold": period_return(new_market["GOLD"], first, last),
            }
            for name, (first, last) in CRISES.items()
        },
        "monthly_correlation_with_equity": {
            "swedish_bonds": monthly_correlation(new_market),
            "old_bonds": monthly_correlation(old_market),
        },
        "bond_index_validation": {
            name: fund_validation(
                fund,
                synthetic_bond_index((load_riksbank(NETTO_DIR / f"{name}.csv") / 100.0).dropna(), maturity, BOND_FUND_FEE),
            )
            for name, maturity in (("SE2Y", 2.0), ("SE5Y", 5.0), ("SE10Y", 10.0))
        },
        "net_before_2024": {
            "cagr": cagr(before_2024),
            "sharpe": monthly_sharpe(before_2024, t_bill),
        },
        "t_bill_cagr_2008": cagr((1.0 + t_bill.loc[MAIN_START:END] / 252.0).cumprod()),
    }
    (RESULTS_DIR / "netto_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    keys = ("start", "days", "final_equity", "cagr", "volatility", "sharpe", "max_drawdown", "max_drawdown_end", "longest_underwater_days", "negative_years", "total_cost", "total_tax")
    for name, case in cases.items():
        row = {key: (round(case[key], 4) if isinstance(case[key], float) else case[key]) for key in keys}
        years = case["calendar_returns"]
        print(name.ljust(34), row, "2008", round(years.get("2008", 9.0), 3), "2022", round(years["2022"], 3))
    print({key: summary[key] for key in ("large_account", "bond_cagr", "crises", "monthly_correlation_with_equity", "bond_index_validation", "net_before_2024", "t_bill_cagr_2008")})
    for row in summary["tax_by_year"]:
        print(row["year"], round(row["rate"] * 100, 3), round(row["capital_base"]), round(row["amount"], 1))


if __name__ == "__main__":
    main()
