"""Public SEC event lists for E12-G3, E14-G1 and E15-G1 (no prices, no licensed data). Written to data/raw/SHARADAR_EVENTS.

The licensed account receives copies of these CSV files as inputs; they are SEC-derived and not Sharadar data."""

import gzip
import hashlib
import io
import json
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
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
BULK_INTERVAL_SECONDS = 1.0  # SEC throttled long header runs at 0.2 s and 0.5 s on 2026-11-17
BULK_RETRIES = 0  # on 429/503 stop at once instead of retrying; the caller resumes from the cache after a long pause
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
    client = SecClient(environment, min_interval=BULK_INTERVAL_SECONDS, retries=BULK_RETRIES) if environment.get("SEC_USER_AGENT") else None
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
    client = SecClient(environment, min_interval=BULK_INTERVAL_SECONDS, retries=BULK_RETRIES) if environment.get("SEC_USER_AGENT") else None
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
    return {"first_reported": len(first), "without_fiscal_period": int((pd.to_numeric(first["fy"], errors="coerce").isna() | first["fp"].isna()).sum()),
            "surprises": len(surprises), "events": len(selected),
            "per_year": {str(k): int(v) for k, v in pd.DatetimeIndex(selected["accepted"]).year.value_counts().sort_index().items()}}


SUMMARY = {"E12": ("e12_events.csv", "day", 63, "2006-01-01", "2022-09-15"),
           "E14": ("e14_events.csv", "accepted", 63, "2010-01-01", "2022-12-30"),
           "E15": ("e15_events.csv", "accepted", 60, "2012-01-01", "2022-12-30")}


def _fsds_filers(root: Path) -> pd.DataFrame:
    """CIK and filer status (afs) of every cached 10-K/10-Q submission; cached archives only, nothing is downloaded."""
    frames = []
    for path in sorted((root / OUT / "fsds").glob("*.zip")):
        with zipfile.ZipFile(path) as archive:
            sub = pd.read_csv(io.BytesIO(archive.read("sub.txt")), sep="\t", dtype=str, usecols=["cik", "form", "afs"])
        frames.append(sub[sub["form"].isin(["10-K", "10-Q"])])
    if not frames:
        return pd.DataFrame(columns=["cik", "form", "afs"])
    return pd.concat(frames, ignore_index=True)


def summarize_events(frame: pd.DataFrame, column: str, holding: int, first: str, last: str) -> dict[str, Any]:
    """Counts that exist before any price data: raw signals, issuers, repeats inside the holding window, approximate
    overlapping positions on a weekday calendar (no holidays) and timestamp checks. No returns."""
    stamps = pd.to_datetime(frame[column], errors="coerce")
    ciks = frame["cik"].astype(str).str.lstrip("0")
    days = stamps.dt.normalize()
    per_issuer = ciks.value_counts()
    calendar = pd.bdate_range(first, last)
    start = calendar.searchsorted(days.dropna().to_numpy(), side="right")
    ordered = pd.DataFrame({"cik": ciks[days.notna()].to_numpy(), "start": start}).sort_values(["cik", "start"])
    gap = ordered.groupby("cik")["start"].diff()
    repeats = int((gap < holding).sum())
    open_count = np.zeros(len(calendar) + holding + 1)
    np.add.at(open_count, start, 1.0)
    np.add.at(open_count, start + holding, -1.0)
    concurrent = np.cumsum(open_count)[:len(calendar)]
    by_month = pd.Series(concurrent, index=calendar).groupby(calendar.to_period("M"))
    has_time = stamps.dt.strftime("%H:%M:%S").ne("00:00:00")
    return {
        "rows": len(frame), "unparseable_timestamps": int(stamps.isna().sum()),
        "first": str(days.min().date()), "last": str(days.max().date()),
        "outside_period": int(((days < pd.Timestamp(first)) | (days > pd.Timestamp(last))).sum()),
        "weekend_share": float(stamps.dt.day_of_week.ge(5).mean()),
        "with_time_share": float(has_time.mean()),
        "after_1730_share": float((has_time & (stamps.dt.hour * 60 + stamps.dt.minute >= 17 * 60 + 30)).mean()),
        "before_0930_share": float((has_time & (stamps.dt.hour * 60 + stamps.dt.minute < 9 * 60 + 30)).mean()),
        "duplicate_rows": int(frame.duplicated().sum()),
        "issuers": int(per_issuer.size), "max_events_per_issuer": int(per_issuer.max()) if per_issuer.size else 0,
        "issuer_effective_n": float(per_issuer.sum() ** 2 / (per_issuer ** 2).sum()) if per_issuer.size else 0.0,
        "same_issuer_within_holding": repeats, "same_issuer_within_holding_share": repeats / max(len(frame), 1),
        "months": int(by_month.ngroups), "months_with_positions": int((by_month.max() > 0).sum()),
        "mean_concurrent_positions": float(concurrent[concurrent > 0].mean()) if (concurrent > 0).any() else 0.0,
        "median_monthly_mean_positions": float(by_month.mean().median()),
        "months_below_5_positions": int((by_month.mean() < 5).sum()),
        "per_year": {str(k): int(v) for k, v in days.dt.year.value_counts().sort_index().items()},
    }


def run_event_summary(root: Path) -> dict[str, Any]:
    """Summary of the three public event lists plus SHA-256 hashes, written to reports/sharadar_event_summary.json."""
    filers = _fsds_filers(root)
    reporting = set(filers["cik"].astype(str).str.lstrip("0"))
    accelerated = set(filers.loc[filers["afs"].fillna("").str.match(r"^\d?-?(LAF|ACC)"), "cik"].astype(str).str.lstrip("0"))
    summary: dict[str, Any] = {"calendar": "weekdays without holidays; position counts are approximate",
                               "fsds_quarters_cached": len(list((root / OUT / "fsds").glob("*.zip")))}
    for hypothesis, (name, column, holding, first, last) in SUMMARY.items():
        path = root / OUT / name
        if not path.exists():
            summary[hypothesis] = "missing"
            continue
        frame = pd.read_csv(path, dtype={"cik": str})
        entry = summarize_events(frame, column, holding, first, last)
        ciks = frame["cik"].astype(str).str.lstrip("0")
        entry["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        if reporting:
            entry["events_by_10k_10q_filers_share"] = float(ciks.isin(reporting).mean())
            entry["events_by_accelerated_filers_share"] = float(ciks.isin(accelerated).mean())
        summary[hypothesis] = entry
    (root / "reports").mkdir(exist_ok=True)
    (root / "reports" / "sharadar_event_summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    return summary
