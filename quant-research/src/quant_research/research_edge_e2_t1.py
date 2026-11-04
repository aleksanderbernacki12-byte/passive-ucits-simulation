"""Runs the frozen E2-T1 protocol. Owner case decides; the cash case is reported only."""

import json
import tomllib
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.data.model import InstrumentHistory
from quant_research.data.providers import PriceProvider
from quant_research.data.snapshot import load_snapshot, save_snapshot
from quant_research.edge.dual_class import CostScenario, FeePlan, LegMarket
from quant_research.edge.switching import (
    EpisodeSettings,
    Pair,
    PairCosts,
    decide_t1,
    find_owner_episodes,
    independent_clusters,
    pair_deviation,
    placebo_means,
    simulate_cash_case,
    year_t,
)
from quant_research.research_edge_e2 import _plans, _scenario, load_gate
from quant_research.validation.experiments import ExperimentRegistry


def load_t1(root: Path) -> dict[str, Any]:
    with (root / "config" / "edge_e2_t1.toml").open("rb") as handle:
        return tomllib.load(handle)


def fetch_e2_t1(root: Path, provider: PriceProvider) -> Path:
    config = load_t1(root)
    first, last = pd.Timestamp(config["period"]["fetch_first"]), pd.Timestamp(config["period"]["last"])
    histories: dict[str, InstrumentHistory] = {}
    missing: list[str] = []
    for pair in config["pair"]:
        for ticker in (pair["home"], pair["other"]):
            try:
                item = provider.history(ticker, first, last + pd.Timedelta(days=1))
            except Exception as error:  # a class may be younger than the window, and that is reported
                missing.append(f"{ticker}: {error}")
                continue
            bars = item.bars[item.bars.index <= last]
            histories[ticker] = InstrumentHistory(item.ticker, item.currency, bars, item.dividends[item.dividends.index <= last], item.splits[item.splits.index <= last])
    now = datetime.now(UTC)
    return save_snapshot(root / "data" / "raw", "E2T1-" + now.strftime("%Y%m%dT%H%M%S"), histories, {}, now.isoformat(), {"prices": provider.name, "licence": provider.licence_note, "missing": "; ".join(missing)})


def _costs(row: dict[str, Any], base_spread: bool) -> PairCosts:
    half_home = max(row["quote_half_spread_home"], row["estimated_half_spread_home"]) if base_spread else row["quote_half_spread_home"]
    half_other = max(row["quote_half_spread_other"], row["estimated_half_spread_other"]) if base_spread else row["quote_half_spread_other"]
    return PairCosts(LegMarket(half_home, row["turnover_home_sek"]), LegMarket(half_other, row["turnover_other_sek"]))


def _settings(config: dict[str, Any], threshold: float = 0.0, delay: int | None = None) -> EpisodeSettings:
    signal = config["signal"]
    return EpisodeSettings(
        median_window=int(signal["median_window"]), threshold=threshold, exit_share=signal["exit_share"], maximum_holding_days=int(signal["maximum_holding_days"]),
        execution_delay_days=int(signal["execution_delay_days"]) if delay is None else delay, minimum_turnover=signal["minimum_turnover_each_class_sek"],
        price_grid=signal["price_grid"], grid_window=int(signal["grid_window"]), grid_share=signal["grid_share"], maximum_days_waiting=int(signal["maximum_days_waiting_for_trade"]),
        first_signal=pd.Timestamp(config["period"]["first_signal"]), last=pd.Timestamp(config["period"]["last"]),
    )


def _market_returns(pairs: dict[str, Pair]) -> pd.Series:
    """Equal-weighted price return of the home classes. Skips dividends, which Yahoo may scale wrongly here."""
    frame = pd.DataFrame({name: home.bars["close"].astype(float).pct_change() for name, (home, _) in pairs.items()})
    return frame.mean(axis=1, skipna=True)


def _market_over(market: pd.Series, entry: pd.Timestamp, exit_day: pd.Timestamp) -> float:
    window = market[(market.index > entry) & (market.index <= exit_day)]
    return float(np.prod(1.0 + window.to_numpy(float))) - 1.0


def _owner_run(pairs: dict[str, Pair], config: dict[str, Any], scenarios: dict[str, tuple[CostScenario, bool]], capital: float, delay: int | None = None, swapped: bool = False) -> tuple[pd.DataFrame, dict[str, Any]]:
    rows: list[pd.DataFrame] = []
    cancelled = 0
    pair_years = 0.0
    thresholds: dict[str, float] = {}
    base_scenario, _ = scenarios["Bas"]
    multiple = float(config["signal"]["threshold_round_trips"])
    for row in config["pair"]:
        name = row["company"]
        if name not in pairs:
            continue
        home, other = (pairs[name][1], pairs[name][0]) if swapped else pairs[name]
        threshold = multiple * _costs(row, True).owner_cycle(capital, base_scenario)
        thresholds[name] = threshold
        settings = _settings(config, threshold, delay)
        pair_years += float((pair_deviation(home, other, settings).index >= settings.first_signal).sum()) / 252.0
        found, counts = find_owner_episodes(home, other, settings, name)
        cancelled += counts["cancelled_no_trade"]
        if found.empty:
            continue
        for scenario_name, (scenario, base_spread) in scenarios.items():
            found[f"cost_{scenario_name}"] = _costs(row, base_spread).owner_cycle(capital, scenario)
            found[f"net_{scenario_name}"] = found["relative"].to_numpy(float) - _costs(row, base_spread).owner_cycle(capital, scenario)
        rows.append(found)
    frame = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    return frame, {"pair_years": pair_years, "cancelled": cancelled, "thresholds": thresholds}


def _gates(frame: pd.DataFrame, info: dict[str, Any], delayed: pd.DataFrame, placebo: np.ndarray, config: dict[str, Any], capital: float) -> tuple[dict[str, bool], dict[str, float]]:
    limits = config["gates"]
    net = frame["net_Bas"]
    by_pair = (frame.groupby("pair")["net_Bas"].sum()).sort_values(ascending=False)
    positive = by_pair[by_pair > 0.0]
    best_pair = str(by_pair.index[0])
    best_episode = int(np.argmax(net.to_numpy(float)))
    annual = capital * float(net.sum()) / info["pair_years"]
    numbers = {
        "episodes": float(len(frame)),
        "pairs": float(frame["pair"].nunique()),
        "gross_relative": float(frame["relative"].mean()),
        "gross_relative_t": year_t(frame, "relative"),
        "net_optimistic": float(frame["net_Optimistisk"].mean()),
        "net_best_case": float(frame["net_Bast"].mean()),
        "net_base": float(net.mean()),
        "net_base_t": year_t(frame, "net_Bas"),
        "net_stress": float(frame["net_Stress"].mean()),
        "median_closure": float(frame["closure"].median()),
        "annual_profit_per_pair_year": annual,
        "annual_return": annual / capital,
        "net_base_delay_2": float(delayed["net_Bas"].mean()) if not delayed.empty else float("nan"),
        "largest_pair_share_of_positive": float(positive.iloc[0] / positive.sum()) if len(positive) else 1.0,
        "net_without_best_pair": float(frame.loc[frame["pair"] != best_pair, "net_Bas"].mean()),
        "net_without_best_episode": float(np.delete(net.to_numpy(float), best_episode).mean()),
        "placebo_p95": float(np.percentile(placebo, limits["placebo_percentile"])),
        "placebo_mean": float(placebo.mean()),
        "placebo_share_above_observed": float((placebo >= frame["relative"].mean()).mean()),
    }
    passed = {
        "R1": numbers["episodes"] >= limits["minimum_episodes"] and numbers["pairs"] >= limits["minimum_pairs"],
        "R2": numbers["net_optimistic"] > 0.0,
        "R3": numbers["net_base"] > 0.0 and numbers["net_base_t"] >= limits["net_t"],
        "R4": numbers["median_closure"] >= limits["minimum_median_closure"],
        "R5": numbers["annual_profit_per_pair_year"] >= limits["minimum_annual_profit_sek"],
        "R6": numbers["net_base_delay_2"] > 0.0,
        "R7": numbers["largest_pair_share_of_positive"] <= limits["maximum_pair_share_of_profit"] and numbers["net_without_best_pair"] > 0.0 and numbers["net_without_best_episode"] > 0.0,
        "R8": numbers["gross_relative"] > numbers["placebo_p95"],
    }
    return passed, numbers


def _summary(frame: pd.DataFrame, info: dict[str, Any], capital: float) -> dict[str, float]:
    if frame.empty:
        return {"episodes": 0.0}
    return {
        "episodes": float(len(frame)),
        "clusters": float(independent_clusters(frame)),
        "gross_relative": float(frame["relative"].mean()),
        "net_optimistic": float(frame["net_Optimistisk"].mean()),
        "net_base": float(frame["net_Bas"].mean()),
        "net_stress": float(frame["net_Stress"].mean()),
        "median_closure": float(frame["closure"].median()),
        "annual_profit_base": capital * float(frame["net_Bas"].sum()) / info["pair_years"],
    }


def run_e2_t1(folder: Path, root: Path) -> dict[str, Any]:
    config = load_t1(root)
    gate = load_gate(root)
    snapshot = load_snapshot(folder)
    if max(item.bars.index.max() for item in snapshot.histories.values()) > pd.Timestamp(config["period"]["last"]):
        raise ValueError("snapshot holds rows after the test period")
    pairs: dict[str, Pair] = {row["company"]: (snapshot.histories[row["home"]], snapshot.histories[row["other"]]) for row in config["pair"] if row["home"] in snapshot.histories and row["other"] in snapshot.histories}
    plans: dict[str, FeePlan] = _plans(gate)
    volatility = float(config["capital"]["daily_volatility"])
    scenarios = {str(row["name"]).split(",")[0]: (_scenario(row, plans, volatility), bool(row["use_historical_spread"])) for row in gate["scenario"]}
    capital = float(config["capital"]["primary_sek"])
    market = _market_returns(pairs)

    frame, info = _owner_run(pairs, config, scenarios, capital)
    limits = config["gates"]
    if frame.empty:
        passed = {f"R{index}": False for index in range(1, 9)}
        numbers: dict[str, float] = {"episodes": 0.0}
    else:
        frame["market"] = [_market_over(market, pd.Timestamp(str(a)), pd.Timestamp(str(b))) for a, b in zip(frame["entry_date"], frame["exit_date"])]
        frame["company_beyond_market"] = frame["home_return"] - frame["market"]
        delayed, _ = _owner_run(pairs, config, scenarios, capital, int(limits["sensitivity_delay_days"]))
        settings_by_pair = {name: replace(_settings(config, threshold)) for name, threshold in info["thresholds"].items()}
        placebo = placebo_means(pairs, frame, next(iter(settings_by_pair.values())), int(limits["placebo_draws"]), int(limits["placebo_seed"]))
        passed, numbers = _gates(frame, info, delayed, placebo, config, capital)
    decision = decide_t1(passed)

    details: dict[str, Any] = {}
    if not frame.empty:
        frame["pnl"] = capital * frame["net_Bas"]
        generator = np.random.default_rng(20261105)
        boot = [float(np.mean(generator.choice(frame["net_Bas"].to_numpy(float), size=len(frame)))) for _ in range(5000)]
        ordered = frame.sort_values("exit_date")
        average_holder = capital + ordered["pnl"].cumsum().to_numpy(float) / max(1, frame["pair"].nunique())
        peak = np.maximum.accumulate(np.concatenate(([capital], average_holder)))
        per_pair_drawdown = {}
        for name, group in ordered.groupby("pair"):
            path = capital + group["pnl"].cumsum().to_numpy(float)
            top = np.maximum.accumulate(np.concatenate(([capital], path)))
            per_pair_drawdown[str(name)] = float((1.0 - np.concatenate(([capital], path)) / top).max())
        details = {
            "clusters": independent_clusters(frame),
            "net_base_bootstrap_ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
            "wins_net_base": float((frame["net_Bas"] > 0.0).mean()),
            "ended_by": frame["ended_by"].value_counts().to_dict(),
            "holding_days_median": float(frame["holding_days"].median()),
            "share_of_pair_days_in_other_class": float(frame["holding_days"].sum() / (info["pair_years"] * 252.0)),
            "median_snapback": float(frame["snapback"].median()),
            "absolute_mean": float(frame["absolute"].mean()),
            "home_return_mean": float(frame["home_return"].mean()),
            "market_mean": float(frame["market"].mean()),
            "company_beyond_market_mean": float(frame["company_beyond_market"].mean()),
            "convergence_mean": float(frame["convergence"].mean()),
            "dividend_and_compounding_rest_mean": float((frame["relative"] - frame["convergence"]).mean()),
            "correlation_relative_with_market": float(frame["relative"].corr(frame["market"])),
            "beta_relative_on_market": float(np.polyfit(frame["market"].to_numpy(float), frame["relative"].to_numpy(float), 1)[0]),
            "drawdown_average_holder": float((1.0 - np.concatenate(([capital], average_holder)) / peak).max()),
            "drawdown_per_pair": per_pair_drawdown,
            "by_pair": {str(name): {"episodes": int(len(group)), "gross": float(group["relative"].mean()), "net_base": float(group["net_Bas"].mean()), "net_optimistic": float(group["net_Optimistisk"].mean()), "sum_net_base_sek": float(group["pnl"].sum())} for name, group in frame.groupby("pair")},
            "by_year": {str(year): {"episodes": int(len(group)), "gross": float(group["relative"].mean()), "net_base": float(group["net_Bas"].mean())} for year, group in frame.groupby("year")},
            "episodes": [
                {key: (str(value)[:10] if "date" in key else (round(float(value), 5) if isinstance(value, float) else value)) for key, value in row.items() if key in ("pair", "signal_date", "entry_date", "exit_date", "ended_by", "holding_days", "signal_deviation", "entry_deviation", "exit_deviation", "closure", "relative", "absolute", "market", "net_Bas", "net_Optimistisk")}
                for row in frame.sort_values("entry_date").to_dict("records")
            ],
        }

    sensitivity: dict[str, dict[str, float]] = {}
    for label, delay in (("delay_2", 2), ("delay_5", 5)):
        delayed_frame, delayed_info = _owner_run(pairs, config, scenarios, capital, delay)
        sensitivity[label] = _summary(delayed_frame, delayed_info, capital)
    small, small_info = _owner_run(pairs, config, scenarios, float(config["capital"]["secondary_sek"]))
    sensitivity["capital_50k"] = _summary(small, small_info, float(config["capital"]["secondary_sek"]))
    reverse, reverse_info = _owner_run(pairs, config, scenarios, capital, swapped=True)
    sensitivity["owner_of_other_class"] = _summary(reverse, reverse_info, capital)

    thresholds = {row["company"]: float(config["signal"]["threshold_round_trips"]) * _costs(row, True).owner_cycle(capital, scenarios["Bas"][0]) for row in config["pair"] if row["company"] in pairs}
    cash_costs = {row["company"]: _costs(row, True) for row in config["pair"] if row["company"] in pairs}
    cash = simulate_cash_case(pairs, cash_costs, scenarios["Bas"][0], capital, _settings(config), thresholds)
    cash_summary: dict[str, Any] = {"episodes": len(cash.episodes), "drawdown": cash.drawdown, "utilization": cash.utilization, "final_equity": cash.final_equity, "annualized": (cash.final_equity / capital) ** (1.0 / cash.years) - 1.0}
    if not cash.episodes.empty:
        cash.episodes["market"] = [_market_over(market, pd.Timestamp(str(a)), pd.Timestamp(str(b))) for a, b in zip(cash.episodes["entry_date"], cash.episodes["exit_date"])]
        cash_summary |= {
            "gross_absolute": float(cash.episodes["absolute"].mean()),
            "net_absolute": float(cash.episodes["net"].mean()),
            "versus_matched_class": float(cash.episodes["versus_matched"].mean()),
            "versus_matched_t": year_t(cash.episodes, "versus_matched"),
            "market": float(cash.episodes["market"].mean()),
            "absolute_minus_market": float((cash.episodes["absolute"] - cash.episodes["market"]).mean()),
            "beta": float(np.polyfit(cash.episodes["market"].to_numpy(float), cash.episodes["absolute"].to_numpy(float), 1)[0]),
            "market_over_period_buy_and_hold_annualized": float(np.prod(1.0 + market[market.index >= pd.Timestamp(config["period"]["first_signal"])].dropna().to_numpy(float))) ** (1.0 / cash.years) - 1.0,
        }
    usable = {name: float((pair_deviation(home, other, _settings(config)).index >= pd.Timestamp(config["period"]["first_signal"])).sum()) for name, (home, other) in pairs.items()}
    result: dict[str, Any] = {
        "hypothesis": "E2-T1",
        "snapshot": snapshot.snapshot_id,
        "period": [config["period"]["first_signal"], config["period"]["last"]],
        "holdout_used": False,
        "decision": decision,
        "passed": passed,
        "numbers": numbers,
        "details": details,
        "pair_years": info["pair_years"],
        "cancelled": info["cancelled"],
        "thresholds": info["thresholds"],
        "usable_days": usable,
        "sensitivity": sensitivity,
        "cash_case": cash_summary,
        "missing": snapshot.manifest["sources"]["missing"] if isinstance(snapshot.manifest["sources"], dict) else "",
    }
    (root / "reports" / "edge_e2_t1.json").write_text(json.dumps(result, indent=2, default=str) + "\n")
    lines = [f"# E2-T1, utfall", "", f"Beslut: {decision}", "", "```json", json.dumps({key: result[key] for key in ("passed", "numbers", "sensitivity", "cash_case", "pair_years", "cancelled")}, indent=1, default=str), "```", ""]
    (root / "reports" / "edge_e2_t1.md").write_text("\n".join(lines))
    ExperimentRegistry(root / "experiments" / "registry.jsonl").record("edge_e2_t1_frozen", {key: config[key] for key in ("period", "signal", "capital", "gates")}, snapshot.snapshot_id, {"numbers": numbers, "passed": passed, "decision": decision}, decision)
    return result
