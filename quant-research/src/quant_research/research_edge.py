"""Wires hypothesis E1 together: frozen config, snapshot, event study, gates and report."""

import json
import math
import tomllib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.data.model import InstrumentHistory
from quant_research.data.providers import PriceProvider
from quant_research.data.snapshot import load_snapshot, save_snapshot
from quant_research.edge.ex_dividend import (
    CostCase,
    ExDividendSettings,
    build_events,
    build_placebo,
    compute_metrics,
    evaluate_gates,
    round_trip_cost,
    simulate_capital,
    year_clustered_t,
)
from quant_research.validation.experiments import ExperimentRegistry, file_digest


def load_e1(root: Path) -> dict[str, Any]:
    with (root / "config" / "edge_e1.toml").open("rb") as handle:
        return tomllib.load(handle)


def usable_histories(snapshot_histories: dict[str, InstrumentHistory], config: dict[str, Any]) -> dict[str, InstrumentHistory]:
    return {name: item for name, item in snapshot_histories.items() if name not in config["universe"]["excluded"]}


def e1_settings(
    config: dict[str, Any], minimum_yield: float | None = None, minimum_turnover: float | None = None, use_grid: bool = True
) -> ExDividendSettings:
    filters = config["filters"]
    return ExDividendSettings(
        first_event=pd.Timestamp(config["period"]["first_event"]),
        last_event=pd.Timestamp(config["period"]["last_event"]),
        minimum_yield=filters["minimum_yield"] if minimum_yield is None else minimum_yield,
        maximum_yield=filters["maximum_yield"],
        minimum_median_turnover=filters["minimum_median_turnover_sek"] if minimum_turnover is None else minimum_turnover,
        turnover_window=int(filters["turnover_window"]),
        placebo_shift_days=int(config["gates"]["placebo_shift_days"]),
        price_grid=float(filters["price_grid"]) if use_grid else None,
        grid_window=int(filters["grid_window"]),
        grid_share=float(filters["grid_share"]),
    )


def cost_case(config: dict[str, Any], slippage_key: str, position: float | None = None) -> CostCase:
    costs = config["costs"]
    return CostCase(
        position=costs["position_sek"] if position is None else position,
        courtage_rate=costs["courtage_rate"],
        courtage_minimum=costs["courtage_minimum_sek"],
        slippage=costs[slippage_key],
    )


def fetch_e1(root: Path, provider: PriceProvider) -> Path:
    config = load_e1(root)
    first = pd.Timestamp(config["period"]["fetch_first"])
    last = pd.Timestamp(config["period"]["fetch_last"])
    histories: dict[str, InstrumentHistory] = {}
    missing: list[str] = []
    for ticker in config["universe"]["tickers"]:
        try:
            item = provider.history(ticker, first, last + pd.Timedelta(days=1))
        except Exception as error:  # the frozen list holds delisted names on purpose, and their absence is a result
            missing.append(f"{ticker}: {error}")
            continue
        bars = item.bars[item.bars.index <= last]
        if bars.empty:
            missing.append(f"{ticker}: no rows before the cut-off")
            continue
        dividends = item.dividends[item.dividends.index <= last]
        splits = item.splits[item.splits.index <= last]
        histories[ticker] = InstrumentHistory(item.ticker, item.currency, bars, dividends, splits)
    now = datetime.now(UTC)
    snapshot_id = "E1-" + now.strftime("%Y%m%dT%H%M%S")
    return save_snapshot(
        root / "data" / "raw",
        snapshot_id,
        histories,
        {},
        now.isoformat(),
        {"prices": provider.name, "licence": provider.licence_note, "missing": "; ".join(missing)},
    )


def sample_e1_dates(folder: Path, root: Path) -> list[tuple[str, str]]:
    """Picks the ex-dates to check by hand. Only names and dates leave this function."""
    config = load_e1(root)
    events, _ = build_events(usable_histories(load_snapshot(folder).histories, config), e1_settings(config))
    generator = np.random.default_rng(int(config["gates"]["date_check_seed"]))
    picked = generator.choice(len(events), size=int(config["gates"]["date_check_sample"]), replace=False)
    rows = events.iloc[sorted(int(index) for index in picked)]
    return [(str(row.ticker), pd.Timestamp(str(row.ex_date)).strftime("%Y-%m-%d")) for row in rows.itertuples()]


def _date_share(root: Path) -> tuple[float, list[dict[str, Any]]]:
    with (root / "config" / "edge_e1_date_check.toml").open("rb") as handle:
        checks: list[dict[str, Any]] = tomllib.load(handle)["check"]
    return sum(bool(row["matches"]) for row in checks) / len(checks), checks


def _percent(value: float, decimals: int = 3) -> str:
    return "n/a" if math.isnan(value) else f"{value * 100:.{decimals}f} %".replace(".", ",")


def _number(value: float, decimals: int = 2) -> str:
    return "n/a" if math.isnan(value) else f"{value:.{decimals}f}".replace(".", ",")


def run_e1(folder: Path, root: Path, output: Path | None = None) -> dict[str, Any]:
    config = load_e1(root)
    target = root if output is None else output
    snapshot = load_snapshot(folder)
    last_row = max(item.bars.index.max() for item in snapshot.histories.values())
    if last_row > pd.Timestamp(config["period"]["fetch_last"]):
        raise ValueError("snapshot holds rows after the research period")
    settings = e1_settings(config)
    histories = usable_histories(snapshot.histories, config)
    events, dropped = build_events(histories, settings)
    placebo = build_placebo(histories, events, settings.placebo_shift_days)
    base, stress = cost_case(config, "slippage_base"), cost_case(config, "slippage_stress")
    years = list(range(settings.first_event.year, settings.last_event.year + 1))
    capital = config["capital"]
    date_share, checks = _date_share(root)
    metrics = compute_metrics(
        events, placebo, base, stress, int(config["period"]["split_year"]), float(config["gates"]["trim_share"]), years,
        float(capital["total_sek"]), int(capital["maximum_positions"]), date_share,
    )
    gates = evaluate_gates(metrics, config["gates"], capital)
    frame = events.copy()
    frame["net"] = frame["abnormal"] - round_trip_cost(base)
    by_year = frame.groupby("year").agg(events=("net", "size"), abnormal=("abnormal", "mean"), net=("net", "mean"), drop_off=("drop_off", "median"))
    sensitivity = _sensitivity(histories, frame, config)
    decided = "rejected" if not all(gates.values()) else "provisionally_supported"
    if not (gates["D1_enough_data"] and gates["D2_dates_verified"]):
        decided = "data_blocked"
    result: dict[str, Any] = {
        "hypothesis": "E1",
        "snapshot": snapshot.snapshot_id,
        "period": [str(settings.first_event.date()), str(settings.last_event.date())],
        "holdout_used": False,
        "decision": decided,
        "metrics": metrics,
        "gates": gates,
        "dropped": dict(sorted(dropped.items())),
        "round_trip_base": round_trip_cost(base),
        "round_trip_stress": round_trip_cost(stress),
        "by_year": {str(year): {key: float(value) for key, value in row.items()} for year, row in by_year.to_dict("index").items()},
        "sensitivity": sensitivity,
        "date_checks": checks,
        "instruments": len(snapshot.histories),
        "missing": snapshot.manifest["sources"]["missing"] if isinstance(snapshot.manifest["sources"], dict) else "",
    }
    source_files = sorted((root / "src" / "quant_research" / "edge").glob("*.py")) + [root / "src" / "quant_research" / "research_edge.py"]
    result["code_digest"] = file_digest(source_files)
    reports = target / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "edge_e1_evaluation.json").write_text(json.dumps(result, indent=2, default=str) + "\n")
    (reports / "edge_e1_evaluation.md").write_text(_render(result))
    ExperimentRegistry(target / "experiments" / "registry.jsonl").record(
        "edge_e1_frozen", {key: config[key] for key in ("period", "filters", "costs", "capital", "gates")}, snapshot.snapshot_id,
        {"metrics": metrics, "gates": gates, "decision": decided}, decided, code_digest=result["code_digest"],
    )
    return result


def _sensitivity(histories: dict[str, InstrumentHistory], frame: pd.DataFrame, config: dict[str, Any]) -> dict[str, float]:
    """Reported only. None of these numbers can change the decision."""
    results: dict[str, float] = {}
    base = cost_case(config, "slippage_base")
    large = cost_case(config, "slippage_base", 100_000.0)
    results["net_position_100k"] = float((frame["abnormal"] - round_trip_cost(large)).mean())
    results["raw_sell_open_mean"] = float((((frame["open_ex"] + frame["dividend"] - frame["close_before"]) / frame["close_before"])).mean())
    results["raw_sell_close_mean"] = float(frame["gross"].mean())
    all_yields, _ = build_events(histories, e1_settings(config, minimum_yield=0.0))
    results["gross_any_yield"] = float(all_yields["abnormal"].mean())
    results["gross_any_yield_t"] = year_clustered_t(all_yields, "abnormal")
    results["events_any_yield"] = float(len(all_yields))
    liquid, _ = build_events(histories, e1_settings(config, minimum_turnover=50_000_000.0))
    results["gross_turnover_50m"] = float(liquid["abnormal"].mean())
    results["net_turnover_50m"] = float((liquid["abnormal"] - round_trip_cost(base)).mean())
    results["events_turnover_50m"] = float(len(liquid))
    unfiltered, _ = build_events(histories, e1_settings(config, use_grid=False))
    results["gross_without_grid_filter"] = float(unfiltered["abnormal"].mean())
    results["events_without_grid_filter"] = float(len(unfiltered))
    slope, intercept = np.polyfit(frame["market"].to_numpy(float), frame["gross"].to_numpy(float), 1)
    results["market_beta"] = float(slope)
    results["market_alpha"] = float(intercept)
    high = frame["yield_signal"] >= frame["yield_signal"].median()
    results["gross_high_yield"] = float(frame.loc[high, "abnormal"].mean())
    results["gross_low_yield"] = float(frame.loc[~high, "abnormal"].mean())
    results["win_rate_net"] = float((frame["net"] > 0.0).mean())
    suspect = frame["drop_off"] < 0.25
    results["suspect_no_drop_share"] = float(suspect.mean())
    results["gross_without_no_drop"] = float(frame.loc[~suspect, "abnormal"].mean())
    results["net_std"] = float(frame["net"].std())
    results["worst_net"] = float(frame["net"].min())
    results["best_net"] = float(frame["net"].max())
    stress_capital = simulate_capital(frame, cost_case(config, "slippage_stress"), int(config["capital"]["maximum_positions"]), float(config["capital"]["total_sek"]), list(range(2010, 2023)))
    results["annual_profit_stress"] = stress_capital.annual_profit
    return results


def _render(result: dict[str, Any]) -> str:
    metrics = result["metrics"]
    lines = [
        "# E1: ex-utdelning, låst utvärdering",
        "",
        f"**Beslut: {result['decision']}.** Snapshot `{result['snapshot']}`, ex-dagar {result['period'][0]} till {result['period'][1]}. Slutprovet är inte använt.",
        "",
        "## Kriterier",
        "| Kriterium | Klarat |",
        "|---|---|",
    ]
    lines += [f"| {name} | {'ja' if passed else '**nej**'} |" for name, passed in result["gates"].items()]
    lines += [
        "",
        "## Huvudtal",
        "| Mått | Värde |",
        "|---|---:|",
        f"| Händelser | {int(metrics['events'])} |",
        f"| Aktier med händelser | {int(metrics['tickers'])} |",
        f"| Brutto-AR per händelse | {_percent(metrics['gross_mean'])} |",
        f"| t, årsgrupperat | {_number(metrics['gross_t'])} |",
        f"| Kostnad bas, per runda | {_percent(result['round_trip_base'])} |",
        f"| Netto-AR bas | {_percent(metrics['net_mean'])} |",
        f"| t netto | {_number(metrics['net_t'])} |",
        f"| Netto-AR stress | {_percent(metrics['stress_mean'])} |",
        f"| Netto 2010–2016 | {_percent(metrics['net_first'])} |",
        f"| Netto 2017–2022 | {_percent(metrics['net_second'])} |",
        f"| Andel positiva år | {_percent(metrics['positive_year_share'], 1)} |",
        f"| Lutning mot D/P | {_number(metrics['slope'], 3)} |",
        f"| t lutning | {_number(metrics['slope_t'])} |",
        f"| Median drop-off | {_number(metrics['median_drop_off'], 3)} |",
        f"| Falska datum, medel | {_percent(metrics['placebo_mean'])} |",
        f"| Falska datum, t | {_number(metrics['placebo_t'])} |",
        f"| Netto utan bästa 1 % | {_percent(metrics['net_trimmed'])} |",
        f"| Netto utan bästa aktien | {_percent(metrics['net_without_best_ticker'])} |",
        f"| Vinst per år, 100 000 kr | {_number(metrics['annual_profit'], 0)} kr |",
        f"| Drawdown | {_percent(metrics['drawdown'], 2)} |",
        f"| Affärer i kapitalräkningen | {int(metrics['capital_trades'])} |",
        "",
        "## Per år",
        "| År | Händelser | Brutto-AR | Netto-AR | Median drop-off |",
        "|---|---:|---:|---:|---:|",
    ]
    for year, row in result["by_year"].items():
        lines.append(f"| {year} | {int(row['events'])} | {_percent(row['abnormal'])} | {_percent(row['net'])} | {_number(row['drop_off'], 3)} |")
    lines += ["", "## Känslighet, ändrar inget beslut", "| Mått | Värde |", "|---|---:|"]
    lines += [f"| `{name}` | {value:.5f} |".replace(".", ",") for name, value in result["sensitivity"].items()]
    lines += ["", "## Bortfall", "| Skäl | Antal |", "|---|---:|"]
    lines += [f"| {name} | {count} |" for name, count in result["dropped"].items()]
    lines += ["", f"**Saknas i Yahoo:** {result['missing'] or 'inga'}", ""]
    return "\n".join(lines)
