"""Public SEC event lists for E12-G3, E14-G1 and E15-G1 (no prices, no licensed data). Written to data/raw/SHARADAR_EVENTS.

The licensed account receives copies of these CSV files as inputs; they are SEC-derived and not Sharadar data."""

import gzip
import io
import json
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd

from quant_research.edge.e10_sources import SecClient, form_index_url
from quant_research.edge.sec_signals import (
    e14_events,
    first_reported_eps,
    header_url,
    initial_13d_candidates,
    parse_sec_header,
    quarterly_eps,
    standardized_surprise,
    top_decile_trailing,
)
from quant_research.edge.spinoff import parse_form_index
from quant_research.edge.insider_us import routine_issuers
from quant_research.research_edge_e12 import _rules, _usable

OUT = Path("data") / "raw" / "SHARADAR_EVENTS"
FSDS_URL = "https://www.sec.gov/files/dera/data/financial-statement-data-sets/{quarter}.zip"


def run_e12_event_list(root: Path) -> dict[str, Any]:
    """Usable non-routine E12 clusters exactly as frozen for E12 (data/raw/E12SEC/events.csv.gz), filing day only."""
    events = pd.read_csv(root / "data" / "raw" / "E12SEC" / "events.csv.gz", dtype={"issuer_cik": str}, parse_dates=["signal_day"])
    last = pd.Timestamp(_rules(root)["research_period"]["last_signal"])
    usable = _usable(events[~routine_issuers(events)])
    usable = usable[(usable["signal_day"] >= pd.Timestamp("2006-01-01")) & (usable["signal_day"] <= last)]
    frame = pd.DataFrame({"cik": usable["issuer_cik"].astype(str).str.lstrip("0"), "day": usable["signal_day"].dt.strftime("%Y-%m-%d")})
    (root / OUT).mkdir(parents=True, exist_ok=True)
    frame.to_csv(root / OUT / "e12_events.csv", index=False)
    return {"events": len(frame), "last_signal": str(last.date()),
            "per_year": {str(k): int(v) for k, v in usable["signal_day"].dt.year.value_counts().sort_index().items()}}


def _form_index(root: Path, client: SecClient | None, year: int, quarter: int) -> str:
    """SC 13D lines of the quarterly EDGAR form index; only those lines are cached."""
    cache = root / OUT / "form_index" / f"sc13d_{year}_{quarter}.idx"
    if cache.exists():
        return cache.read_text()
    if client is None:
        raise RuntimeError("SEC_USER_AGENT is needed to fetch missing form indexes")
    text = client.get(form_index_url(year, quarter)).decode("latin-1")
    kept = "\n".join(line for line in text.splitlines() if line.startswith("SC 13D")) + "\n"
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(kept)
    return kept


def run_e14_event_list(root: Path, environment: dict[str, str], fetch_headers: bool) -> dict[str, Any]:
    client = SecClient(environment) if environment.get("SEC_USER_AGENT") else None
    candidates = pd.concat([initial_13d_candidates(parse_form_index(_form_index(root, client, year, quarter)))
                            for year in range(2010, 2023) for quarter in range(1, 5)], ignore_index=True).drop_duplicates("accession")
    summary: dict[str, Any] = {"initial_13d_accessions": len(candidates),
                               "per_year": {str(k): int(v) for k, v in candidates["filed"].dt.year.value_counts().sort_index().items()}}
    if not fetch_headers:
        return summary
    if client is None:
        raise RuntimeError("SEC_USER_AGENT is needed to fetch headers")
    cache = root / OUT / "e14_headers.jsonl.gz"
    seen: dict[str, dict[str, Any]] = {}
    if cache.exists():
        with gzip.open(cache, "rt") as handle:
            for line in handle:
                row = json.loads(line)
                seen[row["accession"]] = row
    with gzip.open(cache, "at") as handle:
        for accession, path in zip(candidates["accession"], candidates["path"], strict=True):
            if accession in seen:
                continue
            parsed = parse_sec_header(client.get(header_url(path)).decode("latin-1"))
            row = {"accession": accession, "accepted": str(parsed["accepted"]), "form": parsed["form"],
                   "subject_cik": parsed["subject_cik"], "filer_ciks": parsed["filer_ciks"]}
            handle.write(json.dumps(row) + "\n")
            seen[accession] = row
    headers = pd.DataFrame(list(seen.values()))
    headers["accepted"] = pd.to_datetime(headers["accepted"], errors="coerce")
    events = e14_events(headers, pd.Timestamp("2010-01-01"), pd.Timestamp("2022-12-30 23:59:59"))
    events.to_csv(root / OUT / "e14_events.csv", index=False)
    summary.update({"headers": len(headers), "events": len(events)})
    return summary


def _fsds_quarter(root: Path, client: SecClient | None, quarter: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    path = root / OUT / "fsds" / f"{quarter}.zip"
    if not path.exists():
        if client is None:
            raise RuntimeError("SEC_USER_AGENT is needed to fetch financial statement data sets")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(client.get(FSDS_URL.format(quarter=quarter)))
    with zipfile.ZipFile(path) as archive:
        subs = pd.read_csv(io.BytesIO(archive.read("sub.txt")), sep="\t", dtype=str, usecols=["adsh", "cik", "form", "period", "fy", "fp", "accepted"])
        nums = []
        with archive.open("num.txt") as handle:
            for chunk in pd.read_csv(handle, sep="\t", dtype=str, chunksize=1_000_000, encoding="latin-1", on_bad_lines="skip"):
                nums.append(chunk[chunk["tag"].isin(["EarningsPerShareDiluted", "EarningsPerShareBasic"])])
    numbers = pd.concat(nums, ignore_index=True)
    numbers["value"] = pd.to_numeric(numbers["value"], errors="coerce")
    return subs, numbers.dropna(subset=["value"])


def run_e15_event_list(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    client = SecClient(environment) if environment.get("SEC_USER_AGENT") else None
    quarters = [f"{year}q{quarter}" for year in range(2009, 2023) for quarter in range(1, 5) if (year, quarter) >= (2009, 2)]
    reported = []
    for quarter in quarters:
        subs, numbers = _fsds_quarter(root, client, quarter)
        reported.append(first_reported_eps(subs, numbers))
    first = pd.concat(reported, ignore_index=True).sort_values("accepted").drop_duplicates(["cik", "fy", "fp"])
    surprises = standardized_surprise(quarterly_eps(first), history=8)
    selected = top_decile_trailing(surprises, months=3)
    selected = selected[(selected["accepted"] >= pd.Timestamp("2012-01-01")) & (selected["accepted"] <= pd.Timestamp("2022-12-30 23:59:59"))]
    (root / OUT).mkdir(parents=True, exist_ok=True)
    selected[["cik", "accepted", "sue"]].to_csv(root / OUT / "e15_events.csv", index=False)
    return {"first_reported": len(first), "surprises": len(surprises), "events": len(selected),
            "per_year": {str(k): int(v) for k, v in pd.DatetimeIndex(selected["accepted"]).year.value_counts().sort_index().items()}}
