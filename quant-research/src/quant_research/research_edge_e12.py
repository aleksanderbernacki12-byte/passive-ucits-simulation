"""E12 investigation. SEC material and the public ticker list only: no price, no return and no vendor credential."""

import gzip
import hashlib
import json
import tomllib
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

from quant_research.edge.e10_sources import SecClient, parse_submissions, submissions_url, urllib_transport
from quant_research.edge.e12_vendor import securities_by_cik, vendor_verdict
from quant_research.edge.e12_power import bonferroni_t, calendar_minimum_effect, effective_events_fast, slots_taken
from quant_research.edge.e13 import assign_status, evaluate_listing_gate, falsifiable_effect, net_power
from quant_research.edge.insider_us import (
    cluster_signals,
    open_market_purchases,
    normalise_symbol,
    parse_original_filing,
    prices_agree,
    read_quarter_zip,
    routine_issuers,
    timing_class,
)
from quant_research.edge.spinoff import trade_cost

SIGNAL_FILE = "config/edge_e12_signal.toml"
FOLDER = Path("data/raw/E12SEC")
TICKER_LIST = Path("data/raw/E10TI-20261104T152908/supported_tickers.csv")
QUARTER_URL = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{year}q{quarter}_form345.zip"
FIRST_YEAR = 2006
LAST_YEAR = 2022
HOLD_DAYS = 91
MAJOR_EXCHANGES = ("NYSE", "NASDAQ", "AMEX", "NYSE MKT", "NYSE ARCA", "BATS")


def _records(frame: pd.DataFrame) -> list[Any]:
    return list(frame.itertuples())


def _rules(root: Path) -> dict[str, Any]:
    rules: dict[str, Any] = tomllib.loads((root / SIGNAL_FILE).read_text())
    return rules


def run_e12_ingest(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """Keeps only qualifying rows and the file hash per quarter. Stops at 2022, so the locked period is never read."""
    client = SecClient(environment)
    rules = _rules(root)
    folder = root / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    frames, manifest = [], []
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        for quarter in (1, 2, 3, 4):
            raw = client.get(QUARTER_URL.format(year=year, quarter=quarter))
            tables = read_quarter_zip(raw)
            purchases, steps = open_market_purchases(tables, rules["purchase"])
            frames.append(purchases)
            filed = pd.to_datetime(tables.submission["FILING_DATE"], format="%d-%b-%Y", errors="coerce")
            manifest.append(
                {
                    "quarter": f"{year}q{quarter}",
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "submissions": len(tables.submission),
                    "first_filed": f"{filed.min():%Y-%m-%d}",
                    "last_filed": f"{filed.max():%Y-%m-%d}",
                    "unparsed_filing_dates": int(filed.isna().sum()),
                    **steps,
                }
            )
            print(manifest[-1]["quarter"], steps["usable_symbol"], flush=True)
    combined = pd.concat(frames, ignore_index=True)
    with gzip.open(folder / "purchases.csv.gz", "wt") as target:
        combined.to_csv(target, index=False)
    payload = {"quarters": manifest, "rows": len(combined)}
    (root / "reports" / "e12_ingest_manifest.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def load_purchases(root: Path) -> pd.DataFrame:
    frame = pd.read_csv(
        root / FOLDER / "purchases.csv.gz", dtype={"accession": str, "row": str, "issuer_cik": str, "symbol": str, "owners": str, "all_owners": str},
        parse_dates=["filed", "trade_date", "original_filing"], keep_default_na=False, na_values={"original_filing": [""], "shares": [""], "price": [""]},
    )
    return frame


def _per_year(events: pd.DataFrame) -> dict[str, int]:
    return {str(year): int(count) for year, count in events["signal_day"].dt.year.value_counts().sort_index().items()}


def _variant(purchases: pd.DataFrame, minimum: int, window: int, cooldown: int, last: pd.Timestamp) -> pd.DataFrame:
    events = cluster_signals(purchases, window, minimum, cooldown)
    return events[events["signal_day"] <= last].reset_index(drop=True)


def _usable(events: pd.DataFrame) -> pd.DataFrame:
    """From filing data alone: price and size filters, plus a cap on values only a typing error produces."""
    same = events["same_day_same_price"].astype(str) == "True"
    plausible = (events["last_price"] <= 5_000.0) & (events["dollars"] <= 500_000_000.0)
    return events[(events["last_price"] >= 5.0) & (events["dollars"] >= 50_000.0) & ~same & plausible]


def run_e12_counts(root: Path) -> dict[str, Any]:
    """Counts only, under variants fixed here. Variants show sensitivity and are not choices to pick from."""
    rules = _rules(root)
    purchases = load_purchases(root)
    cluster = rules["cluster"]
    last = pd.Timestamp(rules["research_period"]["last_signal"])
    events = _variant(purchases, cluster["minimum_decisions"], cluster["window_days"], cluster["cooldown_days"], last)
    with gzip.open(root / FOLDER / "events.csv.gz", "wt") as target:
        events.to_csv(target, index=False)
    variants: dict[str, pd.DataFrame] = {
        "base": events,
        "not_same_day_same_price": events[~events["same_day_same_price"]],
        "price_at_least_5": events[events["last_price"] >= 5.0],
        "dollars_at_least_50k": events[events["dollars"] >= 50_000.0],
        "officer_and_director": events[events["both_roles"]],
        "three_or_more_decisions": events[events["decisions"] >= 3],
        "direct_only": _variant(purchases[purchases["direct"] == "D"], 2, 30, 91, last),
        "cooldown_180": _variant(purchases, 2, 30, 180, last),
    }
    routine = routine_issuers(events)
    variants["not_routine"] = events[~routine]
    variants["usable_filing_data"] = _usable(events)
    variants["usable_and_not_routine"] = _usable(events[~routine])
    month = events["signal_day"].dt.to_period("M").value_counts()
    period = events[events["signal_day"] >= pd.Timestamp("2016-01-01")]
    payload = {
        "purchase_rows": len(purchases),
        "issuers_with_purchases": int(purchases["issuer_cik"].nunique()),
        "amendment_rows": int((purchases["document"] == "4/A").sum()),
        "variants": {
            name: {
                "events": len(frame),
                "issuers": int(frame["issuer_cik"].nunique()),
                "symbols": int(frame["symbol"].nunique()),
                "per_year": _per_year(frame),
            }
            for name, frame in variants.items()
        },
        "busiest_months": {str(key): int(value) for key, value in month.head(8).items()},
        "median_events_per_month": float(month.median()),
        "symbols_2016_on": int(period["symbol"].nunique()),
        "events_2016_on": len(period),
        "median_lag_days": float(events["largest_lag_days"].median()),
        "implausible_price_events": int((events["last_price"] > 5_000.0).sum()),
        "implausible_dollar_events": int((events["dollars"] > 500_000_000.0).sum()),
        "share_of_events_from_issuers_with_5_or_more": round(
            float(events.groupby("issuer_cik")["issuer_cik"].transform("size").ge(5).mean()), 3
        ),
        "routine_share": round(float(routine.mean()), 3),
    }
    (root / "reports" / "e12_event_counts.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def _hash_order(values: list[str], seed: str) -> list[str]:
    return sorted(values, key=lambda value: hashlib.sha256(f"{seed}:{value}".encode()).hexdigest())


def _reconcile_sample(purchases: pd.DataFrame, seed: str) -> list[str]:
    """Spread over time, with amendments and joint filings forced in, because those are where a flat file goes wrong."""
    chosen: list[str] = []
    for start, stop in (("2006", "2009"), ("2010", "2014"), ("2015", "2018"), ("2019", "2022")):
        part = purchases[(purchases["filed"] >= pd.Timestamp(f"{start}-01-01")) & (purchases["filed"] <= pd.Timestamp(f"{stop}-12-31"))]
        joint = part[part["all_owners"].str.contains(" ")]
        amended = part[part["document"] == "4/A"]
        plain = part[(part["document"] == "4") & ~part["all_owners"].str.contains(" ")]
        for group, count in ((plain, 12), (joint, 5), (amended, 5)):
            chosen += _hash_order(sorted(set(group["accession"])), seed)[:count]
    return chosen


def run_e12_reconcile(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """Each sampled bulk filing against the original on EDGAR, including the acceptance time the bulk file lacks."""
    client = SecClient(environment)
    purchases = load_purchases(root)
    sample = _reconcile_sample(purchases, "E12-reconcile-20261105")
    rows: list[dict[str, Any]] = []
    for accession in sample:
        bulk = purchases[purchases["accession"] == accession]
        issuer = bulk["issuer_cik"].iloc[0]
        url = f"https://www.sec.gov/Archives/edgar/data/{issuer}/{accession.replace('-', '')}/{accession}.txt"
        try:
            filing = parse_original_filing(client.get(url).decode("latin-1"))
        except Exception as failure:
            rows.append({"accession": accession, "error": type(failure).__name__})
            continue
        originals = [trade for trade in filing.trades if trade[1] == "P"]
        reported = _records(bulk)
        found = all(
            any(
                f"{row.trade_date:%Y-%m-%d}" == day and abs(row.shares - shares) <= 0.00501
                and prices_agree(row.price, price) and row.direct == direct
                for day, _, shares, price, direct in originals
            )
            for row in reported
        )
        exact_price = all(any(row.price == price for _, _, _, price, _ in originals) for row in reported)
        rows.append(
            {
                "accession": accession,
                "document": bulk["document"].iloc[0],
                "filed_year": int(bulk["filed"].iloc[0].year),
                "joint": " " in bulk["all_owners"].iloc[0],
                "form_matches": filing.form == bulk["document"].iloc[0],
                "filed_matches": filing.filed == bulk["filed"].iloc[0],
                "issuer_matches": filing.issuer_cik == issuer,
                "symbol_matches": filing.symbol == bulk["symbol"].iloc[0],
                "owners_match": " ".join(filing.owners) == bulk["all_owners"].iloc[0],
                "bulk_rows_found_in_original": found,
                "price_exact_before_rounding": exact_price,
                "accepted_time_present": filing.accepted is not None,
                "accepted_day_equals_filed": None if filing.accepted is None else filing.accepted.normalize() == filing.filed,
                "accepted_after_filed_day": None if filing.accepted is None else filing.accepted.normalize() > filing.filed,
                "timing": None if filing.accepted is None else timing_class(filing.accepted),
            }
        )
    checks = ("form_matches", "filed_matches", "issuer_matches", "symbol_matches", "owners_match", "bulk_rows_found_in_original", "accepted_time_present")
    good = [row for row in rows if "error" not in row]
    payload = {
        "sampled": len(rows),
        "read": len(good),
        "errors": dict(Counter(row["error"] for row in rows if "error" in row)),
        "matches": {name: int(sum(bool(row[name]) for row in good)) for name in checks},
        "price_exact_before_rounding": int(sum(bool(row["price_exact_before_rounding"]) for row in good)),
        "accepted_day_equals_filed": int(sum(row["accepted_day_equals_filed"] is True for row in good)),
        "accepted_after_filed_day": int(sum(row["accepted_after_filed_day"] is True for row in good)),
        "timing": dict(Counter(row["timing"] for row in good if row["timing"])),
        "rows": rows,
    }
    (root / "reports" / "e12_reconciliation.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def _exit_status(payload: dict[str, Any], day: pd.Timestamp) -> str:
    """As in E13, plus a company whose reports have stopped, which E13 wrongly called listed when no exit form was seen."""
    company = parse_submissions(payload)
    status, _ = assign_status(company.filings, day)
    periodic = company.filings[company.filings["form"].isin(("10-K", "10-Q", "20-F", "40-F"))]
    stopped = periodic.empty or periodic["filed"].max() < pd.Timestamp("2025-01-01")
    return "exited_reports_stopped" if status == "listed" and stopped and not company.tickers else status


def run_e12_listing(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """Frozen sample by signal period and SEC status. Symbol as filed on the day, against the public list. No series."""
    rules = _rules(root)
    sample_rules = rules["coverage_sample"]
    client = SecClient(environment)
    with gzip.open(root / FOLDER / "events.csv.gz", "rt") as source:
        events = pd.read_csv(source, dtype={"issuer_cik": str, "symbol": str}, parse_dates=["signal_day"], keep_default_na=False)
    listing = pd.read_csv(root / TICKER_LIST, dtype=str, keep_default_na=False)
    listing["start"] = pd.to_datetime(listing["startDate"], errors="coerce")
    listing["end"] = pd.to_datetime(listing["endDate"], errors="coerce")
    listing["ticker"] = listing["ticker"].str.upper()
    order = _hash_order(sorted(f"{row.issuer_cik}|{row.signal_day:%Y-%m-%d}" for row in _records(events)), sample_rules["seed"])
    cells: Counter[tuple[str, str]] = Counter()
    rows = []
    lookup = {f"{row.issuer_cik}|{row.signal_day:%Y-%m-%d}": row for row in _records(events)}
    periods = {"2006-2010": (2006, 2010), "2011-2015": (2011, 2015), "2016-2019": (2016, 2019), "2020-2022": (2020, 2022)}
    cache = root / FOLDER / "submissions"
    cache.mkdir(exist_ok=True)
    for key in order:
        event = lookup[key]
        period = next(name for name, (low, high) in periods.items() if low <= event.signal_day.year <= high)
        if all(cells[(period, status)] >= sample_rules["per_cell"] for status in ("listed", "exited")):
            continue
        path = cache / f"{event.issuer_cik}.json"
        if not path.exists():
            path.write_text(client.get(submissions_url(event.issuer_cik)).decode())
        status = _exit_status(json.loads(path.read_text()), event.signal_day)
        group = "listed" if status == "listed" else "exited"
        if cells[(period, group)] >= sample_rules["per_cell"]:
            continue
        cells[(period, group)] += 1
        symbol = event.symbol.replace(".", "-").replace("/", "-")
        active = listing[(listing["ticker"] == symbol) & (listing["start"] <= event.signal_day) & (listing["end"] >= event.signal_day)]
        rows.append(
            {
                "period": period,
                "status": group,
                "sec_status": status,
                "symbol": event.symbol,
                "signal_day": f"{event.signal_day:%Y-%m-%d}",
                "price_band": "under_5" if event.last_price < 5.0 else "5_or_more",
                "verdict": "covered" if len(active) else "missing",
                "exchange": None if active.empty else str(active.iloc[0]["exchange"]),
                "ticker_ever_listed": bool((listing["ticker"] == symbol).any()),
            }
        )
    frame = pd.DataFrame(rows)
    gate = evaluate_listing_gate(rows, sample_rules["overall_limit"], sample_rules["exited_limit"], sample_rules["survivor_gap_limit"])
    by_period = {
        period: evaluate_listing_gate(
            [row for row in rows if row["period"] == period], sample_rules["overall_limit"], sample_rules["exited_limit"], sample_rules["survivor_gap_limit"],
        )
        for period in periods
    }
    all_symbols = events.assign(symbol=events["symbol"].str.replace(r"[./]", "-", regex=True))
    symbol_issuers = all_symbols.groupby("symbol")["issuer_cik"].nunique()
    issuer_symbols = all_symbols.groupby("issuer_cik")["symbol"].nunique()
    payload = {
        "layer": "listing metadata only, no series",
        "gate": gate,
        "by_period": by_period,
        "cells": {f"{period}/{status}": count for (period, status), count in cells.items()},
        "exchange_of_covered": dict(Counter(row["exchange"] for row in rows if row["exchange"])),
        "major_exchange_share_of_covered": float(frame[frame["verdict"] == "covered"]["exchange"].isin(MAJOR_EXCHANGES).mean()),
        "missing_where_ticker_exists_on_other_dates": int(((frame["verdict"] == "missing") & frame["ticker_ever_listed"]).sum()),
        "symbols_used_by_several_issuers": int((symbol_issuers > 1).sum()),
        "issuers_with_several_symbols": int((issuer_symbols > 1).sum()),
        "distinct_symbols": int(len(symbol_issuers)),
        "rows": rows,
    }
    (root / "reports" / "e12_listing_gate.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def run_e12_census(root: Path) -> dict[str, Any]:
    """Every event against the public list. After the frozen gate, so it explains that result and cannot replace it."""
    with gzip.open(root / FOLDER / "events.csv.gz", "rt") as source:
        events = pd.read_csv(source, dtype={"issuer_cik": str, "symbol": str}, parse_dates=["signal_day"], keep_default_na=False)
    current = json.loads((root / FOLDER / "company_tickers.json").read_text())
    today: dict[str, set[str]] = {}
    for row in current.values():
        today.setdefault(str(row["cik_str"]), set()).add(normalise_symbol(str(row["ticker"])))
    listing = pd.read_csv(root / TICKER_LIST, dtype=str, keep_default_na=False)
    spans: dict[str, list[tuple[pd.Timestamp, pd.Timestamp, str]]] = {}
    for row in _records(listing):
        start, end = pd.to_datetime(row.startDate, errors="coerce"), pd.to_datetime(row.endDate, errors="coerce")
        if pd.notna(start) and pd.notna(end) and row.assetType == "Stock":
            spans.setdefault(str(row.ticker).upper(), []).append((start, end, str(row.exchange)))

    def active(symbol: str, day: pd.Timestamp) -> str | None:
        return next((exchange for start, end, exchange in spans.get(symbol, []) if start <= day <= end), None)

    rows = []
    for event in _records(events):
        symbol = normalise_symbol(event.symbol)
        exchange = active(symbol, event.signal_day)
        alias = None
        if exchange is None:
            alias = next((other for other in sorted(today.get(event.issuer_cik, set())) if active(other, event.signal_day)), None)
        rows.append(
            {
                "year": event.signal_day.year,
                "current": event.issuer_cik in today,
                "usable": bool(5.0 <= event.last_price <= 5000.0 and event.dollars >= 50_000.0),
                "as_filed": exchange is not None,
                "with_alias": exchange is not None or alias is not None,
                "exchange": exchange if exchange is not None else (active(alias, event.signal_day) if alias else None),
            }
        )
    frame = pd.DataFrame(rows)
    frame["period"] = pd.cut(frame["year"], [2005, 2010, 2015, 2019, 2022], labels=["2006-2010", "2011-2015", "2016-2019", "2020-2022"]).astype(str)
    frame["major"] = frame["exchange"].isin(MAJOR_EXCHANGES)
    table = []
    for (period, current_flag, usable_flag), group in frame.groupby(["period", "current", "usable"]):
        table.append(
            {
                "period": period,
                "issuer_in_sec_current_list": bool(current_flag),
                "usable": bool(usable_flag),
                "events": len(group),
                "as_filed": round(float(group["as_filed"].mean()), 3),
                "with_alias": round(float(group["with_alias"].mean()), 3),
                "on_major_exchange": round(float(group["major"].mean()), 3),
            }
        )
    payload = {
        "note": "Metadata only. A hit does not prove the row is the same company. SEC's list holds today's tickers only.",
        "events": len(frame),
        "share_current": round(float(frame["current"].mean()), 3),
        "table": table,
    }
    (root / "reports" / "e12_listing_census.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def run_e12_power(root: Path) -> dict[str, Any]:
    """Real signal dates, assumed spreads and effects. Nothing here has seen a return."""
    with gzip.open(root / FOLDER / "events.csv.gz", "rt") as source:
        events = pd.read_csv(source, parse_dates=["signal_day"], keep_default_na=False)
    events["issuer_cik"] = events["issuer_cik"].astype(str)
    usable = _usable(events[~routine_issuers(events)])
    windows = {
        "2006-2022, needs old delisted data": ("2006-01-01", "2022-09-15", 201),
        "2016-2022": ("2016-01-01", "2022-09-15", 81),
    }
    effects = {"1_percent": 0.01, "2_percent": 0.02, "3_percent": 0.03, "5_percent": 0.05}
    costs = {"gross": 0.0, "large": trade_cost(10_000.0, 0.0005, 1.0), "mid": trade_cost(10_000.0, 0.002, 1.0), "small": trade_cost(10_000.0, 0.005, 1.0)}
    grid = []
    summaries = {}
    for label, (start, stop, months) in windows.items():
        part = usable[(usable["signal_day"] >= pd.Timestamp(start)) & (usable["signal_day"] <= pd.Timestamp(stop))]
        days = list(part["signal_day"])
        summaries[label] = {
            "events": len(part),
            "months": months,
            "slots_5": slots_taken(days, 5, HOLD_DAYS),
            "slots_20": slots_taken(days, 20, HOLD_DAYS),
        }
        for correlation in (0.0, 0.01, 0.02, 0.05, 0.10):
            effective = effective_events_fast(days, HOLD_DAYS, correlation)
            for event_sd in (0.20, 0.30, 0.40):
                grid.append(
                    {
                        "window": label,
                        "correlation": correlation,
                        "event_sd": event_sd,
                        "effective": round(effective, 1),
                        "ci95_half_width": round(1.96 * event_sd / effective**0.5, 4),
                        "minimum_effect_80": round(falsifiable_effect(effective, event_sd), 4),
                        "power": {
                            cost_name: {name: round(net_power(effect, cost, effective, event_sd), 3) for name, effect in effects.items()}
                            for cost_name, cost in costs.items()
                        },
                    }
                )
    calendar = [
        {
            "window": label,
            "months": months,
            "monthly_sd": monthly_sd,
            "tests": tests,
            "minimum_yearly_alpha": round(calendar_minimum_effect(months, monthly_sd, bonferroni_t(tests)), 4),
        }
        for label, (_, _, months) in windows.items()
        for monthly_sd in (0.015, 0.02, 0.03, 0.04)
        for tests in (1, 3, 10)
    ]
    payload = {
        "assumptions": "Effects, spreads and correlations are assumptions. Conditional power, not a chance of success.",
        "usable_rule": "Price 5-5000, 50 000 dollars to 500 million, not all at one date and price, not routine. Filing data only.",
        "summaries": summaries,
        "costs_round_trip": {name: round(value, 4) for name, value in costs.items()},
        "bonferroni": {str(tests): round(bonferroni_t(tests), 2) for tests in (1, 3, 5, 10, 20)},
        "grid": grid,
        "calendar": calendar,
    }
    (root / "reports" / "e12_power.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


NASDAQ_KEY_VARIABLE = "NASDAQ_DATA_LINK_API_KEY"
TICKERS_URL = "https://data.nasdaq.com/api/v3/datatables/SHARADAR/TICKERS.json"


def fetch_sharadar_tickers(root: Path, environment: dict[str, str]) -> pd.DataFrame:
    """Whole metadata table, sent with the key in a header so it never sits in an address or a log line."""
    key = environment.get(NASDAQ_KEY_VARIABLE, "")
    if not key:
        raise PermissionError(f"{NASDAQ_KEY_VARIABLE} is not set, so no request was made")
    cache = root / FOLDER / "vendor_full" / "sharadar_tickers.csv"
    if cache.exists():
        return pd.read_csv(cache, dtype=str, keep_default_na=False)
    headers = {"X-Api-Token": key, "Accept": "application/json", "User-Agent": "quant-research"}
    frames, cursor = [], None
    for _ in range(100):
        query = "qopts.per_page=10000" + ("" if cursor is None else f"&qopts.cursor_id={cursor}")
        answer = urllib_transport(f"{TICKERS_URL}?{query}", headers)
        if answer.status != 200:
            raise RuntimeError(f"Nasdaq Data Link answered {answer.status} for the TICKERS table")
        payload = json.loads(answer.body)
        table = payload["datatable"]
        columns = [column["name"] for column in table["columns"]]
        frames.append(pd.DataFrame(table["data"], columns=columns).astype(str))
        cursor = payload.get("meta", {}).get("next_cursor_id")
        if not cursor:
            break
    combined = pd.concat(frames, ignore_index=True)
    cache.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(cache, index=False)
    return combined


def run_e12_cik_gate(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """The frozen CIK gate on the same 96 events as the frozen listing gate, then every event as a census."""
    limits = tomllib.loads((root / "config" / "edge_e12_vendor_gate.toml").read_text())["limits"]
    tickers = fetch_sharadar_tickers(root, environment)
    by_cik = securities_by_cik(tickers)
    with gzip.open(root / FOLDER / "events.csv.gz", "rt") as source:
        events = pd.read_csv(source, dtype={"issuer_cik": str, "symbol": str}, parse_dates=["signal_day"], keep_default_na=False)
    lookup = {(row.symbol, f"{row.signal_day:%Y-%m-%d}"): row.issuer_cik for row in _records(events)}
    frozen = json.loads((root / "reports" / "e12_listing_gate.json").read_text())
    rows = []
    for row in frozen["rows"]:
        cik = lookup[(row["symbol"], row["signal_day"])]
        securities = by_cik.get(cik.lstrip("0"), [])
        verdict = vendor_verdict(securities, pd.Timestamp(row["signal_day"]))
        rows.append(
            {key: row[key] for key in ("period", "status", "symbol", "signal_day")}
            | {"tiingo_verdict": row["verdict"], "verdict": verdict, "share_classes": len(securities)}
        )
    gate = evaluate_listing_gate(rows, limits["overall"], limits["exited"], limits["survivor_gap"])
    by_period = {
        period: evaluate_listing_gate([row for row in rows if row["period"] == period], limits["overall"], limits["exited"], limits["survivor_gap"])
        for period in sorted({row["period"] for row in rows})
    }
    current = json.loads((root / FOLDER / "company_tickers.json").read_text())
    today = {str(row["cik_str"]) for row in current.values()}
    census = []
    for event in _records(events):
        census.append(
            {
                "year": event.signal_day.year,
                "current": event.issuer_cik in today,
                "usable": bool(5.0 <= event.last_price <= 5000.0 and event.dollars >= 50_000.0),
                "covered": vendor_verdict(by_cik.get(event.issuer_cik, []), event.signal_day) == "covered",
            }
        )
    frame = pd.DataFrame(census)
    frame["period"] = pd.cut(frame["year"], [2005, 2010, 2015, 2019, 2022], labels=["2006-2010", "2011-2015", "2016-2019", "2020-2022"]).astype(str)
    table = [
        {"period": period, "issuer_in_sec_current_list": bool(flag), "usable": bool(usable), "events": len(group), "covered": round(float(group["covered"].mean()), 3)}
        for (period, flag, usable), group in frame.groupby(["period", "current", "usable"])
    ]
    price_rows = tickers[tickers["table"].isin(("SEP", "stocks"))]
    payload = {
        "source": "Sharadar TICKERS through Nasdaq Data Link, metadata only. No prices, no returns.",
        "tickers_rows": len(tickers),
        "price_table_securities": len(price_rows),
        "price_securities_with_cik": int(sum(len(values) for values in by_cik.values())),
        "frozen_gate": gate,
        "frozen_gate_by_period": by_period,
        "verdicts": dict(Counter(row["verdict"] for row in rows)),
        "tiingo_missing_now_covered": sum(1 for row in rows if row["tiingo_verdict"] == "missing" and row["verdict"] == "covered"),
        "tiingo_covered_now_missing": sum(1 for row in rows if row["tiingo_verdict"] == "covered" and row["verdict"] != "covered"),
        "census": table,
        "rows": rows,
    }
    (root / "reports" / "e12_cik_gate.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload
