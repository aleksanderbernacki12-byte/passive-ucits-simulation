"""Recomputes the frozen Strategy B evaluation with the separate ledger, from raw CSV files."""

import json
import sys
from datetime import date
from pathlib import Path

from independent_ledger import (
    Book,
    Costs,
    Listing,
    equal_available_weights,
    fixed_weights,
    ranked_weights,
    scheduled_weights,
    simulate,
    trend_weights,
)

SNAPSHOT = Path("data/raw/20261103T190013")
SPREADS = {
    "WORLD": 10.0, "EMERGING": 20.0, "EUROPE": 10.0, "EURO_GOVT": 20.0, "GOLD": 15.0, "US": 10.0, "EUROPE_SMALL": 20.0, "JAPAN": 15.0,
    "ASIA_EX_JAPAN": 20.0, "EM": 20.0, "GERMAN_GOVT": 10.0, "EURO_CORP": 15.0, "EURO_INFLATION": 15.0, "US_TREASURY": 15.0,
    "COMMODITIES": 20.0, "PROPERTY": 20.0,
}
UNIVERSE = ["US", "EUROPE", "EUROPE_SMALL", "JAPAN", "ASIA_EX_JAPAN", "EM", "GERMAN_GOVT", "EURO_CORP", "EURO_INFLATION", "US_TREASURY", "GOLD", "COMMODITIES", "PROPERTY"]
FIXED = Costs(0.0005, 0.0, 3.0, 0.0003, 5.0)
QUARTERLY = {2, 5, 8, 11}
report = json.loads(Path("reports/strategy_b_evaluation.json").read_text())
listings = [Listing(name, "EUR", spread) for name, spread in SPREADS.items()]


def run(end: date, start: date, cases: dict[str, tuple[object, ...]]) -> dict[str, tuple[float, float, int]]:
    book = Book(SNAPSHOT, listings, end)
    results: dict[str, tuple[float, float, int]] = {}
    for name, (weights, band, months) in cases.items():
        ledger = simulate(book, weights, 50_000.0, FIXED, band, 500.0, 0.10, start, months)  # type: ignore[arg-type]
        results[name] = (ledger.equity[-1], ledger.commission + ledger.fx_fees + ledger.implicit, len(ledger.fills))
    return results


main_cases: dict[str, tuple[object, ...]] = {
    "strategy_b": (ranked_weights(252, 21, 3, UNIVERSE), 0.25, QUARTERLY),
    "no_signal": (equal_available_weights(252, 21, UNIVERSE), 0.25, QUARTERLY),
    "fixed_portfolio": (fixed_weights({"WORLD": 0.5, "EURO_GOVT": 0.3, "GOLD": 0.2}), 0.0, {12}),
    "strategy_a": (trend_weights(252, 63, 0.03, 0.30, ["WORLD", "EMERGING", "EUROPE", "EURO_GOVT", "GOLD"]), 0.25, None),
    "world": (fixed_weights({"WORLD": 1.0}), 0.25, {12}),
}
schedule = [
    (date.fromisoformat(fold["train_end"]), ranked_weights(fold["lookback"], fold["skip"], fold["top_n"], UNIVERSE))
    for fold in report["walk_forward"]["folds"]
]
oos_cases: dict[str, tuple[object, ...]] = {
    "walk_forward": (scheduled_weights(schedule), 0.25, QUARTERLY),
    "frozen_baseline": (ranked_weights(252, 21, 3, UNIVERSE), 0.25, QUARTERLY),
}

rows: dict[str, dict[str, float]] = {}
worst = 0.0
for name, (equity, costs, orders) in run(date(2022, 12, 31), date(2010, 12, 1), main_cases).items():
    metrics = report["measured"][name]
    difference = equity - metrics["final_equity"]
    worst = max(worst, abs(difference))
    rows[name] = {"ledger": equity, "engine": metrics["final_equity"], "difference": difference, "ledger_costs": costs, "engine_costs": metrics["total_costs"] + metrics["implicit_costs"], "ledger_orders": orders, "engine_orders": metrics["orders"]}
for name, (equity, costs, orders) in run(date(2022, 11, 30), date(2014, 12, 1), oos_cases).items():
    metrics = report["walk_forward"]["measured"][name]
    difference = equity - metrics["final_equity"]
    worst = max(worst, abs(difference))
    rows[f"oos_{name}"] = {"ledger": equity, "engine": metrics["final_equity"], "difference": difference, "ledger_costs": costs, "engine_costs": metrics["total_costs"] + metrics["implicit_costs"], "ledger_orders": orders, "engine_orders": metrics["orders"]}

Path("reports/audit_strategy_b_ledger.json").write_text(json.dumps(rows, indent=2) + "\n")
for name, row in rows.items():
    print(f"{name:22} ledger {row['ledger']:12.2f} engine {row['engine']:12.2f} diff {row['difference']:9.4f} costs {row['ledger_costs']:9.2f}/{row['engine_costs']:9.2f} orders {row['ledger_orders']:.0f}/{row['engine_orders']:.0f}")
sys.exit(0 if worst < 0.01 else 1)
