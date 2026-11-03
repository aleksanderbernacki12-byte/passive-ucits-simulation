"""Frozen review of the fixed 50/30/20 portfolio, its benchmarks and ISK tax. It has no order path."""

import json
import tomllib
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.backtesting.costs import CostModel
from quant_research.backtesting.engine import BacktestConfig, BacktestResult, run_backtest
from quant_research.data.market import Market
from quant_research.reporting.attribution import pnl_by_instrument
from quant_research.reporting.capital import contribution_cost, money_weighted_return, savings_against_edge, whole_share_error
from quant_research.reporting.downside import downside_measures, monthly_returns, without_best_years, yearly_returns
from quant_research.reporting.report_portfolio import write_portfolio_report
from quant_research.reporting.metrics import cagr_from_capital
from quant_research.research import _cost_model, _full_market, _measure as _frozen_measure, _monthly_excess, _period_metrics, _split
from quant_research.research_b import _window_return, load_strategy_b, with_strategy_b_instruments
from quant_research.strategies.base import StaticWeights
from quant_research.tax.isk import IskAccount, load_tax_rules
from quant_research.tax.scenarios import project_account
from quant_research.validation.experiments import ExperimentRegistry, file_digest
from quant_research.validation.robustness import (
    advantage_verdict,
    frozen_fx,
    gold_dependence,
    presample_passes,
    static_mix_path,
    structure_verdict,
)
from quant_research.validation.statistics import block_bootstrap_sharpe_difference

REPORT_NAME = "portfolio_robustness"
DAYS_PER_YEAR = 365.25
MARKET_DATA_SEK_PER_YEAR = 16.25 * 12 * 11.0
RISKLESS_VOLATILITY = 0.001
ADVANTAGE_BENCHMARKS = ("global_equity", "stock_bond_60_40")


def _measure(result: BacktestResult, market: Market, benchmark: pd.Series | None) -> dict[str, float]:
    """As for the frozen strategies, but CAGR counts from the capital put in, and a riskless path has no Sharpe."""
    metrics = _frozen_measure(result, market, benchmark)
    metrics["cagr_from_first_close"] = metrics["cagr"]
    metrics["cagr"] = cagr_from_capital(result.equity, result.initial_capital)
    if metrics["annual_volatility"] < RISKLESS_VOLATILITY or metrics["orders"] == 0.0:
        metrics["sharpe"] = metrics["sortino"] = metrics["excess_t_value"] = 0.0
    return metrics


def load_robustness(folder: Path) -> dict[str, Any]:
    return tomllib.loads((folder / "portfolio_robustness.toml").read_text())


def _presample_prices(folder: Path, settings: dict[str, Any]) -> tuple[pd.DataFrame, pd.Series]:
    """US-listed funds converted to SEK, cut at the end of the window before anything is calculated."""
    window = settings["presample"]
    last = pd.Timestamp(window["last"])
    names = [*window["equity"], window["bond"], window["gold"]]

    def series(path: Path) -> pd.Series:
        frame = pd.read_csv(path, index_col=0, parse_dates=True)
        return frame.iloc[:, 0].loc[pd.Timestamp(window["first"]) - pd.Timedelta(days=10) : last].dropna()

    usd_sek = series(folder / "ucits" / "USDSEK.csv")
    bill = series(folder / "ucits" / "SSVX3M.csv") / 100.0
    prices = pd.DataFrame({name: series(folder / f"{name}.csv") for name in names}).dropna()
    prices = prices.mul(usd_sek.reindex(prices.index, method="ffill"), axis=0).loc[pd.Timestamp(window["first"]) :]
    prices["EQUITY"] = sum(share * prices[name] / float(prices[name].iloc[0]) for name, share in window["equity"].items())
    return prices, bill.reindex(prices.index, method="ffill")


def _path_figures(path: pd.Series, bill: pd.Series) -> dict[str, float]:
    days = (path.index[-1] - path.index[0]).days
    cagr = float(path.iloc[-1] / path.iloc[0]) ** (DAYS_PER_YEAR / days) - 1.0
    daily = path.pct_change().dropna()
    gaps = np.diff(pd.DatetimeIndex(path.index).to_numpy()).astype("timedelta64[D]").astype(float)
    excess = daily.to_numpy(float) - bill.to_numpy(float)[:-1] * gaps / 365.0
    return {
        "cagr": cagr,
        "sharpe": float(excess.mean() / excess.std(ddof=1) * np.sqrt(252.0)),
        "max_drawdown": float((1.0 - path / path.cummax()).max()),
        "annual_volatility": float(daily.std(ddof=1) * np.sqrt(252.0)),
        "bill_cagr": float(np.prod(1.0 + bill.to_numpy(float)[:-1] * gaps / 365.0) ** (DAYS_PER_YEAR / days) - 1.0),
    }


def _presample(folder: Path, settings: dict[str, Any]) -> dict[str, Any]:
    prices, bill = _presample_prices(folder, settings)
    window = settings["presample"]
    bond, gold = window["bond"], window["gold"]
    cost = float(window["cost_per_side"])
    mixes = {
        "candidate": {"EQUITY": 0.5, bond: 0.3, gold: 0.2},
        "gold_pro_rata": {"EQUITY": 0.625, bond: 0.375},
        "stock_bond_60_40": {"EQUITY": 0.6, bond: 0.4},
        "global_equity": {"EQUITY": 1.0},
    }
    found = {name: _path_figures(static_mix_path(prices, mix, cost), bill) for name, mix in mixes.items()}
    found["first_session"] = str(pd.Timestamp(prices.index[0]).date())  # type: ignore[assignment]
    found["last_session"] = str(pd.Timestamp(prices.index[-1]).date())  # type: ignore[assignment]
    return found


def _cross_source(folder: Path, research: Market, settings: dict[str, Any]) -> dict[str, dict[str, float]]:
    """Monthly SEK returns of the UCITS data against US-listed funds of the same exposure, in the research period only."""
    last = research.calendar[-1]
    first = pd.Timestamp("2011-01-01")

    def load(name: str) -> pd.Series:
        frame = pd.read_csv(folder / f"{name}.csv", index_col=0, parse_dates=True)
        return frame.iloc[:, 0].loc[first - pd.Timedelta(days=40) : last].dropna()

    usd = load("ucits/USDSEK")
    shares = settings["presample"]["equity"]
    equity = sum(share * load(name) / float(load(name).iloc[0]) for name, share in shares.items())
    assert isinstance(equity, pd.Series)
    pairs = {"WORLD": equity, "GOLD": load(settings["presample"]["gold"])}
    found: dict[str, dict[str, float]] = {}
    for name, proxy in pairs.items():
        column = research.column(name)
        own = pd.Series(research.adjusted[:, column] * research.fx[:, column], index=research.calendar).dropna().loc[first - pd.Timedelta(days=40) :]
        in_sek = proxy.mul(usd.reindex(proxy.index, method="ffill")).dropna()
        one, two = monthly_returns(own), monthly_returns(in_sek)
        joined = pd.DataFrame({"own": one, "proxy": two}).dropna()
        found[name] = {
            "months": float(len(joined)),
            "correlation": float(joined["own"].corr(joined["proxy"])),
            "annual_difference": float((joined["own"] - joined["proxy"]).mean() * 12.0),
            "annual_tracking": float((joined["own"] - joined["proxy"]).std(ddof=1) * np.sqrt(12.0)),
        }
    return found


def run_portfolio_review(
    folder: Path,
    config: dict[str, Any],
    settings: dict[str, Any],
    tax_path: Path,
    strategy_b_summary: dict[str, Any] | None,
    presample_folder: Path,
    output: Path,
    label: str = "REAL MARKET DATA",
) -> dict[str, Any]:
    b_settings = load_strategy_b(Path(__file__).resolve().parents[2] / "config")
    merged = with_strategy_b_instruments(config, b_settings)
    market, snapshot_id = _full_market(folder, merged)
    split = _split(config)
    research = split.research_market(market)
    account = config["research"]["account"]
    profile = settings["profile"]
    costs = _cost_model(config, profile, "ibkr_profiles")
    capital = float(settings["capital_sek"])
    rules = load_tax_rules(tax_path)
    registry = ExperimentRegistry(output / "experiments" / "registry.jsonl")
    code_digest = file_digest(list(Path(__file__).resolve().parent.rglob("*.py")))
    base = BacktestConfig(
        capital,
        costs,
        rebalance_band=float(settings["rebalance_band"]),
        min_order_value=float(account["min_order_value_sek"]),
        max_volume_share=float(account["max_volume_share"]),
        start=split.research_start,
        decision_months=frozenset(int(month) for month in settings["decision_months"]),
    )

    def run(name: str, weights: dict[str, float], run_market: Market | None = None, **changes: Any) -> BacktestResult:
        source = research if run_market is None else run_market
        held = [key for key, value in weights.items() if value > 0.0]
        chosen = source.select(held) if held else source.select([source.instruments[0].instrument_id])
        strategy = StaticWeights({key: weights[key] for key in held}, name)
        result = run_backtest(chosen, strategy, replace(base, **changes))
        registry.record(f"p_{name}", {"weights": weights, **{key: str(value) for key, value in changes.items()}}, snapshot_id, _measure(result, source, None), "completed", code_digest=code_digest)
        return result

    candidate_weights = {key: float(value) for key, value in settings["candidate"]["weights"].items()}
    benchmark_weights = {name: {key: float(value) for key, value in row.items()} for name, row in settings["benchmarks"].items()}
    candidate = run("candidate", candidate_weights)
    bill_run = run("sek_bill", {}, cash_earns_rate=True)
    runs: dict[str, BacktestResult] = {"candidate": candidate, "sek_bill": bill_run}
    for name, weights in benchmark_weights.items():
        runs[name] = run(name, weights, cash_earns_rate="sek_bill" in name)
    world_volatility = _measure(runs["global_equity"], research, None)["annual_volatility"]
    candidate_volatility = _measure(candidate, research, None)["annual_volatility"]
    matched_share = min(1.0, candidate_volatility / world_volatility)
    runs["equity_bill_same_volatility"] = run("equity_bill_same_volatility", {"WORLD": matched_share}, cash_earns_rate=True)
    measured = {name: {**_measure(result, research, None), **downside_measures(result.equity, runs["global_equity"].equity)} for name, result in runs.items()}
    periods = {
        name: {
            "train": _period_metrics(result, research, split.research_start, split.train_end),
            "validation": _period_metrics(result, research, split.train_end, split.validation_end),
        }
        for name, result in runs.items()
    }
    years = {name: yearly_returns(result.equity) for name, result in runs.items()}
    without_best = {name: {"one": without_best_years(row, 1), "two": without_best_years(row, 2)} for name, row in years.items()}

    candidate_monthly = _monthly_excess(candidate, research)
    comparisons: dict[str, dict[str, float]] = {}
    for name in ("global_equity", "stock_bond_60_40", "stock_sek_bill_60_40", "equal_thirds", "equity_bill_same_volatility"):
        other = runs[name]
        alpha = _measure(candidate, research, other.equity)
        low, high = block_bootstrap_sharpe_difference(candidate_monthly, _monthly_excess(other, research))
        comparisons[name] = {
            "alpha_annual": alpha["alpha_annual"],
            "alpha_t": alpha["alpha_t_value"],
            "beta": alpha["beta"],
            "bootstrap_low": low,
            "bootstrap_high": high,
            "train_sharpe_difference": periods["candidate"]["train"]["sharpe"] - periods[name]["train"]["sharpe"],
            "validation_sharpe_difference": periods["candidate"]["validation"]["sharpe"] - periods[name]["validation"]["sharpe"],
            "cagr_difference": measured["candidate"]["cagr"] - measured[name]["cagr"],
        }

    grid_settings = settings["weight_grid"]
    grid: list[dict[str, float]] = []
    for equity_share in grid_settings["equity"]:
        for gold_share in grid_settings["gold"]:
            bond_share = round(1.0 - float(equity_share) - float(gold_share), 4)
            weights = {grid_settings["equity_instrument"]: float(equity_share), grid_settings["bond_instrument"]: bond_share, grid_settings["gold_instrument"]: float(gold_share)}
            row = _measure(run("grid", weights), research, None)
            grid.append({"equity": float(equity_share), "gold": float(gold_share), "bond": bond_share, **row})
    candidate_row = next(row for row in grid if row["equity"] == 0.5 and row["gold"] == 0.2)
    neighbours = [row for row in grid if (abs(row["equity"] - 0.5) < 0.101 and row["gold"] == 0.2 and row["equity"] != 0.5) or (abs(row["gold"] - 0.2) < 0.101 and row["equity"] == 0.5 and row["gold"] != 0.2)]
    verdict_limits = settings["verdict"]
    neighbour_ok = all(
        abs(row["sharpe"] - candidate_row["sharpe"]) <= float(verdict_limits["neighbour_max_sharpe_change"])
        and abs(row["cagr"] - candidate_row["cagr"]) <= float(verdict_limits["neighbour_max_cagr_change"])
        for row in neighbours
    )

    swaps: dict[str, dict[str, float]] = {}
    for name, row in settings["instrument_swaps"].items():
        weights = {key: float(value) for key, value in row.items()}
        swaps[name] = _measure(run(f"swap_{name}", weights, cash_earns_rate="sek_bill" in name), research, None)
    within = sum(measured["candidate"]["sharpe"] - row["sharpe"] <= float(verdict_limits["swap_max_sharpe_drop"]) for row in swaps.values()) / len(swaps)
    swaps_ok = within >= float(verdict_limits["swap_min_share_within"])

    gold_rows: dict[str, dict[str, float]] = {}
    for name, row in settings["gold_counterfactuals"].items():
        weights = {key: float(value) for key, value in row.items()}
        gold_rows[name] = _measure(run(f"gold_{name}", weights, cash_earns_rate="sek_bill" in name), research, None)
    excess = measured["candidate"]["annual_excess_return"]
    sharpe_drop = measured["candidate"]["sharpe"] - gold_rows["pro_rata"]["sharpe"]
    lost_share = (excess - gold_rows["to_sek_bill"]["annual_excess_return"]) / excess if excess > 0.0 else 1.0
    dependent = gold_dependence(sharpe_drop, lost_share, float(verdict_limits["gold_max_sharpe_drop"]), float(verdict_limits["gold_max_excess_share"]))
    attribution = pnl_by_instrument(candidate, research.select(list(candidate_weights)), costs)

    def asset_figures(name: str, first: pd.Timestamp, last: pd.Timestamp) -> dict[str, float]:
        column = research.column(name)
        in_sek = pd.Series(research.adjusted[:, column] * research.fx[:, column], index=research.calendar).dropna().loc[first:last]
        local = pd.Series(research.adjusted[:, column], index=research.calendar).dropna().loc[first:last]
        span = (in_sek.index[-1] - in_sek.index[0]).days
        return {
            "cagr_sek": float(in_sek.iloc[-1] / in_sek.iloc[0]) ** (DAYS_PER_YEAR / span) - 1.0,
            "cagr_eur": float(local.iloc[-1] / local.iloc[0]) ** (DAYS_PER_YEAR / span) - 1.0,
            "max_drawdown_sek": float((1.0 - in_sek / in_sek.cummax()).max()),
            "volatility_sek": float(in_sek.pct_change().std(ddof=1) * np.sqrt(252.0)),
        }

    subperiods = [(pd.Timestamp(a), pd.Timestamp(b)) for a, b in settings["regimes"]["subperiods"]]
    assets = {
        name: {"whole": asset_figures(name, split.research_start, research.calendar[-1]), **{f"{a.year}-{b.year}": asset_figures(name, a, b) for a, b in subperiods}}
        for name in candidate_weights
    }

    fixed = frozen_fx(research, split.research_start)
    currency = {
        name: {"actual_cagr": measured[name]["cagr"], "frozen_cagr": _measure(run(f"frozen_fx_{name}", weights, fixed), fixed, None)["cagr"]}
        for name, weights in {"candidate": candidate_weights, "global_equity": benchmark_weights["global_equity"], "stock_bond_60_40": benchmark_weights["stock_bond_60_40"]}.items()
    }
    fx_series = pd.Series(research.fx[:, research.column("WORLD")], index=research.calendar).ffill()
    first_fx, last_fx = float(fx_series.loc[split.research_start :].iloc[0]), float(fx_series.iloc[-1])
    span_years = (research.calendar[-1] - split.research_start).days / DAYS_PER_YEAR
    fx_monthly = monthly_returns(fx_series.loc[split.research_start :])
    usd_series = pd.read_csv(presample_folder / "ucits" / "USDSEK.csv", index_col=0, parse_dates=True).iloc[:, 0].loc[split.research_start : research.calendar[-1]].dropna()

    rebalance: dict[str, dict[str, float]] = {}
    for name, row in settings["rebalancing"].items():
        rebalance[name] = _measure(run(f"rebalance_{name}", candidate_weights, decision_months=frozenset(int(month) for month in row["months"]), rebalance_band=float(row["band"])), research, None)

    sensitivity = settings["sensitivity"]
    cost_rows = [{"multiplier": float(mult), **_measure(run("cost", candidate_weights, costs=costs.scaled(float(mult))), research, None)} for mult in sensitivity["cost_multipliers"]]
    capital_rows = [{"capital": float(amount), **_measure(run("capital", candidate_weights, initial_capital=float(amount)), research, None)} for amount in sensitivity["capitals_sek"]]
    profile_rows = {name: _measure(run("profile", candidate_weights, costs=_cost_model(config, name, "ibkr_profiles")), research, None) for name in sensitivity["profiles"]}

    start_rows: list[dict[str, float]] = []
    for year in sensitivity["start_years"]:
        start = pd.Timestamp(int(year), 12, 1)
        start_row: dict[str, float] = {"year": float(year)}
        for name, weights, earning in (("candidate", candidate_weights, False), ("global_equity", benchmark_weights["global_equity"], False), ("stock_bond_60_40", benchmark_weights["stock_bond_60_40"], False), ("sek_bill", {}, True)):
            found = _measure(run(f"start_{name}", weights, start=start, cash_earns_rate=earning), research, None)
            start_row[f"{name}_cagr"], start_row[f"{name}_sharpe"], start_row[f"{name}_drawdown"] = found["cagr"], found["sharpe"], found["max_drawdown"]
        start_rows.append(start_row)
    starts_ok = all(row["candidate_cagr"] > row["sek_bill_cagr"] for row in start_rows) and (
        sum(row["candidate_sharpe"] > float(verdict_limits["start_min_share_sharpe_over"]) for row in start_rows) / len(start_rows) >= float(verdict_limits["start_share_required"])
    )

    months = int(sensitivity["rolling_years"]) * 12
    monthly_frame = pd.DataFrame({name: monthly_returns(runs[name].equity) for name in ("candidate", "global_equity", "stock_bond_60_40", "sek_bill")}).dropna()
    rolling = ((1.0 + monthly_frame).rolling(months).apply(np.prod, raw=True).dropna() ** (12.0 / months)) - 1.0
    rolling_summary = {
        "windows": float(len(rolling)),
        "candidate_min": float(rolling["candidate"].min()),
        "candidate_max": float(rolling["candidate"].max()),
        "share_over_bill": float((rolling["candidate"] > rolling["sek_bill"]).mean()),
        "share_over_world": float((rolling["candidate"] > rolling["global_equity"]).mean()),
        "share_over_60_40": float((rolling["candidate"] > rolling["stock_bond_60_40"]).mean()),
    }

    world_col, gold_col = research.column("WORLD"), research.column("GOLD")
    gold_series = pd.Series(research.adjusted[:, gold_col] * research.fx[:, gold_col], index=research.calendar).ffill()
    bill_series = pd.Series(research.rates, index=research.calendar).ffill()
    month_index = monthly_frame.index
    rate_change = bill_series.groupby(pd.DatetimeIndex(bill_series.index).to_period("M")).last().diff(12).shift(1).reindex(month_index)
    states = {
        "equity_up": monthly_frame["global_equity"] >= 0.0,
        "equity_down": monthly_frame["global_equity"] < 0.0,
        "gold_up": monthly_returns(gold_series).reindex(month_index) >= 0.0,
        "gold_down": monthly_returns(gold_series).reindex(month_index) < 0.0,
        "krona_weakening": fx_monthly.reindex(month_index) >= 0.0,
        "krona_strengthening": fx_monthly.reindex(month_index) < 0.0,
        "rates_rising": rate_change > 0.0,
        "rates_falling": rate_change <= 0.0,
    }
    regimes = {
        state: {"months": float(mask.sum()), **{name: float(monthly_frame[name][mask].mean() * 12.0) for name in ("candidate", "global_equity", "stock_bond_60_40")}}
        for state, mask in states.items()
    }
    stress = {
        name: {key: _window_return(runs[key].equity, pd.Timestamp(first), pd.Timestamp(last)) for key in ("candidate", "global_equity", "stock_bond_60_40", "equal_thirds")}
        for name, (first, last) in settings["regimes"]["stress"].items()
    }
    sub_rows = [
        {"first": str(a.date()), "last": str(b.date()), **{name: _window_return(runs[name].equity, a, b) for name in ("candidate", "global_equity", "stock_bond_60_40", "sek_bill")}}
        for a, b in subperiods
    ]
    correlation_columns = pd.DataFrame(
        {
            "WORLD": monthly_returns(pd.Series(research.adjusted[:, world_col] * research.fx[:, world_col], index=research.calendar).ffill()),
            "EURO_GOVT": monthly_returns(pd.Series(research.adjusted[:, research.column("EURO_GOVT")] * research.fx[:, research.column("EURO_GOVT")], index=research.calendar).ffill()),
            "GOLD": monthly_returns(gold_series),
            "EURSEK": monthly_returns(fx_series),
        }
    ).loc[split.research_start :]
    correlation = {name: {other: float(value) for other, value in row.items()} for name, row in correlation_columns.corr().to_dict().items()}

    close_market = replace(research, open=np.where(np.isnan(research.close), research.open, research.close))
    data_checks = {
        "filled_at_close": _measure(run("filled_at_close", candidate_weights, close_market), close_market, None),
        "cross_source": _cross_source(presample_folder, research, settings),
        "euro_govt_zero_volume_share": float((np.nan_to_num(research.volume[:, research.column("EURO_GOVT")][research.calendar >= split.research_start]) == 0.0).mean()),
        "candidate_rejected_orders": float(len(candidate.rejections)),
    }
    presample = _presample(presample_folder, settings)
    presample_ok = presample_passes(presample["candidate"], presample["global_equity"])
    checks = {"neighbours": neighbour_ok, "instruments": swaps_ok, "starts": starts_ok, "presample": presample_ok}
    advantage_inputs = {name: comparisons[name] for name in ADVANTAGE_BENCHMARKS}

    tax_cases = {"candidate": candidate_weights, **benchmark_weights, "sek_bill": {}}
    bill_daily = pd.Series(research.rates, index=research.calendar).ffill().fillna(0.0)

    def taxed(name: str, weights: dict[str, float], amount: float) -> dict[str, Any]:
        earning = name in ("sek_bill", "stock_sek_bill_60_40")
        outside = IskAccount(rules, deduct_tax=False)
        inside = IskAccount(rules, deduct_tax=True)
        external = run(f"tax_external_{name}", weights, initial_capital=amount, account_flows=outside, cash_earns_rate=earning)
        deducted = run(f"tax_deducted_{name}", weights, initial_capital=amount, account_flows=inside, cash_earns_rate=earning)
        span = (external.equity.index[-1] - external.equity.index[0]).days / DAYS_PER_YEAR
        dates = pd.DatetimeIndex(external.equity.index)
        growth = 0.0
        for year, tax in outside.tax_paid.items():
            due = pd.Timestamp(year + 1, rules.payment_month, rules.payment_day)
            held = bill_daily.loc[due:]
            growth += tax * float(np.prod(1.0 + held.to_numpy(float)[:-1] * np.diff(pd.DatetimeIndex(held.index).to_numpy()).astype("timedelta64[D]").astype(float) / 365.0))
        accrued_outside, accrued_inside = outside.accrued_tax(), inside.accrued_tax()
        external_net = float(external.equity.iloc[-1]) - growth - accrued_outside
        deducted_net = float(deducted.equity.iloc[-1]) - accrued_inside
        return {
            "capital": amount,
            "pre_tax_final": float(external.equity.iloc[-1]),
            "pre_tax_cagr": (float(external.equity.iloc[-1]) / amount) ** (1.0 / span) - 1.0,
            "external_tax_nominal": sum(outside.tax_paid.values()) + accrued_outside,
            "external_tax_with_lost_interest": growth + accrued_outside,
            "external_net_final": external_net,
            "external_net_cagr": (external_net / amount) ** (1.0 / span) - 1.0,
            "deducted_tax_nominal": sum(inside.tax_paid.values()) + accrued_inside,
            "deducted_final_after_accrued": deducted_net,
            "deducted_cagr": (deducted_net / amount) ** (1.0 / span) - 1.0,
            "deducted_extra_orders": float(len(deducted.fills) - len(external.fills)),
            "deducted_trading_costs": deducted.total_costs + deducted.total_implicit_costs,
            "external_trading_costs": external.total_costs + external.total_implicit_costs,
            "unpaid": deducted.unpaid_withdrawals,
            "tax_by_year": {int(year): tax for year, tax in outside.tax_paid.items()} | {2022: accrued_outside},
            "capital_base_by_year": {int(year): base for year, base in outside.capital_bases.items()},
            "first_session": str(dates[0].date()),
        }

    taxes = {name: {f"{amount:.0f}": taxed(name, weights, float(amount)) for amount in sensitivity["capitals_sek"][1:]} for name, weights in tax_cases.items()}

    scenario_settings = tomllib.loads(tax_path.read_text())["scenarios"]
    scenarios: list[dict[str, float]] = []
    for start_capital in scenario_settings["capitals_sek"]:
        for saving in scenario_settings["monthly_contributions_sek"]:
            for yearly in scenario_settings["annual_returns"]:
                for bond_rate in scenario_settings["statslaneranta"]:
                    for free in scenario_settings["free_amounts_sek"]:
                        for other in scenario_settings["other_savings_sek"]:
                            rows = project_account(float(start_capital), float(saving), float(yearly), max(float(bond_rate) + 0.01, 0.0125), float(free), float(other), int(scenario_settings["years"]), True)
                            scenarios.append(
                                {
                                    "capital": float(start_capital), "monthly": float(saving), "return": float(yearly), "statslaneranta": float(bond_rate), "free": float(free), "other": float(other),
                                    "first_year_tax": rows[0]["tax"], "first_year_share": rows[0]["tax_share"], "tax_total": sum(row["tax"] for row in rows), "end_value": rows[-1]["end_value"],
                                    "first_taxed_year": next((row["year"] for row in rows if row["tax"] > 0.0), 0.0),
                                }
                            )

    world_price = float(research.close[:, world_col][~np.isnan(research.close[:, world_col])][-1])
    last_prices = {
        item.instrument_id: float(pd.Series(research.close[:, column]).dropna().iloc[-1]) * float(pd.Series(research.fx[:, column]).dropna().iloc[-1])
        for column, item in enumerate(research.instruments)
    }
    universe = [row["id"] for row in b_settings["instruments"]]
    whole_shares = {
        f"{amount:.0f}": {
            "three_funds": whole_share_error(float(amount), candidate_weights, last_prices),
            "thirteen_funds_equal": whole_share_error(float(amount), {name: 1.0 / len(universe) for name in universe}, last_prices),
        }
        for amount in sensitivity["capitals_sek"]
    }
    per_order = _order_cost_example(costs, 11.0)
    contributions_table = [
        {"monthly": float(monthly), "months_between": float(gap), "one_fund": contribution_cost(float(monthly), gap, 1, per_order["commission"], per_order["variable"]), "three_funds": contribution_cost(float(monthly), gap, 3, per_order["commission"], per_order["variable"])}
        for monthly in (500, 1000, 2000, 5000)
        for gap in (1, 3, 12)
    ]
    saving_runs = {}
    calendar_months = pd.date_range("2011-01-01", "2022-12-01", freq="MS")
    for name, months_set in (("annual", {12}), ("quarterly", {3, 6, 9, 12})):
        flows = {pd.Timestamp(day): 2000.0 for day in calendar_months}
        saved = IskAccount(rules, deduct_tax=False, contributions=flows)
        result = run(f"saving_{name}", candidate_weights, account_flows=saved, decision_months=frozenset(months_set))
        everything = {split.research_start: capital, **flows}
        saving_runs[name] = {"final": float(result.equity.iloc[-1]), "paid_in": sum(everything.values()), "money_weighted": money_weighted_return(everything, float(result.equity.iloc[-1]), pd.Timestamp(result.equity.index[-1])), "costs": result.total_costs + result.total_implicit_costs, "orders": float(len(result.fills))}
    saving_table = [
        {"start": float(start), "monthly": float(monthly), **savings_against_edge(float(start), float(monthly), 0.05, 0.01, 10)}
        for start in (50_000.0, 100_000.0)
        for monthly in (0.0, 1000.0, 2000.0, 5000.0)
    ]
    edge_table = [{"capital": float(amount), **{f"edge_{int(edge * 1000)}": float(amount) * edge for edge in (0.005, 0.01, 0.02)}, "market_data_share": MARKET_DATA_SEK_PER_YEAR / float(amount)} for amount in (25_000.0, 50_000.0, 100_000.0, 300_000.0, 1_000_000.0)]

    summary: dict[str, Any] = {
        "label": label,
        "snapshot_id": snapshot_id,
        "code_digest": code_digest,
        "research_start": str(split.research_start.date()),
        "research_end": str(pd.Timestamp(research.calendar[-1]).date()),
        "holdout_used": False,
        "candidate_weights": candidate_weights,
        "matched_equity_share": matched_share,
        "measured": measured,
        "periods": periods,
        "years": years,
        "without_best_years": without_best,
        "comparisons": comparisons,
        "grid": grid,
        "neighbours": neighbours,
        "swaps": swaps,
        "swap_share_within": within,
        "gold": {
            "counterfactuals": gold_rows,
            "sharpe_drop": sharpe_drop,
            "lost_excess_share": lost_share,
            "dependent": dependent,
            "attribution": attribution,
            "total_gain": float(candidate.equity.iloc[-1]) - capital,
        },
        "assets": assets,
        "currency": currency,
        "fx": {"first": first_fx, "last": last_fx, "annual_change": (last_fx / first_fx) ** (1.0 / span_years) - 1.0, "correlation": correlation, "usd_first": float(usd_series.iloc[0]), "usd_last": float(usd_series.iloc[-1]), "usd_annual_change": (float(usd_series.iloc[-1]) / float(usd_series.iloc[0])) ** (1.0 / span_years) - 1.0},
        "rebalancing": rebalance,
        "costs": {"stress": cost_rows, "capital": capital_rows, "profiles": profile_rows},
        "starts": start_rows,
        "rolling": rolling_summary,
        "regimes": regimes,
        "stress": stress,
        "subperiods": sub_rows,
        "data_checks": data_checks,
        "presample": presample,
        "taxes": taxes,
        "tax_scenarios": scenarios,
        "capital": {
            "whole_shares": whole_shares,
            "order_example": per_order,
            "contributions": contributions_table,
            "saving_runs": saving_runs,
            "saving_against_edge": saving_table,
            "edge_value": edge_table,
            "market_data_sek_per_year": MARKET_DATA_SEK_PER_YEAR,
            "world_share_price_eur": world_price,
            "frozen_strategies": strategy_b_summary["measured"] if strategy_b_summary else {},
        },
        "verdict": {
            "checks": checks,
            "gold_dependent": dependent,
            "structure": structure_verdict(checks, dependent),
            "credible_advantage": advantage_verdict(advantage_inputs, float(verdict_limits["advantage_min_alpha_t"])),
        },
    }
    (output / "reports").mkdir(parents=True, exist_ok=True)
    (output / "reports" / f"{REPORT_NAME}.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    write_portfolio_report(summary, output / "reports" / f"{REPORT_NAME}.md")
    return summary


def _order_cost_example(costs: CostModel, eur_sek: float) -> dict[str, float]:
    """A typical small order in SEK, with the 15 bps spread used in the IBKR cost table."""
    return {"commission": costs.commission(0.0, eur_sek), "variable": costs.fx_rate_fee + costs.price_impact(15.0)}
