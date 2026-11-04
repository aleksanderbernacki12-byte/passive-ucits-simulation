"""Availability probe for E4: can Yahoo find a sample of purchase ISINs, and do its levels match FI's prices?

No returns are computed. Only aggregates are written. Pauses keep the load low.
"""

import json
import random
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

from quant_research.edge.insider import qualifying_purchases
from quant_research.research_edge_e4 import _load_samples

HEADERS = {"User-Agent": "Mozilla/5.0"}
SAMPLE_SIZE = 100
PAUSE = 1.5


def get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def probe(isin: str, trade_day: pd.Timestamp, fi_price: float) -> dict:
    search = get_json(
        "https://query1.finance.yahoo.com/v1/finance/search?q=" + urllib.parse.quote(isin) + "&quotesCount=3&newsCount=0"
    )
    quotes = search.get("quotes", [])
    if not quotes:
        return {"found": False}
    symbol = quotes[0]["symbol"]
    time.sleep(PAUSE)
    first = int(trade_day.timestamp()) - 5 * 86400
    last = int(trade_day.timestamp()) + 5 * 86400
    chart = get_json(
        f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}"
        f"?period1={first}&period2={last}&interval=1d"
    )["chart"]["result"][0]
    closes = [c for c in (chart.get("indicators", {}).get("quote", [{}])[0].get("close") or []) if c]
    if not closes:
        return {"found": True, "history_at_event": False}
    return {"found": True, "history_at_event": True, "level_ratio": closes[0] / fi_price}


def main(folder: Path, output: Path) -> None:
    filings = _load_samples(folder)
    purchases = qualifying_purchases(filings)
    purchases = purchases[(purchases["sample"] <= "2022") & (purchases["isin"] != "")]
    first_seen = purchases.sort_values("published").drop_duplicates("isin")
    rows = first_seen.to_dict("records")
    random.Random(4).shuffle(rows)
    results = []
    for row in rows[:SAMPLE_SIZE]:
        try:
            outcome = probe(row["isin"], row["trade_date"], row["price"])
        except Exception as error:  # A failed lookup is itself a coverage result.
            outcome = {"found": False, "error": type(error).__name__}
        results.append(outcome | {"year": row["sample"], "venue": row["venue"]})
        time.sleep(PAUSE)
    frame = pd.DataFrame(results)
    ratios = frame.get("level_ratio", pd.Series(dtype=float)).dropna()
    frame["usable"] = frame["found"] & frame.get("history_at_event", False).fillna(False).astype(bool)
    summary = {
        "note": "Random sample of purchase ISINs from capped register samples up to 2022. No returns computed.",
        "isins_available": len(rows),
        "probed": len(frame),
        "found_share": round(float(frame["found"].mean()), 3),
        "history_at_event_share": round(float(frame["usable"].mean()), 3),
        "usable_share_by_venue": frame.groupby("venue")["usable"].agg(["mean", "count"]).round(3).to_dict("index"),
        "usable_share_early_2016_2019": round(float(frame[frame["year"] <= "2019"]["usable"].mean()), 3),
        "usable_share_late_2020_2022": round(float(frame[frame["year"] > "2019"]["usable"].mean()), 3),
        "level_ratio_median": round(float(ratios.median()), 3) if len(ratios) else None,
        "level_ratio_within_10pct_share": round(float(((ratios > 0.9) & (ratios < 1.1)).mean()), 3) if len(ratios) else None,
        "level_ratio_off_by_over_30pct_share": round(float(((ratios < 0.7) | (ratios > 1.3)).mean()), 3) if len(ratios) else None,
    }
    output.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
