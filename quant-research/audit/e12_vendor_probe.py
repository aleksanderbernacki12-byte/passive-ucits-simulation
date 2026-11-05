"""Sharadar's published sample key against the frozen E12 coverage sample: metadata and actions only, never prices.

Raw answers stay outside Git in data/raw/E12SEC/vendor. Only verdicts are written to reports.
"""

import csv
import gzip
import io
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_KEY = "test-api-key"
BASE = "https://api.sharadar.com/v1.0/data/{table}?"


def fetch(table: str, ticker: str, cache: Path) -> list[dict[str, str]]:
    path = cache / f"{table}_{re.sub(r'[^A-Z0-9-]', '_', ticker)}.csv"
    if not path.exists():
        query = urllib.parse.urlencode({"api_key": SAMPLE_KEY, "format": "csv", "ticker": ticker})
        request = urllib.request.Request(BASE.format(table=table) + query, headers={"User-Agent": "quant-research"})
        path.write_bytes(urllib.request.urlopen(request, timeout=40).read())
        time.sleep(1.0)
    return list(csv.DictReader(io.StringIO(path.read_text())))


def main() -> None:
    cache = ROOT / "data" / "raw" / "E12SEC" / "vendor"
    cache.mkdir(parents=True, exist_ok=True)
    gate = json.loads((ROOT / "reports" / "e12_listing_gate.json").read_text())
    with gzip.open(ROOT / "data" / "raw" / "E12SEC" / "events.csv.gz", "rt") as source:
        events = {(row["symbol"], row["signal_day"][:10]): row["issuer_cik"] for row in csv.DictReader(source)}
    results = []
    for row in gate["rows"]:
        cik = events[(row["symbol"], row["signal_day"])]
        symbol = re.sub(r"\.(OB|PK)$", "", row["symbol"].strip("()").upper())
        tickers = [line for line in fetch("tickers", symbol, cache) if line.get("table") == "stocks"]
        same = [line for line in tickers if re.search(r"CIK=0*" + cik + r"\b", line.get("secfilings", ""))]
        chosen = same[0] if same else None
        covers = bool(
            chosen and chosen["firstpricedate"] and chosen["firstpricedate"] <= row["signal_day"] <= (chosen["lastpricedate"] or "")
        )
        kinds = "not in the free sample: the sample key refuses actions for tickers other than AAPL"
        results.append(
            {
                "period": row["period"],
                "status": row["status"],
                "tiingo_verdict": row["verdict"],
                "symbol": row["symbol"],
                "signal_day": row["signal_day"],
                "rows_under_symbol": len(tickers),
                "same_cik_found": chosen is not None,
                "other_company_under_symbol": len(tickers) > len(same),
                "covers_signal_day": covers,
                "delisted_flag": None if chosen is None else chosen["isdelisted"],
                "current_ticker": None if chosen is None else chosen["ticker"],
                "action_types": kinds,
            }
        )
    out = ROOT / "reports" / "e12_sharadar_sample_probe.json"
    summary = {}
    for name in ("listed", "exited"):
        group = [row for row in results if row["status"] == name]
        summary[name] = {
            "rows": len(group),
            "same_cik_found": sum(row["same_cik_found"] for row in group),
            "covers_signal_day": sum(row["covers_signal_day"] for row in group),
        }
    missing = [row for row in results if row["tiingo_verdict"] == "missing"]
    summary["tiingo_missing"] = {
        "rows": len(missing),
        "same_cik_found": sum(row["same_cik_found"] for row in missing),
        "covers_signal_day": sum(row["covers_signal_day"] for row in missing),
    }
    out.write_text(json.dumps({"source": "Sharadar tickers and actions via the vendor's published sample key, metadata only", "summary": summary, "rows": results}, indent=1) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
