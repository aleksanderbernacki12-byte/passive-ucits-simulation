"""E17-D3: point-in-time reconstruction of the definitive-agreement event for every D1 primary deal, the frozen validation sample and its comparison. No prices."""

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
from quant_research.edge.e17_d3 import (
    KEEP,
    agreement_disclosure,
    background_events,
    background_section,
    consideration,
    deal_structure,
    executed_date,
    proposal_terms,
    qualifies,
)
from quant_research.research_edge_e12 import _records
from quant_research.research_edge_e17 import FOLDER, NY, Fetcher, load_events

CONFIG = "config/edge_e17_d3.toml"
D3_FOLDER = FOLDER / "d3"
AGREEMENT_FORMS = ("8-K", "8-K/A", "DEFA14A", "SC TO-C", "SC14D9C", "SC 14D9", "SC TO-T", "PREM14A", "DEFM14A", "SC 13E3")
PROPOSAL_FORMS = ("8-K", "8-K/A", "DEFA14A", "SC 13D", "SC 13D/A", "SC TO-C", "SC14D9C", "SC TO-T", "SC 14D9", "SC 13E3")
BACKGROUND_FORMS = ("DEFM14A", "PREM14A", "SC 14D9", "DEFM14C", "PREM14C", "SC 13E3")
PROPOSAL_8K_ITEMS = ("1.01", "7.01", "8.01")


def _config(root: Path) -> dict[str, Any]:
    return tomllib.loads((root / CONFIG).read_text())


def _texts(fetcher: Fetcher, cik: str, row: Any, exhibits: int) -> list[tuple[str, str]]:
    names = [str(row.document)] if row.document else []
    if str(row.form).startswith("8-K") and exhibits:
        names += fetcher.exhibits(cik, row.accession)[:exhibits]
    out = []
    for name in names:
        try:
            out.append((name, fetcher.text(cik, row.accession, name)))
        except Exception:
            continue
    return out


def reconstruct(fetcher: Fetcher, event: Mapping[str, Any], b_row: Mapping[str, Any], rules: Mapping[str, Any]) -> dict[str, Any]:
    """One deal: the first executed-agreement disclosure, earlier proposals, consideration at that disclosure and the deal structure."""
    cik = str(event["target_cik"])
    filings = fetcher.company(cik)[1]
    timing = rules["timing"]
    d1_decision = pd.Timestamp(event["decision_time"]).tz_convert(NY)
    window = filings[(filings["accepted"] >= d1_decision - pd.Timedelta(days=timing["agreement_lookback_days"])) & (filings["accepted"] <= d1_decision + pd.Timedelta(days=timing["agreement_after_d1_days"])) & filings["form"].isin(AGREEMENT_FORMS)]
    out: dict[str, Any] = {"event_id": event["event_id"], "d2_in_b": bool(b_row.get("in_b")), "d2_decision": str(b_row.get("decision_time")), "d1_price": event.get("price")}
    qualifying = None
    for row in _records(window.sort_values("accepted")):
        texts = _texts(fetcher, cik, row, timing["exhibits_per_8k"])
        combined = "\n".join(text for _, text in texts)
        if texts and qualifies(combined):
            qualifying = (row, texts[0][0], combined)
            break
    if qualifying is None:
        return out | {"timing_status": "unresolved", "timing_reason": "no_qualifying_filing", "consideration": {"class": "price_unparsed", "price": None}}
    row, document, text = qualifying
    acceptance = pd.Timestamp(row.accepted)
    background_text, background_form = "", None
    after = filings[(filings["accepted"] >= acceptance - pd.Timedelta(days=1)) & (filings["accepted"] <= acceptance + pd.Timedelta(days=timing["background_days"]))]
    for form in BACKGROUND_FORMS:
        found = after[after["form"] == form]
        if len(found):
            first = next(iter(_records(found.head(1))))
            pieces = _texts(fetcher, cik, first, 0)
            if pieces:
                background_text, background_form = pieces[0][1], form
                break
    events = background_events(background_section(background_text)) if background_text else []
    disclosure = agreement_disclosure(acceptance, text, events, executed_date(text))
    proposals = []
    scan = filings[(filings["accepted"] >= acceptance - pd.Timedelta(days=timing["proposal_lookback_days"])) & (filings["accepted"] < acceptance) & filings["form"].isin(PROPOSAL_FORMS)]
    scan = scan[~scan["form"].astype(str).str.startswith("8-K") | scan["items"].astype(str).str.contains("|".join(re.escape(item) for item in PROPOSAL_8K_ITEMS))]
    for prow in _records(scan.sort_values("accepted").head(timing["proposal_max_filings"])):
        for _, ptext in _texts(fetcher, cik, prow, 3):
            terms = proposal_terms(ptext, str(prow.form))
            if terms:
                proposals.append({"date": str(pd.Timestamp(prow.accepted).date()), "accepted": str(prow.accepted), "accession": prow.accession, "form": prow.form, "source": "filing"} | terms)
                break
        if proposals:
            break
    for item in events:
        if item["kind"] == "public_proposal" and pd.Timestamp(item["date"]) < pd.Timestamp(disclosure["disclosure_date"]):
            proposals.append({"date": item["date"], "source": "background", "binding": None, "price": None, "text": item["text"]})
    proposals.sort(key=lambda item: item["date"])
    end = pd.Timestamp(b_row["outcome_time"]) if b_row.get("outcome_time") else acceptance + pd.Timedelta(days=400)
    end = end.tz_localize(NY) if end.tzinfo is None else end
    forms_after = list(filings[(filings["accepted"] >= acceptance - pd.Timedelta(days=5)) & (filings["accepted"] <= min(end, acceptance + pd.Timedelta(days=400)))]["form"].astype(str))
    tender_text = background_text if background_form == "SC 14D9" else ""
    return out | {
        "qualifying_accession": row.accession, "qualifying_form": row.form, "qualifying_document": document,
        "timing_status": disclosure.pop("status"), "timing_reason": disclosure.pop("reason", None), **disclosure,
        "background_form": background_form, "background_events": len(events),
        "earliest_public_proposal": proposals[0] if proposals else None, "proposal_before_agreement": bool(proposals),
        "consideration": consideration(text),
        **deal_structure(forms_after, text, tender_text),
    }


def run_e17_d3_reconstruct(root: Path, environment: dict[str, str], output: str = "reconstruct.jsonl", only: Sequence[str] | None = None) -> dict[str, Any]:
    """Frozen D3 rules on every D1 primary deal (or a development subset). Resumable; one unreadable deal is recorded, never dropped."""
    rules = _config(root)
    fetcher = Fetcher(root, SecClient(environment) if environment.get("SEC_USER_AGENT") else None)
    universe_b = {str(row["event_id"]): row for row in (json.loads(line) for line in (root / "reports" / "e17_d2_universe_b.jsonl").read_text().splitlines())}
    folder = root / D3_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / output
    done = {json.loads(line)["event_id"] for line in path.read_text().splitlines()} if path.exists() else set()
    primary = [event for event in load_events(root) if event.get("stratum") == "primary" and (only is None or event["event_id"] in only)]
    with path.open("a") as sink:
        for event in primary:
            if event["event_id"] in done:
                continue
            try:
                row = reconstruct(fetcher, event, universe_b[str(event["event_id"])], rules)
            except Exception as error:  # recorded as unresolved, so it stays in the count
                row = {"event_id": event["event_id"], "d2_in_b": bool(universe_b[str(event["event_id"])].get("in_b")), "timing_status": "unresolved", "timing_reason": f"error: {type(error).__name__}: {error}"[:200], "consideration": {"class": "price_unparsed", "price": None}}
            sink.write(json.dumps(row, default=str) + "\n")
            sink.flush()
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    return {"deals": len(rows), "requests": fetcher.requests, "timing": dict(Counter(row["timing_status"] for row in rows)), "consideration": dict(Counter(row["consideration"]["class"] for row in rows))}


def d3_status(row: Mapping[str, Any]) -> str:
    """Where a deal lands in D3: excluded by D2, excluded on consideration, in the universe but unresolved, or tradable."""
    if not row.get("d2_in_b"):
        return "excluded_d2"
    cls = row["consideration"]["class"]
    if cls == "price_unparsed":
        return "unresolved_consideration"
    if cls not in KEEP:
        return "excluded_consideration"
    return "tradable" if row["timing_status"] == "resolved" else "unresolved_timing"


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def read_rows(root: Path, output: str = "reconstruct.jsonl") -> list[dict[str, Any]]:
    path = root / D3_FOLDER / output
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def seeded(seed: str, ids: Sequence[str]) -> list[str]:
    return sorted(ids, key=lambda value: hashlib.sha256(f"{seed}:{value}".encode()).hexdigest())


def previously_read(root: Path) -> set[str]:
    """Every deal a person or agent has already read for E17: D1 hand sample, D2 adjudication and rule calls, D2 blind sample."""
    read: set[str] = set(json.loads((root / "reports" / "e17_d1_analysis.json").read_text())["hand_sample_ids"])
    read |= set(tomllib.loads((root / "config" / "edge_e17_d2_adjudication.toml").read_text()).get("cases", {}))
    read |= set(tomllib.loads((root / "config" / "edge_e17_d2_rule_calls.toml").read_text()).get("confirmed", {}))
    flags = (json.loads(line) for line in (root / FOLDER / "d2" / "rules.jsonl").read_text().splitlines())
    read |= {str(row["event_id"]) for row in flags if row.get("exclusion") or row.get("no_agreement")}
    read |= {str(row["event_id"]) for row in (json.loads(line) for line in (root / FOLDER / "d2" / "blind_key.jsonl").read_text().splitlines())}
    return read


def draw_sample(rows: Sequence[Mapping[str, Any]], read: set[str], seed: str, in_universe: int, excluded: int) -> list[dict[str, Any]]:
    """Frozen sample: deals in the D3 universe (tradable or unresolved) and deals D3 or D2 excluded, none read before. The order hides the stratum."""
    fresh = [row for row in rows if str(row["event_id"]) not in read]
    inside = [str(row["event_id"]) for row in fresh if d3_status(row) in ("tradable", "unresolved_timing", "unresolved_consideration")]
    outside = [str(row["event_id"]) for row in fresh if d3_status(row) in ("excluded_d2", "excluded_consideration")]
    chosen = [(event_id, "universe") for event_id in seeded(seed + ":universe", inside)[:in_universe]] + [(event_id, "excluded") for event_id in seeded(seed + ":excluded", outside)[:excluded]]
    ordered = seeded(seed + ":order", [event_id for event_id, _ in chosen])
    strata = dict(chosen)
    return [{"case": number, "event_id": event_id, "stratum": strata[event_id]} for number, event_id in enumerate(ordered, 1)]


def universe_summary(rows: Sequence[Mapping[str, Any]], universe_b: Mapping[str, Mapping[str, Any]], rules: Mapping[str, Any]) -> dict[str, Any]:
    """Phase 7 counts and power on the D3 universe, from D3 entry opens and the D2 outcome times. No price is read."""
    from quant_research.edge.merger_arb import open_counts, power_mde, shared_break_sd

    statuses = Counter(d3_status(row) for row in rows)
    tradable = [row for row in rows if d3_status(row) == "tradable"]
    in_universe = [row for row in rows if d3_status(row) in ("tradable", "unresolved_timing", "unresolved_consideration")]
    months = pd.period_range("2007-01", "2021-12", freq="M")
    censor = pd.Timestamp("2022-12-31 23:59")
    starts = [pd.Timestamp(row["executable_open"]).tz_convert(NY).tz_localize(None) for row in tradable]
    ends = []
    breaks = np.zeros(len(months), dtype=int)
    for row in tradable:
        b_row = universe_b[str(row["event_id"])]
        end = pd.Timestamp(b_row["outcome_time"]) if b_row.get("outcome_time") else censor
        if end.tzinfo is not None:
            end = end.tz_convert(NY).tz_localize(None)
        ends.append(end)
        if b_row["category"] == "terminated":
            period = end.to_period("M")
            if months[0] <= period <= months[-1]:
                breaks[(period - months[0]).n] += 1
    open_deals = open_counts(starts, ends, months)
    hazard = float(breaks.sum()) / float(open_deals.sum()) if open_deals.sum() else 0.0
    power = rules["power"]
    grid = []
    for loss in power["loss_given_break_assumed"]:
        for noise in power["noise_assumed"]:
            shared = shared_break_sd(breaks, open_deals, hazard, loss, 0.005)
            grid.append({"loss": loss, "noise": noise, "mde": round(power_mde(open_deals, hazard, loss, noise, shared, power["t_limit"], power["power_z"]), 4)})
    central = next(row for row in grid if row["loss"] == 0.25 and row["noise"] == 0.02)
    years = Counter(pd.Timestamp(row["executable_open"]).year for row in tradable)
    timed = [row for row in rows if row.get("disclosure_source")]
    return {
        "statuses": dict(statuses), "in_universe": len(in_universe), "tradable": len(tradable),
        "unresolved_share_of_universe": round((len(in_universe) - len(tradable)) / len(in_universe), 4) if in_universe else None,
        "consideration_classes_in_b": dict(Counter(row["consideration"]["class"] for row in rows if row.get("d2_in_b"))),
        "disclosure_source_in_b": dict(Counter(row.get("disclosure_source") for row in timed if row.get("d2_in_b"))),
        "precision_in_b": dict(Counter(row.get("precision") for row in timed if row.get("d2_in_b"))),
        "proposal_before_agreement_tradable": sum(1 for row in tradable if row.get("proposal_before_agreement")),
        "structure_tradable": dict(Counter(row.get("structure") for row in tradable)),
        "holder_action_tradable": dict(Counter(row.get("holder_action") for row in tradable)),
        "tradable_per_year": {str(year): years[year] for year in sorted(years)},
        "median_open": float(np.median(open_deals)), "monthly_break_hazard": round(hazard, 5), "breaks": int(breaks.sum()),
        "power_grid": grid, "central_mde": central["mde"],
    }


BUNDLE_FORMS = ("8-K", "8-K/A", "DEFA14A", "SC TO-C", "SC TO-T", "SC TO-T/A", "SC 14D9", "SC 14D9/A", "SC14D9C", "PREM14A", "DEFM14A", "PREM14C", "DEFM14C", "SC 13E3", "SC 13E3/A", "SC 13D", "SC 13D/A", "25", "25-NSE", "15-12B", "15-12G")
EXHIBIT_ITEMS = ("1.01", "1.02", "2.01", "7.01", "8.01")


def _write_jsonl(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, default=str) + "\n" for row in rows))


def run_e17_d3_universe(root: Path) -> dict[str, Any]:
    """Phase 7 on the frozen reconstruction: statuses, unresolved share, consideration, structure and power. No price is read."""
    rows = read_rows(root)
    universe_b = {str(row["event_id"]): row for row in (json.loads(line) for line in (root / "reports" / "e17_d2_universe_b.jsonl").read_text().splitlines())}
    summary = universe_summary(rows, universe_b, _config(root))
    _write_jsonl(root / "reports" / "e17_d3_universe.jsonl", [row | {"d3_status": d3_status(row)} for row in rows])
    (root / "reports" / "e17_d3_universe.json").write_text(json.dumps(summary, indent=1, default=str) + "\n")
    return summary


def run_e17_d3_sample(root: Path) -> dict[str, Any]:
    """Draw the frozen validation sample and seal D3's own answers for it with a digest, before any bundle is built."""
    rules = _config(root)["validation"]
    rows = read_rows(root)
    key = draw_sample(rows, previously_read(root), rules["seed"], rules["universe_cases"], rules["excluded_cases"])
    by_id = {str(row["event_id"]): row for row in rows}
    predictions = [entry | {"d3_status": d3_status(by_id[entry["event_id"]]), "d3": by_id[entry["event_id"]]} for entry in key]
    _write_jsonl(root / D3_FOLDER / "validation_key.jsonl", key)
    _write_jsonl(root / "reports" / "e17_d3_predictions.jsonl", predictions)
    digest = hashlib.sha256((root / "reports" / "e17_d3_predictions.jsonl").read_bytes()).hexdigest()
    (root / "reports" / "e17_d3_predictions_digest.json").write_text(json.dumps({"sha256": digest, "cases": len(key), "strata": dict(Counter(entry["stratum"] for entry in key))}, indent=1) + "\n")
    return {"cases": len(key), "strata": dict(Counter(entry["stratum"] for entry in key)), "sha256": digest}


def run_e17_d3_bundles(root: Path, environment: dict[str, str], out: Path) -> dict[str, Any]:
    """Blind bundles: filing list and text from 400 days before discovery to the outcome window. No D1, D2 or D3 field, no stratum."""
    key = _read_key(root)
    protocol = (root / "docs" / "E17_D3_PREREGISTRATION.md").read_text()
    out.mkdir(parents=True, exist_ok=True)
    (out / "INSTRUCTIONS.md").write_text(protocol.split("<!-- REVIEW-INSTRUCTIONS-START -->")[1].split("<!-- REVIEW-INSTRUCTIONS-END -->")[0].strip() + "\n")
    events = {str(event["event_id"]): event for event in load_events(root) if event.get("stratum") == "primary"}
    fetcher = Fetcher(root, SecClient(environment) if environment.get("SEC_USER_AGENT") else None)
    for entry in key:
        event = events[entry["event_id"]]
        cik = str(event["target_cik"])
        discovered = pd.Timestamp(str(entry["event_id"]).split("|")[1]).tz_localize(NY)
        filings = fetcher.company(cik)[1]
        span = filings[(filings["accepted"] >= discovered - pd.Timedelta(days=400)) & (filings["accepted"] <= discovered + pd.Timedelta(days=500))]
        listed = span[span["form"].isin(BUNDLE_FORMS)].head(150)
        folder = out / f"case_{int(entry['case']):03d}"
        folder.mkdir(parents=True, exist_ok=True)
        lines = ["accepted_new_york\tform\titems\taccession\tfiles"]
        for row in _records(listed):
            exhibits = 3 if str(row.form).startswith("8-K") and any(item in str(row.items) for item in EXHIBIT_ITEMS) else 0
            saved = []
            for name, text in _texts(fetcher, cik, row, exhibits):
                file_name = re.sub(r"[^\w.-]", "_", f"{row.accession}_{name}") + ".txt"
                (folder / file_name).write_text(text)
                saved.append(file_name)
            lines.append(f"{row.accepted}\t{row.form}\t{row.items}\t{row.accession}\t{' '.join(saved)}")
        (folder / "filings.tsv").write_text("\n".join(lines) + "\n")
        (folder / "all_forms.tsv").write_text("accepted_new_york\tform\titems\n" + "".join(f"{row.accepted}\t{row.form}\t{row.items}\n" for row in _records(span)))
        (folder / "case.txt").write_text(f"case {int(entry['case']):03d}\ntarget: {event['target_name']}\nCIK: {cik}\nperiod of interest: around {discovered.date()}\n")
    return {"cases": len(key), "requests": fetcher.requests}


def _read_key(root: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in (root / D3_FOLDER / "validation_key.jsonl").read_text().splitlines()]


def run_e17_d3_compare(root: Path, answers: Path) -> dict[str, Any]:
    """Check the sealed predictions, hash and copy every answer, then compare and apply the frozen criteria."""
    from quant_research.edge.e17_d3 import compare_d3_case, d3_criteria

    sealed = json.loads((root / "reports" / "e17_d3_predictions_digest.json").read_text())["sha256"]
    if hashlib.sha256((root / "reports" / "e17_d3_predictions.jsonl").read_bytes()).hexdigest() != sealed:
        raise ValueError("D3 predictions changed after they were sealed")
    predictions = [json.loads(line) for line in (root / "reports" / "e17_d3_predictions.jsonl").read_text().splitlines()]
    copies = root / "reports" / "e17_d3_review_answers"
    copies.mkdir(parents=True, exist_ok=True)
    digests, cases = {}, []
    for entry in predictions:
        path = answers / f"case_{int(entry['case']):03d}.json"
        answer = None
        if path.exists():
            digests[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
            (copies / path.name).write_bytes(path.read_bytes())
            answer = json.loads(path.read_text())
        cases.append({"case": entry["case"], "stratum": entry["stratum"]} | compare_d3_case(answer, entry["d3"], entry["d3_status"]))
    resolution_path = root / "config" / "edge_e17_d3_resolution.toml"
    resolution = tomllib.loads(resolution_path.read_text()).get("cases", {}) if resolution_path.exists() else {}
    universe = json.loads((root / "reports" / "e17_d3_universe.json").read_text())
    frozen = _config(root)
    criteria = d3_criteria(cases, resolution, frozen, float(universe["unresolved_share_of_universe"]), float(universe["central_mde"]), float(universe["median_open"]))
    raw = {check: dict(Counter(case["checks"].get(check, "not_compared") for case in cases)) for check in ("eligibility", "timing", "consideration", "tender")}
    payload = {"digests": digests, "missing": [case["case"] for case in cases if case["answer_missing"]], "raw": raw, "criteria": criteria, "cases": cases}
    (root / "reports" / "e17_d3_review.json").write_text(json.dumps(payload, indent=1, default=str) + "\n")
    return payload
