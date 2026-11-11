"""E17-D1 SEC ingestion: deal episodes from the quarterly index, terms at announcement, outcomes afterwards. No prices."""

import json
import math
import re
from dataclasses import replace
import tomllib
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.edge.e10_sources import SecClient, SecError, document_url, html_text
from quant_research.research_edge_e12 import _records
from quant_research.edge.merger_arb import (
    _AGREEMENT,
    _LISTING_SENTENCE,
    acceptance_in_new_york,
    announcement_terms,
    cash_price,
    classify_outcome,
    eligibility,
    next_open,
    shares_outstanding,
    target_symbol,
)
from quant_research.edge.e12_g2 import venue_from_report

CONFIG = "config/edge_e17_d1.toml"
FOLDER = Path("data/raw/E17SEC")
PERIODIC = ("10-K", "10-Q", "10-KSB", "10-QSB", "10KSB", "10QSB", "10-K405", "10-KT")
FUND_FORMS = ("N-CSR", "N-CSRS", "N-Q", "NPORT-P", "N-30D")
EPISODE_GAP_DAYS = 365
OUTCOME_HORIZON_DAYS = 3 * 365  # deviation, logged: SEC pages beyond three years after discovery are not fetched


def _rules(root: Path) -> dict[str, Any]:
    return tomllib.loads((root / CONFIG).read_text())


def episodes(rows: pd.DataFrame) -> pd.DataFrame:
    """One episode per target and burst of discovery forms. A gap over a year starts a new episode."""
    ordered = rows.assign(filed=pd.to_datetime(rows["filed"])).sort_values(["cik", "filed"])
    out = []
    for cik, group in ordered.groupby("cik"):
        start = None
        previous = None
        forms: list[str] = []
        for row in _records(group):
            if previous is not None and (row.filed - previous).days > EPISODE_GAP_DAYS:
                out.append({"cik": str(cik), "first_discovery": start, "forms": ",".join(sorted(set(forms))), "company": row.company})
                start, forms = None, []
            start = row.filed if start is None else start
            forms.append(str(row.form))
            previous = row.filed
        out.append({"cik": str(cik), "first_discovery": start, "forms": ",".join(sorted(set(forms))), "company": group.iloc[-1]["company"]})
    return pd.DataFrame(out)


class Fetcher:
    def __init__(self, root: Path, client: SecClient | None) -> None:
        self.root, self.client = root, client
        self.requests = 0

    def _get(self, url: str) -> bytes:
        if self.client is None:
            raise FileNotFoundError(url)
        self.requests += 1
        return self.client.get(url)

    def company(self, cik: str, start: str = "2006-01-01", end: str = "2023-01-31") -> tuple[dict[str, Any], pd.DataFrame]:
        folder = self.root / FOLDER / "submissions"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{int(cik)}.json"
        if not path.exists():
            path.write_bytes(self._get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"))
        payload: dict[str, Any] = json.loads(path.read_text())
        frames = [payload["filings"]["recent"]]
        for page in payload["filings"].get("files", []):
            if str(page.get("filingTo", "9999")) < start or str(page.get("filingFrom", "0000")) > end:
                continue  # Older pages outside the study window are never needed
            page_path = folder / str(page["name"])
            if not page_path.exists():
                page_path.write_bytes(self._get(f"https://data.sec.gov/submissions/{page['name']}"))
            frames.append(json.loads(page_path.read_text()))
        table = pd.concat(
            [
                pd.DataFrame(
                    {
                        "accession": frame["accessionNumber"], "form": frame["form"], "items": frame["items"],
                        "document": frame["primaryDocument"], "accepted": [acceptance_in_new_york(value) for value in frame["acceptanceDateTime"]],
                    }
                )
                for frame in frames
            ],
            ignore_index=True,
        )
        return payload, table.sort_values("accepted").reset_index(drop=True)

    def text(self, cik: str, accession: str, document: str) -> str:
        folder = self.root / FOLDER / "docs"
        folder.mkdir(parents=True, exist_ok=True)
        safe = re.sub(r"[^\w.-]", "_", f"{accession}_{document or 'full'}")
        path = folder / f"{safe}.txt"
        if not path.exists():
            if document:
                url = document_url(cik, accession, document)
            else:
                url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{accession}.txt"
            raw = self._get(url).decode("utf-8", errors="replace")
            path.write_text(html_text(raw)[:400_000] if "<" in raw[:2000] else raw[:400_000])
        return path.read_text()

    def exhibits(self, cik: str, accession: str) -> list[str]:
        folder = self.root / FOLDER / "indexes"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{accession}.json"
        if not path.exists():
            path.write_bytes(self._get(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/index.json"))
        items = json.loads(path.read_text())["directory"]["item"]
        return [str(item["name"]) for item in items if re.search(r"ex-?99|ex991|dex99", str(item["name"]), re.I) and str(item["name"]).endswith((".htm", ".html", ".txt"))]


def _announcement_text(fetcher: Fetcher, cik: str, row: Any) -> tuple[str, str]:
    text = fetcher.text(cik, row.accession, row.document)
    if cash_price(text) is not None:
        return text, str(row.document)
    for name in fetcher.exhibits(cik, row.accession)[:2]:
        exhibit = fetcher.text(cik, row.accession, name)
        if cash_price(exhibit) is not None:
            return exhibit, name
    return text, str(row.document)


def build_event(fetcher: Fetcher, episode: dict[str, Any], rules: dict[str, Any]) -> dict[str, Any]:
    cik = episode["cik"]
    start = (pd.Timestamp(episode["first_discovery"]) - pd.Timedelta(days=400)).strftime("%Y-%m-%d")
    horizon = min(pd.Timestamp(episode["first_discovery"]) + pd.Timedelta(days=OUTCOME_HORIZON_DAYS), pd.Timestamp(rules["period"]["outcome_censor"]))
    payload, filings = fetcher.company(cik, start, horizon.strftime("%Y-%m-%d"))
    base: dict[str, Any] = {"event_id": f"{cik}|{episode['first_discovery']:%Y-%m-%d}", "target_cik": cik, "target_name": payload.get("name")}
    if payload.get("entityType") == "other" or filings["form"].isin(FUND_FORMS).any():
        return base | {"stratum": "excluded", "reason": "fund"}
    discovery = pd.Timestamp(episode["first_discovery"]).tz_localize("America/New_York") + pd.Timedelta(days=1)
    lookback = discovery - pd.Timedelta(days=rules["discovery"]["announcement_lookback_days"] + 1)
    window = filings[(filings["accepted"] >= lookback) & (filings["accepted"] < discovery)]
    allowed = set(rules["discovery"]["announcement_forms"]) | set(rules["discovery"]["target_forms"])
    items = set(rules["discovery"]["announcement_items"])
    candidates = window[
        window["form"].isin(allowed) & ((window["form"] != "8-K") | window["items"].map(lambda value: bool(items & set(str(value).split(",")))))
    ]
    # Deal documents and agreement 8-Ks first, so a busy filer's routine 8-Ks cannot crowd the announcement out.
    primary_kinds = candidates["form"].isin(allowed - {"8-K"}) | candidates["items"].astype(str).str.contains("1.01")
    chosen = None
    for row in _records(candidates[primary_kinds])[:10]:
        text, document = _announcement_text(fetcher, cik, row)
        terms = announcement_terms(text)
        if terms.price is not None and (terms.agreement or terms.tender):
            chosen = (row, text, document, terms)
            break
    if chosen is not None:
        # A press release under item 7.01 or 8.01 can precede the agreement filing by a few days; the earliest one decides.
        earlier = candidates[~primary_kinds & (candidates["accepted"] < chosen[0].accepted) & (candidates["accepted"] >= chosen[0].accepted - pd.Timedelta(days=5))]
        for row in _records(earlier):
            text, document = _announcement_text(fetcher, cik, row)
            terms = announcement_terms(text)
            if terms.price is not None and (terms.agreement or terms.tender):
                chosen = (row, text, document, terms)
                break
    if chosen is None:
        return base | {"stratum": "excluded", "reason": "no_announcement_found", "candidates_read": len(candidates)}
    row, text, document, terms = chosen
    decision = row.accepted
    securities = filings[(filings["form"] == "425") & (filings["accepted"] <= decision) & (filings["accepted"] >= decision - pd.Timedelta(days=30))]
    if row.form == "425" or len(securities):
        terms = replace(terms, stock_or_mixed=True)  # Rule 425 covers only deals that offer securities
    first, last = pd.Timestamp(rules["period"]["first_announcement"]), pd.Timestamp(rules["period"]["last_announcement"])
    if not (first <= decision.tz_localize(None) <= last + pd.Timedelta(days=1)):
        return base | {"stratum": "out_of_period", "reason": "announcement_outside_period", "decision_time": str(decision)}
    reports = filings[filings["form"].isin(PERIODIC) & (filings["accepted"] < decision)]
    shares, shares_source, listed_in_report = None, None, False
    if len(reports):
        report = reports.iloc[-1]
        report_text = fetcher.text(cik, report["accession"], report["document"])
        shares = shares_outstanding(report_text)
        shares_source = report["accession"]
        annual = reports[reports["form"].isin(("10-K", "10-KSB", "10KSB", "10-K405", "10-KT"))]
        if len(annual):
            last = annual.iloc[-1]
            annual_text = report_text if last["accession"] == report["accession"] else fetcher.text(cik, last["accession"], last["document"])
            listed_in_report = venue_from_report(annual_text, last["accepted"].tz_localize(None))[0] == "exchange" or bool(
                _LISTING_SENTENCE.search(annual_text[:200_000])
            )
    equity = None if shares is None or terms.price is None else shares * terms.price
    eligibility_rules = rules["eligibility"]
    stratum, reason = eligibility(terms, equity, eligibility_rules["primary_minimum_usd"], eligibility_rules["primary_maximum_usd"], listed_in_report)
    event = base | {
        "decision_time": str(decision), "entry_open": str(next_open(decision)), "announcement_accession": row.accession,
        "announcement_form": row.form, "announcement_document": document, "source_url": document_url(cik, row.accession, document),
        "price": terms.price, "tender": terms.tender, "symbol": target_symbol(text, str(payload.get("name", ""))),
        "first_exchange_tag": terms.symbol, "listed_in_report": listed_in_report, "listed_sentence": terms.listed_sentence,
        "no_financing_condition": terms.no_financing_condition, "financing_condition": terms.financing_condition,
        "expected_close": terms.expected_close, "regulators": ",".join(terms.regulators), "shares_outstanding": shares,
        "shares_source": shares_source, "equity_value": equity, "stratum": stratum, "reason": reason,
        "going_private": bool(re.search(r"going\s+private|Rule\s+13e-3", text, re.I)),
    }
    if stratum not in ("primary", "large"):
        return event
    censor = min(pd.Timestamp(rules["period"]["outcome_censor"]), horizon)  # outcomes are read for at most three years
    return event | outcome_fields(fetcher, cik, filings, decision, censor)


def run_e17_events(root: Path, environment: dict[str, str], years: tuple[int, ...] | None = None) -> dict[str, Any]:
    rules = _rules(root)
    rows = pd.read_csv(root / FOLDER / "discovery_rows.csv", dtype=str)
    table = episodes(rows)
    table = table[(table["first_discovery"] >= pd.Timestamp("2007-01-01")) & (table["first_discovery"] <= pd.Timestamp("2022-06-30"))]
    if years:
        table = table[table["first_discovery"].dt.year.isin(years)]
    fetcher = Fetcher(root, SecClient(environment) if environment else None)
    out_path = root / FOLDER / ("events.jsonl" if not years else f"events_{'_'.join(map(str, years))}.jsonl")
    done: dict[str, dict[str, Any]] = {}
    if out_path.exists():
        for line in out_path.read_text().splitlines():
            record = json.loads(line)
            done[record["event_id"]] = record
    with out_path.open("a") as sink:
        for episode in [{str(key): value for key, value in record.items()} for record in table.to_dict("records")]:
            key = f"{episode['cik']}|{episode['first_discovery']:%Y-%m-%d}"
            if key in done:
                continue
            try:
                event = build_event(fetcher, episode, rules)
            except Exception as error:  # A single malformed filing is recorded, not allowed to stop the run.
                event = {"event_id": key, "target_cik": episode["cik"], "stratum": "error", "reason": f"{type(error).__name__}: {error}"[:300]}
            done[key] = event
            sink.write(json.dumps(event, default=str) + "\n")
            sink.flush()
    counts = Counter((record.get("stratum"), record.get("outcome")) for record in done.values())
    return {"episodes": len(table), "requests": fetcher.requests, "counts": {f"{key[0]}/{key[1]}": value for key, value in counts.items()}}


def _year_sample(seed: str, years: range, count: int) -> list[int]:
    import hashlib

    return sorted(sorted(years, key=lambda year: hashlib.sha256(f"{seed}:{year}".encode()).hexdigest())[:count])


def run_e17_recall_audit(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """Merger-agreement terminations found by EDGAR full-text search, checked against discovery. Measures recall only."""
    import urllib.parse

    from quant_research.edge import e10_sources
    from quant_research.edge.merger_arb import _TERMINATION

    rules = _rules(root)
    audit = rules["recall_audit"]
    setattr(e10_sources, "SEC_HOSTS", (*e10_sources.SEC_HOSTS, "https://efts.sec.gov/"))  # SEC full-text search host, same fair-access rules
    client = SecClient(environment)
    fetcher = Fetcher(root, client)
    folder = root / FOLDER / "recall"
    folder.mkdir(parents=True, exist_ok=True)
    years = _year_sample(audit["seed"], range(2007, 2022), audit["years_sampled"])
    discovery = episodes(pd.read_csv(root / FOLDER / "discovery_rows.csv", dtype=str))
    by_cik: dict[str, list[pd.Timestamp]] = {}
    for record in _records(discovery):
        by_cik.setdefault(str(int(record.cik)), []).append(pd.Timestamp(record.first_discovery))
    rows = []
    failed_pages: list[dict[str, Any]] = []
    for year in years:
        for start in range(0, 1500, 100):
            path = folder / f"fts_{year}_{start}.json"
            if not path.exists():
                query = urllib.parse.urlencode(
                    {"q": audit["query"], "forms": ",".join(audit["forms"]), "dateRange": "custom", "startdt": f"{year}-01-01", "enddt": f"{year}-12-31", "from": start}
                )
                try:
                    path.write_bytes(client.get(f"https://efts.sec.gov/LATEST/search-index?{query}"))
                except SecError as error:
                    failed_pages.append({"year": year, "from": start, "error": str(error)[:120]})
                    continue
            hits = json.loads(path.read_text())["hits"]["hits"]
            for hit in hits:
                source = hit["_source"]
                if "1.02" not in (source.get("items") or []):
                    continue  # Only an item 1.02 filing reports a terminated agreement; other hits quote termination clauses
                accession = str(hit["_id"]).split(":")[0]
                document = str(hit["_id"]).split(":")[1] if ":" in str(hit["_id"]) else ""
                cik = str(int(source["ciks"][0]))
                filed = pd.Timestamp(source["file_date"])
                text = fetcher.text(cik, accession, document)
                cash_deal = cash_price(text) is not None and bool(_TERMINATION.search(text))
                found = any(filed - pd.Timedelta(days=540) <= day <= filed + pd.Timedelta(days=30) for cik_ in source["ciks"] for day in by_cik.get(str(int(cik_)), []))
                rows.append({"year": year, "accession": accession, "cik": cik, "name": source["display_names"][0], "filed": str(filed.date()), "cash_deal_termination": cash_deal, "found": found})
            if len(hits) < 100:
                break
    frame = pd.DataFrame(rows).drop_duplicates("accession")
    relevant = frame[frame["cash_deal_termination"]]
    payload = {
        "years": years,
        "hits": len(frame),
        "cash_deal_terminations": len(relevant),
        "found_in_discovery": int(relevant["found"].sum()),
        "recall": float(relevant["found"].mean()) if len(relevant) else None,
        "failed_pages": failed_pages,
        "item_102_hits": len(frame),
        "missed": relevant[~relevant["found"]].to_dict("records"),
    }
    (root / "reports" / "e17_recall_audit.json").write_text(json.dumps(payload, indent=1, default=str) + "\n")
    return payload


def load_events(root: Path, with_overrides: bool = True) -> list[dict[str, Any]]:
    """Built events, then outcomes recomputed by run_e17_reclassify, then the supersession rule."""
    from quant_research.edge.merger_arb import apply_supersession

    records: dict[str, dict[str, Any]] = {}
    for path in sorted((root / FOLDER).glob("events_*.jsonl")):
        for line in path.read_text().splitlines():
            record = json.loads(line)
            records[record["event_id"]] = record
    overrides = root / FOLDER / "outcomes.jsonl"
    if with_overrides and overrides.exists():
        for line in overrides.read_text().splitlines():
            row = json.loads(line)
            if row["event_id"] in records:
                records[row["event_id"]] = records[row["event_id"]] | row
    return apply_supersession(list(records.values())) if with_overrides else list(records.values())


def event_history(root: Path, events: list[dict[str, Any]]) -> pd.DataFrame:
    """Researcher view as timestamped rows. Amendment times come from SEC acceptance, read from the cached filing list."""
    from quant_research.edge.merger_arb import DECISION_FIELDS

    fetcher = Fetcher(root, None)
    rows = []
    for event in events:
        if event.get("stratum") not in ("primary", "large") or not event.get("decision_time"):
            continue
        decision = pd.Timestamp(event["decision_time"])
        rows.append({"kind": "announcement", "available_at": decision} | {key: event.get(key) for key in DECISION_FIELDS if key != "decision_time"} | {"decision_time": decision})
        accessions = [value for value in str(event.get("amendment_accessions") or "").split(",") if value]
        if accessions:
            discovered = pd.Timestamp(str(event["event_id"]).split("|")[1])
            horizon = min(discovered + pd.Timedelta(days=OUTCOME_HORIZON_DAYS), pd.Timestamp("2022-12-31"))
            _, filings = fetcher.company(str(event["target_cik"]), (discovered - pd.Timedelta(days=400)).strftime("%Y-%m-%d"), horizon.strftime("%Y-%m-%d"))
            times = dict(zip(filings["accession"], filings["accepted"], strict=True))
            for accession in accessions:
                rows.append({"event_id": event["event_id"], "kind": "amendment", "available_at": times[accession], "accession": accession})
        if event.get("outcome_time"):
            rows.append(
                {
                    "event_id": event["event_id"], "kind": "outcome", "available_at": pd.Timestamp(event["outcome_time"]),
                    "outcome": event["outcome"], "final_price": event.get("final_price"), "accession": event.get("outcome_accession"),
                }
            )
    frame = pd.DataFrame(rows)
    frame["available_at"] = pd.to_datetime(frame["available_at"], utc=True).dt.tz_convert("America/New_York")
    return frame


NY = "America/New_York"
_DATELINE = re.compile(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s+(20\d\d)")


def _deals(root: Path, events: list[dict[str, Any]], censor: pd.Timestamp) -> pd.DataFrame:
    frame = pd.DataFrame([event for event in events if event.get("stratum") in ("primary", "large")])
    frame["decision"] = pd.to_datetime(frame["decision_time"], utc=True).dt.tz_convert(NY)
    frame["resolved_at"] = pd.to_datetime(frame["outcome_time"], utc=True).dt.tz_convert(NY)
    frame["end"] = frame["resolved_at"].fillna(censor)
    frame["days"] = (frame["end"] - frame["decision"]).dt.total_seconds() / 86400.0
    frame["cause"] = frame["outcome"].where(frame["outcome"].isin(["completed", "broken", "topped"]), "")
    frame["year"] = frame["decision"].dt.year
    sics = {}
    for cik in frame["target_cik"].unique():
        path = root / FOLDER / "submissions" / f"{int(cik)}.json"
        payload = json.loads(path.read_text()) if path.exists() else {}
        sics[cik] = str(payload.get("sic") or "")
    frame["sic2"] = frame["target_cik"].map(lambda cik: sics.get(cik, "")[:2] or "unknown")
    return frame


def _dateline_lag(root: Path, event: dict[str, Any]) -> int | None:
    from quant_research.edge.merger_arb import business_days_between

    paths = list((root / FOLDER / "docs").glob(f"{event['announcement_accession']}_*"))
    text = ""
    for path in paths:
        if re.sub(r"[^\w.-]", "_", str(event.get("announcement_document"))) in path.name:
            text = path.read_text()
    found = _DATELINE.search(text[:6000])
    if found is None:
        return None
    released = pd.Timestamp(f"{found.group(1)} {found.group(2)} {found.group(3)}")
    decision = pd.Timestamp(event["decision_time"]).tz_convert(NY).tz_localize(None)
    if decision.normalize() < released:
        return -business_days_between(decision, released)
    return business_days_between(released, decision)


def run_e17_analysis(root: Path) -> dict[str, Any]:
    import hashlib

    from quant_research.edge.merger_arb import (
        cumulative_incidence,
        expected_close_date,
        kaplan_meier,
        open_counts,
        power_mde,
        shared_break_sd,
        wilson,
    )

    rules = _rules(root)
    gates = rules["gates"]
    censor = pd.Timestamp(rules["period"]["outcome_censor"], tz=NY) + pd.Timedelta(hours=23, minutes=59)
    events = load_events(root)
    universe = Counter(f"{event.get('stratum')}/{event.get('reason')}" for event in events)
    deals = _deals(root, events, censor)
    primary = deals[deals["stratum"] == "primary"].copy()
    months = pd.period_range("2007-01", "2021-12", freq="M")

    def summary(group: pd.DataFrame) -> dict[str, Any]:
        resolved = group[group["cause"] != ""]
        broken = int((group["cause"] == "broken").sum())
        low, high = wilson(broken, len(resolved))
        incidence = {}
        for cause in ("completed", "broken", "topped"):
            table = cumulative_incidence(list(group["days"]), list(group["cause"]), cause)
            incidence[cause] = {str(day): round(float(table[table["t"] <= day]["incidence"].max() if (table["t"] <= day).any() else 0.0), 4) for day in (90, 180, 365, 730)}
        completed = group[group["cause"] == "completed"]["days"]
        return {
            "deals": len(group),
            "outcomes": dict(Counter(group["outcome"].fillna("pending"))),
            "break_share_of_resolved": {"share": broken / len(resolved) if len(resolved) else None, "low": low, "high": high},
            "cumulative_incidence": incidence,
            "completion_days": {q: round(float(completed.quantile(q)), 1) for q in (0.1, 0.25, 0.5, 0.75, 0.9)} if len(completed) else {},
            "completion_mean_days": round(float(completed.mean()), 1) if len(completed) else None,
            "tender_share": round(float(group["tender"].astype(bool).mean()), 3),
        }

    survival = kaplan_meier(list(primary["days"]), list(primary["cause"] != ""))
    starts, ends = list(primary["decision"].dt.tz_localize(None)), list(primary["end"].dt.tz_localize(None))
    open_primary = open_counts(starts, ends, months)
    broken_rows = primary[primary["cause"] == "broken"]
    breaks = np.zeros(len(months), dtype=int)
    for moment in broken_rows["resolved_at"].dt.tz_localize(None):
        period = moment.to_period("M")
        if months[0] <= period <= months[-1]:
            breaks[(period - months[0]).n] += 1
    deal_months = float(open_primary.sum())
    hazard = float(breaks.sum()) / deal_months if deal_months else 0.0

    # Delay against the announcement's own expected close, completed deals only
    delays = []
    for row in _records(primary[primary["cause"] == "completed"]):
        expected = expected_close_date(row.expected_close if isinstance(row.expected_close, str) else None, row.decision.tz_localize(None))
        if expected is not None:
            delays.append((row.resolved_at.tz_localize(None) - expected).days)
    revisions = []
    for row in _records(primary[(primary["cause"] == "completed") & primary["final_price"].notna()]):
        revisions.append(round(float(row.final_price) / float(row.price) - 1.0, 4))
    revision_counts = Counter("raised" if value > 0.001 else "lowered" if value < -0.001 else "unchanged" for value in revisions)

    # Gates 1 and 7: power, from measured counts and hazard with assumed loss and noise
    grid = []
    for loss in gates["loss_given_break_assumed"]:
        for noise in gates["noise_assumed"]:
            shared = shared_break_sd(breaks, open_primary, hazard, loss, 0.005)
            grid.append({"loss": loss, "noise": noise, "shared": round(shared, 5), "mde": round(power_mde(open_primary, hazard, loss, noise, shared, gates["t_limit"], gates["power_z"]), 4)})
    central = next(row for row in grid if row["loss"] == 0.25 and row["noise"] == 0.02)
    # Gate 2: completeness
    resolved = primary[primary["cause"] != ""]
    broken_count = int((primary["cause"] == "broken").sum())
    low, high = wilson(broken_count, len(resolved))
    half_width = (high - low) / 2.0
    early = primary[primary["decision"] < pd.Timestamp("2021-01-01", tz=NY)]
    unresolved_share = float((early["cause"] == "").mean()) if len(early) else 1.0
    # Gate 5: capital
    median_open = float(np.median(open_primary))
    # Gate 6: downside precision
    deal_years = deal_months / 12.0
    rate = broken_count / deal_years if deal_years else 0.0
    rate_se = math.sqrt(max(broken_count, 1)) / deal_years if deal_years else float("inf")
    loss_se = 0.15 / math.sqrt(max(broken_count, 1))
    downside_half = 1.96 * math.sqrt((0.25 * rate_se) ** 2 + (rate * loss_se) ** 2)
    # Gate 4 descriptive: dateline lag over all primary deals, plus the seeded hand sample
    lags = [lag for lag in (_dateline_lag(root, event) for event in events if event.get("stratum") == "primary") if lag is not None]
    seed = rules["validation"]["hand_seed"]
    ids = sorted(primary["event_id"], key=lambda value: hashlib.sha256(f"{seed}:{value}".encode()).hexdigest())[: rules["validation"]["hand_sample"]]
    payload = {
        "universe": dict(universe),
        "episodes": len(events),
        "primary": summary(primary),
        "large": summary(deals[deals["stratum"] == "large"]),
        "primary_per_year": {str(year): int(count) for year, count in primary["year"].value_counts().sort_index().items()},
        "primary_outcomes_per_year": {str(year): dict(Counter(group["outcome"].fillna("pending"))) for year, group in primary.groupby("year")},
        "broken_by_industry": dict(Counter(broken_rows["sic2"])),
        "primary_by_industry_top": dict(Counter(primary["sic2"]).most_common(12)),
        "survival_any_resolution": {str(day): round(float(survival[survival["t"] <= day]["survival"].min()) if (survival["t"] <= day).any() else 1.0, 4) for day in (90, 180, 365, 730)},
        "open_primary": {"median": median_open, "min": int(open_primary.min()), "max": int(open_primary.max()), "by_year_mean": {str(year): round(float(open_primary[[month.year == year for month in months]].mean()), 1) for year in range(2007, 2022)}},
        "monthly_break_hazard": round(hazard, 5),
        "breaks_per_year": {str(year): int(sum(breaks[index] for index, month in enumerate(months) if month.year == year)) for year in range(2007, 2022)},
        "delay_days_vs_expected": {"count": len(delays), "median": float(np.median(delays)) if delays else None, "share_late": float(np.mean([value > 0 for value in delays])) if delays else None, "share_over_90_days_late": float(np.mean([value > 90 for value in delays])) if delays else None},
        "price_revisions_completed": {"with_final_price": len(revisions), "counts": dict(revision_counts)},
        "financing_condition_share": round(float(primary["financing_condition"].astype(bool).mean()), 3),
        "regulator_mentions": dict(Counter(value for item in primary["regulators"].fillna("") for value in str(item).split(",") if value)),
        "going_private_share": round(float(primary["going_private"].astype(bool).mean()), 3),
        "dateline_lag_business_days": {"count": len(lags), "negative": sum(1 for lag in lags if lag < 0), "over_4": sum(1 for lag in lags if lag > 4), "median": float(np.median(lags)) if lags else None},
        "hand_sample_ids": ids,
        "gates": {
            "G1_G7_power": {"grid": grid, "central_mde": central["mde"], "limit": gates["worthwhile_net_per_year"], "passed": central["mde"] <= gates["worthwhile_net_per_year"], "fragile_corners": [row for row in grid if row["mde"] > gates["worthwhile_net_per_year"]]},
            "G2_completeness": {"break_ci_half_width": round(half_width, 4), "unresolved_share_before_2021": round(unresolved_share, 4), "passed_unresolved": unresolved_share <= half_width},
            "G5_capital": {"median_open": median_open, "positions": [8, 10], "passed_50k": median_open >= 8, "passed_100k": median_open >= 10},
            "G6_downside": {"broken": broken_count, "deal_years": round(deal_years, 1), "annual_break_rate": round(rate, 4), "half_width_at_L_0_25": round(downside_half, 4), "limit": gates["worthwhile_net_per_year"], "passed": downside_half <= gates["worthwhile_net_per_year"]},
        },
    }
    (root / "reports" / "e17_d1_analysis.json").write_text(json.dumps(payload, indent=1, default=str) + "\n")
    return payload


def run_e17_data_gate(root: Path) -> dict[str, Any]:
    """Gate 3 from cached Sharadar TICKERS metadata. Completed deals must trade into the close; broken and pending ones past the outcome.

    The frozen text says 'outcome plus 21 days' for every deal. A completed target stops trading at the close, so for completed
    deals the requirement is read as prices up to the last session before completion, with the listing ended. Decided before running.
    """
    from quant_research.edge.e12_g2 import identify_security
    from quant_research.edge.merger_arb import wilson

    rules = _rules(root)
    censor = pd.Timestamp(rules["period"]["outcome_censor"], tz=NY)
    tickers = pd.read_csv(root / "data/raw/E12SEC/vendor_full/sharadar_tickers.csv", dtype=str, keep_default_na=False)
    tickers = tickers[tickers["table"].isin(["SEP"])]
    deals = _deals(root, load_events(root), censor)
    primary = deals[deals["stratum"] == "primary"]
    rows = []
    for row in _records(primary):
        decision = row.decision.tz_localize(None).normalize()
        names = [str(row.target_name)]
        found = identify_security(tickers, str(row.target_cik), str(row.symbol or ""), names, decision, 0.5, 1)
        covered = False
        if found["permaticker"] is not None:
            security = tickers[tickers["permaticker"] == found["permaticker"]].iloc[0]
            first = pd.Timestamp(security["firstpricedate"])
            last = pd.Timestamp(security["lastpricedate"])
            if first <= decision:
                if row.cause == "completed":
                    covered = last >= row.resolved_at.tz_localize(None).normalize() - pd.Timedelta(days=7)
                elif row.cause in ("broken", "topped"):
                    covered = last >= row.resolved_at.tz_localize(None).normalize() + pd.Timedelta(days=21)
                else:
                    covered = last >= censor.tz_localize(None).normalize() - pd.Timedelta(days=7)
        rows.append({"event_id": row.event_id, "cause": row.cause or "pending", "route": found["route"], "verdict": found["verdict"], "covered": covered})
    frame = pd.DataFrame(rows)

    def share(mask: pd.Series) -> dict[str, Any]:
        part = frame[mask]
        hits = int(part["covered"].sum())
        low, high = wilson(hits, len(part))
        return {"events": len(part), "covered": hits, "share": hits / len(part) if len(part) else None, "low": low, "high": high}

    overall, broken, completed = share(frame["event_id"].notna()), share(frame["cause"] == "broken"), share(frame["cause"] == "completed")
    gap = None if broken["share"] is None or completed["share"] is None else completed["share"] - broken["share"]
    payload = {
        "source": "Sharadar TICKERS metadata, SEP rows, cached from E12. Dates only; no price read.",
        "overall": overall,
        "completed": completed,
        "broken": broken,
        "topped": share(frame["cause"] == "topped"),
        "pending": share(frame["cause"] == "pending"),
        "gap_completed_minus_broken": gap,
        "routes": dict(Counter(str(value) for value in frame["route"])),
        "passed": bool(overall["share"] and overall["share"] >= 0.90 and broken["share"] is not None and broken["share"] >= 0.90 and gap is not None and gap <= 0.05),
        "missing": frame[~frame["covered"]].to_dict("records"),
    }
    (root / "reports" / "e17_data_gate.json").write_text(json.dumps(payload, indent=1, default=str) + "\n")
    return payload


def run_e17_execution(root: Path) -> dict[str, Any]:
    """Phase 6 from measured durations and counts, with IBKR fees from the E12 review and assumed spreads. No price is read.

    A completed cash merger pays cash for the shares, so it has no sale; a broken deal is sold. Spreads are assumptions.
    """
    from quant_research.edge.e12_review import ibkr_fixed_commission

    rules = _rules(root)
    censor = pd.Timestamp(rules["period"]["outcome_censor"], tz=NY)
    deals = _deals(root, load_events(root), censor)
    primary = deals[deals["stratum"] == "primary"]
    months = pd.period_range("2007-01", "2021-12", freq="M")
    from quant_research.edge.merger_arb import open_counts

    counts = open_counts(list(primary["decision"].dt.tz_localize(None)), list(primary["end"].dt.tz_localize(None)), months)
    resolved = primary[primary["cause"] != ""]
    mean_days = float(resolved["days"].mean())
    broken_share = float((resolved["cause"] == "broken").mean())
    usd_sek = 10.0
    out: dict[str, Any] = {"mean_holding_days": round(mean_days, 1), "broken_share": round(broken_share, 4), "portfolios": {}}
    for equity, positions in ((50_000, 8), (100_000, 10)):
        position_usd = equity / positions / usd_sek
        utilisation = float(np.mean(np.minimum(counts, positions) / positions))
        deals_per_year = utilisation * positions * 365.0 / mean_days
        rows = {}
        for label, half_spread in (("low", 0.001), ("central", 0.003), ("high", 0.008)):
            commission = ibkr_fixed_commission(int(position_usd // 20), position_usd) / position_usd  # a 20-dollar share, the minimum binds
            fx = 0.0003
            buy = commission + fx + half_spread + 0.0005
            sell_if_broken = commission + fx + half_spread + 0.0005
            per_deal = buy + fx + broken_share * sell_if_broken
            rows[label] = {"per_deal": round(per_deal, 5), "per_year_share_of_equity": round(per_deal * deals_per_year / positions, 5)}
        out["portfolios"][str(equity)] = {
            "positions": positions,
            "position_sek": equity / positions,
            "months_with_fewer_open_deals_than_positions": round(float(np.mean(counts < positions)), 3),
            "capital_utilisation": round(utilisation, 3),
            "deals_entered_per_year": round(deals_per_year, 1),
            "single_break_loss_share_of_equity_at_L_0_25": round(0.25 / positions, 4),
            "costs": rows,
        }
    (root / "reports" / "e17_execution.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def outcome_fields(fetcher: Fetcher, cik: str, filings: pd.DataFrame, decision: pd.Timestamp, censor: pd.Timestamp) -> dict[str, Any]:
    """Researcher-view outcome from the filings after the decision time, read up to the censor date."""
    after = filings[filings["accepted"] > decision]
    texts: dict[str, str] = {}
    window_end = censor + pd.Timedelta(days=1)
    for later in _records(after[after["form"].str.startswith("8-K") & after["items"].astype(str).str.contains("1.02")]):
        if later.accepted.tz_localize(None) <= window_end:
            texts[later.accession] = fetcher.text(cik, later.accession, later.document)
    outcome = classify_outcome(after, censor, texts)
    if outcome["outcome"] in ("broken", "topped"):
        follow = after[(after["accepted"] > outcome["outcome_time"]) & (after["accepted"] <= outcome["outcome_time"] + pd.Timedelta(days=30))]
        for later in _records(follow[follow["form"].str.startswith("8-K") & follow["items"].astype(str).str.contains("1.01")]):
            texts[later.accession] = fetcher.text(cik, later.accession, later.document)
        outcome = classify_outcome(after, censor, texts)
    ended = outcome["outcome_time"]
    amendments = after[after["form"].str.startswith("8-K") & after["items"].astype(str).str.contains("1.01")]
    if ended is not None:
        amendments = amendments[amendments["accepted"] < ended]
    amendments = amendments[amendments["accepted"].dt.tz_localize(None) <= window_end]
    final_price = None
    if outcome["outcome"] == "completed":
        completion = after[after["accession"] == outcome["outcome_accession"]].iloc[0]
        if str(completion["form"]).startswith("8-K"):
            final_price = cash_price(fetcher.text(cik, completion["accession"], completion["document"]))
    return {
        "outcome": outcome["outcome"], "outcome_time": None if ended is None else str(ended), "outcome_accession": outcome["outcome_accession"],
        "later_completion_time": None if outcome["later_completion_time"] is None else str(outcome["later_completion_time"]),
        "final_price": final_price, "agreement_amendments": int(len(amendments)), "amendment_accessions": ",".join(amendments["accession"].head(5)),
    }


def run_e17_reclassify(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """Recompute every outcome with the current rules from cached SEC records, so all years use the same classifier."""
    rules = _rules(root)
    fetcher = Fetcher(root, SecClient(environment) if environment else None)
    overrides = []
    for event in load_events(root, with_overrides=False):
        if event.get("stratum") not in ("primary", "large") or not event.get("decision_time"):
            continue
        discovered = pd.Timestamp(str(event["event_id"]).split("|")[1])
        horizon = min(discovered + pd.Timedelta(days=OUTCOME_HORIZON_DAYS), pd.Timestamp(rules["period"]["outcome_censor"]))
        _, filings = fetcher.company(str(event["target_cik"]), (discovered - pd.Timedelta(days=400)).strftime("%Y-%m-%d"), horizon.strftime("%Y-%m-%d"))
        decision = pd.Timestamp(event["decision_time"]).tz_convert(NY)
        overrides.append({"event_id": event["event_id"]} | outcome_fields(fetcher, str(event["target_cik"]), filings, decision, horizon))
    path = root / FOLDER / "outcomes.jsonl"
    path.write_text("".join(json.dumps(row, default=str) + "\n" for row in overrides))
    return {"events": len(overrides), "requests": fetcher.requests, "outcomes": dict(Counter(row["outcome"] for row in overrides))}
