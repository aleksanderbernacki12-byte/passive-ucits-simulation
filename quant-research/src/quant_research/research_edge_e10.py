"""E10 data audit on listing dates and costs. It fetches no price, because the protocol comes before any outcome."""

import hashlib
import json
import tomllib
import urllib.request
import zipfile
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from typing import Any

import pandas as pd

from quant_research.edge.spinoff import (
    LISTED_EXCHANGES,
    exits_per_year,
    parse_ticker_list,
    required_annual_excess,
    trade_cost,
    withholding_break_even,
)

TICKER_LIST_URL = "https://apimedia.tiingo.com/docs/tiingo/daily/supported_tickers.zip"
OTC_EXCHANGES = ("PINK", "OTCMKTS", "OTCBB", "OTCQB", "OTCQX", "OTCGREY", "EXPM")
STILL_TRADING_FROM = "2026-01-01"
SPIN_YEAR_TOLERANCE = 1


def fetch_e10_ticker_list(root: Path) -> Path:
    retrieved = datetime.now(UTC)
    folder = root / "data" / "raw" / f"E10TI-{retrieved.strftime('%Y%m%dT%H%M%S')}"
    folder.mkdir(parents=True)
    with urllib.request.urlopen(TICKER_LIST_URL, timeout=120) as response:
        body = response.read()
    with zipfile.ZipFile(BytesIO(body)) as archive:
        text = archive.read("supported_tickers.csv")
    (folder / "supported_tickers.csv").write_bytes(text)
    manifest = {
        "retrieved_utc": retrieved.isoformat(),
        "source": TICKER_LIST_URL,
        "files": [{"file": "supported_tickers.csv", "bytes": len(text), "sha256": hashlib.sha256(text).hexdigest()}],
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return folder


def probe_rows(raw: pd.DataFrame, probes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for probe in probes:
        matches = raw[raw["ticker"].str.upper() == probe["ticker"]]
        spin_year = int(probe["spin_year"])
        near = [
            match
            for match in matches.itertuples()
            if abs(pd.Timestamp(str(match.startDate)).year - spin_year) <= SPIN_YEAR_TOLERANCE
        ]
        if not near:
            outcome = "not_found"
        elif near[0].assetType != "Stock":
            outcome = "wrong_asset_type"
        else:
            outcome = "found"
        first = near[0] if near else None
        rows.append(
            {
                "company": probe["company"],
                "ticker": probe["ticker"],
                "spin_year": spin_year,
                "outcome": outcome,
                "start": str(first.startDate)[:10] if first else None,
                "end": str(first.endDate)[:10] if first else None,
            }
        )
    return rows


def cost_rows(cost: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for segment, half_spread in cost["half_spread"].items():
        for capital in cost["capital_sek"]:
            order = capital / cost["positions"]
            rows.append(
                {
                    "segment": segment,
                    "half_spread": half_spread,
                    "capital_sek": capital,
                    "order_sek": order,
                    "round_trip": round(trade_cost(order, half_spread, 1.0), 5),
                    "round_trip_stress": round(trade_cost(order, half_spread, cost["stress"]), 5),
                    "required_annual_excess": round(
                        required_annual_excess(capital, cost["positions"], half_spread, 1.0, cost["annual_hurdle_sek"]), 5
                    ),
                    "required_annual_excess_stress": round(
                        required_annual_excess(
                            capital, cost["positions"], half_spread, cost["stress"], cost["annual_hurdle_sek"]
                        ),
                        5,
                    ),
                }
            )
    return rows


def run_e10_audit(root: Path, snapshot: str) -> dict[str, Any]:
    config = tomllib.loads((root / "config" / "edge_e10.toml").read_text())
    text = (root / "data" / "raw" / snapshot / "supported_tickers.csv").read_text()
    raw = pd.read_csv(root / "data" / "raw" / snapshot / "supported_tickers.csv", dtype=str, keep_default_na=False)
    cutoff = pd.Timestamp(STILL_TRADING_FROM)
    listed = parse_ticker_list(text)
    otc = parse_ticker_list(text, OTC_EXCHANGES)
    probes = probe_rows(raw, config["probe"])
    payload = {
        "snapshot": snapshot,
        "note": "Listing dates and costs only. No price or return was fetched.",
        "listed_exchanges": list(LISTED_EXCHANGES),
        "listed_us_stock_rows": len(listed),
        "reused_listed_tickers": int(listed["ticker"].duplicated().sum()),
        "listed_exits_per_year": exits_per_year(listed, cutoff),
        "otc_exits_per_year": exits_per_year(otc, cutoff),
        "probe_outcomes": {
            name: sum(row["outcome"] == name for row in probes) for name in ("found", "wrong_asset_type", "not_found")
        },
        "probe": probes,
        "cost": cost_rows(config["cost"]),
        "odd_lot_withholding_break_even": {
            "treaty_15": round(withholding_break_even(0.15), 4),
            "default_30": round(withholding_break_even(0.30), 4),
        },
    }
    (root / "reports" / "edge_e10_data_audit.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    return payload
