"""E17-D2 blind-review comparison. Fixed before any reviewer answer is read; answers are hashed before they are compared."""

import hashlib
import json
import re
import tomllib
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import pandas as pd

from quant_research.edge.merger_arb import business_days_between, wilson

NY = "America/New_York"
ELIGIBLE_TYPES = ("merger_under_agreement", "tender_under_agreement")
UNLISTED = ("otc", "pink", "not listed", "unlisted", "none")
COMPLETED = ("completed_as_agreed", "completed_revised")
FIELDS = ("eligibility", "outcome", "price", "first_public", "first_filing")


def file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reviewer_eligible(answer: Mapping[str, Any]) -> bool:
    """The reviewer's facts read through the frozen D2 rules: a signed all-cash fixed-price deal for a listed company's shares."""
    if not answer.get("deal_found"):
        return False
    if str(answer.get("deal_type")) not in ELIGIBLE_TYPES:
        return False
    if not answer.get("signed_agreement_at_first_announcement") or not answer.get("all_cash_fixed_price"):
        return False
    exchange = str(answer.get("listed_exchange") or "unknown").lower()
    return not any(word in exchange for word in UNLISTED)


def _outcome(answer: Mapping[str, Any]) -> str:
    value = str(answer.get("outcome") or "unknown")
    return "pending_at_censor" if value == "pending_at_2022_end" else value


def _date(value: Any) -> pd.Timestamp | None:
    if value in (None, "", "unknown", "null"):
        return None
    try:
        stamp = pd.Timestamp(str(value)[:10])
    except (ValueError, TypeError):
        return None
    return None if pd.isna(stamp) else stamp


def _accession(value: Any) -> str | None:
    found = re.search(r"\d{10}-\d{2}-\d{6}", str(value or ""))
    return found.group(0) if found else None


def compare_case(answer: Mapping[str, Any], row: Mapping[str, Any], d1_price: float, d2_accession: str) -> dict[str, Any]:
    """One case: the reviewer's blind answer against universe B. Nothing here changes either side."""
    d2_eligible = bool(row["in_b"])
    rev_eligible = reviewer_eligible(answer)
    out: dict[str, Any] = {
        "event_id": row["event_id"], "d1_outcome": row["d1_outcome"], "reviewer_eligible": rev_eligible, "d2_eligible": d2_eligible,
        "reviewer_type": answer.get("deal_type"), "d2_exclusion": row.get("rule_exclusion") or row.get("hand_exclusion"),
        "agree": {"eligibility": rev_eligible == d2_eligible}, "reviewer_confidence": answer.get("confidence"),
    }
    out["reviewer_outcome"], out["d2_outcome"] = _outcome(answer), row["category"]
    both = rev_eligible and d2_eligible
    out["agree"]["outcome"] = (out["reviewer_outcome"] == out["d2_outcome"]) if both else None
    price = answer.get("cash_price_at_first_announcement")
    out["reviewer_price"], out["d1_price"] = price, d1_price
    out["agree"]["price"] = (abs(float(price) - d1_price) < 0.005) if both and isinstance(price, (int, float)) else None
    decision = pd.Timestamp(row["decision_time"]).tz_convert(NY).tz_localize(None)
    first = _date(answer.get("first_public_date"))
    out["reviewer_first_public"], out["d2_decision_time"] = None if first is None else str(first.date()), str(decision)
    if both and first is not None:
        out["decision_before_first_public"] = decision.normalize() < first
        out["sessions_after_first_public"] = business_days_between(first, decision)
        out["agree"]["first_public"] = out["sessions_after_first_public"] <= 4 and not out["decision_before_first_public"]
    else:
        out["decision_before_first_public"], out["sessions_after_first_public"], out["agree"]["first_public"] = None, None, None
    rev_accession = _accession(answer.get("first_sec_filing_with_price"))
    out["reviewer_first_filing"], out["d2_first_filing"] = rev_accession, d2_accession
    out["agree"]["first_filing"] = (rev_accession == d2_accession) if both and rev_accession else None
    out["false_completion_claim"] = both and out["d2_outcome"] in COMPLETED and out["reviewer_outcome"] not in COMPLETED
    return out


def apply_resolution(cases: Sequence[dict[str, Any]], resolution: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """Settled disagreements: 'd2' means universe B stood, 'reviewer' or 'both_wrong' means B was wrong. Unsettled ones are counted apart."""
    errors: Counter[str] = Counter()
    unsettled: Counter[str] = Counter()
    settled_rows = []
    for case in cases:
        for field in FIELDS:
            if case["agree"].get(field) is not False:
                continue
            verdict = resolution.get(case["event_id"], {}).get(field)
            if verdict is None:
                unsettled[field] += 1
            else:
                settled_rows.append({"event_id": case["event_id"], "field": field, "verdict": verdict})
                if verdict in ("reviewer", "both_wrong"):
                    errors[field] += 1
    return {"d2_errors": dict(errors), "unsettled": dict(unsettled), "settled": settled_rows}


def summarise(cases: Sequence[dict[str, Any]], resolution: Mapping[str, Mapping[str, Any]], rules: Mapping[str, Any]) -> dict[str, Any]:
    in_b = [case for case in cases if case["d2_eligible"]]
    completed_b = [case for case in in_b if case["d2_outcome"] in COMPLETED]
    settled = apply_resolution(cases, resolution)
    raw = {field: {"compared": sum(1 for case in cases if case["agree"].get(field) is not None), "disagree": sum(1 for case in cases if case["agree"].get(field) is False)} for field in FIELDS}
    false_completions = [case["event_id"] for case in completed_b if case["false_completion_claim"] and resolution.get(case["event_id"], {}).get("outcome") in ("reviewer", "both_wrong")]
    claims = [case["event_id"] for case in completed_b if case["false_completion_claim"]]
    upper = wilson(len(false_completions), len(completed_b))[1] if completed_b else None
    timed = [case for case in in_b if case["sessions_after_first_public"] is not None]
    before = [case["event_id"] for case in timed if case["decision_before_first_public"]]
    late = [case["event_id"] for case in timed if case["sessions_after_first_public"] > 4]
    k4_resolved_late = [event_id for event_id in late if resolution.get(event_id, {}).get("first_public") != "d2"]
    k4_resolved_before = [event_id for event_id in before if resolution.get(event_id, {}).get("first_public") != "d2"]
    outcome_errors = settled["d2_errors"].get("outcome", 0)
    eligibility_errors = settled["d2_errors"].get("eligibility", 0)
    return {
        "cases": len(cases), "in_b": len(in_b), "completed_in_b": len(completed_b), "raw_agreement": raw,
        "settled": settled,
        "K2_false_completions": {"claims": claims, "confirmed": false_completions, "completed_reviewed": len(completed_b), "upper_95": upper, "passed": len(false_completions) == 0 and not settled["unsettled"].get("outcome")},
        "K3_accuracy": {"outcome_errors": outcome_errors, "eligibility_errors": eligibility_errors, "limits": {"outcome": rules["outcome_errors_max"], "eligibility": rules["eligibility_errors_max"]}, "unsettled": settled["unsettled"], "passed": outcome_errors <= rules["outcome_errors_max"] and eligibility_errors <= rules["eligibility_errors_max"] and not settled["unsettled"]},
        "K4_timing": {"timed": len(timed), "before_first_public": k4_resolved_before, "late_over_four_sessions": k4_resolved_late, "share_late": len(k4_resolved_late) / len(timed) if timed else None, "limit": 0.05, "passed": bool(timed) and not k4_resolved_before and len(k4_resolved_late) / len(timed) <= 0.05},
    }


def run_blind_compare(root: Path, answers: Path, key: Sequence[Mapping[str, Any]], universe_b: Mapping[str, Mapping[str, Any]], d1_prices: Mapping[str, float], d2_accessions: Mapping[str, str], resolution_path: Path, out_dir: Path) -> dict[str, Any]:
    """Hash and copy every answer file, then compare. The copy, not the scratch file, is the record."""
    out_dir.mkdir(parents=True, exist_ok=True)
    digests, cases, missing = {}, [], []
    for entry in sorted(key, key=lambda item: int(item["case"])):
        path = answers / f"case_{int(entry['case']):02d}.json"
        if not path.exists():
            missing.append(int(entry["case"]))
            continue
        digests[path.name] = file_digest(path)
        (out_dir / path.name).write_bytes(path.read_bytes())
        answer = json.loads(path.read_text())
        event_id = str(entry["event_id"])
        cases.append({"case": int(entry["case"])} | compare_case(answer, universe_b[event_id], d1_prices[event_id], d2_accessions[event_id]))
    resolution = tomllib.loads(resolution_path.read_text()).get("cases", {}) if resolution_path.exists() else {}
    rules = {"outcome_errors_max": 2, "eligibility_errors_max": 3}
    payload = {"digests": digests, "missing_cases": missing, "resolution_file": str(resolution_path.name), "summary": summarise(cases, resolution, rules), "cases": cases}
    (root / "reports" / "e17_d2_blind_review.json").write_text(json.dumps(payload, indent=1, default=str) + "\n")
    return payload


K4_READINGS = ("signed_agreement", "any_public_cash_offer")
K4_AMENDMENT_VERSION = "e17-d2-k4-amendment-v1"


def _k4_reference(case: Mapping[str, Any], answer: Mapping[str, Any], reading: str, agreement_disclosure: Mapping[str, Mapping[str, Any]]) -> tuple[pd.Timestamp | None, str]:
    reviewer_date = _date(answer.get("first_public_date"))
    if reading == "any_public_cash_offer":
        return (reviewer_date, "reviewer") if reviewer_date is not None else (None, "missing")
    adjudicated = agreement_disclosure.get(str(case["event_id"]))
    if adjudicated is not None:
        return _date(adjudicated.get("date")), "adjudicated_agreement"
    if reviewer_date is None:
        return None, "missing"
    if answer.get("signed_agreement_at_first_announcement"):
        return reviewer_date, "reviewer"
    return None, "not_comparable"


def k4_case_status(case: Mapping[str, Any], answer: Mapping[str, Any], resolution: Mapping[str, Any], reading: str, agreement_disclosure: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """One preregistered review case under one reading of 'first public'. Every case gets a status; none is dropped."""
    eligibility_verdict = resolution.get("eligibility")
    if not case["d2_eligible"]:
        disputed = case["reviewer_eligible"] and eligibility_verdict != "d2"
        return {"status": "eligibility_disagreement" if disputed else "out_of_b", "in_denominator": False}
    if not case["reviewer_eligible"] and eligibility_verdict != "d2":
        return {"status": "eligibility_disagreement", "in_denominator": True, "eligibility_verdict": eligibility_verdict}
    reference, source = _k4_reference(case, answer, reading, agreement_disclosure)
    if reference is None:
        return {"status": source, "in_denominator": True}
    decision = pd.Timestamp(case["d2_decision_time"])
    decision = decision.tz_convert(NY).tz_localize(None) if decision.tzinfo is not None else decision
    sessions = business_days_between(reference, decision)
    before = bool(decision.normalize() < reference)
    status = "incorrect_before" if before else "incorrect_late" if sessions > 4 else "correct"
    if status != "correct" and resolution.get("first_public") == "d2":
        status = "correct"
    return {"status": status, "in_denominator": True, "reference": str(reference.date()), "reference_source": source, "sessions_after": sessions}


def k4_amended(cases: Sequence[Mapping[str, Any]], answers: Mapping[int, Mapping[str, Any]], resolution: Mapping[str, Mapping[str, Any]], agreement_disclosure: Mapping[str, Mapping[str, Any]], limit: float = 0.05) -> dict[str, Any]:
    """K4 over every sampled deal in B. Missing or non-comparable timings count against a pass instead of leaving the denominator."""
    out: dict[str, Any] = {"version": K4_AMENDMENT_VERSION, "readings": {}}
    for reading in K4_READINGS:
        rows = []
        for case in cases:
            status = k4_case_status(case, answers[int(case["case"])], resolution.get(str(case["event_id"]), {}), reading, agreement_disclosure)
            rows.append({"case": case["case"], "event_id": case["event_id"]} | status)
        denominator = [row for row in rows if row["in_denominator"]]
        counts = Counter(row["status"] for row in rows)
        before = [row["event_id"] for row in denominator if row["status"] == "incorrect_before"]
        late = [row["event_id"] for row in denominator if row["status"] == "incorrect_late"]
        unresolved = [row["event_id"] for row in denominator if row["status"] in ("missing", "not_comparable")]
        share_late = len(late) / len(denominator) if denominator else None
        out["readings"][reading] = {
            "cases": rows, "counts": dict(counts), "denominator": len(denominator), "before_first_public": before,
            "late_over_four_sessions": late, "unresolved": unresolved, "share_late": share_late, "limit": limit,
            "passed": bool(denominator) and not before and not unresolved and share_late is not None and share_late <= limit,
        }
    out["passed_under_every_reading"] = all(reading["passed"] for reading in out["readings"].values())
    return out
