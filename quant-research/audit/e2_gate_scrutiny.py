"""Stress-reads the E2 gate after the fact. Reported only: the locked decision stays as computed."""

import json
from pathlib import Path

import pandas as pd

from quant_research.data.snapshot import load_snapshot
from quant_research.research_edge_e2 import _pair_measures, load_gate

config = load_gate(Path("."))
report = json.loads(Path("reports/edge_e2_gate.json").read_text())
histories = load_snapshot(Path("data/raw") / report["snapshot"]).histories
rows: dict[str, dict[str, object]] = {}
all_gains: dict[str, list[tuple[pd.Period, float]]] = {"Bas|50000": [], "Bas|100000": [], "Optimistisk|100000": []}
for pair in config["pair"]:
    name = pair["company"]
    if name not in report["pairs"]:
        continue
    measures = _pair_measures(histories, config, pair)
    assert measures is not None
    deviation = measures["deviation"].abs()
    peaks = deviation.groupby(pd.DatetimeIndex(deviation.index).to_period("M")).max()
    row: dict[str, object] = {"days": len(deviation)}
    for key in all_gains:
        costs = report["pairs"][name]["costs"][key]
        hits = peaks[peaks >= costs["required_deviation"]]
        months = [period.ordinal for period in hits.index]
        runs = sum(1 for index, month in enumerate(months) if index == 0 or month != months[index - 1] + 1)
        over = (deviation >= costs["required_deviation"]).mean()
        row[key] = {"episode_months": len(hits), "separate_runs": runs, "share_of_days_over_requirement": float(over)}
        all_gains[key] += [(period, 0.5 * float(value) - costs["round_trip"]) for period, value in hits.items()]
    rows[name] = row
years = 7
run_profit: dict[str, dict[str, float]] = {}
for key in all_gains:
    capital = float(key.split("|")[1])
    peak_total = 0.0
    first_total = 0.0
    count = 0
    for pair in config["pair"]:
        name = pair["company"]
        if name not in report["pairs"]:
            continue
        measures = _pair_measures(histories, config, pair)
        assert measures is not None
        deviation = measures["deviation"].abs()
        costs = report["pairs"][name]["costs"][key]
        over = deviation >= costs["required_deviation"]
        peaks = deviation.groupby(pd.DatetimeIndex(deviation.index).to_period("M")).max()
        hits = peaks[peaks >= costs["required_deviation"]]
        months = [period for period in hits.index]
        starts = [period for index, period in enumerate(months) if index == 0 or period.ordinal != months[index - 1].ordinal + 1]
        for start in starts:
            position = months.index(start)
            run = [start]
            while position + len(run) < len(months) and months[position + len(run)].ordinal == run[-1].ordinal + 1:
                run.append(months[position + len(run)])
            in_run = deviation[pd.DatetimeIndex(deviation.index).to_period("M").isin(run)]
            first_value = float(in_run[in_run >= costs["required_deviation"]].iloc[0])
            peak_total += max(0.0, 0.5 * float(in_run.max()) - costs["round_trip"])
            first_total += max(0.0, 0.5 * first_value - costs["round_trip"])
            count += 1
    run_profit[key] = {
        "runs": count,
        "profit_per_year_peak_of_run": capital * peak_total / years,
        "profit_per_year_first_touch": capital * first_total / years,
    }
totals: dict[str, object] = {}
for key, gains in all_gains.items():
    capital = float(key.split("|")[1])
    # One position at a time and only the first month of each separate run, no best-month selection.
    totals[key] = {
        "episode_months_per_year": len(gains) / years,
        "separate_runs_per_year": sum(int(row[key]["separate_runs"]) for row in rows.values()) / years,  # type: ignore[index, call-overload]
    }
    pair_counts = {name: int(row[key]["episode_months"]) for name, row in rows.items()}  # type: ignore[index, call-overload]
    totals[key]["episodes_by_pair"] = pair_counts  # type: ignore[index]
    totals[key]["capital"] = capital  # type: ignore[index]
closures: dict[str, dict[str, float]] = {}
for name, row in report["pairs"].items():
    costs = row["costs"]["Bas|100000"]
    closures[name] = {str(q): costs["round_trip"] / row["quantiles"][q] for q in ("p50", "p90", "p95", "p99")}
result = {"pairs": rows, "totals": totals, "profit_counting_each_run_once": run_profit, "closure_needed_base_100k": closures}
Path("reports/edge_e2_gate_scrutiny.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(run_profit, indent=1))
for name, row in report["pairs"].items():
    print(name, "level", round(row["level_median"], 3), "ohlc", [round(x * 1e4) for x in row["ohlc_full_spread"]], "quote_half", [round(x * 1e4, 1) for x in row["quote_half_spread"]], "turn", [round(x / 1e6, 1) for x in row["turnover"]], {k: round(v * 100, 2) for k, v in row["quantiles"].items()})
    for key in ("Optimistisk|50000", "Bas|50000", "Stress|50000", "Optimistisk|100000", "Bas|100000", "Stress|100000"):
        c = row["costs"][key]
        print("   ", key, "switch", round(c["single_switch"] * 100, 2), "rt", round(c["round_trip"] * 100, 2), "cash", round(c["entry_exit_from_cash"] * 100, 2), "need", round(c["required_deviation"] * 100, 2))
