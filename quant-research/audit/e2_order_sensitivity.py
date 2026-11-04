"""Round-trip cost by order size for the measured E2 pairs, plus a separate standard-library check of the gate's costs."""

import json
import math
from pathlib import Path

from quant_research.edge.dual_class import CostScenario, FeePlan, LegMarket, best_plan_for_order, round_trip_cost
from quant_research.research_edge_e2 import load_gate

config = load_gate(Path("."))
report = json.loads(Path("reports/edge_e2_gate.json").read_text())
plans = [FeePlan(row["name"], row["rate"], row["minimum"]) for row in config["plan"] if row["name"].startswith("Nordnet")]
volatility = config["impact"]["daily_volatility"]
sizes = config["capital"]["order_sizes_sek"]
table: dict[str, dict[str, dict[str, float | str]]] = {}
for name, row in report["pairs"].items():
    half = [max(row["quote_half_spread"][index], row["ohlc_full_spread"][index] / 2.0) for index in (0, 1)]
    first, second = LegMarket(half[0], row["turnover"][0]), LegMarket(half[1], row["turnover"][1])
    table[name] = {}
    for order in sizes:
        plan = best_plan_for_order(order, plans)
        cost = round_trip_cost(order, first, second, CostScenario("Bas", plan, 1.0, 0.0005, 0.5, volatility))
        table[name][str(int(order))] = {"plan": plan.name, "round_trip": cost, "order_share_of_thin_class": order / min(row["turnover"])}

# Separate arithmetic for the gate's Bas|100000 column, without the project's cost functions.
largest = 0.0
for name, row in report["pairs"].items():
    total = 0.0
    for index in (0, 1):
        half = max(row["quote_half_spread"][index], row["ohlc_full_spread"][index] / 2.0)
        fee = max(100_000.0 * 0.00069, 69.0) / 100_000.0
        impact = 0.5 * 0.015 * math.sqrt(100_000.0 / row["turnover"][index])
        total += 2.0 * (fee + half + 0.0005 + impact)
    largest = max(largest, abs(total - row["costs"]["Bas|100000"]["round_trip"]))
result = {"order_sizes": table, "largest_difference_in_gate_cost_check": largest}
Path("reports/edge_e2_order_sensitivity.json").write_text(json.dumps(result, indent=2) + "\n")
print(largest)
for name, rows in table.items():
    print(name, {order: round(float(row["round_trip"]) * 100, 2) for order, row in rows.items()}, round(float(rows["50000"]["order_share_of_thin_class"]) * 100, 2))
