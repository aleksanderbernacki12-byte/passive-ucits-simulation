"""Recomputes E2-T1's episode returns from raw CSV files with the standard library only."""

import csv
import json
import tomllib
from pathlib import Path

report = json.loads(Path("reports/edge_e2_t1.json").read_text())
config = tomllib.loads(Path("config/edge_e2_t1.toml").read_text())
folder = Path("data/raw") / report["snapshot"]
classes = {row["company"]: (row["home"], row["other"]) for row in config["pair"]}


def read(path: Path) -> dict[str, float]:
    with path.open() as handle:
        reader = list(csv.DictReader(handle))
    if not reader:
        return {}
    column = "close" if "close" in reader[0] else "value"
    return {row["date"]: float(row[column]) for row in reader}


def total(ticker: str, entry: str, leaving: str) -> float:
    close = read(folder / f"{ticker}.csv")
    paid = read(folder / f"{ticker}.dividends.csv")
    received = sum(value for day, value in paid.items() if entry < day <= leaving)
    return (close[leaving] + received) / close[entry] - 1.0


relative = []
largest = 0.0
for episode in report["details"]["episodes"]:
    home, other = classes[episode["pair"]]
    value = total(other, episode["entry_date"], episode["exit_date"]) - total(home, episode["entry_date"], episode["exit_date"])
    relative.append(value)
    largest = max(largest, abs(value - episode["relative"]))
mean = sum(relative) / len(relative)
result = {
    "episodes": len(relative),
    "separate_gross_relative": mean,
    "report_gross_relative": report["numbers"]["gross_relative"],
    "largest_episode_difference_after_rounding": largest,
    "difference_in_mean": abs(mean - report["numbers"]["gross_relative"]),
}
Path("reports/audit_edge_e2_t1.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
if result["difference_in_mean"] > 1e-5 or largest > 1e-4:
    raise SystemExit("separate calculation disagrees")
