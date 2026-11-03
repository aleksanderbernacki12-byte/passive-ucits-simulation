"""Tries to break the E1 rejection after the fact. Reported only: nothing here can change the frozen decision."""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from quant_research.data.snapshot import load_snapshot
from quant_research.edge.ex_dividend import build_events, round_trip_cost, year_clustered_t
from quant_research.research_edge import cost_case, e1_settings, load_e1, usable_histories

ROOT = Path(".")
config = load_e1(ROOT)
report = json.loads(Path("reports/edge_e1_evaluation.json").read_text())
histories = usable_histories(load_snapshot(ROOT / "data" / "raw" / report["snapshot"]).histories, config)
events, _ = build_events(histories, e1_settings(config))
cost = round_trip_cost(cost_case(config, "slippage_base"))
free_cost = 2.0 * config["costs"]["slippage_base"]
events["net"] = events["abnormal"] - cost
yearly = events.groupby("year")["abnormal"].mean()
half_width = 2.179 * float(yearly.std(ddof=1)) / math.sqrt(len(yearly))  # t(12), 95 %
ordered = events.sort_values("abnormal")
trims = {}
for share in (0.01, 0.05, 0.10, 0.20):
    removed = math.ceil(len(events) * share)
    trims[f"gross_without_worst_{int(share * 100)}pct"] = float(ordered.iloc[removed:]["abnormal"].mean())
generator = np.random.default_rng(20261104)
resampled = [float(np.mean(generator.choice(yearly.to_numpy(), size=len(yearly)))) for _ in range(10_000)]
regimes = {
    "2010_2019": float(events.loc[events["year"] <= 2019, "abnormal"].mean()),
    "up_market": float(events.loc[events["market"] > 0.0, "abnormal"].mean()),
    "down_market": float(events.loc[events["market"] <= 0.0, "abnormal"].mean()),
}
columns = ["ticker", "ex_date", "dividend", "yield_signal", "market", "abnormal", "drop_off"]


def listing(frame: pd.DataFrame) -> list[dict[str, object]]:
    out = frame[columns].copy()
    out["ex_date"] = out["ex_date"].dt.strftime("%Y-%m-%d")
    return [{key: (round(value, 5) if isinstance(value, float) else value) for key, value in row.items()} for row in out.to_dict("records")]


open_gain = (events["open_ex"] + events["dividend"] - events["close_before"]) / events["close_before"]
intraday = events["close_ex"] / events["open_ex"] - 1.0
control_overnight: list[float] = []
control_intraday: list[float] = []
for ticker in events["ticker"].unique():
    bars = histories[str(ticker)].bars
    paid_days = set(histories[str(ticker)].dividends.index)
    frame = pd.DataFrame({"open": bars["open"], "close": bars["close"], "previous": bars["close"].shift(1)}).dropna()
    frame = frame[(frame.index.year >= 2010) & ~frame.index.isin(paid_days)]
    picks = events[events["ticker"] == ticker]["ex_date"]
    window = frame[frame.index.month.isin(sorted(set(picks.dt.month)))]
    control_overnight += (window["open"] / window["previous"] - 1.0).tolist()
    control_intraday += (window["close"] / window["open"] - 1.0).tolist()
result = {
    "control_overnight_mean": float(np.mean(control_overnight)),
    "control_intraday_mean": float(np.mean(control_intraday)),
    "control_days": len(control_overnight),
    "gross_mean": float(events["abnormal"].mean()),
    "gross_median": float(events["abnormal"].median()),
    "gross_ci95_years": [float(yearly.mean() - half_width), float(yearly.mean() + half_width)],
    "gross_bootstrap_ci95_years": [float(np.percentile(resampled, 2.5)), float(np.percentile(resampled, 97.5))],
    "round_trip_base": cost,
    "round_trip_without_courtage": free_cost,
    "net_without_courtage": float(events["abnormal"].mean() - free_cost),
    "trims": trims,
    "regimes": regimes,
    "market_t_check": year_clustered_t(events, "market"),
    "overnight_raw_mean": float(open_gain.mean()),
    "overnight_raw_year_t": year_clustered_t(events.assign(value=open_gain), "value"),
    "ex_day_intraday_mean": float(intraday.mean()),
    "worst_20": listing(ordered.head(20)),
    "best_20": listing(ordered.tail(20).iloc[::-1]),
}
Path("reports/edge_e1_adversarial.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({key: value for key, value in result.items() if key not in ("worst_20", "best_20")}, indent=2))
for name in ("worst_20", "best_20"):
    print(name)
    for row in result[name]:
        print(row)
