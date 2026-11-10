"""E12-G2: who was investable at the signal date, from SEC documents, and whether a vendor holds that exact security."""

import html
import math
import re
from collections.abc import Mapping, Sequence
from typing import Any

import pandas as pd

from quant_research.edge.e12_vendor import cik_from_link

NASDAQ_EXCHANGE_FROM = pd.Timestamp("2007-03-01")
_TWELVE_B = re.compile(r"section\s*12\s*\(\s*b\s*\)")
_TWELVE_G = re.compile(r"section\s*12\s*\(\s*g\s*\)")
_EXCHANGE = re.compile(r"new york stock exchange|\bnyse\b|nasdaq|american stock exchange|\bamex\b|\bcboe\b|\bbats\b")
_OTC = re.compile(
    r"otc bulletin board|\botcbb\b|over-the-counter bulletin board|pink sheets|pink otc|otc markets|\botcqb\b|\botcqx\b"
    r"|otc pink|pink open market|no established public trading market"
)
_NONE = re.compile(r"\bnone\b|not applicable|\bn/a\b")
_FLOAT = re.compile(
    r"aggregate market value[^$]{0,400}?\$\s*([\d,]+(?:\.\d+)?)\s*(billion|million|thousand)?", re.IGNORECASE | re.DOTALL
)
_SCALE = {"billion": 1e9, "million": 1e6, "thousand": 1e3}
_LEGAL = {
    "INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "PLC", "THE", "HOLDINGS", "HOLDING",
    "GROUP", "LLC", "LP", "NV", "SA", "AG", "NEW", "DEL", "DE", "AND",
}
_SUFFIXES = re.compile(r"\.(OB|PK)$")


def document_text(raw: str) -> str:
    without = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    without = re.sub(r"(?s)<[^>]+>", " ", without)
    return re.sub(r"\s+", " ", html.unescape(without).replace("\xa0", " ")).strip()


def venue_from_report(text: str, filed: pd.Timestamp, nasdaq_exchange_from: pd.Timestamp = NASDAQ_EXCHANGE_FROM) -> tuple[str, str]:
    """The cover names the exchange under 12(b). Before Nasdaq was an exchange, its companies sat under 12(g), so the text decides."""
    low = text.lower()
    start = _TWELVE_B.search(low)
    if start is not None:
        tail = low[start.end() : start.end() + 3000]
        end = _TWELVE_G.search(tail)
        window = tail[: end.start() if end else 1500]
        if _EXCHANGE.search(window):
            return "exchange", "cover_12b"
        if filed >= nasdaq_exchange_from and _NONE.search(window):
            return "otc", "cover_12b_none"
    exchange, otc = bool(_EXCHANGE.search(low)), bool(_OTC.search(low))
    if exchange and not otc:
        return "exchange", "text_exchange_only"
    if otc and not exchange:
        return "otc", "text_otc_only"
    return "review", "text_both" if exchange else "text_none"


def parse_public_float(text: str) -> float | None:
    found = _FLOAT.search(text)
    if found is None:
        return None
    value = float(found.group(1).replace(",", ""))
    return value * _SCALE.get((found.group(2) or "").lower(), 1.0)


def float_group(public_float: float | None) -> str:
    """SEC filer thresholds, so each group means the same thing in every year."""
    if public_float is None:
        return "unknown"
    if public_float < 75e6:
        return "under_75m"
    return "75m_to_700m" if public_float < 700e6 else "700m_or_more"


def is_registered_fund(forms: Sequence[str], fund_forms: Sequence[str]) -> bool:
    return any(form in fund_forms for form in forms)


def pick_annual_report(filings: pd.DataFrame, day: pd.Timestamp, forms: Sequence[str], window_days: int) -> dict[str, Any] | None:
    earlier = filings[filings["form"].isin(forms) & (filings["filed"] < day) & (filings["filed"] >= day - pd.Timedelta(days=window_days))]
    if earlier.empty:
        return None
    return {str(key): value for key, value in earlier.sort_values("filed").iloc[-1].items()}


def _tokens(name: str) -> set[str]:
    cleaned = re.sub(r"/[A-Z]{2,3}/", " ", name.upper())
    return {token for token in re.split(r"[^A-Z0-9]+", cleaned) if token and token not in _LEGAL}


def name_similarity(first: str, second: str) -> float:
    left, right = _tokens(first), _tokens(second)
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def _symbol(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", _SUFFIXES.sub("", value.strip().upper()))


def _row_symbols(row: Mapping[str, Any]) -> set[str]:
    related = str(row.get("relatedtickers", "") or "").split()
    return {_symbol(str(row.get("ticker", "")))} | {_symbol(value) for value in related}


def _span_verdict(rows: Sequence[Mapping[str, Any]], day: pd.Timestamp, hold_days: int) -> str:
    hold_end = day + pd.Timedelta(days=hold_days)
    reasons = []
    for row in rows:
        first = pd.to_datetime(str(row.get("firstpricedate", "")), errors="coerce")
        last = pd.to_datetime(str(row.get("lastpricedate", "")), errors="coerce")
        if pd.isna(first) or pd.isna(last):
            reasons.append("no_price_dates")
        elif first > day:
            reasons.append("prices_start_after_signal")
        elif last >= hold_end or (str(row.get("isdelisted")) == "Y" and last > day):
            return "covered"
        else:
            reasons.append("prices_end_without_delisting")
    return sorted(reasons)[0]


def identify_security(
    tickers: pd.DataFrame, cik: str, symbol: str, names: Sequence[str], day: pd.Timestamp, similarity: float, hold_days: int
) -> dict[str, Any]:
    """The exact common security, never just the issuer. A different CIK counts only with the filed symbol and an agreeing name."""
    records: list[dict[str, Any]] = [{str(key): value for key, value in row.items()} for row in tickers.to_dict("records")]
    rows = [row for row in records if "Common Stock" in str(row.get("category", ""))]
    wanted, issuer = _symbol(symbol), cik.lstrip("0")

    def named(row: Mapping[str, Any]) -> bool:
        return max((name_similarity(str(row.get("name", "")), name) for name in names), default=0.0) >= similarity

    own = [row for row in rows if cik_from_link(str(row.get("secfilings", ""))) == issuer]
    by_symbol = [row for row in own if wanted in _row_symbols(row)]
    chosen: list[dict[str, Any]]
    if by_symbol:
        chosen, route = by_symbol, "cik_symbol"
    elif len(own) == 1 and named(own[0]):
        chosen, route = own, "cik_single_class"
    elif len(own) > 1:
        return {"verdict": "unresolved_class", "route": None, "permaticker": None, "ticker": None}
    elif own:
        return {"verdict": "unresolved_identity", "route": None, "permaticker": None, "ticker": None}
    else:
        chosen = []
        for row in rows:
            first = pd.to_datetime(str(row.get("firstpricedate", "")), errors="coerce")
            last = pd.to_datetime(str(row.get("lastpricedate", "")), errors="coerce")
            if wanted in _row_symbols(row) and named(row) and pd.notna(first) and pd.notna(last) and first <= day <= last:
                chosen.append(row)
        route = "other_cik_symbol_name"
        if not chosen:
            return {"verdict": "not_in_vendor", "route": None, "permaticker": None, "ticker": None}
    exact = [row for row in chosen if _symbol(str(row.get("ticker", ""))) == wanted]
    if exact:
        chosen = exact  # A related ticker can name a sister class or a paired security, so it never outranks the symbol itself
    return {
        "verdict": _span_verdict(chosen, day, hold_days),
        "route": route,
        "permaticker": str(chosen[0].get("permaticker")),
        "ticker": str(chosen[0].get("ticker")),
    }


def wilson_interval(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    if total == 0:
        return 0.0, 1.0
    share = successes / total
    centre = (share + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(share * (1 - share) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return centre - half, centre + half


def newcombe_difference(first_hits: int, first_total: int, second_hits: int, second_total: int) -> tuple[float, float, float]:
    """Newcombe's hybrid score interval for a difference of two shares."""
    first, second = first_hits / first_total, second_hits / second_total
    first_low, first_high = wilson_interval(first_hits, first_total)
    second_low, second_high = wilson_interval(second_hits, second_total)
    point = first - second
    lower = point - math.sqrt((first - first_low) ** 2 + (second_high - second) ** 2)
    upper = point + math.sqrt((first_high - first) ** 2 + (second - second_low) ** 2)
    return point, lower, upper


def stratified_weighted_share(cells: Sequence[tuple[int, int, int]]) -> tuple[float, float, float]:
    """Cells are (population size, hits, sampled). Weighted to the population, normal interval clipped to 0-1."""
    population = sum(size for size, _, sampled in cells if sampled)
    share = variance = 0.0
    for size, hits, sampled in cells:
        if not sampled:
            continue
        weight, part = size / population, hits / sampled
        share += weight * part
        variance += weight * weight * part * (1 - part) / sampled
    half = 1.96 * math.sqrt(variance)
    return share, max(0.0, share - half), min(1.0, share + half)
