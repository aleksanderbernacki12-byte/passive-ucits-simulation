"""Wires the E2 cost gate together. Measures sizes of A/B gaps and costs, and never what happens to a gap afterwards."""

import json
import tomllib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from quant_research.data.model import InstrumentHistory
from quant_research.data.providers import PriceProvider
from quant_research.data.snapshot import load_snapshot, save_snapshot
from quant_research.edge.dual_class import (
    CostScenario,
    FeePlan,
    LegMarket,
    best_plan_for_order,
    break_even_closure,
    capacity_limited_profit,
    entry_exit_cost,
    gate_decision,
    measure_deviation,
    required_deviation,
    round_trip_cost,
    single_switch_cost,
    spread_from_ohlc,
    usable_days,
)
from quant_research.validation.experiments import ExperimentRegistry


def load_gate(root: Path) -> dict[str, Any]:
    with (root / "config" / "edge_e2_gate.toml").open("rb") as handle:
        return tomllib.load(handle)


def fetch_e2_gate(root: Path, provider: PriceProvider) -> Path:
    config = load_gate(root)
    first, last = pd.Timestamp(config["period"]["first"]), pd.Timestamp(config["period"]["last"])
    histories: dict[str, InstrumentHistory] = {}
    missing: list[str] = []
    for pair in config["pair"]:
        for ticker in (pair["first"], pair["second"]):
            try:
                item = provider.history(ticker, first, last + pd.Timedelta(days=1))
            except Exception as error:  # younger or delisted classes are expected, and their absence is reported
                missing.append(f"{ticker}: {error}")
                continue
            bars = item.bars[item.bars.index <= last]
            if bars.empty:
                missing.append(f"{ticker}: no rows before the cut-off")
                continue
            histories[ticker] = InstrumentHistory(item.ticker, item.currency, bars, item.dividends[item.dividends.index <= last], item.splits[item.splits.index <= last])
    now = datetime.now(UTC)
    return save_snapshot(root / "data" / "raw", "E2GATE-" + now.strftime("%Y%m%dT%H%M%S"), histories, {}, now.isoformat(), {"prices": provider.name, "licence": provider.licence_note, "missing": "; ".join(missing)})


def _plans(config: dict[str, Any]) -> dict[str, FeePlan]:
    plans = {row["name"]: FeePlan(row["name"], row["rate"], row["minimum"]) for row in config["plan"]}
    plans["none"] = FeePlan("none", 0.0, 0.0)
    return plans


def _scenario(row: dict[str, Any], plans: dict[str, FeePlan], volatility: float) -> CostScenario:
    return CostScenario(row["name"], plans[row["plan"]], row["spread_multiplier"], row["slippage"], row["impact_coefficient"], volatility)


def _pair_measures(snapshot_histories: dict[str, InstrumentHistory], config: dict[str, Any], pair: dict[str, str]) -> dict[str, Any] | None:
    if pair["first"] not in snapshot_histories or pair["second"] not in snapshot_histories:
        return None
    settings = config["measure"]
    first, second = snapshot_histories[pair["first"]].bars, snapshot_histories[pair["second"]].bars
    mask = usable_days(first, second, settings["minimum_turnover_each_class_sek"], settings["price_grid"], settings["grid_window"], settings["grid_share"])
    days = mask.index[mask]
    if len(days) <= settings["median_window"]:
        return None
    ratio = first.loc[days, "close"] / second.loc[days, "close"]
    deviation = measure_deviation(ratio, int(settings["median_window"])).dropna()
    deviation = deviation[deviation.index >= pd.Timestamp(config["period"]["measure_first"])]
    if deviation.empty:
        return None
    return {
        "days": len(deviation),
        "share_of_trading_days": len(deviation) / max(1, int((first.index >= pd.Timestamp(config["period"]["measure_first"])).sum())),
        "level_median": float(ratio.loc[deviation.index].median()) - 1.0,
        "deviation": deviation,
        "quantiles": {f"p{int(q * 100)}": float(deviation.abs().quantile(q)) for q in (0.5, 0.9, 0.95, 0.99)},
        "spread_first": spread_from_ohlc(first.loc[days]),
        "spread_second": spread_from_ohlc(second.loc[days]),
    }


def run_e2_gate(folder: Path, root: Path) -> dict[str, Any]:
    config = load_gate(root)
    snapshot = load_snapshot(folder)
    last_row = max(item.bars.index.max() for item in snapshot.histories.values())
    if last_row > pd.Timestamp(config["period"]["last"]):
        raise ValueError("snapshot holds rows after the gate period")
    quotes = json.loads((root / "config" / "edge_e2_quotes_20261104.json").read_text())["quotes"]
    plans = _plans(config)
    volatility = float(config["impact"]["daily_volatility"])
    scenarios = [_scenario(row, plans, volatility) for row in config["scenario"]]
    historical_flags = {row["name"]: row["use_historical_spread"] for row in config["scenario"]}
    closure = float(config["measure"]["closure_share"])
    minimum_turnover = float(config["decision"]["minimum_current_turnover_thin_class_sek"])
    years = pd.Timestamp(config["period"]["last"]).year - pd.Timestamp(config["period"]["measure_first"]).year + 1

    pairs: dict[str, dict[str, Any]] = {}
    not_measured: dict[str, str] = {}
    for pair in config["pair"]:
        name = pair["company"]
        first_quote, second_quote = quotes.get(pair["first"]), quotes.get(pair["second"])
        if not first_quote or not second_quote or not first_quote["half_spread"] or not second_quote["half_spread"]:
            not_measured[name] = "no current quote in both classes"
            continue
        thin = min(first_quote["turnover_sek"] or 0.0, second_quote["turnover_sek"] or 0.0)
        if thin < minimum_turnover:
            not_measured[name] = f"thin class turned over SEK {thin:,.0f} in the snapshot"
            continue
        measures = _pair_measures(snapshot.histories, config, pair)
        if measures is None:
            not_measured[name] = "too few usable days in 2010-2016"
            continue
        pairs[name] = {"first_quote": first_quote, "second_quote": second_quote, **measures}

    summary: dict[str, dict[str, Any]] = {}
    pair_tables: dict[str, dict[str, Any]] = {}
    for scenario in scenarios:
        for capital in config["capital"]["scenarios_sek"]:
            gains: dict[int, list[float]] = {}
            episodes = 0
            for name, row in pairs.items():
                use_history = historical_flags[scenario.name]
                half_first = max(row["first_quote"]["half_spread"], row["spread_first"] / 2.0) if use_history else row["first_quote"]["half_spread"]
                half_second = max(row["second_quote"]["half_spread"], row["spread_second"] / 2.0) if use_history else row["second_quote"]["half_spread"]
                first_leg = LegMarket(half_first, row["first_quote"]["turnover_sek"])
                second_leg = LegMarket(half_second, row["second_quote"]["turnover_sek"])
                cost = round_trip_cost(capital, first_leg, second_leg, scenario)
                needed = required_deviation(cost, closure)
                peaks = row["deviation"].abs().groupby(pd.DatetimeIndex(row["deviation"].index).to_period("M")).max()
                hits = peaks[peaks >= needed]
                episodes += len(hits)
                for period, value in hits.items():
                    gains.setdefault(period.year, []).append(closure * float(value) - cost)
                pair_tables.setdefault(name, {})[f"{scenario.name}|{int(capital)}"] = {
                    "single_switch": single_switch_cost(capital, first_leg, second_leg, scenario),
                    "round_trip": cost,
                    "entry_exit_from_cash": entry_exit_cost(capital, second_leg, scenario),
                    "required_deviation": needed,
                    "episodes": len(hits),
                    "break_even_closure_at_p95": break_even_closure(cost, row["quantiles"]["p95"]),
                    "break_even_closure_at_p99": break_even_closure(cost, row["quantiles"]["p99"]),
                }
            profit = capacity_limited_profit(gains, capital, int(config["measure"]["maximum_cycles_per_year"]), years)
            per_year = episodes / years
            summary[f"{scenario.name}|{int(capital)}"] = {
                "episodes_per_year": per_year,
                "annual_profit": profit,
                "annual_return": profit / capital,
                "passes": per_year >= config["decision"]["minimum_episodes_per_year"] and profit >= config["decision"]["minimum_annual_profit_sek"],
            }

    optimistic_passes = bool(summary["Optimistisk|100000"]["passes"])
    base_passes = bool(summary["Bas|50000"]["passes"] or summary["Bas|100000"]["passes"])
    decision = gate_decision(optimistic_passes, base_passes)

    best_cases = {}
    liquid_leg = LegMarket(0.0003, 500_000_000.0)
    for order in config["capital"]["order_sizes_sek"]:
        chosen = best_plan_for_order(order, [plans[key] for key in ("Nordnet Mini", "Nordnet Liten", "Nordnet Mellan", "Nordnet Fast")])
        scenario = CostScenario("order", chosen, 1.0, 0.0, 0.0, volatility)
        best_cases[str(int(order))] = {"plan": chosen.name, "courtage_round_trip": 4.0 * max(order * chosen.rate, chosen.minimum) / order, "liquid_pair_round_trip": round_trip_cost(order, liquid_leg, liquid_leg, scenario)}

    result: dict[str, Any] = {
        "hypothesis": "E2",
        "snapshot": snapshot.snapshot_id,
        "decision": decision,
        "optimistic_passes": optimistic_passes,
        "base_passes": base_passes,
        "summary": summary,
        "pairs": {
            name: {"days": row["days"], "share_of_trading_days": row["share_of_trading_days"], "level_median": row["level_median"], "quantiles": row["quantiles"], "ohlc_full_spread": [row["spread_first"], row["spread_second"]], "quote_half_spread": [row["first_quote"]["half_spread"], row["second_quote"]["half_spread"]], "turnover": [row["first_quote"]["turnover_sek"], row["second_quote"]["turnover_sek"]], "costs": pair_tables[name]}
            for name, row in pairs.items()
        },
        "not_measured": not_measured,
        "order_sizes": best_cases,
        "missing": snapshot.manifest["sources"]["missing"] if isinstance(snapshot.manifest["sources"], dict) else "",
    }
    (root / "reports" / "edge_e2_gate.json").write_text(json.dumps(result, indent=2, default=str) + "\n")
    (root / "reports" / "edge_e2_gate.md").write_text(_render(result))
    ExperimentRegistry(root / "experiments" / "registry.jsonl").record("edge_e2_cost_gate", {key: config[key] for key in ("period", "measure", "decision")}, snapshot.snapshot_id, {"summary": summary, "decision": decision}, decision, note="Cost gate, no trading rule and no forward returns")
    return result


def _pct(value: float, decimals: int = 2) -> str:
    return f"{value * 100:.{decimals}f} %".replace(".", ",")


def _render(result: dict[str, Any]) -> str:
    lines = [f"# E2: kostnadsspärr, utfall", "", f"**Beslut enligt låst regel: {result['decision']}.** Snapshot `{result['snapshot']}`.", "", "## Sammanställning", "| Scenario och kapital | Episoder per år | Kr per år | Andel av kapital | Klarar |", "|---|---:|---:|---:|---|"]
    for key, row in result["summary"].items():
        scenario, capital = key.split("|")
        lines.append(f"| {scenario}, {int(capital):,} kr | {row['episodes_per_year']:.1f} | {row['annual_profit']:,.0f} | {_pct(row['annual_return'])} | {'ja' if row['passes'] else 'nej'} |".replace(",", " "))
    lines += ["", "## Per par, 100 000 kr", "| Par | Dagar | Nivå A/B | p95 | p99 | Byte Bas | Runda Bas | Runda Opt. | Krav Bas, hälften stängs | Stängning vid p99, Bas |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, row in sorted(result["pairs"].items(), key=lambda item: item[1]["costs"]["Bas|100000"]["round_trip"]):
        base, optimistic = row["costs"]["Bas|100000"], row["costs"]["Optimistisk|100000"]
        lines.append(f"| {name} | {row['days']} | {_pct(row['level_median'], 1)} | {_pct(row['quantiles']['p95'])} | {_pct(row['quantiles']['p99'])} | {_pct(base['single_switch'])} | {_pct(base['round_trip'])} | {_pct(optimistic['round_trip'])} | {_pct(base['required_deviation'])} | {base['break_even_closure_at_p99'] * 100:.0f} % |")
    lines += ["", "## Inte mätta", "| Par | Skäl |", "|---|---|"]
    lines += [f"| {name} | {reason} |" for name, reason in result["not_measured"].items()]
    lines += ["", "## Orderstorlek, likvitt par 3 punkters halv spread", "| Order | Bästa klass | Courtage runda | Runda totalt |", "|---:|---|---:|---:|"]
    lines += [f"| {order} kr | {row['plan']} | {_pct(row['courtage_round_trip'])} | {_pct(row['liquid_pair_round_trip'])} |" for order, row in result["order_sizes"].items()]
    return "\n".join(lines) + "\n"
