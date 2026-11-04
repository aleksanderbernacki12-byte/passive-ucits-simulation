"""E10 adapters: event list from EDGAR, listing dates from Tiingo, cost arithmetic. No function here reads a return."""

import io
import re
from collections.abc import Mapping
from dataclasses import dataclass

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
