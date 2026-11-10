"""E12 vendor identity gate: Sharadar metadata joined to SEC issuers by CIK. Holds no price and no return."""

import re
from collections.abc import Mapping, Sequence
from typing import Any

import pandas as pd

PRICE_TABLES = ("SEP", "stocks")
HOLD_CALENDAR_DAYS = 91
_CIK = re.compile(r"CIK=0*(\d+)")


def cik_from_link(link: str) -> str | None:
    found = _CIK.search(link or "")
    return None if found is None else found.group(1)


def securities_by_cik(tickers: pd.DataFrame) -> dict[str, list[dict[str, Any]]]:
    """Price-table rows only, keyed by the CIK in the SEC link, so a reused symbol can never stand in for the issuer."""
    rows = tickers[tickers["table"].isin(PRICE_TABLES)]
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows.to_dict("records"):
        cik = cik_from_link(str(row.get("secfilings", "")))
        if cik is not None:
            grouped.setdefault(cik, []).append({str(key): value for key, value in row.items()})
    return grouped


def vendor_verdict(securities: Sequence[Mapping[str, Any]], signal_day: pd.Timestamp) -> str:
    """Frozen rule: prices span the signal day and the hold, or stop at a recorded delisting after the signal."""
    if not securities:
        return "issuer_not_in_vendor"
    hold_end = signal_day + pd.Timedelta(days=HOLD_CALENDAR_DAYS)
    reasons = []
    for security in securities:
        first = pd.to_datetime(str(security.get("firstpricedate", "")), errors="coerce")
        last = pd.to_datetime(str(security.get("lastpricedate", "")), errors="coerce")
        if pd.isna(first) or pd.isna(last):
            reasons.append("no_price_dates")
            continue
        if first > signal_day:
            reasons.append("prices_start_after_signal")
            continue
        if last >= hold_end or (str(security.get("isdelisted")) == "Y" and last > signal_day):
            return "covered"
        reasons.append("prices_end_before_hold_without_delisting")
    return sorted(reasons)[0]
