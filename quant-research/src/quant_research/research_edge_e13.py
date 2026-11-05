"""E13 feasibility runs. Reads SEC filings and the public ticker list. No price, no return and no vendor credential."""

import hashlib
import json
import re
import tomllib
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.edge.e10_sources import (
    PRICE_CUTOFF,
    SecClient,
    TiingoBudget,
    TiingoClient,
    merge_filing_pages,
    parse_submissions,
    submissions_url,
)
from quant_research.edge.e13 import (
    CLASSES,
    assign_status,
    capture_recapture,
    effective_events,
    evaluate_listing_gate,
    falsifiable_effect,
    heavy_tail_study,
    match_listing,
    net_power,
    rank_candidates,
    resolution_probability,
    required_series_guard,
    series_continuity,
    stratified_sample,
    validate_universe,
)
from quant_research.edge.spinoff import required_annual_excess, trade_cost

E10_CACHE = Path("data/raw/E10GATE-20261104T152908/cache")
TICKER_LIST = Path("data/raw/E10TI-20261104T152908/supported_tickers.csv")
HOLD_DAYS = 365
UNIVERSE_FILE = "config/edge_e13_event_universe.toml"
FEASIBILITY_FILE = "config/edge_e13_feasibility.toml"


def load_events(root: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    config = tomllib.loads((root / UNIVERSE_FILE).read_text())
    events = [
        {
            "id": row[0],
            "company": row[1],
            "parent": row[2],
            "route": row[3],
            "symbols": [row[4], *row[5].split()],
            "day": row[6],
            "class": "conventional_pro_rata",
            "primary": True,
            "reason": config["definition"]["primary"],
        }
        for row in config["primary"][0]["rows"]
    ]
    others = [
        {"id": row[0], "company": row[0], "class": row[1], "primary": False, "reason": row[2], "source": row[3]}
        for row in config["other"][0]["rows"]
    ]
    validate_universe([*events, *others])
    return events, {"config": config, "others": others}


def write_universe_report(root: Path) -> dict[str, Any]:
    events, extra = load_events(root)
    config, others = extra["config"], extra["others"]
    second = config["second_list"]
    only_second = set(second["found_only_through_second_list"])
    missing = set(second["missing_from_second_list"])
    sec_side = len(events) - len(only_second)
    second_side = len(events) - len(missing)
    both = sec_side - len(missing)
    review = tomllib.loads((root / "config" / "edge_e10_event_review.toml").read_text())
    excluded_e10 = {
        name: len(review[name]) for name in ("out_of_period", "not_completed_or_not_listed", "not_a_spin_off")
    }
    rows = [
        {key: event[key] for key in ("id", "company", "parent", "route", "day", "class", "primary")} | {"symbol": event["symbols"][0]}
        for event in events
    ] + [{key: row.get(key) for key in ("id", "company", "class", "primary", "reason", "source")} for row in others]
    pd.DataFrame(rows).to_csv(root / "reports" / "e13_event_records.csv", index=False)
    per_year = Counter(event["day"][:4] for event in events)
    report = {
        "primary_events": len(events),
        "per_year": dict(sorted(per_year.items())),
        "routes": dict(Counter(event["route"] for event in events)),
        "classes": {name: sum(row["class"] == name for row in others) for name in CLASSES if name != "conventional_pro_rata"},
        "sec_side": sec_side,
        "second_list_side": second_side,
        "in_both": both,
        "capture_recapture_floor": round(capture_recapture(sec_side, second_side, both), 1),
        "only_in_second_list": sorted(only_second),
        "partial_stake_sensitivity": sum(row["class"] == "partial_stake_first_listing" for row in others),
        "flags": {name: len(values) for name, values in config["flags"].items()},
        "e10_exclusions_carried_by_reference": excluded_e10,
        "distinct_parents": len({event["parent"] for event in events}),
    }
    (root / "reports" / "e13_event_universe.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def _client(environment: dict[str, str]) -> SecClient:
    return SecClient(environment)


def _submissions(root: Path, cik: str, client: SecClient | None) -> dict[str, Any]:
    """Prefers the E10 cache. A company outside it is fetched once and kept in the same uncommitted cache."""
    cache = root / E10_CACHE
    path = cache / f"sub_{cik}.json"
    if not path.exists():
        if client is None:
            raise FileNotFoundError(path)
        path.write_text(client.get(submissions_url(cik)).decode())
    payload: dict[str, Any] = json.loads(path.read_text())
    return payload


def _filings(root: Path, cik: str, client: SecClient | None) -> tuple[pd.DataFrame, tuple[str, ...]]:
    payload = _submissions(root, cik, client)
    company = parse_submissions(payload)
    pages = []
    for name in company.older_pages:
        path = root / E10_CACHE / name
        if not path.exists():
            if client is None:
                continue
            path.write_text(client.get(f"https://data.sec.gov/submissions/{name}").decode())
        pages.append(json.loads(path.read_text()))
    return merge_filing_pages(company, pages).filings, company.tickers


def strata_for(root: Path, event: dict[str, Any], client: SecClient | None) -> dict[str, Any]:
    filings, tickers = _filings(root, event["id"], client)
    day = pd.Timestamp(event["day"])
    status, exit_day = assign_status(filings, day)
    strata = [status]
    aliases = event["symbols"][1:]
    if aliases or (tickers and event["symbols"][0] not in tickers):
        strata.append("ticker_changed")
    text_path = root / E10_CACHE / "audit" / f"reg_{event['id']}.txt"
    if text_path.exists() and re.search(r"when[- ]issued", text_path.read_text(errors="ignore"), re.IGNORECASE):
        strata.append("when_issued")
    after = filings[(filings["filed"] > day) & (filings["form"] == "8-K")]
    if after["items"].str.contains("3.03", regex=False).any():
        strata.append("other_corporate_action")
    return {
        "id": event["id"],
        "company": event["company"],
        "day": event["day"],
        "symbols": event["symbols"],
        "sec_current_tickers": list(tickers),
        "status": status,
        "exit_day": None if exit_day is None else f"{exit_day:%Y-%m-%d}",
        "strata": strata,
    }


def run_e13_sample(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """Frozen by the config in Git. Reads only SEC material, so the pick cannot follow the vendor's coverage."""
    events, _ = load_events(root)
    frozen = tomllib.loads((root / FEASIBILITY_FILE).read_text())["sample"]
    client = _client(environment) if environment.get("SEC_USER_AGENT") else None
    rows = [strata_for(root, event, client) for event in events]
    chosen = stratified_sample(rows, frozen["seed"], frozen["per_stratum"])
    payload = {
        "seed": frozen["seed"],
        "frame": len(rows),
        "frame_status": dict(Counter(row["status"] for row in rows)),
        "frame_flags": dict(Counter(stratum for row in rows for stratum in row["strata"][1:])),
        "sample": chosen,
        "rows": rows,
    }
    (root / "reports" / "e13_coverage_sample.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def _extended_symbols(row: dict[str, Any]) -> list[str]:
    """SEC's current ticker comes last and is only an alias. A row keyed under it must still fit the dates."""
    return [*row["symbols"], *(ticker for ticker in row["sec_current_tickers"] if ticker not in row["symbols"])]


def run_e13_listing_gate(root: Path) -> dict[str, Any]:
    """Uses the public ticker list, not a series. Passing it shows metadata only, and never price continuity."""
    sampled = json.loads((root / "reports" / "e13_coverage_sample.json").read_text())
    limits = tomllib.loads((root / FEASIBILITY_FILE).read_text())["limits"]
    listing = pd.read_csv(root / TICKER_LIST, dtype=str, keep_default_na=False)
    results = []
    for row in sampled["rows"]:
        exit_day = None if row["exit_day"] is None else pd.Timestamp(row["exit_day"])
        match = match_listing(listing, _extended_symbols(row), pd.Timestamp(row["day"]), exit_day)
        results.append(
            {key: row[key] for key in ("id", "company", "day", "status", "exit_day", "strata")}
            | {"in_sample": row["id"] in sampled["sample"], "first_symbol": row["symbols"][0]}
            | match
        )
    gate_rows = [row for row in results if row["in_sample"]]
    per_stratum = {}
    for stratum in sorted({value for row in results for value in row["strata"]}):
        members = [row for row in gate_rows if stratum in row["strata"]]
        per_stratum[stratum] = {
            "sampled": len(members),
            "covered": sum(row["verdict"] == "covered" for row in members),
            "alias": sum(bool(row["alias_used"]) for row in members),
        }
    payload = {
        "snapshot_sha256": hashlib.sha256((root / TICKER_LIST).read_bytes()).hexdigest(),
        "layer": "listing metadata only, no series",
        "sample_gate": evaluate_listing_gate(gate_rows, limits["overall"], limits["exited"], limits["survivor_gap"]),
        "census_check": evaluate_listing_gate(results, limits["overall"], limits["exited"], limits["survivor_gap"]),
        "per_stratum_sample": per_stratum,
        "verdicts_census": dict(Counter(row["verdict"] for row in results)),
        "not_covered": [
            {key: row[key] for key in ("company", "first_symbol", "status", "verdict", "day", "exit_day")}
            for row in results
            if row["verdict"] != "covered"
        ],
        "alias_matches": [
            {key: row[key] for key in ("company", "first_symbol", "symbol", "start", "end")}
            for row in results
            if row["alias_used"]
        ],
        "rows": results,
    }
    (root / "reports" / "e13_listing_gate.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def _cached_days(root: Path) -> dict[str, pd.DatetimeIndex]:
    days = {}
    for path in sorted((root / E10_CACHE).glob("days_*.json")):
        rows = json.loads(path.read_text())
        values = [row["date"] if isinstance(row, dict) else row for row in rows]
        days[path.stem.split("_")[1]] = pd.DatetimeIndex(pd.to_datetime(values)).tz_localize(None).normalize()
    return days


def run_e13_cached_series(root: Path) -> dict[str, Any]:
    """Date series already fetched in E10, before the run was stopped. Local, opportunistic and not the frozen sample."""
    days = _cached_days(root)
    calendar = pd.DatetimeIndex(sorted({day for series in days.values() for day in series}))
    gate = {row["first_symbol"]: row for row in json.loads((root / "reports" / "e13_listing_gate.json").read_text())["rows"]}
    gate |= {row["symbol"]: row for row in gate.values() if row.get("symbol")}
    rows = []
    for symbol, series in days.items():
        row = gate.get(symbol)
        day = pd.Timestamp(row["day"]) if row else series.min()
        rows.append(
            {"symbol": symbol, "status": row["status"] if row else None, "exit_day": row["exit_day"] if row else None}
            | {"in_frozen_sample": bool(row and row["in_sample"]), "first_vendor_date": f"{series.min():%Y-%m-%d}"}
            | {"sessions_before_sec_day": int((series < day).sum())}
            | series_continuity(series, calendar, day)
        )
    payload = {
        "note": "Calendar is the union of these series, so it can miss a market-wide gap. Dates only. Not the frozen step.",
        "rows": rows,
    }
    (root / "reports" / "e13_cached_series.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def credential_digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def run_e13_series(root: Path, environment: dict[str, str], retired_digest_path: Path) -> dict[str, Any]:
    """The frozen date step. Refuses to start until the exposed credential is replaced, and asks only for dates."""
    current = credential_digest(environment.get("TIINGO_API_TOKEN", ""))
    retired = retired_digest_path.read_text().strip() if retired_digest_path.exists() else ""
    if not required_series_guard(retired, current):
        raise PermissionError("the Tiingo credential has not been replaced, so no authenticated call was made")
    folder = root / "data" / "raw" / "E13SERIES"
    folder.mkdir(parents=True, exist_ok=True)
    budget = TiingoBudget(folder / "tiingo_budget.json")
    client = TiingoClient(environment, budget)
    gate = json.loads((root / "reports" / "e13_listing_gate.json").read_text())
    limits = tomllib.loads((root / FEASIBILITY_FILE).read_text())["limits"]
    calendar = client.session_dates("SPY", pd.Timestamp("2016-01-01"), PRICE_CUTOFF)
    if calendar is None:
        raise RuntimeError("the market calendar was not served")
    rows = []
    for row in gate["rows"]:
        if not row["in_sample"]:
            continue
        symbol = row["symbol"] or row["first_symbol"]
        day = pd.Timestamp(row["day"])
        sessions = client.session_dates(symbol, day - pd.Timedelta(days=45), PRICE_CUTOFF)
        result = series_continuity(sessions if sessions is not None else pd.DatetimeIndex([]), calendar, day)
        verdict = "covered" if result["share"] >= limits["series_sessions_share"] else "missing"
        rows.append({"company": row["company"], "symbol": symbol, "status": row["status"], "verdict": verdict} | result)
    payload = {
        "gate": evaluate_listing_gate(rows, limits["overall"], limits["exited"], limits["survivor_gap"]),
        "rows": rows,
    }
    (root / "reports" / "e13_series_gate.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def _cost_rows(events_per_year: float) -> list[dict[str, Any]]:
    rows = []
    for capital in (50_000.0, 100_000.0):
        for positions, label in ((5, "five positions, frozen capital plan"), (round(events_per_year), "every event")):
            for half_spread, segment in ((0.0005, "large"), (0.002, "mid"), (0.005, "small"), (0.015, "micro")):
                rows.append(
                    {
                        "capital": capital,
                        "positions": positions,
                        "plan": label,
                        "segment": segment,
                        "order_sek": round(capital / positions),
                        "round_trip": round(trade_cost(capital / positions, half_spread, 1.0), 4),
                        "required_yearly_excess": round(
                            required_annual_excess(capital, positions, half_spread, 1.0, 1000.0), 4
                        ),
                    }
                )
    return rows


def run_e13_power(root: Path) -> dict[str, Any]:
    """Real event dates and parents, and synthetic outcomes. Nothing here has seen a return of any spin-off."""
    events, _ = load_events(root)
    days = [pd.Timestamp(event["day"]) for event in events]
    parents = [event["parent"] for event in events]
    per_year = len(events) / 5.92
    dependence = []
    for market, same_parent in ((0.0, 0.0), (0.02, 0.1), (0.05, 0.2), (0.10, 0.3), (0.20, 0.3)):
        dependence.append(
            {
                "market_correlation": market,
                "same_parent_correlation": same_parent,
                "effective_events": round(effective_events(days, parents, HOLD_DAYS, market, same_parent), 1),
            }
        )
    effects = {"floor_4": 0.04, "modest_6": 0.06, "strong_9": 0.09, "reported_13_4": 0.134}
    costs = {"gross": 0.0, "large_100k": 0.022, "mixed_50k": 0.039}
    grid = []
    for row in dependence:
        for event_sd in (0.3, 0.4, 0.5, 0.7):
            effective = float(row["effective_events"])
            grid.append(
                {
                    **row,
                    "event_sd": event_sd,
                    "standard_error": round(event_sd / effective**0.5, 4),
                    "ci95_half_width": round(1.96 * event_sd / effective**0.5, 4),
                    "smallest_net_effect_with_80_percent_power": round(falsifiable_effect(effective, event_sd), 4),
                    "power": {
                        cost_name: {
                            name: round(net_power(effect, cost, effective, event_sd), 3) for name, effect in effects.items()
                        }
                        for cost_name, cost in costs.items()
                    },
                }
            )
    generator = np.random.default_rng(20261105)
    tails = []
    for event_sd in (0.4, 0.7, 1.0):
        for market, same_parent in ((0.0, 0.0), (0.05, 0.2), (0.10, 0.3)):
            for gross in (0.0, 0.06, 0.134):
                result = heavy_tail_study(days, parents, event_sd, gross, 0.0, HOLD_DAYS, market, same_parent, generator, 4000)
                row_values: dict[str, float | None] = {
                    "event_sd": event_sd, "market": market, "same_parent": same_parent, "gross_effect": gross,
                }
                tails.append(
                    row_values
                    | {key: (None if value != value else round(value, 3)) for key, value in result.items()}
                )
    needed = []
    for effect_name, effect in effects.items():
        for event_sd in (0.4, 0.5):
            design = len(events) / float(dependence[2]["effective_events"])
            needed.append(
                {
                    "effect": effect_name,
                    "event_sd": event_sd,
                    "events_for_80_percent_gross": round(((2.0 + 0.8416) * event_sd / effect) ** 2 * design),
                    "events_for_80_percent_after_2_2_percent_cost": (
                        round(((2.0 + 0.8416) * event_sd / (effect - 0.022)) ** 2 * design)
                    ),
                    "years_at_current_rate": round(((2.0 + 0.8416) * event_sd / effect) ** 2 * design / per_year, 1),
                }
            )
    payload = {
        "events": len(events),
        "events_per_year": round(per_year, 1),
        "assumptions": "SD and correlations are assumptions. Outcomes are synthetic lognormal draws.",
        "dependence": dependence,
        "grid": grid,
        "heavy_tails": tails,
        "needed": needed,
        "costs": _cost_rows(per_year),
    }
    (root / "reports" / "e13_power.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def count_form_rows(texts: list[str], forms: tuple[str, ...]) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for text in texts:
        for line in text.splitlines():
            form = line[:17].strip()
            if form in forms:
                counts[form] += 1
    return dict(counts)


def _resolution_rows(candidates: list[dict[str, Any]], worthwhile_per_year: float) -> list[dict[str, Any]]:
    rows = []
    for row in candidates:
        generator = np.random.default_rng(20261105)
        worthwhile = worthwhile_per_year / float(row["turns_per_year"])
        chance = resolution_probability(
            row["effect_low"], row["effect_high"], row["prior_low"], row["prior_high"], row["events"], row["sd"],
            row["cost"], worthwhile, generator, 200000,
        )
        data = (row["data_low"] + row["data_high"]) / 2.0
        hours = (row["hours_low"] + row["hours_high"]) / 2.0
        rows.append(
            {"id": row["id"], "data_mid": data, "hours_mid": hours}
            | {key: round(value, 3) for key, value in chance.items()}
            | {"resolved_per_100_hours": round(chance["resolved"] * data / hours * 100.0, 3)}
        )
    return sorted(rows, key=lambda item: -float(item["resolved_per_100_hours"]))


def _shift(candidates: list[dict[str, Any]], changes: dict[str, dict[str, float]]) -> dict[str, float]:
    shifted = [
        {**row, **{key: value for prefix, values in changes.items() if row["id"].startswith(prefix) for key, value in values.items()}}
        for row in candidates
    ]
    result = rank_candidates(shifted, np.random.default_rng(20261105), 20000)
    return {name: round(values["share_first"], 3) for name, values in result.items()}


def run_e13_priority(root: Path, environment: dict[str, str]) -> dict[str, Any]:
    """Ranking inputs are written ranges in the config. Only filing counts are measured. No alternative is backtested."""
    config = tomllib.loads((root / "config" / "edge_e13_priority.toml").read_text())
    cache = root / "data" / "raw" / "E13-form-counts"
    cache.mkdir(parents=True, exist_ok=True)
    counts_path = cache / "counts_2019.json"
    if not counts_path.exists():
        client = _client(environment)
        texts = [
            client.get(f"https://www.sec.gov/Archives/edgar/full-index/2019/QTR{quarter}/form.idx").decode("latin-1")
            for quarter in (1, 2, 3, 4)
        ]
        counts_path.write_text(json.dumps(count_form_rows(texts, tuple(config["forms"])), indent=1))
    counts = json.loads(counts_path.read_text())
    candidates = config["candidate"]
    ranking = rank_candidates(candidates, np.random.default_rng(20261105), 20000)
    resolution = _resolution_rows(candidates, float(config["worthwhile_net_per_year"]))
    sensitivity = {
        "e13_effect_capped_at_9_percent": _shift(candidates, {"E13": {"effect_high": 0.09}}),
        "all_priors_ten_to_twenty": _shift(candidates, {"": {"prior_low": 0.10, "prior_high": 0.20}}),
        "all_data_steps_succeed": _shift(candidates, {"": {"data_low": 1.0, "data_high": 1.0}}),
        "all_hours_equal": _shift(candidates, {"": {"hours_low": 60, "hours_high": 60}}),
    }
    payload = {
        "form_rows_2019": counts,
        "note": "Inputs other than the form counts are judgement ranges. The ranking is a structured opinion.",
        "candidates": candidates,
        "resolution": resolution,
        "resolution_at_1_5_percent": _resolution_rows(candidates, 0.015),
        "resolution_at_6_percent": _resolution_rows(candidates, 0.06),
        "sensitivity_first_place_share": sensitivity,
        "ranking": dict(sorted(ranking.items(), key=lambda item: -item[1]["median_score_per_100_hours"])),
    }
    (root / "reports" / "e13_priority.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload
