"""E17-D2: eligibility rules, completion screen, first-announcement rule, blind sample and the corrected universe B. No prices."""

import hashlib
import json
import re
import tomllib
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.edge.e10_sources import SecClient
from quant_research.edge.merger_arb import (
    _AGREEMENT,
    _LISTING,
    _STOCK,
    _PRICE,
    announcement_terms,
    business_days_between,
    next_open,
    open_counts,
    wilson,
)
from quant_research.research_edge_e12 import _records
from quant_research.research_edge_e17 import FOLDER, NY, OUTCOME_HORIZON_DAYS, PERIODIC, Fetcher, load_events

CONFIG = "config/edge_e17_d2.toml"
ADJUDICATION = "config/edge_e17_d2_adjudication.toml"
RESOLUTION = "config/edge_e17_d2_blind_resolution.toml"
RULE_CALLS = "config/edge_e17_d2_rule_calls.toml"
D2_FOLDER = FOLDER / "d2"
ANNUAL = ("10-K", "10-KSB", "10KSB", "10-K405", "10-KT")
EXIT_FORMS = ("25", "25-NSE", "15-12B", "15-12G", "15-15D")
UNRESOLVED = ("pending_at_censor", "unknown")
CATEGORIES = ("completed_as_agreed", "completed_revised", "topped", "terminated", *UNRESOLVED)

_SPAC = re.compile(r"blank\s+check|special\s+purpose\s+acquisition", re.I)
_PARTIAL = re.compile(
    r"self-tender|issuer\s+tender\s+offer|dutch\s+auction|mini-tender|recapitali[sz]ation"
    r"|(?:offer|tender)[^.]{0,120}?\bup\s+to\s+(?:an\s+aggregate\s+of\s+)?[\d,.]+\s*(?:%|percent|shares|million\s+shares)",
    re.I,
)
_TOP_UP = re.compile(r"top-up|option", re.I)
_MIXED = re.compile(
    r"half\s+in\s+(?:stock|cash|shares)|partly\s+in\s+(?:stock|shares)|\d{1,2}\s*%\s+(?:in|of\s+the\s+consideration\s+in)\s+(?:stock|shares)"
    r"|(?:stock|shares)\s+and\s+(?:the\s+)?(?:remainder|balance)\s+in\s+cash",
    re.I,
)
_CONTINGENT = re.compile(r"contingent\s+(?:cash\s+)?(?:payment|consideration|right)|earn-?out|escrow|holdback", re.I)
_UNLISTED = re.compile(
    r"no\s+(?:established\s+)?public\s+(?:trading\s+)?market|not\s+listed\s+on\s+an?y?\s*(?:national\s+)?securities\s+exchange|not\s+(?:currently\s+)?traded\s+on\s+any\s+exchange",
    re.I,
)


def _ny(value: Any) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    return stamp.tz_localize(NY) if stamp.tzinfo is None else stamp.tz_convert(NY)


def _config(root: Path) -> dict[str, Any]:
    return tomllib.loads((root / CONFIG).read_text())


def d2_exclusion(announcement: str, sic: str, annual_report: str, window: int = 8000) -> str | None:
    """First frozen D2 rule the deal fails, read from announcement-time documents only. None means the deal stays."""
    head = announcement[:window]
    if sic == "6770" or _SPAC.search(head):
        return "spac"
    for found in _PARTIAL.finditer(head):
        start = head.rfind(".", 0, found.start()) + 1
        end = head.find(".", found.end())
        sentence = head[start : end if end > 0 else len(head)]
        if "up to" not in found.group(0).lower() or not _TOP_UP.search(sentence):
            return "partial_or_issuer_offer"
    if _STOCK.search(announcement) or _MIXED.search(announcement):
        return "mixed_consideration"
    for pattern in _PRICE:
        for found in pattern.finditer(announcement):
            if _CONTINGENT.search(announcement[max(0, found.start() - 200) : found.end() + 500]):
                return "contingent_payment"
    if _UNLISTED.search(annual_report[:200_000]) and not _LISTING.search(announcement):
        return "not_listed"
    return None


def no_signed_agreement(announcement: str) -> bool:
    """Frozen eligibility text: a tender offer counts only under a signed agreement. Flags announcements that show none."""
    return not announcement_terms(announcement).agreement


def confirmed_exclusions(flags: Mapping[str, Mapping[str, Any]], calls: Mapping[str, str]) -> dict[str, str | None]:
    """A deal leaves universe B by rule only when the code flagged it and the hand call on the announcement passage confirmed it."""
    out: dict[str, str | None] = {}
    for event_id, flag in flags.items():
        flagged = flag.get("exclusion") is not None or bool(flag.get("no_agreement"))
        out[event_id] = calls.get(event_id) if flagged else None
    unflagged = [event_id for event_id in calls if not (flags.get(event_id, {}).get("exclusion") is not None or flags.get(event_id, {}).get("no_agreement"))]
    if unflagged:
        raise ValueError(f"rule calls on deals the code never flagged: {unflagged}")
    return out


def completion_screen(filings: pd.DataFrame, decision: pd.Timestamp, outcome_time: pd.Timestamp, outcome_accession: str) -> tuple[str, ...]:
    """Frozen mechanical flags on a D1 completion. A flag only sends the deal to hand reading."""
    flags = []
    outcome = filings[filings["accession"] == outcome_accession]
    if len(outcome):
        row = outcome.iloc[0]
        items = str(row["items"] or "")
        near = filings[(filings["accepted"] >= outcome_time - pd.Timedelta(days=10)) & (filings["accepted"] <= outcome_time + pd.Timedelta(days=60))]
        if str(row["form"]).startswith("8-K") and "2.01" in items and "3.01" not in items and "5.01" not in items and not near["form"].isin(EXIT_FORMS).any():
            flags.append("S1")
    later = filings[filings["accepted"] > outcome_time + pd.Timedelta(days=120)]
    if later["form"].isin(PERIODIC).any():
        flags.append("S2")
    if (outcome_time - decision).days > 365:
        flags.append("S3")
    between = filings[(filings["accepted"] > decision) & (filings["accepted"] < outcome_time) & (filings["accession"] != outcome_accession)]
    if (between["form"].astype(str).str.startswith("8-K") & between["items"].astype(str).str.contains("1.02", regex=False)).any():
        flags.append("S4")
    return tuple(flags)


def seeded_order(seed: str, ids: Sequence[str]) -> list[str]:
    return sorted(ids, key=lambda value: hashlib.sha256(f"{seed}:{value}".encode()).hexdigest())


def _hand_labelled(event: Mapping[str, Any], labels: Mapping[str, str]) -> bool:
    name = str(event.get("target_name") or "").upper()
    year = str(event.get("decision_time") or "")[:4]
    return any(key.split("|")[0] == name and (("|" not in key) or key.split("|")[1] == year) for key in labels)


def blind_sample(primary: Sequence[Mapping[str, Any]], d1_hand_ids: Sequence[str], labels: Mapping[str, str], seed: str, completed: int, other: int) -> list[str]:
    """Frozen sample: completed deals outside every earlier hand set, plus non-completed deals. The order hides the stratum."""
    fresh = [str(event["event_id"]) for event in primary if event.get("outcome") == "completed" and event["event_id"] not in d1_hand_ids and not _hand_labelled(event, labels)]
    rest = [str(event["event_id"]) for event in primary if event.get("outcome") != "completed"]
    return seeded_order(seed + ":order", seeded_order(seed + ":completed", fresh)[:completed] + seeded_order(seed + ":other", rest)[:other])


def _qualifies(text: str, d1_price: float) -> bool:
    terms = announcement_terms(text)
    if terms.unsolicited:
        return False
    if terms.price is not None and (terms.agreement or terms.tender):
        return True
    shown = re.search(rf"\$\s?{re.escape(f'{d1_price:.2f}')}(?!\d)", text)
    return bool(shown) and bool(_AGREEMENT.search(text))


def first_announcement(fetcher: Fetcher, cik: str, filings: pd.DataFrame, d1_decision: pd.Timestamp, d1_price: float, forms: Sequence[str], lookback_days: int) -> dict[str, Any] | None:
    """Earliest target filing before the D1 decision that already states the deal. Its SEC acceptance is the D2 decision time."""
    window = filings[(filings["accepted"] >= d1_decision - pd.Timedelta(days=lookback_days)) & (filings["accepted"] < d1_decision) & filings["form"].isin(list(forms))]
    for row in _records(window.sort_values("accepted")):
        names = [str(row.document)]
        if str(row.form).startswith("8-K"):
            names += fetcher.exhibits(cik, row.accession)[:4]
        for name in names:
            if _qualifies(fetcher.text(cik, row.accession, name), d1_price):
                return {"decision_time": str(row.accepted), "accession": row.accession, "form": row.form, "document": name}
    return None


def acceptance_bucket(accepted: pd.Timestamp) -> str:
    local = accepted.tz_convert(NY)
    if local.weekday() >= 5:
        return "weekend"
    minutes = local.hour * 60 + local.minute
    return "before_open" if minutes < 570 else "after_close" if minutes >= 960 else "session"


def _filings(fetcher: Fetcher, event: Mapping[str, Any], censor: str) -> pd.DataFrame:
    discovered = pd.Timestamp(str(event["event_id"]).split("|")[1])
    horizon = min(discovered + pd.Timedelta(days=OUTCOME_HORIZON_DAYS), pd.Timestamp(censor))
    return fetcher.company(str(event["target_cik"]), (discovered - pd.Timedelta(days=400)).strftime("%Y-%m-%d"), horizon.strftime("%Y-%m-%d"))[1]


def _primary(root: Path) -> list[dict[str, Any]]:
    return [event for event in load_events(root) if event.get("stratum") == "primary"]


def _write(root: Path, name: str, rows: Sequence[Mapping[str, Any]]) -> None:
    folder = root / D2_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text("".join(json.dumps(row, default=str) + "\n" for row in rows))


def _read(root: Path, name: str) -> list[dict[str, Any]]:
    path = root / D2_FOLDER / name
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def run_e17_d2_rules(root: Path) -> dict[str, Any]:
    """Frozen eligibility rules on all 982 D1 primary deals, from cached announcement-time text. No outcome field is read."""
    censor = _config(root)["source"]["outcome_censor"]
    fetcher = Fetcher(root, None)
    rows = []
    for event in _primary(root):
        cik = str(event["target_cik"])
        announcement = fetcher.text(cik, event["announcement_accession"], event["announcement_document"])
        payload = json.loads((root / FOLDER / "submissions" / f"{int(cik)}.json").read_text())
        filings = _filings(fetcher, event, censor)
        decision = pd.Timestamp(event["decision_time"])
        annual = filings[filings["form"].isin(ANNUAL) & (filings["accepted"] < decision)]
        report = ""
        if len(annual):
            last = annual.iloc[-1]
            try:
                report = fetcher.text(cik, last["accession"], last["document"])
            except FileNotFoundError:
                report = ""
        rows.append({"event_id": event["event_id"], "exclusion": d2_exclusion(announcement, str(payload.get("sic") or ""), report), "no_agreement": no_signed_agreement(announcement)})
    _write(root, "rules.jsonl", rows)
    return dict(Counter(str(row["exclusion"]) for row in rows)) | {"no_agreement": sum(1 for row in rows if row["no_agreement"])}


def run_e17_d2_screen(root: Path) -> dict[str, Any]:
    censor = _config(root)["source"]["outcome_censor"]
    fetcher = Fetcher(root, None)
    rows = []
    for event in _primary(root):
        if event.get("outcome") != "completed":
            continue
        filings = _filings(fetcher, event, censor)
        flags = completion_screen(filings, pd.Timestamp(event["decision_time"]).tz_convert(NY), pd.Timestamp(event["outcome_time"]).tz_convert(NY), str(event["outcome_accession"]))
        rows.append({"event_id": event["event_id"], "flags": ",".join(flags)})
    _write(root, "screen.jsonl", rows)
    return dict(Counter(row["flags"] or "none" for row in rows))


def run_e17_d2_timing(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """First-announcement rule on every D1 primary deal. Fetches earlier target filings from SEC; resumable."""
    rules = _config(root)
    fetcher = Fetcher(root, SecClient(environment) if environment else None)
    done = {row["event_id"]: row for row in _read(root, "timing.jsonl")}
    folder = root / D2_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "timing.jsonl").open("a") as sink:
        for event in _primary(root):
            if event["event_id"] in done:
                continue
            decision = pd.Timestamp(event["decision_time"]).tz_convert(NY)
            row: dict[str, Any] = {"event_id": event["event_id"], "d1_decision": str(decision)}
            try:
                found = first_announcement(fetcher, str(event["target_cik"]), _filings(fetcher, event, rules["source"]["outcome_censor"]), decision, float(event["price"]), rules["timing"]["forms"], rules["timing"]["lookback_days"])
                row["earlier"] = found
            except Exception as error:  # one unreadable filing is recorded and the D1 time stands
                row["earlier"], row["error"] = None, f"{type(error).__name__}: {error}"[:200]
            done[event["event_id"]] = row
            sink.write(json.dumps(row, default=str) + "\n")
            sink.flush()
    moved = [row for row in done.values() if row.get("earlier")]
    return {"deals": len(done), "moved_earlier": len(moved), "errors": sum(1 for row in done.values() if row.get("error")), "requests": fetcher.requests}


BUNDLE_FORMS = ("8-K", "8-K/A", "DEFA14A", "SC TO-C", "SC TO-T", "SC TO-T/A", "SC 14D9", "SC 14D9/A", "SC14D9C", "PREM14A", "DEFM14A", "SC 13E3", "SC 13E3/A", "SC TO-I", *EXIT_FORMS)
EXHIBIT_ITEMS = ("1.01", "1.02", "2.01", "7.01", "8.01")


def run_e17_d2_bundles(root: Path, environment: dict[str, str], out: Path) -> dict[str, Any]:
    """Blind-review bundles: filing list and document text per sampled deal, with no D1 label, hand call or decision time."""
    rules = _config(root)
    review = rules["blind_review"]
    primary = _primary(root)
    analysis = json.loads((root / "reports/e17_d1_analysis.json").read_text())
    labels = tomllib.loads((root / "config/edge_e17_outcome_hand_labels.toml").read_text())["labels"]
    ids = blind_sample(primary, analysis["hand_sample_ids"], labels, review["seed"], review["completed_stratum"], review["non_completed_stratum"])
    by_id = {event["event_id"]: event for event in primary}
    fetcher = Fetcher(root, SecClient(environment) if environment else None)
    key = []
    for number, event_id in enumerate(ids, 1):
        event = by_id[event_id]
        cik = str(event["target_cik"])
        discovered = pd.Timestamp(event_id.split("|")[1]).tz_localize(NY)
        filings = _filings(fetcher, event, rules["source"]["outcome_censor"])
        window = filings[(filings["accepted"] >= discovered - pd.Timedelta(days=200)) & filings["form"].isin(BUNDLE_FORMS)].head(90)
        folder = out / f"case_{number:02d}"
        folder.mkdir(parents=True, exist_ok=True)
        lines = ["accepted_new_york\tform\titems\taccession\tfiles"]
        for row in _records(window):
            names = [str(row.document)] if row.document else []
            if str(row.form).startswith("8-K") and any(item in str(row.items) for item in EXHIBIT_ITEMS):
                try:
                    names += fetcher.exhibits(cik, row.accession)[:3]
                except Exception:
                    pass
            saved = []
            for name in names:
                try:
                    text = fetcher.text(cik, row.accession, name)
                except Exception:
                    continue
                file_name = re.sub(r"[^\w.-]", "_", f"{row.accession}_{name}") + ".txt"
                (folder / file_name).write_text(text)
                saved.append(file_name)
            lines.append(f"{row.accepted}\t{row.form}\t{row.items}\t{row.accession}\t{' '.join(saved)}")
        all_forms = filings[filings["accepted"] >= discovered - pd.Timedelta(days=200)]
        (folder / "filings.tsv").write_text("\n".join(lines) + "\n")
        (folder / "all_forms.tsv").write_text("accepted_new_york\tform\titems\n" + "".join(f"{row.accepted}\t{row.form}\t{row.items}\n" for row in _records(all_forms)))
        (folder / "case.txt").write_text(f"case {number:02d}\ntarget: {event['target_name']}\nCIK: {cik}\n")
        key.append({"case": number, "event_id": event_id})
    _write(root, "blind_key.jsonl", key)
    return {"cases": len(key), "requests": fetcher.requests}


def d1_category(event: Mapping[str, Any]) -> str:
    """D1 label in D2 terms, for deals that no one adjudicated. Only a D1 completion maps without hand reading."""
    if event.get("outcome") == "completed":
        final = event.get("final_price")
        return "completed_revised" if final is not None and abs(float(final) / float(event["price"]) - 1.0) > 0.001 else "completed_as_agreed"
    return {"broken": "terminated", "topped": "topped"}.get(str(event.get("outcome")), "unknown")


def build_universe_b(primary: Sequence[Mapping[str, Any]], exclusions: Mapping[str, str | None], cases: Mapping[str, Mapping[str, Any]], timing: Mapping[str, Mapping[str, Any]]) -> list[dict[str, Any]]:
    """One row per D1 primary deal: whether it stays, why not, the D2 category and where each came from."""
    rows = []
    for event in primary:
        event_id = str(event["event_id"])
        case = cases.get(event_id, {})
        rule = exclusions.get(event_id)
        hand = None if case.get("eligible", True) else str(case.get("eligibility_reason") or "hand_removed")
        category = str(case.get("category") or d1_category(event))
        earlier = (timing.get(event_id) or {}).get("earlier")
        decision = pd.Timestamp(earlier["decision_time"] if earlier else event["decision_time"]).tz_convert(NY)
        rows.append(
            {
                "event_id": event_id, "target_name": event.get("target_name"), "d1_outcome": event.get("outcome"), "in_b": rule is None and hand is None,
                "rule_exclusion": rule, "hand_exclusion": hand, "category": category, "as_if_category": str(case.get("as_if_category") or d1_category(event)), "substatus": case.get("substatus", ""),
                "outcome_time": str(case.get("outcome_time") or event.get("outcome_time") or ""), "adjudicated": bool(case),
                "confidence": case.get("confidence", ""), "decision_time": str(decision), "entry_open": str(next_open(decision)),
                "decision_moved": bool(earlier), "price": event.get("price"), "tender": event.get("tender"), "target_cik": event.get("target_cik"), "symbol": event.get("symbol"),
            }
        )
    return rows


def completeness(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """K1: unresolved share before 2021 against the Wilson half-width of the break share, D1 gate 2 formula."""
    resolved = [row for row in rows if row["category"] not in UNRESOLVED]
    broken = sum(1 for row in resolved if row["category"] == "terminated")
    low, high = wilson(broken, len(resolved))
    early = [row for row in rows if _ny(row["decision_time"]) < pd.Timestamp("2021-01-01", tz=NY)]
    unresolved = sum(1 for row in early if row["category"] in UNRESOLVED)
    share = unresolved / len(early) if early else 1.0
    return {
        "deals": len(rows), "resolved": len(resolved), "terminated": broken, "break_share": broken / len(resolved) if resolved else None, "break_low": low, "break_high": high,
        "half_width": (high - low) / 2.0, "unresolved_before_2021": unresolved, "deals_before_2021": len(early), "unresolved_share": share, "passed": share <= (high - low) / 2.0,
        "break_share_if_unresolved_broken": (broken + len(rows) - len(resolved)) / len(rows) if rows else None,
        "break_share_if_unresolved_completed": broken / len(rows) if rows else None,
    }


def _coverage(root: Path, rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    from quant_research.edge.e12_g2 import identify_security

    tickers = pd.read_csv(root / "data/raw/E12SEC/vendor_full/sharadar_tickers.csv", dtype=str, keep_default_na=False)
    tickers = tickers[tickers["table"].isin(["SEP"])]
    hits, missing = 0, []
    for row in rows:
        decision = _ny(row["decision_time"]).tz_localize(None).normalize()
        found = identify_security(tickers, str(row["target_cik"]), str(row["symbol"] or ""), [str(row["target_name"])], decision, 0.5, 1)
        covered = False
        if found["permaticker"] is not None:
            security = tickers[tickers["permaticker"] == found["permaticker"]].iloc[0]
            ended = _ny(row["outcome_time"]).tz_localize(None).normalize()
            covered = pd.Timestamp(security["firstpricedate"]) <= decision and pd.Timestamp(security["lastpricedate"]) >= ended + pd.Timedelta(days=21)
        hits += covered
        if not covered:
            missing.append(row["event_id"])
    low, high = wilson(hits, len(rows))
    return {"events": len(rows), "covered": hits, "share": hits / len(rows) if rows else None, "low": low, "high": high, "missing": missing}


def run_e17_d2_universe(root: Path) -> dict[str, Any]:
    """Universe B, the change log and criteria K1, K5, K6 and K7 from the frozen rules, the adjudication file and the timing rule."""
    censor = pd.Timestamp(_config(root)["source"]["outcome_censor"], tz=NY)
    primary = _primary(root)
    calls_path = root / RULE_CALLS
    calls = tomllib.loads(calls_path.read_text()).get("confirmed", {}) if calls_path.exists() else {}
    exclusions = confirmed_exclusions({row["event_id"]: row for row in _read(root, "rules.jsonl")}, calls)
    path = root / ADJUDICATION
    cases = tomllib.loads(path.read_text()).get("cases", {}) if path.exists() else {}
    timing = {row["event_id"]: row for row in _read(root, "timing.jsonl")}
    rows = build_universe_b(primary, exclusions, cases, timing)
    b_rows = [row for row in rows if row["in_b"]]
    # K5 reference: hand-only removals put back with the outcome their offer had, or the D1 label where no offer existed
    with_hand_back = [row if row["in_b"] else row | {"category": row["as_if_category"]} for row in rows if row["rule_exclusion"] is None]
    k1, k5_reference = completeness(b_rows), completeness(with_hand_back)
    months = pd.period_range("2007-01", "2021-12", freq="M")
    starts = [_ny(row["decision_time"]).tz_localize(None) for row in b_rows]
    ends = [(_ny(row["outcome_time"]) if row["outcome_time"] and row["category"] not in UNRESOLVED else censor).tz_localize(None) for row in b_rows]
    counts = open_counts(starts, ends, months)
    terminated = [row for row in b_rows if row["category"] == "terminated"]
    k6 = _coverage(root, terminated)
    completed_days = [(end - start).days for row, start, end in zip(b_rows, starts, ends, strict=True) if row["category"].startswith("completed")]
    changes = [
        {
            "event_id": row["event_id"], "target_name": row["target_name"], "d1": row["d1_outcome"], "d2": row["category"] if row["in_b"] else "removed",
            "reason": row["rule_exclusion"] or row["hand_exclusion"] or ("adjudicated" if row["adjudicated"] else ""), "affects": "population" if not row["in_b"] else "label",
            "by": "rule" if row["rule_exclusion"] else "hand",
        }
        for row in rows
        if not row["in_b"] or (row["adjudicated"] and row["category"] != d1_category(next(event for event in primary if event["event_id"] == row["event_id"])))
    ]
    removed_by_d1 = Counter((row["d1_outcome"], row["rule_exclusion"] or row["hand_exclusion"]) for row in rows if not row["in_b"])
    d1_counts = Counter(row["d1_outcome"] for row in rows)
    rule_share = {outcome: sum(1 for row in rows if row["d1_outcome"] == outcome and row["rule_exclusion"]) / count for outcome, count in d1_counts.items()}
    payload = {
        "universe_a": dict(d1_counts),
        "universe_b": {"deals": len(b_rows), "categories": dict(Counter(row["category"] for row in b_rows)), "per_year": dict(sorted(Counter(row["decision_time"][:4] for row in b_rows).items()))},
        "removed": {f"{key[0]}/{key[1]}": value for key, value in removed_by_d1.items()},
        "rule_exclusion_share_by_d1_outcome": rule_share,
        "decision_moved_earlier": sum(1 for row in b_rows if row["decision_moved"]),
        "K1_completeness": k1,
        "K5_selection": {"break_share_b": k1["break_share"], "break_share_with_hand_removals_back": k5_reference["break_share"], "difference": abs((k1["break_share"] or 0.0) - (k5_reference["break_share"] or 0.0)), "limit": k1["half_width"], "passed": abs((k1["break_share"] or 0.0) - (k5_reference["break_share"] or 0.0)) <= k1["half_width"]},
        "K6_failed_deal_prices": k6 | {"passed": bool(k6["share"] is not None and k6["share"] >= 0.90)},
        "K7_capital": {"median_open": float(np.median(counts)), "min_open": int(counts.min()), "passed": bool(np.median(counts) >= 10), "open_by_year_mean": {str(year): round(float(counts[[month.year == year for month in months]].mean()), 1) for year in range(2007, 2022)}},
        "completion_days": {str(q): float(np.quantile(completed_days, q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)} if completed_days else {},
        "terminated_per_year": dict(sorted(Counter(row["outcome_time"][:4] for row in terminated).items())),
        "topped": sum(1 for row in b_rows if row["category"] == "topped"),
        "completed_revised": sum(1 for row in b_rows if row["category"] == "completed_revised"),
        "tender_share": float(np.mean([bool(row["tender"]) for row in b_rows])) if b_rows else None,
    }
    (root / "reports" / "e17_d2_universe.json").write_text(json.dumps(payload, indent=1, default=str) + "\n")
    (root / "reports" / "e17_d2_universe_changes.json").write_text(json.dumps(changes, indent=1, default=str) + "\n")
    pd.DataFrame(rows).to_json(root / "reports" / "e17_d2_universe_b.jsonl", orient="records", lines=True)
    return payload


def run_e17_d2_blind_compare(root: Path, answers: Path) -> dict[str, Any]:
    """Compare the frozen blind answers with universe B. The answers are hashed and copied into reports/ before the comparison."""
    from quant_research.edge.e17_blind import run_blind_compare

    key = _read(root, "blind_key.jsonl")
    universe_b = {str(row["event_id"]): row for row in (json.loads(line) for line in (root / "reports" / "e17_d2_universe_b.jsonl").read_text().splitlines())}
    primary = {str(event["event_id"]): event for event in _primary(root)}
    timing = {row["event_id"]: row for row in _read(root, "timing.jsonl")}
    prices = {event_id: float(event["price"]) for event_id, event in primary.items()}
    accessions = {event_id: str(((timing.get(event_id) or {}).get("earlier") or {}).get("accession") or event["announcement_accession"]) for event_id, event in primary.items()}
    return run_blind_compare(root, answers, key, universe_b, prices, accessions, root / RESOLUTION, root / "reports" / "e17_d2_blind_answers")



K4_AMENDMENT = "config/edge_e17_d2_k4_amendment.toml"


def run_e17_d2_k4_amendment(root: Path) -> dict[str, Any]:
    """Versioned K4 amendment from the frozen, hashed answer copies and the original comparison. The D2 report is read, never rewritten."""
    import tomllib

    from quant_research.edge.e17_blind import file_digest, k4_amended

    review = json.loads((root / "reports" / "e17_d2_blind_review.json").read_text())
    copies = root / "reports" / "e17_d2_blind_answers"
    for name, digest in review["digests"].items():
        if file_digest(copies / name) != digest:
            raise ValueError(f"answer copy {name} no longer matches its recorded digest")
    answers = {int(case["case"]): json.loads((copies / f"case_{int(case['case']):02d}.json").read_text()) for case in review["cases"]}
    resolution = tomllib.loads((root / RESOLUTION).read_text()).get("cases", {})
    disclosure = tomllib.loads((root / K4_AMENDMENT).read_text()).get("agreement_disclosure", {})
    payload = {"original_k4": review["summary"]["K4_timing"], "d2_decision_unchanged": "FURTHER DATA VALIDATION REQUIRED, K4 failed"} | k4_amended(review["cases"], answers, resolution, disclosure)
    (root / "reports" / "e17_d2_k4_amendment_v1.json").write_text(json.dumps(payload, indent=1, default=str) + "\n")
    return payload
