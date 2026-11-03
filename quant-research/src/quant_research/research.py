"""Connects data, engine and validation into reproducible research runs. It has no order path."""

import json
import math
import tomllib
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.backtesting.costs import CostModel
from quant_research.backtesting.engine import BacktestConfig, BacktestResult, run_backtest
from quant_research.data.market import Instrument, Market, build_market
from quant_research.data.providers import PriceProvider, SeriesProvider
from quant_research.data.quality import QualityIssue, check_history
from quant_research.data.snapshot import load_snapshot, save_snapshot
from quant_research.reporting.cost_load import FrequencyCase, annual_load, write_cost_load_report
from quant_research.reporting.metrics import compute_metrics, excess_daily_returns, trade_statistics
from quant_research.reporting.report import write_baseline_report
from quant_research.strategies.base import StaticWeights, Strategy
from quant_research.strategies.trend import TimeSeriesMomentum
from quant_research.validation.experiments import ExperimentRegistry, file_digest
from quant_research.validation.gates import evaluate_gates
from quant_research.validation.splits import ResearchSplit
from quant_research.validation.statistics import block_bootstrap_sharpe_interval, deflated_sharpe_ratio

PERCENT = 100.0
BENCHMARK_INSTRUMENT = "WORLD"


def load_config(folder: Path) -> dict[str, Any]:
    return {name: tomllib.loads((folder / f"{name}.toml").read_text()) for name in ("research", "strategies")}


def _instruments(config: dict[str, Any]) -> list[Instrument]:
    return [
        Instrument(row["id"], row["ticker"], row["currency"], row["asset_class"], float(row["spread_bps"]))
        for row in config["research"]["instruments"]
    ]


def _split(config: dict[str, Any]) -> ResearchSplit:
    values = config["research"]["split"]
    return ResearchSplit(
        pd.Timestamp(values["research_start"]),
        pd.Timestamp(values["train_end"]),
        pd.Timestamp(values["validation_end"]),
        pd.Timestamp(values["holdout_end"]),
    )


def _cost_model(config: dict[str, Any], profile: str, table: str = "cost_profiles") -> CostModel:
    values = config["research"][table][profile]
    return CostModel(
        float(values["commission_rate"]),
        float(values["commission_minimum"]),
        float(values["fx_rate_fee"]),
        float(values["slippage_bps"]),
        commission_minimum_listing=float(values.get("commission_minimum_listing", 0.0)),
    )


def fetch_snapshot(
    config: dict[str, Any], root: Path, snapshot_id: str, prices: PriceProvider, series_source: SeriesProvider
) -> Path:
    data = config["research"]["data"]
    first, last = pd.Timestamp(data["first_date"], tz="UTC"), pd.Timestamp(data["last_date"], tz="UTC")
    histories = {row["id"]: prices.history(row["ticker"], first, last) for row in config["research"]["instruments"]}
    for row in config["research"]["instruments"]:
        if histories[row["id"]].currency != row["currency"]:
            raise ValueError(f"{row['id']} is listed in {histories[row['id']].currency}, not {row['currency']}")
    series = {name: series_source.series(code, first, last) for name, code in data["riksbank_series"].items()}
    series[data["cash_rate_series"]] = series[data["cash_rate_series"]] / PERCENT
    sources = {prices.name: prices.licence_note, series_source.name: series_source.licence_note}
    return save_snapshot(root, snapshot_id, histories, series, datetime.now(UTC).isoformat(), sources)


def quality_report(folder: Path, config: dict[str, Any]) -> dict[str, list[QualityIssue]]:
    snapshot = load_snapshot(folder)
    as_of = pd.Timestamp(config["research"]["data"]["as_of"])
    return {name: check_history(history, as_of) for name, history in snapshot.histories.items()}


def _full_market(folder: Path, config: dict[str, Any]) -> tuple[Market, str]:
    snapshot = load_snapshot(folder)
    data = config["research"]["data"]
    fx = {currency: snapshot.series[name] for currency, name in data["fx_series"].items()}
    market = build_market(_instruments(config), snapshot.histories, fx, snapshot.series[data["cash_rate_series"]])
    return market, snapshot.snapshot_id


def build_research_market(folder: Path, config: dict[str, Any]) -> Market:
    """Everything research code may see. The holdout is cut away before any strategy runs."""
    market, _ = _full_market(folder, config)
    return _split(config).research_market(market)


def _measure(result: BacktestResult, market: Market, benchmark: pd.Series | None) -> dict[str, float]:
    rates = pd.Series(market.rates, index=market.calendar)
    metrics = compute_metrics(result.equity, rates, result.exposure, benchmark)
    excess = excess_daily_returns(result.equity, rates)
    years = (pd.Timestamp(str(result.equity.index[-1])) - pd.Timestamp(str(result.equity.index[0]))).days / 365.25
    metrics["excess_t_value"] = (
        float(excess.mean()) / float(excess.std(ddof=1)) * math.sqrt(len(excess)) if float(excess.std(ddof=1)) > 0.0 else 0.0
    )
    metrics["annual_excess_return"] = float(excess.mean()) * 252.0
    metrics["final_equity"] = float(result.equity.iloc[-1])
    metrics.update(trade_statistics(result.round_trips, result.fills, float(result.equity.mean()), years))
    metrics["annual_cost_share"] = metrics["total_costs"] / float(result.equity.mean()) / years
    metrics["implicit_costs"] = result.total_implicit_costs
    metrics["all_in_annual_cost_share"] = (metrics["total_costs"] + metrics["implicit_costs"]) / float(result.equity.mean()) / years
    metrics["rejected_orders"] = float(len(result.rejections))
    metrics["dividends_received"] = result.dividends_received
    return metrics


def _period_metrics(result: BacktestResult, market: Market, first: pd.Timestamp, last: pd.Timestamp) -> dict[str, float]:
    rates = pd.Series(market.rates, index=market.calendar)
    equity = result.equity.loc[first:last]
    metrics = compute_metrics(equity, rates, result.exposure.loc[first:last])
    excess = excess_daily_returns(equity, rates)
    metrics["annual_excess_return"] = float(excess.mean()) * 252.0
    metrics["excess_t_value"] = float(excess.mean()) / float(excess.std(ddof=1)) * math.sqrt(len(excess))
    return metrics


def _monthly_excess(result: BacktestResult, market: Market) -> np.ndarray[Any, np.dtype[np.float64]]:
    excess = excess_daily_returns(result.equity, pd.Series(market.rates, index=market.calendar))
    grouped = (1.0 + excess).groupby(pd.DatetimeIndex(excess.index).to_period("M")).prod() - 1.0
    return grouped.to_numpy(float)


def _per_period_sharpe(values: np.ndarray[Any, np.dtype[np.float64]]) -> float:
    return float(values.mean()) / float(values.std(ddof=1))


def run_baseline_research(folder: Path, config: dict[str, Any], output: Path, label: str = "REAL MARKET DATA") -> dict[str, Any]:
    market, snapshot_id = _full_market(folder, config)
    split = _split(config)
    research = split.research_market(market)
    account = config["research"]["account"]
    settings = config["strategies"]["time_series_momentum"]
    baseline_values = settings["baseline"]
    base_costs = _cost_model(config, account["base_cost_profile"])
    capital = float(account["initial_capital_sek"])
    package = Path(__file__).resolve().parent
    code_digest = file_digest(list(package.rglob("*.py")))
    registry = ExperimentRegistry(output / "experiments" / "registry.jsonl")
    base_settings = BacktestConfig(
        capital,
        base_costs,
        rebalance_band=float(account["rebalance_band"]),
        min_order_value=float(account["min_order_value_sek"]),
        max_volume_share=float(account["max_volume_share"]),
        start=split.research_start,
    )

    def strategy(lookback: int, risk: float, use_signal: bool = True) -> TimeSeriesMomentum:
        return TimeSeriesMomentum(lookback, int(baseline_values["volatility_days"]), risk, float(baseline_values["max_weight"]), use_signal)

    def execute(name: str, chosen: Strategy, run_settings: BacktestConfig, parameters: dict[str, Any]) -> BacktestResult:
        try:
            result = run_backtest(research, chosen, run_settings)
        except Exception as error:
            registry.record(name, parameters, snapshot_id, {}, "failed", str(error), code_digest)
            raise
        return result

    lookback, risk = int(baseline_values["lookback_days"]), float(baseline_values["risk_per_asset"])
    baseline = execute("baseline", strategy(lookback, risk), base_settings, {"lookback": lookback, "risk": risk})
    no_signal = execute("no_signal", strategy(lookback, risk, use_signal=False), base_settings, {"lookback": lookback, "risk": risk})
    world = execute("world_only", StaticWeights({BENCHMARK_INSTRUMENT: 1.0}, "world_only"), base_settings, {})
    registry.record("baseline", baseline_values, snapshot_id, _measure(baseline, research, no_signal.equity), "completed", code_digest=code_digest)
    registry.record("no_signal", baseline_values, snapshot_id, _measure(no_signal, research, None), "completed", code_digest=code_digest)
    registry.record("world_only", {}, snapshot_id, _measure(world, research, None), "completed", code_digest=code_digest)

    grid_rows: list[dict[str, float]] = []
    trial_sharpes: list[float] = []
    for grid_lookback in settings["grid"]["lookback_days"]:
        for grid_risk in settings["grid"]["risk_per_asset"]:
            parameters = {"lookback": grid_lookback, "risk": grid_risk}
            result = execute("grid", strategy(int(grid_lookback), float(grid_risk)), base_settings, parameters)
            measured = _measure(result, research, None)
            registry.record("grid", parameters, snapshot_id, measured, "completed", code_digest=code_digest)
            grid_rows.append({"lookback": float(grid_lookback), "risk": float(grid_risk), **measured})
            trial_sharpes.append(_per_period_sharpe(_monthly_excess(result, research)))

    cost_rows: list[dict[str, float]] = []
    for multiplier in account["cost_multipliers"]:
        stressed = replace(base_settings, costs=base_costs.scaled(float(multiplier)))
        measured = _measure(execute("cost_stress", strategy(lookback, risk), stressed, {"multiplier": multiplier}), research, None)
        registry.record("cost_stress", {"multiplier": multiplier}, snapshot_id, measured, "completed", code_digest=code_digest)
        cost_rows.append({"multiplier": float(multiplier), **measured})

    capital_rows: list[dict[str, float]] = []
    for amount in [*account["capital_sensitivity_sek"]]:
        sized = replace(base_settings, initial_capital=float(amount))
        measured = _measure(execute("capital", strategy(lookback, risk), sized, {"capital": amount}), research, None)
        registry.record("capital", {"capital": amount}, snapshot_id, measured, "completed", code_digest=code_digest)
        capital_rows.append({"capital": float(amount), **measured})

    profile_rows: dict[str, dict[str, float]] = {}
    for profile in config["research"]["cost_profiles"]:
        priced = replace(base_settings, costs=_cost_model(config, profile))
        measured = _measure(execute("profile", strategy(lookback, risk), priced, {"profile": profile}), research, None)
        registry.record("profile", {"profile": profile}, snapshot_id, measured, "completed", code_digest=code_digest)
        profile_rows[profile] = measured

    earning = replace(base_settings, cash_earns_rate=True)
    with_interest = execute("cash_interest", strategy(lookback, risk), earning, {"cash_earns_rate": True})
    registry.record(
        "cash_interest", {"cash_earns_rate": True}, snapshot_id, _measure(with_interest, research, None), "completed", code_digest=code_digest
    )

    monthly = _monthly_excess(baseline, research)
    per_period = _per_period_sharpe(monthly)
    centred = monthly - monthly.mean()
    scale = float(centred.std(ddof=0))
    skewness = float(np.mean((centred / scale) ** 3))
    kurtosis = float(np.mean((centred / scale) ** 4))
    trials = len(trial_sharpes)
    deflated = deflated_sharpe_ratio(per_period, len(monthly), skewness, kurtosis, trials, float(np.var(trial_sharpes, ddof=1)))
    interval = block_bootstrap_sharpe_interval(monthly)

    metrics = _measure(baseline, research, no_signal.equity)
    train = _period_metrics(baseline, research, split.research_start, split.train_end)
    validation = _period_metrics(baseline, research, split.train_end, split.validation_end)
    stress_multiplier = float(config["research"]["gates"]["max_cost_multiplier_tested"])
    stress = next(row for row in cost_rows if row["multiplier"] == stress_multiplier)
    gate_values = {
        "excess_t_value": metrics["excess_t_value"],
        "alpha_t_value": metrics["alpha_t_value"],
        "max_drawdown": metrics["max_drawdown"],
        "deflated_sharpe": deflated,
        "annual_cost_share": metrics["annual_cost_share"],
        "positive_parameter_share": sum(row["annual_excess_return"] > 0.0 for row in grid_rows) / len(grid_rows),
        "excess_t_value_at_stress_cost": stress["excess_t_value"],
        "positive_excess_train": train["annual_excess_return"],
        "positive_excess_validation": validation["annual_excess_return"],
    }
    gates = evaluate_gates(gate_values, {key: float(value) for key, value in config["research"]["gates"].items()})

    summary: dict[str, Any] = {
        "label": label,
        "snapshot_id": snapshot_id,
        "code_digest": code_digest,
        "research_start": str(split.research_start.date()),
        "research_end": str(pd.Timestamp(research.calendar[-1]).date()),
        "holdout_used": False,
        "universe": {item.instrument_id: item.ticker for item in research.instruments},
        "baseline": {"parameters": baseline_values, "metrics": metrics},
        "no_signal": _measure(no_signal, research, None),
        "world_only": _measure(world, research, None),
        "t_bill_annual_excess_reference": 0.0,
        "train": train,
        "validation": validation,
        "grid": grid_rows,
        "cost_stress": cost_rows,
        "capital": capital_rows,
        "profiles": profile_rows,
        "cash_earning": _measure(with_interest, research, None),
        "statistics": {
            "monthly_observations": len(monthly),
            "trials": trials,
            "deflated_sharpe": deflated,
            "bootstrap_sharpe_90": list(interval),
            "skewness": skewness,
            "kurtosis": kurtosis,
        },
        "gate_values": gate_values,
        "gates": gates,
    }
    (output / "reports").mkdir(parents=True, exist_ok=True)
    (output / "reports" / "strategy_a_baseline.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    write_baseline_report(summary, output / "reports" / "strategy_a_baseline.md")
    return summary


def run_cost_load(config: dict[str, Any], output: Path) -> list[dict[str, Any]]:
    """Planning figures for what a trading frequency costs at IBKR. No market data is involved."""
    settings = config["research"]["cost_load"]
    rows: list[dict[str, Any]] = []
    for case_values in settings["cases"]:
        case = FrequencyCase(case_values["name"], float(case_values["orders_per_year"]), float(case_values["order_share"]))
        for profile in config["research"]["ibkr_profiles"]:
            costs = _cost_model(config, profile, "ibkr_profiles")
            for capital in settings["capitals_sek"]:
                row = annual_load(float(capital), case, costs, float(settings["spread_bps"]), float(settings["eur_sek"]))
                rows.append({"case": case.name, "profile": profile, "capital": float(capital), **row})
    (output / "reports").mkdir(parents=True, exist_ok=True)
    (output / "reports" / "ibkr_cost_load.json").write_text(json.dumps(rows, indent=2) + "\n")
    write_cost_load_report(rows, settings, output / "reports" / "ibkr_cost_load.md")
    return rows
