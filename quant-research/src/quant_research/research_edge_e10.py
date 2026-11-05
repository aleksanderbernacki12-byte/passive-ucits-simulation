"""E10 data audit on listing dates and costs. It fetches no price, because the protocol comes before any outcome."""

import hashlib
import json
import time
import tomllib
import urllib.request
import zipfile
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from typing import Any

import pandas as pd

from quant_research.edge.e10_sources import (
    DOCUMENT_SAMPLE,
    PRICE_CUTOFF,
    UNIVERSE_END,
    UNIVERSE_START,
    COMPLETION_ITEM,
    SecClient,
    TiingoBudget,
    TiingoClient,
    Transport,
    BudgetExhausted,
    SecError,
    TiingoRateLimited,
    assess_capabilities,
    classify_registration,
    completion_reports,
    discontinued_on,
    distribution_day,
    document_check,
    document_sample,
    document_url,
    evaluate_gate,
    event_coverage,
    filing_directory,
    form_index_url,
    html_text,
    registration_documents,
    merge_filing_pages,
    parse_submissions,
    resolve_instrument,
    submissions_url,
    urllib_transport,
)
from quant_research.edge.spinoff import (
    LISTED_EXCHANGES,
    REGISTRATION_FORMS,
    classify_event_universe,
    event_standard_error,
    events_needed,
    exits_per_year,
    parse_form_index,
    minimum_event_decision,
    parse_ticker_list,
    power_at,
    required_annual_excess,
    trade_cost,
    withholding_break_even,
)

TICKER_LIST_URL = "https://apimedia.tiingo.com/docs/tiingo/daily/supported_tickers.zip"
OTC_EXCHANGES = ("PINK", "OTCMKTS", "OTCBB", "OTCQB", "OTCQX", "OTCGREY", "EXPM")
STILL_TRADING_FROM = "2026-01-01"
SPIN_YEAR_TOLERANCE = 1
FIRST_INDEX_YEAR = 2014
LAST_INDEX_YEAR = 2021
CALENDAR_TICKER = "SPY"
REPORTS_READ = 5
VERSIONS_READ = 4
GATE_WAIT_SECONDS = 3700.0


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


def run_independent_pilot(root: Path, snapshot: str) -> dict[str, Any]:
    """Events from a tax authority's table against the vendor's list. Tickers are from memory, so it proves no coverage."""
    config = tomllib.loads((root / "config" / "edge_e10.toml").read_text())
    listing = pd.read_csv(root / "data" / "raw" / snapshot / "supported_tickers.csv", dtype=str, keep_default_na=False)
    rows = []
    for event in config["independent"]:
        day = pd.Timestamp(event["day"])
        match = resolve_instrument(listing, (event["ticker"],), day)
        rows.append(
            {
                "company": event["company"],
                "parent": event["parent"],
                "tax_authority_day": event["day"],
                "ticker_from_memory": event["ticker"],
                "found": match is not None,
                "asset_type": None if match is None else match.asset_type,
                "exchange": None if match is None else match.exchange,
                "vendor_start": None if match is None else f"{match.start:%Y-%m-%d}",
                "start_gap_days": None if match is None else (match.start - day).days,
                "vendor_end": None if match is None else f"{match.end:%Y-%m-%d}",
            }
        )
    payload = {
        "snapshot": snapshot,
        "source": "Canada Revenue Agency, eligible spin-offs, table of approvals from 2020",
        "note": "A vendor list check, not the frozen gate. No session dates or prices were requested.",
        "events": len(rows),
        "found": sum(row["found"] for row in rows),
        "rows": rows,
    }
    (root / "reports" / "edge_e10_independent_pilot.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def run_tiingo_capabilities(
    root: Path, folder: Path, environment: Mapping[str, str], transport: Transport = urllib_transport
) -> dict[str, Any]:
    """Prices are read only for frozen instruments outside the event list, and only the answers are written down."""
    config = tomllib.loads((root / "config" / "edge_e10.toml").read_text())
    controls = config["control"]
    tickers = frozenset(str(control["ticker"]) for control in controls.values())
    client = TiingoClient(environment, TiingoBudget(folder / "tiingo_budget.json"), tickers, transport)
    frames = {
        name: client.control_prices(control["ticker"], pd.Timestamp(control["start"]), pd.Timestamp(control["end"]))
        for name, control in controls.items()
    }
    payload = {"controls": controls, "answers": assess_capabilities(frames)}
    (root / "reports" / "edge_e10_tiingo_capabilities.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def _cached(path: Path, fetch: Callable[[], str]) -> str:
    """Every answer is kept and written whole, so a stopped run resumes without asking twice."""
    if path.exists():
        return path.read_text()
    text = fetch()
    partial = path.with_name(f"{path.name}.partial")
    partial.write_text(text)
    partial.replace(path)
    return text


def _decode(body: bytes) -> str:
    return body.decode("utf-8", errors="replace")


def _registration_rows(client: SecClient, cache: Path, first_year: int, last_year: int) -> pd.DataFrame:
    """Keeps only the registration lines of each quarter, since a full index file is about 40 MB."""
    frames = []
    for year in range(first_year, last_year + 1):
        for quarter in range(1, 5):
            url = form_index_url(year, quarter)

            def relevant(address: str = url) -> str:
                rows = _decode(client.get(address)).splitlines()
                return "\n".join(row for row in rows if row.startswith(REGISTRATION_FORMS))

            frames.append(_cached(cache / f"form_{year}_{quarter}.idx", relevant))
    index = parse_form_index("\n".join(frames))
    return index[index["form"].isin(REGISTRATION_FORMS)].sort_values("filed")


def _decide_registration(client: SecClient, cache: Path, cik: str, group: pd.DataFrame) -> dict[str, Any]:
    last = group.iloc[-1]
    summary = {"cik": cik, "company": str(last["company"]), "first_filed": f"{group.iloc[0]['filed']:%Y-%m-%d}"}
    documents: list[str] = []
    decision = classify_registration("")
    try:
        for version in group.iloc[::-1].head(VERSIONS_READ).itertuples():
            directory = filing_directory(cik, Path(str(version.path)).stem)
            items = json.loads(client.get(f"{directory}/index.json"))["directory"]["item"]
            documents = registration_documents(items)
            decision = classify_registration(" ".join(html_text(_decode(client.get(f"{directory}/{name}"))) for name in documents))
            if decision.label == "spin_off":
                break
    except SecError as error:
        return {**summary, "label": "review_fetch_failed", "reason": str(error)}
    if decision.label != "spin_off":
        return {**summary, "label": decision.label, "reason": decision.reason, "documents": documents}
    if decision.exchange is None:
        return {**summary, "label": "review_no_exchange", "reason": "no listed exchange in the text"}
    company = parse_submissions(
        json.loads(_cached(cache / f"sub_{cik}.json", lambda: _decode(client.get(submissions_url(cik)))))
    )
    older = []
    for page in company.older_pages:
        address = f"https://data.sec.gov/submissions/{page}"
        older.append(json.loads(_cached(cache / page, lambda: _decode(client.get(address)))))
    company = merge_filing_pages(company, older)
    day = None
    for report in completion_reports(company.filings, pd.Timestamp(last["filed"])).head(REPORTS_READ).itertuples():
        page = html_text(_decode(client.get(document_url(cik, str(report.accession), str(report.document)))))
        found = distribution_day(page, completion_report=COMPLETION_ITEM in str(report.items))
        if found is not None and found <= pd.Timestamp(str(report.filed)):
            day = found
            break
    if day is None:
        return {**summary, "label": "review_no_distribution_day", "reason": f"no date in the first {REPORTS_READ} 8-K forms"}
    if not UNIVERSE_START <= day <= UNIVERSE_END:
        return {**summary, "label": "outside_period", "reason": f"{day:%Y-%m-%d}"}
    exit_day = discontinued_on(company.filings, day)
    return {
        **summary,
        "label": "event",
        "parent": decision.parent,
        "ratio": decision.ratio,
        "exchange": decision.exchange,
        "distribution_day": f"{day:%Y-%m-%d}",
        "sec_symbols": list(dict.fromkeys((*decision.symbols, *company.tickers))),
        "former_names": list(company.former_names),
        "exit_day": None if exit_day is None else f"{exit_day:%Y-%m-%d}",
    }


def _event_universe(
    client: SecClient, cache: Path, first_year: int, last_year: int
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Decided from SEC papers alone, one checkpoint per company. No price can reach this function."""
    registrations = _registration_rows(client, cache, first_year, last_year)
    events: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    for cik, group in registrations.groupby("cik"):
        cik_text = str(cik)
        record = json.loads(
            _cached(cache / f"decision_{cik_text}.json", lambda: json.dumps(_decide_registration(client, cache, cik_text, group)))
        )
        if record["label"] == "event":
            events.append(
                {
                    **record,
                    "distribution_day": pd.Timestamp(record["distribution_day"]),
                    "exit_day": None if record["exit_day"] is None else pd.Timestamp(record["exit_day"]),
                }
            )
        else:
            excluded.append(record)
    return events, excluded


def run_e10_gate(
    root: Path,
    ticker_snapshot: str,
    environment: Mapping[str, str],
    sec_transport: Transport = urllib_transport,
    tiingo_transport: Transport = urllib_transport,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """The frozen gate on identifiers and dates. It stops before any return, whatever the outcome."""
    client = SecClient(environment, sec_transport, sleep=sleep)
    folder = root / "data" / "raw" / f"E10GATE-{ticker_snapshot.split('-')[1]}"
    cache = folder / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    tiingo = TiingoClient(environment, TiingoBudget(folder / "tiingo_budget.json"), transport=tiingo_transport, sleep=sleep)
    events, excluded = _event_universe(client, cache, FIRST_INDEX_YEAR, LAST_INDEX_YEAR)
    listing = pd.read_csv(root / "data" / "raw" / ticker_snapshot / "supported_tickers.csv", dtype=str, keep_default_na=False)

    def calendar_days() -> str:
        days = tiingo.session_dates(CALENDAR_TICKER, UNIVERSE_START, PRICE_CUTOFF)
        return json.dumps([] if days is None else [f"{day:%Y-%m-%d}" for day in days])

    calendar = pd.DatetimeIndex(pd.to_datetime(json.loads(_cached(cache / "calendar.json", calendar_days))))
    rows: list[dict[str, Any]] = []
    for event in events:
        day = event["distribution_day"]
        match = resolve_instrument(listing, tuple(event["sec_symbols"]), day)
        row = {key: event[key] for key in ("cik", "company", "distribution_day", "exit_day", "sec_symbols", "parent", "ratio")}
        row.update(ticker=None, vendor_start=None, vendor_end=None, exited=event["exit_day"] is not None)
        if match is None:
            rows.append({**row, "priced": False, "exited_priced": False, "reason": "no instrument fits the date"})
            continue
        ticker = match.ticker

        def metadata_text(symbol: str = ticker) -> str:
            return json.dumps(tiingo.metadata(symbol))

        metadata = json.loads(_cached(cache / f"meta_{ticker}_{day:%Y%m%d}.json", metadata_text))
        start = pd.Timestamp(metadata["startDate"]).tz_localize(None) if metadata and metadata.get("startDate") else None
        end = pd.Timestamp(metadata["endDate"]).tz_localize(None) if metadata and metadata.get("endDate") else None
        sessions = None
        if start is not None and end is not None:
            first, last = start, end

            def session_text(symbol: str = ticker) -> str:
                days = tiingo.session_dates(symbol, first, last)
                return json.dumps([] if days is None else [f"{value:%Y-%m-%d}" for value in days])

            stored = json.loads(_cached(cache / f"days_{ticker}_{day:%Y%m%d}.json", session_text))
            sessions = pd.DatetimeIndex(pd.to_datetime(stored))
        coverage = event_coverage(start, end, sessions, calendar, day, event["exit_day"])
        rows.append({**row, **coverage, "ticker": ticker, "vendor_start": start, "vendor_end": end})
    frame = pd.DataFrame(rows)
    checked = document_sample(frame) if len(frame) else frame
    differences = [
        {"cik": row["cik"], "company": row["company"], "differences": found}
        for row in checked.to_dict("records")
        if (found := document_check(row))
    ]
    reviews = sum(row["label"].startswith("review") for row in excluded)
    result = evaluate_gate(
        frame.drop(columns=["sec_symbols"]) if len(frame) else frame.assign(priced=[], exited=[], exited_priced=[]),
        len(checked),
        len(checked) - len(differences),
        reviews,
    )
    labels = pd.Series([row["label"] for row in excluded], dtype=str).value_counts().to_dict()
    payload = {
        "status": result.status,
        "stopped_before_returns": True,
        "events": result.coverage.events,
        "priced_share": round(result.coverage.priced_share, 4),
        "exited": int(frame["exited"].sum()) if len(frame) else 0,
        "exited_priced_share": round(result.coverage.exited_priced_share, 4),
        "documents_checked": result.documents_checked,
        "documents_required": DOCUMENT_SAMPLE,
        "documents_matched": result.documents_matched,
        "unresolved_for_review": result.unresolved_events,
        "excluded_by_label": {str(key): int(value) for key, value in labels.items()},
        "document_differences": differences,
        "unpriced_reasons": pd.Series(
            [row["reason"] for row in rows if not row["priced"]], dtype=str
        ).value_counts().to_dict(),
    }
    (folder / "cache" / "events.json").write_text(frame.to_json(orient="records", date_format="iso"))
    (folder / "cache" / "excluded.json").write_text(json.dumps(excluded, indent=1))
    (root / "reports" / "edge_e10_gate.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def run_e10_gate_until_done(
    root: Path,
    ticker_snapshot: str,
    environment: Mapping[str, str],
    sec_transport: Transport = urllib_transport,
    tiingo_transport: Transport = urllib_transport,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Waits out the hourly limit and resumes from its checkpoints. Any other failure stops the run."""
    while True:
        try:
            return run_e10_gate(root, ticker_snapshot, environment, sec_transport, tiingo_transport, sleep)
        except (BudgetExhausted, TiingoRateLimited) as limit:
            if "monthly" in str(limit):
                raise
            sleep(GATE_WAIT_SECONDS)


def run_e10_power_review(root: Path) -> dict[str, Any]:
    """Design review only. Standard deviation, clustering and effect sizes are stated assumptions, not measurements."""
    review = tomllib.loads((root / "config" / "edge_e10.toml").read_text())["power_review"]
    rows = []
    for sd in review["event_sd"]:
        for events in review["events"]:
            error = event_standard_error(events, sd, review["cluster_size"], review["correlation"])
            rows.append(
                {
                    "events": events,
                    "event_sd": sd,
                    "standard_error": round(error, 4),
                    "smallest_effect_for_80_percent_power": round(error * (2.0 + 0.8416), 4),
                    "power": {
                        name: round(power_at(effect, events, sd, review["cluster_size"], review["correlation"]), 3)
                        for name, effect in review["effects"].items()
                    },
                }
            )
    needed = {
        f"{name}_sd_{sd}": events_needed(effect, sd, 0.8, review["cluster_size"], review["correlation"])
        for name, effect in review["effects"].items()
        for sd in review["event_sd"]
    }
    payload = {"assumptions": review, "rows": rows, "events_for_80_percent_power": needed}
    (root / "reports" / "e10_power_review.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def run_e10_event_audit(root: Path, gate_folder: str) -> dict[str, Any]:
    """Counts only. Reads local SEC evidence and the written review, makes no request and holds no vendor date."""
    evidence = json.loads((root / "data" / "raw" / gate_folder / "cache" / "audit" / "evidence.json").read_text())
    review = tomllib.loads((root / "config" / "edge_e10_event_review.toml").read_text())
    audit = classify_event_universe(evidence, review)
    audit["decision_on_minimum_events"] = minimum_event_decision(audit["frozen_upper_bound"])
    audit["blind_review"] = review.get("blind_review", {})
    (root / "reports" / "e10_event_audit.json").write_text(json.dumps(audit, indent=1) + "\n")
    return audit
