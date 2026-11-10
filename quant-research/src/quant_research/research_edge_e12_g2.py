"""E12-G2 runs. Sample from SEC signals, then eligibility from SEC documents, and only then the vendor join. No prices, no returns."""

import gzip
import hashlib
import json
import re
import tomllib
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

from quant_research.edge.e10_sources import SecClient, document_url, merge_filing_pages, parse_submissions, submissions_url
from quant_research.edge.e12_g2 import (
    document_text,
    float_group,
    identify_security,
    is_registered_fund,
    newcombe_difference,
    parse_public_float,
    pick_annual_report,
    stratified_weighted_share,
    venue_from_report,
    wilson_interval,
)
from quant_research.edge.e12_power import bonferroni_t, calendar_minimum_effect, effective_events_fast
from quant_research.edge.insider_us import routine_issuers
from quant_research.research_edge_e12 import FOLDER, _records, _usable, fetch_sharadar_tickers

CONFIG = "config/edge_e12_g2.toml"
REVIEW = "config/edge_e12_g2_review.toml"
PERIODS = {"2006-2010": (2006, 2010), "2011-2015": (2011, 2015), "2016-2019": (2016, 2019), "2020-2022": (2020, 2022)}
_MARKET_WORDS = re.compile(
    r"new york stock exchange|nyse|nasdaq|american stock exchange|amex|otc bulletin board|otcbb|pink sheets|otc markets|otcqb|otcqx"
    r"|over-the-counter|no established public trading market|section 12\(b\)"
)


def _rules(root: Path) -> dict[str, Any]:
    return tomllib.loads((root / CONFIG).read_text())


def _key(seed: str, identifier: str) -> str:
    return hashlib.sha256(f"{seed}:{identifier}".encode()).hexdigest()


def _period(year: int) -> str:
    return next(name for name, (low, high) in PERIODS.items() if low <= year <= high)


def _events(root: Path) -> pd.DataFrame:
    with gzip.open(root / FOLDER / "events.csv.gz", "rt") as source:
        return pd.read_csv(source, dtype={"issuer_cik": str, "symbol": str}, parse_dates=["signal_day"], keep_default_na=False)


def population_frames(events: pd.DataFrame, rules: dict[str, Any]) -> dict[str, pd.DataFrame]:
    """P0 all signals in the window, P1 the usable non-routine ones, and the part below the price floor kept for diagnosis."""
    population = rules["population"]
    window = events[(events["signal_day"] >= pd.Timestamp(population["first_signal"])) & (events["signal_day"] <= pd.Timestamp(population["last_signal"]))]
    routine = routine_issuers(window)
    kept = window[~routine]
    usable = _usable(kept)
    same = kept["same_day_same_price"].astype(str) == "True"
    below = kept[(kept["last_price"] < population["price_floor"]) & (kept["dollars"] >= population["minimum_dollars"]) & ~same]
    return {"all": window, "non_routine": kept, "usable": usable, "below_floor": below}


def draw_sample(root: Path) -> dict[str, Any]:
    """Hash order over every usable signal. One event per issuer, none from an issuer in the first gate."""
    rules = _rules(root)
    sample = rules["sample"]
    events = _events(root)
    frames = population_frames(events, rules)
    first_gate = json.loads((root / "reports" / "e12_listing_gate.json").read_text())["rows"]
    lookup = {(row.symbol, f"{row.signal_day:%Y-%m-%d}"): row.issuer_cik for row in _records(events)}
    excluded = {lookup[(row["symbol"], row["signal_day"])] for row in first_gate}
    current = {str(row["cik_str"]) for row in json.loads((root / FOLDER / "company_tickers.json").read_text()).values()}

    def rows(frame: pd.DataFrame) -> list[dict[str, Any]]:
        listed = []
        for event in _records(frame):
            listed.append(
                {
                    "id": f"{event.issuer_cik}|{event.signal_day:%Y-%m-%d}",
                    "cik": event.issuer_cik,
                    "name": event.issuer_name,
                    "symbol": event.symbol,
                    "signal_day": f"{event.signal_day:%Y-%m-%d}",
                    "period": _period(event.signal_day.year),
                    "current": event.issuer_cik in current,
                    "last_price": float(event.last_price),
                    "dollars": float(event.dollars),
                    "trigger_accession": event.trigger_accession,
                }
            )
        return sorted(listed, key=lambda row: _key(sample["seed"], row["id"]))

    used: set[str] = set(excluded)
    cells: Counter[tuple[str, bool]] = Counter()
    chosen = []
    for row in rows(frames["usable"]):
        cell = (row["period"], row["current"])
        if row["cik"] in used or cells[cell] >= sample["per_cell"]:
            continue
        used.add(row["cik"])
        cells[cell] += 1
        chosen.append(row | {"frame": "usable"})
    diagnostic: list[dict[str, Any]] = []
    for row in rows(frames["below_floor"]):
        if len(diagnostic) >= sample["diagnostic_below_floor"]:
            break
        if row["cik"] in used:
            continue
        used.add(row["cik"])
        diagnostic.append(row | {"frame": "below_floor"})
    usable = frames["usable"].assign(
        period=[_period(day.year) for day in frames["usable"]["signal_day"]], current=frames["usable"]["issuer_cik"].isin(current)
    )
    population = {f"{period}/{flag}": len(group) for (period, flag), group in usable.groupby(["period", "current"])}
    payload = {
        "seed": sample["seed"],
        "counts": {name: len(frame) for name, frame in frames.items()},
        "usable_issuers": int(frames["usable"]["issuer_cik"].nunique()),
        "first_gate_issuers_excluded": len(excluded),
        "population_cells": population,
        "sample_cells": {f"{period}/{flag}": count for (period, flag), count in sorted(cells.items())},
        "rows": chosen + diagnostic,
    }
    (root / "reports" / "e12_g2_sample.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def _company(root: Path, cik: str, client: SecClient | None) -> tuple[dict[str, Any], pd.DataFrame]:
    cache = root / FOLDER / "submissions"
    path = cache / f"{int(cik)}.json"
    if not path.exists():
        if client is None:
            raise FileNotFoundError(path)
        path.write_text(client.get(submissions_url(cik)).decode())
    payload: dict[str, Any] = json.loads(path.read_text())
    company = parse_submissions(payload)
    pages = []
    for name in company.older_pages:
        page = cache / "pages" / name
        if not page.exists():
            if client is None:
                raise FileNotFoundError(page)
            page.parent.mkdir(exist_ok=True)
            page.write_text(client.get(f"https://data.sec.gov/submissions/{name}").decode())
        pages.append(json.loads(page.read_text()))
    return payload, merge_filing_pages(company, pages).filings


def _report_text(root: Path, cik: str, report: dict[str, Any], client: SecClient | None) -> str:
    cache = root / FOLDER / "g2_reports" / f"{report['accession']}.txt"
    if not cache.exists():
        if client is None:
            raise FileNotFoundError(cache)
        document = str(report["document"] or "")
        if document:
            url = document_url(cik, str(report["accession"]), document)
        else:
            url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{str(report['accession']).replace('-', '')}/{report['accession']}.txt"
        raw = client.get(url).decode("utf-8", errors="replace")
        cache.parent.mkdir(exist_ok=True)
        cache.write_text(document_text(raw)[:600_000])
    return cache.read_text()


def _snippets(text: str, limit: int = 6) -> list[str]:
    low = text.lower()
    return [text[max(0, found.start() - 160) : found.end() + 160] for found in list(_MARKET_WORDS.finditer(low))[:limit]]


def classify_event(root: Path, row: dict[str, Any], rules: dict[str, Any], client: SecClient | None) -> dict[str, Any]:
    """Eligibility from SEC documents dated before the signal. The vendor is not read here."""
    venue_rules = rules["venue"]
    payload, filings = _company(root, row["cik"], client)
    day = pd.Timestamp(row["signal_day"])
    forms = list(filings["form"])
    fund = is_registered_fund(forms, rules["instrument"]["fund_forms"])
    business_development = "N-54A" in forms
    report = pick_annual_report(filings, day, venue_rules["annual_forms"], venue_rules["report_window_days"])
    result: dict[str, Any] = {
        "id": row["id"],
        "fund": fund,
        "business_development_company": business_development,
        "sic": str(payload.get("sic", "")),
        "names": [str(payload.get("name", "")), *(str(item["name"]) for item in payload.get("formerNames", []))],
        "report": None,
        "public_float": None,
        "snippets": [],
    }
    listing = filings[filings["form"].isin(venue_rules["listing_forms"]) & (filings["filed"] < day)]
    delisting = filings[filings["form"].isin(venue_rules["delisting_forms"]) & (filings["filed"] < day)]
    if report is None:
        if len(listing) and (delisting.empty or delisting["filed"].max() < listing["filed"].max()):
            return result | {"venue": "exchange", "venue_reason": "listing_form_no_report"}
        return result | {"venue": "review", "venue_reason": "no_report"}
    text = _report_text(root, row["cik"], report, client)
    venue, reason = venue_from_report(text, pd.Timestamp(report["filed"]), pd.Timestamp(venue_rules["nasdaq_twelve_g_until"]))
    since = filings[(filings["filed"] > pd.Timestamp(report["filed"])) & (filings["filed"] < day)]
    if venue == "otc" and since["form"].isin(venue_rules["listing_forms"]).any():
        venue, reason = "review", "listing_form_after_report"
    if venue == "exchange" and since["form"].isin(venue_rules["delisting_forms"]).any():
        venue, reason = "review", "delisting_form_after_report"
    public_float = parse_public_float(text)
    return result | {
        "venue": venue,
        "venue_reason": reason,
        "report": {"form": report["form"], "filed": f"{pd.Timestamp(report['filed']):%Y-%m-%d}", "accession": report["accession"]},
        "public_float": public_float,
        "float_group": float_group(public_float),
        "snippets": _snippets(text) if venue == "review" else [],
    }


def run_e12_g2_classify(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    rules = _rules(root)
    sample = json.loads((root / "reports" / "e12_g2_sample.json").read_text())
    client = SecClient(environment)
    rows = [classify_event(root, row, rules, client) for row in sample["rows"]]
    payload = {
        "note": "SEC documents only, dated before each signal. Written before any vendor join.",
        "venues": dict(Counter(row["venue"] for row in rows)),
        "reasons": dict(Counter(row["venue_reason"] for row in rows)),
        "funds": sum(row["fund"] for row in rows),
        "rows": rows,
    }
    (root / "reports" / "e12_g2_classification.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def _final_venue(row: dict[str, Any], reviews: dict[str, Any]) -> tuple[str, str]:
    review = reviews.get(row["id"])
    if review is not None:
        return str(review["venue"]), f"hand: {review['reason']}"
    return str(row["venue"]), str(row["venue_reason"])


def _share(rows: list[dict[str, Any]]) -> dict[str, Any]:
    hits = sum(row["verdict"] == "covered" for row in rows)
    low, high = wilson_interval(hits, len(rows))
    return {"events": len(rows), "covered": hits, "share": hits / len(rows) if rows else None, "low": low, "high": high}


def evaluate_g2(rows: list[dict[str, Any]], population: dict[str, int], limits: dict[str, Any]) -> dict[str, Any]:
    """Frozen limits on the primary universe: operating companies on a national exchange at the signal date."""
    usable = [row for row in rows if row["frame"] == "usable"]
    operating = [row for row in usable if not row["fund"]]
    primary = [row for row in operating if row["final_venue"] == "exchange"]
    listed = [row for row in primary if row["current"]]
    gone = [row for row in primary if not row["current"]]
    cells = []
    otc_cells, unknown_cells = [], []
    for cell, size in population.items():
        period, flag = cell.split("/")
        members = [row for row in usable if row["period"] == period and str(row["current"]) == flag]
        ops = [row for row in members if not row["fund"]]
        prim = [row for row in ops if row["final_venue"] == "exchange"]
        if members and prim:
            cells.append((round(size * len(prim) / len(members)), sum(row["verdict"] == "covered" for row in prim), len(prim)))
        otc_cells.append((size, sum(row["final_venue"] == "otc" for row in ops), len(ops)))
        unknown_cells.append((size, sum(row["final_venue"] == "review" for row in ops), len(ops)))
    overall, overall_low, overall_high = stratified_weighted_share(cells)
    otc, otc_low, otc_high = stratified_weighted_share(otc_cells)
    unknown, unknown_low, unknown_high = stratified_weighted_share(unknown_cells)
    listed_share, gone_share = _share(listed), _share(gone)
    gap, gap_low, gap_high = newcombe_difference(listed_share["covered"], len(listed), gone_share["covered"], len(gone))
    groups = {}
    for group in sorted({str(row.get("float_group")) for row in primary}):
        groups[group] = _share([row for row in primary if str(row.get("float_group")) == group])
    group_ok = all(
        value["share"] >= limits["size_group_floor"] for value in groups.values() if value["events"] >= limits["size_group_minimum_events"]
    )
    checks = {
        "discontinued_point": gone_share["share"] >= limits["discontinued_point"],
        "discontinued_lower": gone_share["low"] >= limits["discontinued_lower"],
        "gap_point": gap <= limits["gap_point"],
        "gap_upper": gap_high <= limits["gap_upper"],
        "overall_weighted": overall >= limits["overall_weighted"],
        "size_groups": group_ok,
        "otc_share": otc <= limits["otc_share_max"],
        "unknown_venue": unknown <= limits["unknown_venue_max"],
    }
    return {
        "primary_events": len(primary),
        "listed": listed_share,
        "discontinued": gone_share,
        "gap": {"point": gap, "low": gap_low, "high": gap_high},
        "overall_weighted": {"share": overall, "low": overall_low, "high": overall_high},
        "otc_share_of_operating": {"share": otc, "low": otc_low, "high": otc_high},
        "unknown_venue_share": {"share": unknown, "low": unknown_low, "high": unknown_high},
        "float_groups": groups,
        "checks": checks,
        "passed": all(checks.values()),
    }


def run_e12_g2_coverage(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    rules = _rules(root)
    identity = rules["identity"]
    sample = json.loads((root / "reports" / "e12_g2_sample.json").read_text())
    classified = {row["id"]: row for row in json.loads((root / "reports" / "e12_g2_classification.json").read_text())["rows"]}
    review_path = root / REVIEW
    reviews = tomllib.loads(review_path.read_text()).get("events", {}) if review_path.exists() else {}
    tickers = fetch_sharadar_tickers(root, environment)
    tickers = tickers[tickers["table"].isin(identity["price_tables"])]
    rows = []
    for event in sample["rows"]:
        facts = classified[event["id"]]
        venue, reason = _final_venue(facts, reviews)
        names = [event["name"], *facts["names"]]
        found = identify_security(
            tickers, event["cik"], event["symbol"], names, pd.Timestamp(event["signal_day"]), identity["name_similarity"], identity["hold_calendar_days"]
        )
        rows.append(
            event
            | {key: facts[key] for key in ("fund", "business_development_company", "sic", "public_float")}
            | {"float_group": facts.get("float_group", "unknown"), "final_venue": venue, "venue_basis": reason, "rule_venue": facts["venue"]}
            | found
        )
    gate = evaluate_g2(rows, sample["population_cells"], rules["limits"])
    rule_only = evaluate_g2([row | {"final_venue": row["rule_venue"]} for row in rows], sample["population_cells"], rules["limits"])
    usable = [row for row in rows if row["frame"] == "usable" and not row["fund"]]
    by = {
        "otc": _share([row for row in usable if row["final_venue"] == "otc"]),
        "venue_unresolved": _share([row for row in usable if row["final_venue"] == "review"]),
        "funds": _share([row for row in rows if row["frame"] == "usable" and row["fund"]]),
        "business_development_companies": _share([row for row in usable if row["business_development_company"]]),
        "below_floor_all": _share([row for row in rows if row["frame"] == "below_floor"]),
        "below_floor_exchange": _share([row for row in rows if row["frame"] == "below_floor" and row["final_venue"] == "exchange"]),
    }
    primary = [row for row in usable if row["final_venue"] == "exchange"]
    payload = {
        "source": "Sharadar TICKERS metadata, SEP and SFP. Metadata does not prove a complete or correctly adjusted series.",
        "gate": gate,
        "gate_frozen_rule_without_hand_calls": rule_only,
        "groups": by,
        "by_period": {
            period: {
                "listed": _share([row for row in primary if row["period"] == period and row["current"]]),
                "discontinued": _share([row for row in primary if row["period"] == period and not row["current"]]),
            }
            for period in PERIODS
        },
        "verdicts_primary": dict(Counter(row["verdict"] for row in primary)),
        "routes_primary": dict(Counter(str(row["route"]) for row in primary)),
        "rows": rows,
    }
    (root / "reports" / "e12_g2_coverage.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def run_e12_g2_first_gate_diagnostic(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """The 96 events of the failed gate under the G2 identity rules. Diagnosis only: the frozen result stays as it is."""
    rules = _rules(root)
    identity = rules["identity"]
    events = _events(root)
    lookup = {(row.symbol, f"{row.signal_day:%Y-%m-%d}"): row for row in _records(events)}
    tickers = fetch_sharadar_tickers(root, environment)
    tickers = tickers[tickers["table"].isin(identity["price_tables"])]
    client = SecClient(environment)
    rows = []
    for row in json.loads((root / "reports" / "e12_cik_gate.json").read_text())["rows"]:
        event = lookup[(row["symbol"], row["signal_day"])]
        sample_row = {"id": f"{event.issuer_cik}|{row['signal_day']}", "cik": event.issuer_cik, "signal_day": row["signal_day"]}
        facts = classify_event(root, sample_row, rules, client)
        names = [event.issuer_name, *facts["names"]]
        found = identify_security(
            tickers, event.issuer_cik, event.symbol, names, event.signal_day, identity["name_similarity"], identity["hold_calendar_days"]
        )
        rows.append(
            {key: row[key] for key in ("period", "status", "symbol", "signal_day", "verdict")}
            | {"cik": event.issuer_cik, "name": event.issuer_name, "price": float(event.last_price), "g2": found}
            | {key: facts.get(key) for key in ("fund", "venue", "venue_reason", "report", "float_group", "snippets")}
        )
    payload = {
        "note": "Diagnosis of the failed frozen CIK gate. Not a new gate result.",
        "frozen_verdicts": dict(Counter(row["verdict"] for row in rows)),
        "g2_verdicts": dict(Counter(row["g2"]["verdict"] for row in rows)),
        "venues": dict(Counter(str(row["venue"]) for row in rows)),
        "rows": rows,
    }
    (root / "reports" / "e12_g2_first_gate_diagnostic.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def run_e12_g2_feasibility(root: Path) -> dict[str, Any]:
    """Counts and power on the usable signal dates, scaled by the measured eligible share. No return is read."""
    rules = _rules(root)
    coverage = json.loads((root / "reports" / "e12_g2_coverage.json").read_text())
    frames = population_frames(_events(root), rules)
    usable = frames["usable"]
    otc = coverage["gate"]["otc_share_of_operating"]["share"]
    unknown = coverage["gate"]["unknown_venue_share"]["share"]
    funds = coverage["groups"]["funds"]["events"] / max(1, sum(1 for row in coverage["rows"] if row["frame"] == "usable"))
    eligible_share = (1 - funds) * (1 - otc - unknown)
    feasibility = rules["feasibility"]
    windows = {"2006-2022": ("2006-01-01", "2022-09-15", 201), "2016-2022": ("2016-01-01", "2022-09-15", 81)}
    out = {}
    for label, (start, stop, months) in windows.items():
        part = usable[(usable["signal_day"] >= pd.Timestamp(start)) & (usable["signal_day"] <= pd.Timestamp(stop))]
        days = list(part["signal_day"])
        out[label] = {
            "usable_events": len(part),
            "eligible_estimate": round(len(part) * eligible_share),
            "effective_at_0_02_correlation_usable": round(effective_events_fast(days, 91, 0.02), 1),
            "effective_at_0_02_correlation_scaled": round(effective_events_fast(days, 91, 0.02) * eligible_share, 1),
            "months": months,
            "minimum_yearly_alpha": round(calendar_minimum_effect(months, feasibility["monthly_sd"], bonferroni_t(feasibility["tests"])), 4),
        }
    float_groups = coverage["gate"]["float_groups"]
    payload = {
        "eligible_share_of_usable": round(eligible_share, 3),
        "windows": out,
        "float_groups_primary": {name: value["events"] for name, value in float_groups.items()},
        "informative_minimum_alpha": feasibility["informative_minimum_alpha"],
    }
    (root / "reports" / "e12_g2_feasibility.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload
