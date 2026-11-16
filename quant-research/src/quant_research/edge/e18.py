"""E18-G0 pure helpers: exchange-notice parsing, seeded stratified sample, term detection, series status. No returns."""

import hashlib
import re
from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal, Mapping, Sequence

SeriesStatus = Literal["traded", "listed_no_trades", "missing"]

_MONTHS = {name: number for number, name in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"], start=1)}


@dataclass(frozen=True)
class ListedInstrument:
    kind: Literal["TR", "BTA"]
    short_name: str
    isin: str
    order_book_id: str
    first_day: date
    last_day: date | None


@dataclass(frozen=True)
class TermsEvidence:
    subscription_price: bool
    ratio: bool
    subscription_period: bool


_DATE = r"[A-Za-z]+ \d{1,2}(?:st|nd|rd|th)?, \d{4}"


def _english_date(text: str) -> date:
    match = re.fullmatch(r"([A-Za-z]+) (\d{1,2})(?:st|nd|rd|th)?, (\d{4})", text.strip())
    if match is None or match.group(1).lower() not in _MONTHS:
        raise ValueError(f"not an English date: {text!r}")
    return date(int(match.group(3)), _MONTHS[match.group(1).lower()], int(match.group(2)))


def parse_rights_notice(text: str) -> list[ListedInstrument]:
    """Instrument blocks of a Nasdaq Stockholm 'Listing of subscription rights' notice, 2009 to today's wording."""
    instruments = []
    for block in re.split(r"(?=With effect from )", " ".join(text.split()))[1:]:
        head = re.match(rf"With effect from (?P<first>{_DATE}), the (?P<what>subscription rights|paid subscription shares)\b", block, re.I)
        isin = re.search(r"ISIN code: (?P<isin>[A-Z]{2}[A-Z0-9]{10})", block)
        book = re.search(r"Order ?book ID: (?P<book>\d+)", block, re.I)
        short = re.search(r"Short name: (?P<short>.+?) (?:Round lot|Clearing|ISIN)", block)
        if head is None or isin is None or book is None or short is None:
            continue
        last = re.search(rf"continue (?:up )?until (?:and including )?(?P<last>{_DATE})", block)
        kind: Literal["TR", "BTA"] = "TR" if head.group("what").lower() == "subscription rights" else "BTA"
        instruments.append(ListedInstrument(kind, short.group("short").strip(), isin.group("isin"), book.group("book"),
                                            _english_date(head.group("first")), _english_date(last.group("last")) if last else None))
    return instruments


def issuer_from_notice(text: str) -> str:
    match = re.search(r"the subscription rights (?:in|of) (.+?)\.? will be (?:quoted|traded)", " ".join(text.split()), re.I)
    if match is None:
        raise ValueError("no issuer in notice text")
    return match.group(1).strip()


def name_key(name: str) -> str:
    cleaned = re.sub(r"\((?:publ)\)|\b(?:AB|ASA|Oyj|A/S|plc|Ltd|Inc\.?|S\.A\.|SE)\b|[.,]", " ", name, flags=re.I)
    return " ".join(cleaned.lower().split())


def seeded_rank(seed: str, identifier: str) -> str:
    return hashlib.sha256(f"{seed}|{identifier}".encode()).hexdigest()


def stratified_sample(strata: Mapping[str, Sequence[str]], seed: str, per_stratum: int) -> dict[str, list[str]]:
    """First `per_stratum` identifiers of each stratum in seeded hash order; all of them if the stratum is smaller."""
    return {name: sorted(members, key=lambda identifier: seeded_rank(seed, identifier))[:per_stratum] for name, members in strata.items()}


def detect_terms(text: str) -> TermsEvidence:
    lowered = " ".join(text.lower().split())
    price = re.search(r"subscription price[^.]{0,60}?(?:sek|kr)\s?\d|subscription price[^.]{0,60}?\d+(?:[.,]\d+)?\s?(?:sek|kr)\b"
                      r"|teckningskurs(?:en)?[^.]{0,60}?\d+(?:[.,]\d+)?\s?(?:sek|kr)\b", lowered)
    ratio = re.search(r"subscription rights? (?:entitles?|confers?|gives?)[^.]{0,80}?(?:new )?shares?"
                      r"|shares?[^.]{0,60}?(?:entitles?|confers?|gives?)[^.]{0,40}?subscription rights?"
                      r"|teckningsrätt(?:er)?[^.]{0,40}?(?:berättigar|ger rätt)"
                      r"|aktie[^.]{0,60}?(?:berättigar|ger|erhåller)[^.]{0,40}?teckningsrätt", lowered)
    period = re.search(r"subscription period[^.]{0,120}?\d{4}|teckningstid(?:en)?[^.]{0,120}?\d{4}", lowered)
    return TermsEvidence(price is not None, ratio is not None, period is not None)


def series_status(rows: Sequence[Mapping[str, str]] | None) -> SeriesStatus:
    """'missing' when no series was returned; 'listed_no_trades' when rows exist but none has a close."""
    if rows is None:
        return "missing"
    return "traded" if any(row.get("close", "").strip() for row in rows) else "listed_no_trades"


def release_before(release_time: str, first_day: date) -> bool:
    return datetime.strptime(release_time[:10], "%Y-%m-%d").date() < first_day


def relative_spread(bid: float, ask: float) -> float:
    return (ask - bid) / ((ask + bid) / 2)
