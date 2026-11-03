"""Recomputes the frozen E1 evaluation from raw CSV files with the standard library only."""

import csv
import json
import statistics
import tomllib
from datetime import date
from pathlib import Path

report = json.loads(Path("reports/edge_e1_evaluation.json").read_text())
config = tomllib.loads(Path("config/edge_e1.toml").read_text())
folder = Path("data/raw") / report["snapshot"]
manifest = json.loads((folder / "manifest.json").read_text())
excluded = set(config["universe"]["excluded"])
tickers = [name for name in manifest["instruments"] if name not in excluded]
GRID, WINDOW = config["filters"]["price_grid"], config["filters"]["grid_window"]


def rows(path: Path) -> list[dict[str, str]]:
    with path.open() as handle:
        return list(csv.DictReader(handle))


books: dict[str, dict[str, object]] = {}
for ticker in tickers:
    bars = rows(folder / f"{ticker}.csv")
    books[ticker] = {
        "days": [row["date"] for row in bars],
        "close": [float(row["close"]) for row in bars],
        "volume": [float(row["volume"]) for row in bars],
        "paid": {row["date"]: float(row["value"]) for row in rows(folder / f"{ticker}.dividends.csv")},
    }

returns_by_day: dict[str, list[float]] = {}
for book in books.values():
    days, close, paid = book["days"], book["close"], book["paid"]
    for index in range(1, len(days)):  # type: ignore[arg-type]
        if days[index] not in paid:  # type: ignore[index, operator]
            returns_by_day.setdefault(days[index], []).append(close[index] / close[index - 1] - 1.0)  # type: ignore[index, arg-type]
market = {day: sum(values) / len(values) for day, values in returns_by_day.items()}

position = config["costs"]["position_sek"]
courtage = max(position * config["costs"]["courtage_rate"], config["costs"]["courtage_minimum_sek"]) / position
cost = 2.0 * (courtage + config["costs"]["slippage_base"])
first, last = date.fromisoformat(config["period"]["first_event"]), date.fromisoformat(config["period"]["last_event"])
abnormal: list[float] = []
by_year: dict[int, list[float]] = {}
for ticker in tickers:
    book = books[ticker]
    days, close, volume, paid = book["days"], book["close"], book["volume"], book["paid"]
    for ex_date, amount in paid.items():  # type: ignore[attr-defined]
        if not first <= date.fromisoformat(ex_date) <= last or ex_date not in days:  # type: ignore[operator]
            continue
        at = days.index(ex_date)  # type: ignore[attr-defined]
        if at < config["filters"]["turnover_window"] + 1:
            continue
        if close[at] * volume[at] <= 0.0 or close[at - 1] * volume[at - 1] <= 0.0:  # type: ignore[index, operator]
            continue
        recent = close[max(0, at - 1 - WINDOW) : at - 1]  # type: ignore[index]
        on_grid = [abs(value / GRID - round(value / GRID)) * GRID < 2e-5 for value in recent]  # type: ignore[attr-defined]
        if sum(on_grid) / len(on_grid) < config["filters"]["grid_share"]:
            continue
        signal = amount / close[at - 2]  # type: ignore[index]
        if signal > config["filters"]["maximum_yield"] or signal < config["filters"]["minimum_yield"]:
            continue
        window = [c * v for c, v in zip(close, volume)][at - 1 - config["filters"]["turnover_window"] : at - 1]  # type: ignore[call-overload, arg-type]
        if statistics.median(window) < config["filters"]["minimum_median_turnover_sek"]:
            continue
        value = (close[at] + amount - close[at - 1]) / close[at - 1] - market[ex_date]  # type: ignore[index, operator]
        abnormal.append(value)
        by_year.setdefault(int(ex_date[:4]), []).append(value)

means = [sum(values) / len(values) for _, values in sorted(by_year.items())]
gross = sum(abnormal) / len(abnormal)
t_value = statistics.mean(means) / (statistics.stdev(means) / len(means) ** 0.5)
checks = {
    "events": (float(len(abnormal)), report["metrics"]["events"]),
    "gross_mean": (gross, report["metrics"]["gross_mean"]),
    "gross_t": (t_value, report["metrics"]["gross_t"]),
    "net_mean": (gross - cost, report["metrics"]["net_mean"]),
    "round_trip": (cost, report["round_trip_base"]),
}
differences = {name: abs(left - right) for name, (left, right) in checks.items()}
result = {"checks": {name: {"separate": left, "report": right} for name, (left, right) in checks.items()}, "largest_difference": max(differences.values())}
Path("reports/audit_edge_e1.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
if max(differences.values()) > 1e-9:
    raise SystemExit("separate calculation disagrees")
