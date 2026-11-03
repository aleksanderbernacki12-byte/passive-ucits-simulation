"""Strategy B research run: frozen baseline, benchmarks, sensitivity and walk-forward. It has no order path."""

import copy
import json
import tomllib
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.backtesting.engine import BacktestConfig, BacktestResult, run_backtest
from quant_research.data.market import Market
from quant_research.reporting.report_b import write_strategy_b_report
from quant_research.research import _cost_model, _full_market, _measure, _monthly_excess, _per_period_sharpe, _period_metrics, _split
from quant_research.strategies.base import StaticWeights, Strategy
from quant_research.strategies.momentum import CrossSectionalMomentum, EqualWeightAvailable, ScheduledStrategy
from quant_research.strategies.trend import TimeSeriesMomentum
from quant_research.validation.experiments import ExperimentRegistry, file_digest
from quant_research.validation.gates import evaluate_strategy_b_gates
from quant_research.validation.statistics import block_bootstrap_sharpe_interval, deflated_sharpe_ratio
from quant_research.validation.walk_forward import select_by_training_sharpe

GridKey = tuple[int, int, int]
REPORT_NAME = "strategy_b_evaluation"
STRATEGY_A_IDS = ["WORLD", "EMERGING", "EUROPE", "EURO_GOVT", "GOLD"]


def load_strategy_b(folder: Path) -> dict[str, Any]:
    return tomllib.loads((folder / "strategy_b.toml").read_text())


def with_strategy_b_instruments(config: dict[str, Any], settings: dict[str, Any]) -> dict[str, Any]:
    """Adds Strategy B's instruments to the data request. An id already in use must mean the same fund."""
    merged = copy.deepcopy(config)
    known = {row["id"]: row["ticker"] for row in merged["research"]["instruments"]}
    for row in settings["instruments"]:
        if row["id"] in known:
            if known[row["id"]] != row["ticker"]:
                raise ValueError(f"{row['id']} means both {known[row['id']]} and {row['ticker']}")
            continue
        merged["research"]["instruments"].append(row)
    return merged


def _window_return(equity: pd.Series, first: pd.Timestamp, last: pd.Timestamp) -> float:
    earlier = equity.loc[: first - pd.Timedelta(days=1)]
    opening = float(earlier.iloc[-1]) if len(earlier) else float(equity.loc[first:].iloc[0])
    return float(equity.loc[:last].iloc[-1]) / opening - 1.0


def _grid_keys(settings: dict[str, Any]) -> list[GridKey]:
    grid = settings["grid"]
    return [(int(look), int(skip), int(top)) for look in grid["lookback_days"] for skip in grid["skip_days"] for top in grid["top_n"]]


def run_strategy_b(folder: Path, config: dict[str, Any], settings: dict[str, Any], output: Path, label: str = "REAL MARKET DATA") -> dict[str, Any]:
    merged = with_strategy_b_instruments(config, settings)
    market, snapshot_id = _full_market(folder, merged)
    split = _split(config)
    research = split.research_market(market)
    account = config["research"]["account"]
    universe = [row["id"] for row in settings["instruments"]]
    base_costs = _cost_model(config, settings["costs"]["base_profile"], "ibkr_profiles")
    code_digest = file_digest(list(Path(__file__).resolve().parent.rglob("*.py")))
    registry = ExperimentRegistry(output / "experiments" / "registry.jsonl")
    quarterly = frozenset(int(month) for month in settings["decisions"]["months"])
    capital = float(account["initial_capital_sek"])
    base = BacktestConfig(
        capital,
        base_costs,
        rebalance_band=float(account["rebalance_band"]),
        min_order_value=float(account["min_order_value_sek"]),
        max_volume_share=float(account["max_volume_share"]),
        start=split.research_start,
        decision_months=quarterly,
    )
    chosen = settings["baseline"]
    baseline_key: GridKey = (int(chosen["lookback_days"]), int(chosen["skip_days"]), int(chosen["top_n"]))
    fixed = settings["fixed_portfolio"]
    fixed_ids = list(fixed["weights"])
    world_id = settings["market_benchmark"]["instrument"]
    b_market = research.select(universe)

    def momentum(key: GridKey) -> CrossSectionalMomentum:
        return CrossSectionalMomentum(key[0], key[1], key[2])

    def execute(name: str, run_market: Market, strategy: Strategy, run_settings: BacktestConfig, parameters: dict[str, Any]) -> BacktestResult:
        try:
            result = run_backtest(run_market, strategy, run_settings)
        except Exception as error:
            registry.record(f"b_{name}", parameters, snapshot_id, {}, "failed", str(error), code_digest)
            raise
        registry.record(f"b_{name}", parameters, snapshot_id, _measure(result, run_market, None), "completed", code_digest=code_digest)
        return result

    no_signal_strategy = EqualWeightAvailable(baseline_key[0], baseline_key[1])
    fixed_strategy = StaticWeights({key: float(value) for key, value in fixed["weights"].items()}, "fixed_50_30_20")
    trend = config["strategies"]["time_series_momentum"]["baseline"]
    trend_strategy = TimeSeriesMomentum(
        int(trend["lookback_days"]), int(trend["volatility_days"]), float(trend["risk_per_asset"]), float(trend["max_weight"])
    )
    fixed_settings = replace(
        base, rebalance_band=float(fixed["rebalance_band"]), decision_months=frozenset(int(month) for month in fixed["decision_months"])
    )
    trend_settings = replace(base, decision_months=None)
    world_strategy = StaticWeights({world_id: 1.0}, "world")
    world_settings = replace(base, decision_months=frozenset({12}))

    def comparators(run_market: Market, start: pd.Timestamp, tag: str) -> dict[str, BacktestResult]:
        fixed_market, a_market, world_market, universe_market = (
            run_market.select(fixed_ids), run_market.select(STRATEGY_A_IDS), run_market.select([world_id]), run_market.select(universe),
        )
        return {
            "no_signal": execute(f"{tag}no_signal", universe_market, no_signal_strategy, replace(base, start=start), {}),
            "fixed_portfolio": execute(f"{tag}fixed_portfolio", fixed_market, fixed_strategy, replace(fixed_settings, start=start), dict(fixed)),
            "strategy_a": execute(f"{tag}strategy_a", a_market, trend_strategy, replace(trend_settings, start=start), dict(trend)),
            "world": execute(f"{tag}world", world_market, world_strategy, replace(world_settings, start=start), {"instrument": world_id}),
        }

    baseline = execute("baseline", b_market, momentum(baseline_key), base, dict(chosen))
    others = comparators(research, split.research_start, "")
    results = {"strategy_b": baseline, **others}
    measured = {name: _measure(result, research, None) for name, result in results.items()}
    against_no_signal = _measure(baseline, research, others["no_signal"].equity)
    against_fixed = _measure(baseline, research, others["fixed_portfolio"].equity)
    periods = {
        name: {
            "train": _period_metrics(result, research, split.research_start, split.train_end),
            "validation": _period_metrics(result, research, split.train_end, split.validation_end),
        }
        for name, result in results.items()
    }

    grid_rows: list[dict[str, Any]] = []
    grid_equities: dict[GridKey, pd.Series] = {}
    trial_sharpes: list[float] = []
    no_signal_cagr = measured["no_signal"]["cagr"]
    for key in _grid_keys(settings):
        result = execute("grid", b_market, momentum(key), base, {"lookback": key[0], "skip": key[1], "top_n": key[2]})
        row = _measure(result, research, None)
        grid_rows.append({"lookback": key[0], "skip": key[1], "top_n": key[2], **row})
        grid_equities[key] = result.equity
        trial_sharpes.append(_per_period_sharpe(_monthly_excess(result, research)))

    cost_rows: list[dict[str, Any]] = []
    for multiplier in settings["costs"]["cost_multipliers"]:
        stressed = replace(base, costs=base_costs.scaled(float(multiplier)))
        row = _measure(execute("cost_stress", b_market, momentum(baseline_key), stressed, {"multiplier": multiplier}), research, others["no_signal"].equity)
        cost_rows.append({"multiplier": float(multiplier), **row})

    capital_rows: list[dict[str, Any]] = []
    for amount in settings["costs"]["capital_sensitivity_sek"]:
        sized = execute("capital", b_market, momentum(baseline_key), replace(base, initial_capital=float(amount)), {"capital": amount})
        capital_rows.append({"capital": float(amount), **_measure(sized, research, None)})

    profile_rows: dict[str, dict[str, float]] = {}
    for profile in config["research"]["ibkr_profiles"]:
        priced = replace(base, costs=_cost_model(config, profile, "ibkr_profiles"))
        profile_rows[profile] = _measure(execute("profile", b_market, momentum(baseline_key), priced, {"profile": profile}), research, None)

    monthly_run = execute("monthly_decisions", b_market, momentum(baseline_key), replace(base, decision_months=None), {"decisions": "monthly"})
    close_market = replace(b_market, open=np.where(np.isnan(b_market.close), b_market.open, b_market.close))
    at_close = execute("filled_at_close", close_market, momentum(baseline_key), base, {"fill": "close"})

    walk = settings["walk_forward"]
    windows = split.walk_forward(int(walk["train_years"]), int(walk["test_years"]))
    rates = pd.Series(research.rates, index=research.calendar)
    schedule: list[tuple[pd.Timestamp, Strategy]] = []
    folds: list[dict[str, Any]] = []
    for train_start, train_end, test_start, test_end in windows:
        rows = int(research.calendar.searchsorted(train_end, side="right")) - 1
        activation = pd.Timestamp(research.calendar[rows])
        key = select_by_training_sharpe(grid_equities, rates, train_start, activation)
        schedule.append((activation, momentum(key)))
        folds.append(
            {
                "train_start": str(train_start.date()),
                "train_end": str(activation.date()),
                "test_start": str(test_start.date()),
                "test_end": str(test_end.date()),
                "lookback": key[0],
                "skip": key[1],
                "top_n": key[2],
            }
        )
    oos_start, oos_end = windows[0][2], windows[-1][3]
    oos_market = research.truncated(oos_end)
    oos_run = execute(
        "walk_forward",
        oos_market.select(universe),
        ScheduledStrategy(schedule, "walk_forward"),
        replace(base, start=oos_start),
        {"folds": [dict(fold) for fold in folds]},
    )
    oos_fixed_baseline = execute("oos_baseline", oos_market.select(universe), momentum(baseline_key), replace(base, start=oos_start), dict(chosen))
    oos_others = comparators(oos_market, oos_start, "oos_")
    oos_results = {"walk_forward": oos_run, "frozen_baseline": oos_fixed_baseline, **oos_others}
    oos_measured = {name: _measure(result, oos_market, None) for name, result in oos_results.items()}
    oos_against_no_signal = _measure(oos_run, oos_market, oos_others["no_signal"].equity)
    wins = 0
    for fold, window in zip(folds, windows):
        fold["return"] = _window_return(oos_run.equity, window[2], window[3])
        fold["no_signal_return"] = _window_return(oos_others["no_signal"].equity, window[2], window[3])
        fold["fixed_portfolio_return"] = _window_return(oos_others["fixed_portfolio"].equity, window[2], window[3])
        wins += fold["return"] > fold["no_signal_return"]

    monthly = _monthly_excess(baseline, research)
    sharpe = _per_period_sharpe(monthly)
    centred = monthly - monthly.mean()
    scale = float(centred.std(ddof=0))
    skewness, kurtosis = float(np.mean((centred / scale) ** 3)), float(np.mean((centred / scale) ** 4))
    limits = settings["gates"]
    trials = int(limits["counted_trials"])
    deflated = deflated_sharpe_ratio(sharpe, len(monthly), skewness, kurtosis, trials, float(np.var(trial_sharpes, ddof=1)))
    active_monthly = monthly - _monthly_excess(others["no_signal"], research)
    stress = next(row for row in cost_rows if row["multiplier"] == float(limits["stress_cost_multiplier"]))
    gate_values = {
        "excess_t_value": measured["strategy_b"]["excess_t_value"],
        "alpha_t_value": against_no_signal["alpha_t_value"],
        "max_drawdown": measured["strategy_b"]["max_drawdown"],
        "deflated_sharpe": deflated,
        "all_in_cost_share": measured["strategy_b"]["all_in_annual_cost_share"],
        "positive_parameter_share": sum(row["annual_excess_return"] > 0.0 for row in grid_rows) / len(grid_rows),
        "parameter_share_over_no_signal": sum(row["cagr"] > no_signal_cagr for row in grid_rows) / len(grid_rows),
        "excess_t_value_at_stress_cost": stress["excess_t_value"],
        "positive_excess_train": periods["strategy_b"]["train"]["annual_excess_return"],
        "positive_excess_validation": periods["strategy_b"]["validation"]["annual_excess_return"],
        "active_over_fixed_portfolio": measured["strategy_b"]["cagr"] - measured["fixed_portfolio"]["cagr"],
        "walk_forward_excess": oos_measured["walk_forward"]["annual_excess_return"],
        "walk_forward_active_over_no_signal": oos_measured["walk_forward"]["cagr"] - oos_measured["no_signal"]["cagr"],
        "folds_over_no_signal": wins / len(folds),
    }
    gates = evaluate_strategy_b_gates(gate_values, {key: float(value) for key, value in limits.items()})
    years = (baseline.equity.index[-1] - baseline.equity.index[0]).days / 365.25
    summary: dict[str, Any] = {
        "label": label,
        "snapshot_id": snapshot_id,
        "code_digest": code_digest,
        "research_start": str(split.research_start.date()),
        "research_end": str(pd.Timestamp(research.calendar[-1]).date()),
        "holdout_used": False,
        "universe": {row["id"]: row["ticker"] for row in settings["instruments"]},
        "fixed_portfolio": {"weights": fixed["weights"], "decision_months": fixed["decision_months"], "band": fixed["rebalance_band"]},
        "baseline_parameters": dict(chosen),
        "measured": measured,
        "against_no_signal": {key: against_no_signal[key] for key in ("alpha_annual", "alpha_t_value", "beta", "information_ratio")},
        "against_fixed_portfolio": {key: against_fixed[key] for key in ("alpha_annual", "alpha_t_value", "beta", "information_ratio")},
        "periods": periods,
        "grid": grid_rows,
        "cost_stress": cost_rows,
        "capital": capital_rows,
        "profiles": profile_rows,
        "monthly_decisions": _measure(monthly_run, research, None),
        "filled_at_close": _measure(at_close, research, None),
        "holding_share": {name: float((baseline.positions[name] > 0).mean()) for name in baseline.positions.columns},
        "walk_forward": {
            "folds": folds,
            "measured": oos_measured,
            "against_no_signal": {key: oos_against_no_signal[key] for key in ("alpha_annual", "alpha_t_value", "beta", "information_ratio")},
        },
        "statistics": {
            "monthly_observations": len(monthly),
            "counted_trials": trials,
            "deflated_sharpe": deflated,
            "bootstrap_sharpe_90": list(block_bootstrap_sharpe_interval(monthly)),
            "bootstrap_active_sharpe_90": list(block_bootstrap_sharpe_interval(active_monthly)),
            "skewness": skewness,
            "kurtosis": kurtosis,
            "orders_per_year": measured["strategy_b"]["orders"] / years,
        },
        "gate_values": gate_values,
        "gates": gates,
    }
    (output / "reports").mkdir(parents=True, exist_ok=True)
    (output / "reports" / f"{REPORT_NAME}.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    write_strategy_b_report(summary, output / "reports" / f"{REPORT_NAME}.md")
    return summary

