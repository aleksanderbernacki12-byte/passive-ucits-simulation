"""E10 adapters: event list from EDGAR, listing dates from Tiingo, cost arithmetic. No function here reads a return."""

import io
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import pandas as pd

REGISTRATION_FORMS = ("10-12B", "10-12B/A")
LISTED_EXCHANGES = ("NYSE", "NASDAQ", "AMEX", "NYSE MKT")
WAIT_SESSIONS = 21
HOLD_SESSIONS = 252
COURTAGE_RATE = 0.0025
COURTAGE_MINIMUM_SEK = 1.0
EXCHANGE_FEE = 0.0025
SLIPPAGE = 0.0005
MINIMUM_EVENTS = 150
MINIMUM_PRICED_SHARE = 0.90
MINIMUM_EXITED_PRICED_SHARE = 0.85
FROZEN_T_THRESHOLD = 2.0
EARLY_REGISTRATION_BEFORE = "2015-07"
_INDEX_ROW = re.compile(r"^(\S.*?)\s{2,}(.+?)\s+(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(edgar/\S+)\s*$")


@dataclass(frozen=True)
class CoverageGate:
    events: int
    priced_share: float
    exited_priced_share: float
    passed: bool


def sec_user_agent(environment: Mapping[str, str]) -> str:
    """The SEC asks for a declared contact. It comes from the user, so the code never holds or guesses one."""
    agent = environment.get("SEC_USER_AGENT", "")
    if not agent:
        raise ValueError("SEC_USER_AGENT is not set")
    if "@" not in agent:
        raise ValueError("the SEC agent needs a contact address")
    return agent


def parse_form_index(text: str) -> pd.DataFrame:
    matches = (_INDEX_ROW.match(line) for line in text.splitlines())
    rows = [
        {"form": hit[1], "company": hit[2], "cik": hit[3], "filed": pd.Timestamp(hit[4]), "path": hit[5]}
        for hit in matches
        if hit
    ]
    return pd.DataFrame(rows, columns=["form", "company", "cik", "filed", "path"])


def first_registrations(index: pd.DataFrame) -> pd.DataFrame:
    """First exchange registration per company. Form 10-12G is left out: it registers without a listing."""
    registrations = index[index["form"].isin(REGISTRATION_FORMS)].sort_values("filed")
    return registrations.drop_duplicates("cik").reset_index(drop=True)


def parse_ticker_list(text: str, exchanges: tuple[str, ...] = LISTED_EXCHANGES) -> pd.DataFrame:
    raw = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
    listing = raw[(raw["assetType"] == "Stock") & raw["exchange"].isin(exchanges)].copy()
    listing["start"] = pd.to_datetime(listing["startDate"], errors="coerce")
    listing["end"] = pd.to_datetime(listing["endDate"], errors="coerce")
    return listing.dropna(subset=["start", "end"]).reset_index(drop=True)


def listed_on(listing: pd.DataFrame, ticker: str, day: pd.Timestamp) -> pd.Series | None:
    """Tickers are reused, so a symbol only means a company together with a date."""
    rows = listing[(listing["ticker"] == ticker) & (listing["start"] <= day) & (listing["end"] >= day)]
    return None if rows.empty else rows.iloc[0]


def exits_per_year(listing: pd.DataFrame, still_trading_from: pd.Timestamp) -> dict[int, int]:
    ended = listing[listing["end"] < still_trading_from]
    counts = ended["end"].dt.year.value_counts().sort_index()
    return {int(year): int(count) for year, count in counts.items()}


def holding_window(sessions: pd.DatetimeIndex) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    """Enter after the wait, leave after the hold, or at the last session when the share disappears before that."""
    if len(sessions) <= WAIT_SESSIONS:
        return None
    return sessions[WAIT_SESSIONS], sessions[min(WAIT_SESSIONS + HOLD_SESSIONS, len(sessions) - 1)]


def trade_cost(order: float, half_spread: float, stress: float) -> float:
    courtage = max(COURTAGE_RATE * order, COURTAGE_MINIMUM_SEK) / order
    return 2.0 * (courtage + EXCHANGE_FEE + half_spread * stress + SLIPPAGE)


def required_annual_excess(capital: float, positions: int, half_spread: float, stress: float, hurdle: float) -> float:
    """Each position turns over once a year, so one round trip plus the yearly kronor hurdle on the capital."""
    return trade_cost(capital / positions, half_spread, stress) + hurdle / capital


def withholding_break_even(rate: float) -> float:
    """Price gap needed to come out even when tax is taken from gross proceeds and never refunded."""
    return rate / (1.0 - rate)


def coverage_gate(events: int, priced: int, exited: int, exited_priced: int) -> CoverageGate:
    """Runs on listing data before any return is read. Missing exits are the bias, so they have their own limit."""
    priced_share = priced / events if events else 0.0
    exited_share = exited_priced / exited if exited else 0.0
    passed = (
        events >= MINIMUM_EVENTS and priced_share >= MINIMUM_PRICED_SHARE and exited_share >= MINIMUM_EXITED_PRICED_SHARE
    )
    return CoverageGate(events, priced_share, exited_share, passed)


def event_standard_error(events: int, event_sd: float, cluster_size: float = 1.0, correlation: float = 0.0) -> float:
    """Spin-offs in the same period share shocks, which counts as fewer events than the list suggests."""
    design_effect = 1.0 + (cluster_size - 1.0) * correlation
    return event_sd * math.sqrt(design_effect / events)


def power_at(
    effect: float, events: int, event_sd: float, cluster_size: float = 1.0, correlation: float = 0.0
) -> float:
    """Chance of clearing the frozen t limit if the true yearly excess equals `effect`, by normal approximation."""
    distance = effect / event_standard_error(events, event_sd, cluster_size, correlation) - FROZEN_T_THRESHOLD
    return 0.5 * (1.0 + math.erf(distance / math.sqrt(2.0)))


def events_needed(effect: float, event_sd: float, power: float, cluster_size: float = 1.0, correlation: float = 0.0) -> int:
    events = 1
    while power_at(effect, events, event_sd, cluster_size, correlation) < power:
        events += 1
    return events


def minimum_event_decision(upper_bound: int) -> str:
    return "enough_events" if upper_bound >= MINIMUM_EVENTS else "fails_minimum_events"


def classify_event_universe(evidence: Mapping[str, Mapping[str, Any]], review: Mapping[str, Any]) -> dict[str, Any]:
    """Counts from SEC evidence and a written review, one place per company. Other routes never enter the frozen count."""
    reviewed: dict[str, list[str]] = {
        "completed": list(review["completed"]),
        **{
            name: [row["cik"] for row in review[name]]
            for name in ("unresolved", "out_of_period", "not_completed_or_not_listed", "not_a_spin_off")
        },
    }
    placed = [cik for ciks in reviewed.values() for cik in ciks]
    repeated = sorted({cik for cik in placed if placed.count(cik) > 1})
    if repeated:
        raise ValueError(f"reviewed more than once: {repeated}")
    second = review.get("second_record", {})
    two_sources = [cik for cik in reviewed["completed"] if evidence[cik].get("list") or cik in second]
    exclusions = {
        "out_of_period": len(reviewed["out_of_period"]),
        "not_completed_or_not_listed": len(reviewed["not_completed_or_not_listed"]),
        "not_a_spin_off": len(reviewed["not_a_spin_off"]),
        "private_person_or_estate": 0,
        "text_has_no_distribution": 0,
        "registered_too_early": 0,
    }
    early_without_date = 0
    for cik, row in evidence.items():
        if cik in placed:
            continue
        if row.get("person_like"):
            exclusions["private_person_or_estate"] += 1
        elif str(row.get("last", "")) < EARLY_REGISTRATION_BEFORE:
            exclusions["registered_too_early"] += 1
            early_without_date += row["label0"] != "outside_period" and not row.get("list")
        elif str(row["label0"]).startswith("rejected_"):
            exclusions["text_has_no_distribution"] += 1
        else:
            raise ValueError(f"not placed in the review: {row['company']}")
    other_routes = sum(len(names) for names in review["other_routes"].values())
    upper = len(reviewed["completed"]) + len(reviewed["unresolved"])
    return {
        "registrants": len(evidence),
        "confirmed_two_sources": len(two_sources),
        "confirmed_one_source": len(reviewed["completed"]) - len(two_sources),
        "unresolved": len(reviewed["unresolved"]),
        "verified_exclusions": exclusions,
        "early_without_a_date": int(early_without_date),
        "frozen_lower_bound": len(two_sources),
        "frozen_upper_bound": upper,
        "other_route_spin_offs_found": other_routes,
        "all_route_estimate_upper": upper + other_routes,
    }
