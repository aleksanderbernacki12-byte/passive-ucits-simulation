"""E4 data work on FI's register. Each export stops at 1000 rows, so a yearly file is a sample, not the year."""

import hashlib
import json
import time
import tomllib
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.edge.dual_class import CostScenario, FeePlan, LegMarket, best_plan_for_order
from quant_research.edge.insider import (
    cluster_signals,
    collapse_events,
    is_truncated,
    normalise_export,
    qualifying_purchases,
    required_excess,
)

REGISTER_URL = "https://marknadssok.fi.se/publiceringsklient/sv-SE/Search/Search"
FIRST_REGISTER_YEAR = 2016
PAUSE_SECONDS = 10.0


def export_url(first_day: str, last_day: str) -> str:
    query = {
        "SearchFunctionType": "Insyn",
        "Utgivare": "",
        "PersonILedandeStällningNamn": "",
        "Transaktionsdatum.From": "",
        "Transaktionsdatum.To": "",
        "Publiceringsdatum.From": first_day,
        "Publiceringsdatum.To": last_day,
        "button": "export",
        "Page": "1",
    }
    return f"{REGISTER_URL}?{urllib.parse.urlencode(query)}"


def fetch_e4_register(root: Path, last_year: int) -> Path:
    retrieved = datetime.now(UTC)
    folder = root / "data" / "raw" / f"E4FI-{retrieved.strftime('%Y%m%dT%H%M%S')}"
    folder.mkdir(parents=True)
    files = []
    for year in range(FIRST_REGISTER_YEAR, last_year + 1):
        url = export_url(f"{year}-01-01", f"{year}-12-31")
        request = urllib.request.Request(url, headers={"User-Agent": "quant-research, one export per year"})
        with urllib.request.urlopen(request, timeout=300) as response:
            body = response.read()
        name = f"fi_register_{year}.csv"
        (folder / name).write_bytes(body)
        files.append({"file": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
        time.sleep(PAUSE_SECONDS)
    manifest = {"retrieved_utc": retrieved.isoformat(), "source": REGISTER_URL, "files": files}
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return folder


def _load_samples(folder: Path) -> pd.DataFrame:
    salt = hashlib.sha256(folder.name.encode()).hexdigest()
    frames = []
    for path in sorted(folder.glob("fi_register_*.csv")):
        export = normalise_export(path.read_bytes().decode("utf-16-le"), salt)
        frames.append(export.assign(sample=path.stem[-4:], truncated=is_truncated(export)))
    return pd.concat(frames, ignore_index=True)


def _shares(values: pd.Series, limits: list[int]) -> dict[str, float]:
    return {str(limit): round(float((values <= limit).mean()), 4) for limit in limits}


def audit_register(folder: Path, register_counts: dict[str, int]) -> dict[str, Any]:
    """Aggregates only: reports hold no names. Windows are the last rows of each year, so December dominates."""
    filings = _load_samples(folder)
    purchases = qualifying_purchases(filings)
    events = collapse_events(purchases)
    lag = (purchases["published"].dt.normalize() - purchases["trade_date"]).dt.days
    hour = purchases["published"].dt.hour + purchases["published"].dt.minute / 60.0
    weekday = purchases["published"].dt.weekday < 5
    per_sample = []
    for sample, rows in filings.groupby("sample"):
        sample_events = collapse_events(qualifying_purchases(rows))
        clusters = cluster_signals(sample_events, window_days=30, minimum_people=2)
        total = register_counts[str(sample)]
        scale = total / len(rows)
        per_sample.append(
            {
                "year": sample,
                "register_rows": total,
                "first_published": str(rows["published"].min()),
                "truncated": bool(rows["truncated"].iloc[0]),
                "qualifying_rows": len(qualifying_purchases(rows)),
                "events": len(sample_events),
                "issuers_with_events": int(sample_events["issuer_key"].nunique()),
                "clusters_in_window": len(clusters),
                "events_per_year_scaled": round(len(sample_events) * scale),
                "clusters_per_year_scaled_lower_bound": round(len(clusters) * scale),
                "program_flag_share": round(float(rows["program"].mean()), 4),
            }
        )
    corrected = filings[filings["status"] != "Aktuell"]
    keys = ["issuer_key", "person_key", "isin", "trade_date", "nature"]
    replacements = filings[filings["correction"] & (filings["status"] == "Aktuell")]
    matched = corrected.merge(replacements, on=keys, suffixes=("", "_new"))
    correction_hours = (matched["published_new"] - matched["published"]).dt.total_seconds() / 3600.0
    return {
        "note": "Capped samples, December heavy. Frequencies are rough scalings, not counts.",
        "rows": len(filings),
        "status_share": filings["status"].value_counts(normalize=True).round(4).to_dict(),
        "correction_share": round(float(filings["correction"].mean()), 4),
        "matched_corrections": len(matched),
        "correction_published_later_share": round(float((correction_hours > 0).mean()), 4),
        "correction_median_hours": round(float(correction_hours.median()), 1),
        "corrected_price_differs_share": round(float((matched["price"] != matched["price_new"]).mean()), 4),
        "exact_duplicate_share": round(
            float(filings.duplicated(keys + ["volume", "price", "published"]).mean()), 4
        ),
        "missing_isin_share": round(float((filings["isin"] == "").mean()), 4),
        "nature_top": filings["nature"].value_counts().head(8).to_dict(),
        "qualifying_share": round(len(purchases) / len(filings), 4),
        "qualifying_instrument_unverified_share": round(float(purchases["instrument_unverified"].mean()), 4),
        "qualifying_venue_share": purchases["venue"].value_counts(normalize=True).head(8).round(4).to_dict(),
        "qualifying_later_cancelled_or_revised_share": round(float((purchases["status"] != "Aktuell").mean()), 4),
        "lag_calendar_days_share_within": _shares(lag, [0, 1, 3, 5, 7, 30]),
        "lag_median": float(lag.median()),
        "published_share": {
            "before_open": round(float(((hour < 9) & weekday).mean()), 4),
            "during_session": round(float(((hour >= 9) & (hour < 17.5) & weekday).mean()), 4),
            "after_close": round(float(((hour >= 17.5) & weekday).mean()), 4),
            "weekend": round(float((~weekday).mean()), 4),
        },
        "event_value_sek_percentiles": {
            str(q): round(float(events["value_sek"].quantile(q / 100.0))) for q in (10, 25, 50, 75, 90)
        },
        "events_by_chief_executive_share": round(float(events["role"].str.contains("VD|verkställande", case=False).mean()), 4),
        "per_sample": per_sample,
    }


def run_e4_audit(root: Path, snapshot: str) -> None:
    config = tomllib.loads((root / "config" / "edge_e4_cost_gate.toml").read_text())
    audit = audit_register(root / "data" / "raw" / snapshot, dict(config["register_rows"]))
    (root / "reports" / "edge_e4_register_audit.json").write_text(json.dumps(audit, indent=1, ensure_ascii=False) + "\n")
    rows = cost_gate_rows(config)
    (root / "reports" / "edge_e4_cost_gate.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")


def cost_gate_rows(config: dict[str, Any]) -> list[dict[str, Any]]:
    plans = [FeePlan(p["name"], p["rate"], p["minimum"]) for p in config["plan"]]
    gate = config["gate"]
    rows: list[dict[str, Any]] = []
    for capital in gate["capital_sek"]:
        for positions in gate["positions"]:
            order = capital / positions
            if order < gate["minimum_order_sek"]:
                continue
            plan = best_plan_for_order(order, plans)
            for hold_months in gate["hold_months"]:
                trades = positions * 12.0 / hold_months
                for segment in config["segment"]:
                    market = LegMarket(segment["half_spread"], segment["daily_turnover_sek"])
                    scenario = CostScenario(
                        "e4", plan, 1.0, gate["slippage"], gate["impact_coefficient"], gate["daily_volatility"]
                    )
                    cost = required_excess(order, trades, market, scenario, 0.0)
                    need = required_excess(order, trades, market, scenario, gate["annual_hurdle_sek"])
                    rows.append(
                        {
                            "capital": capital,
                            "positions": positions,
                            "order": order,
                            "plan": plan.name,
                            "hold_months": hold_months,
                            "trades_per_year": trades,
                            "segment": segment["name"],
                            "round_trip": round(cost, 5),
                            "required_excess_per_trade": round(need, 5),
                            "required_excess_per_year_of_capital": round(need * trades * order / capital, 5),
                            "turnover_share_of_day": round(order / segment["daily_turnover_sek"], 5),
                        }
                    )
    return rows


def liquid_half_spreads(quotes_path: Path) -> dict[str, float]:
    quotes = json.loads(quotes_path.read_text())["quotes"]
    spreads = np.array([quote["half_spread"] for quote in quotes.values() if quote["half_spread"] is not None])
    return {"count": float(len(spreads)), "median": float(np.median(spreads)), "p90": float(np.quantile(spreads, 0.9))}
