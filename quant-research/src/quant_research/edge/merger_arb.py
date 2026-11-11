"""E17 merger arbitrage events from SEC filings: terms at announcement, outcomes afterwards, and two separate views. No prices."""

import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

NEW_YORK = "America/New_York"
OPEN_TIME = pd.Timedelta(hours=9, minutes=30)

_PRICE_PATTERNS = (
    r"\$\s?(\d{1,4}(?:\.\d{1,4})?)\s+(?:per\s+share|for\s+each\s+(?:outstanding\s+)?share)[^.$]{0,160}?\bin\s+cash",
    r"\$\s?(\d{1,4}(?:\.\d{1,4})?)\s+in\s+cash(?:,\s*without\s+interest)?[^.$]{0,60}?(?:per|for\s+each|for\s+every)\s+(?:outstanding\s+)?(?:share|common)",
    r"right\s+to\s+receive\s+\$\s?(\d{1,4}(?:\.\d{1,4})?)\s+(?:per\s+share\s+)?in\s+cash",
    r"(?:cash\s+consideration|purchase\s+price|offer\s+price|merger\s+consideration)\s+of\s+\$\s?(\d{1,4}(?:\.\d{1,4})?)\s+per\s+share",
    r"\$\s?(\d{1,4}(?:\.\d{1,4})?)\s+per\s+share,?\s+(?:net\s+to\s+the\s+seller\s+)?in\s+cash",
)
_PRICE = [re.compile(pattern, re.IGNORECASE | re.DOTALL) for pattern in _PRICE_PATTERNS]
_AGREEMENT = re.compile(
    r"(?:entered\s+into|signed|executed|enter\s+into)\s+(?:a|an|the)\s+(?:definitive\s+)?(?:agreement\s+and\s+plan\s+of\s+merger|merger\s+agreement|agreement)"
    r"|pursuant\s+to\s+(?:a|an|the)\s+(?:agreement\s+and\s+plan\s+of\s+merger|merger\s+agreement)|(?:merger\s+agreement|agreement\s+and\s+plan\s+of\s+merger)\s*,?\s+dated",
    re.I,
)  # Only a signed agreement counts; a mention in a proposal does not
_TENDER = re.compile(r"tender\s+offer", re.I)
_STOCK = re.compile(
    r"in\s+cash\s+and\s+(?:\w+\s+)?(?:stock|shares)\b|cash-and-stock|stock-and-cash|stock\s+consideration|cash\s+and\s+stock\s+(?:consideration|transaction|deal)|stock\s+and\s+cash\s+(?:consideration|transaction|deal)"
    r"|combination\s+of\s+cash\s+and\s+(?:shares|stock)|cash\s+(?:or|and/or)\s+(?:shares|stock)|cash\s+election|stock\s+election|mixed\s+consideration"
    r"|in\s+cash\s+and\s+(?:\d*\.\d+|one|a\s+fraction\s+of\s+a)\s+(?:of\s+a\s+)?shares?\s+of"
    r"|receive\s+(?:[^.]|\.\d){0,120}?(?:\d*\.\d+|one|a\s+fraction\s+of\s+a)\s+(?:of\s+a\s+)?shares?\s+of\s+[A-Z][\w&.,' -]{0,60}?(?:common|ordinary)\s+(?:stock|shares)",
    re.I,
)  # An exchange ratio alone often only converts options in an all-cash deal, so it is not counted
_CVR = re.compile(r"contingent\s+value\s+right|\bCVRs?\b", re.I)
_DISTRESS = re.compile(r"chapter\s+11|section\s+363|bankruptcy\s+court", re.I)
_UNSOLICITED = re.compile(r"unsolicited|hostile|non-binding\s+proposal|letter\s+of\s+intent", re.I)
_FINANCING = re.compile(r"(?:not\s+(?:subject\s+to|conditioned\s+(?:up)?on)\s+(?:any\s+)?financing)|no\s+financing\s+condition", re.I)
_FINANCING_CONDITION = re.compile(r"(?:subject\s+to|conditioned\s+(?:up)?on)\s+(?:the\s+)?(?:receipt\s+of\s+)?(?:debt\s+)?financing", re.I)
_LISTING = re.compile(r"\((?:NASDAQ|Nasdaq|NYSE(?:\s+American|\s+MKT|\s+Amex)?|AMEX|NYSE\s+Arca)\s*(?::|-)\s*([A-Z]{1,5}(?:\.[A-Z])?)\)")
_LISTING_SENTENCE = re.compile(r"(?:listed|traded|quoted)\s+on\s+(?:the\s+)?(?:NASDAQ|Nasdaq|New\s+York\s+Stock\s+Exchange|NYSE|American\s+Stock\s+Exchange)", re.I)
_CLOSE = re.compile(
    r"expected\s+to\s+(?:close|be\s+completed|be\s+consummated)\s+(?:in|during|by|before|within|at)\s+(?:the\s+)?([^.;]{3,60})", re.I
)
_REGULATORS = {
    "hsr": r"Hart-Scott-Rodino|\bHSR\b",
    "bank": r"Federal\s+Reserve|\bFDIC\b|Office\s+of\s+the\s+Comptroller|\bOCC\b",
    "cfius": r"\bCFIUS\b",
    "fcc": r"\bFCC\b|Federal\s+Communications\s+Commission",
    "insurance": r"insurance\s+(?:department|commissioner|regulators?)",
    "energy": r"\bFERC\b|Nuclear\s+Regulatory",
    "foreign_antitrust": r"European\s+Commission|foreign\s+antitrust|competition\s+(?:laws|authorities)",
}
_DEAL = r"(?:agreement\s+and\s+plan\s+of\s+merger|(?:\w+\s+){0,2}?merger\s+agreement|business\s+combination\s+agreement)"
_TERMINATION_DEAL = re.compile(
    rf"terminated\s+(?:the|its|that\s+certain)\s+{_DEAL}"
    rf"|{_DEAL}[^.]{{0,200}}?\b(?:was|has\s+been|have\s+been|were|is\s+hereby)\s+terminated"
    rf"|proposed\s+(?:merger|transaction|acquisition)[^.]{{0,200}}?\b(?:was|has\s+been)\s+terminated"
    rf"|(?:agreed|decided|elected|determined|resolved|voted)\s+to\s+terminate\s+(?:the\s+)?{_DEAL}"
    rf"|(?<!upon\s)(?<!until\s)(?<!following\s)(?<!prior\sto\s)(?<!of\sany\s)(?<!event\sof\s)\btermination\s+of\s+(?:the\s+)?{_DEAL}",
    re.I,
)
_TERMINATION_WORDS = re.compile(r"mutually\s+terminated|(?<!consent\sand\s)termination\s+agreement|notice\s+of\s+termination|termination\s+notice|mutual\s+termination", re.I)
_CONDITIONAL = re.compile(
    r"\b(?:upon|until|following|prior\s+to|in\s+the\s+event\s+of|could\s+lead\s+to|right\s+to|rights\s+to|earlier\s+of|later\s+of)\b[^.;]{0,60}$",
    re.I,
)


class _Termination:
    """Search object with the regex interface the callers use: a dated statement that this deal was terminated."""

    def search(self, text: str) -> re.Match[str] | None:
        for found in _TERMINATION_DEAL.finditer(text):
            if not _CONDITIONAL.search(text[max(0, found.start() - 70) : found.start()]):
                return found
        for found in _TERMINATION_WORDS.finditer(text):
            start = text.rfind(".", 0, found.start()) + 1
            end = text.find(".", found.end())
            sentence = text[start : end if end > 0 else len(text)]
            if re.search(_DEAL, sentence, re.I) and re.search(r"terminat", sentence[found.end() - start :] + sentence[: found.start() - start], re.I):
                return found
        return None


_TERMINATION = _Termination()  # Conditional clauses such as 'upon termination of the merger agreement' never count
_NEW_AGREEMENT = re.compile(
    r"entered\s+into\s+an?\s+(?:new\s+)?agreement\s+and\s+plan\s+of\s+merger|in\s+order\s+to\s+enter\s+into"
    r"|to\s+(?:accept|enter\s+into)\s+(?:a|an|the)\s+(?:definitive\s+)?(?:agreement\s+and\s+plan\s+of\s+merger|merger\s+agreement|superior\s+proposal)",
    re.I,
)
_SUPERIOR = re.compile(r"superior\s+(?:company\s+)?proposal|superior\s+offer", re.I)
_COMPLETION_ITEMS = ("2.01", "5.01")  # 3.01 alone is also a listing-deficiency notice during a pending deal
_COMPLETION_FORMS = ("25", "25-NSE", "15-12B", "15-12G")


def acceptance_in_new_york(value: str) -> pd.Timestamp:
    """EDGAR's JSON marks acceptance with Z and it is UTC: 12:25:59Z is 08:25:59 in New York on the filing index page."""
    stamp = pd.Timestamp(value)
    stamp = stamp.tz_localize("UTC") if stamp.tzinfo is None else stamp.tz_convert("UTC")
    return stamp.tz_convert(NEW_YORK)


def _nth_weekday(year: int, month: int, weekday: int, nth: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.weekday()) % 7
    return first + pd.Timedelta(days=offset + 7 * (nth - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.weekday() - weekday) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.weekday() == 5:
        return day - pd.Timedelta(days=1)
    if day.weekday() == 6:
        return day + pd.Timedelta(days=1)
    return day


def _easter(year: int) -> pd.Timestamp:
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_value = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_value) // 451
    month = (h + l_value - 7 * m + 114) // 31
    day = (h + l_value - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year=year, month=month, day=day)


SPECIAL_CLOSURES = ("2007-01-02", "2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09")


def nyse_holidays(year: int) -> set[pd.Timestamp]:
    days = {
        _nth_weekday(year, 1, 0, 3), _nth_weekday(year, 2, 0, 3), _easter(year) - pd.Timedelta(days=2),
        _last_weekday(year, 5, 0), _observed(pd.Timestamp(year=year, month=7, day=4)), _nth_weekday(year, 9, 0, 1),
        _nth_weekday(year, 11, 3, 4), _observed(pd.Timestamp(year=year, month=12, day=25)),
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.weekday() != 5:
        days.add(_observed(new_year))
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    days |= {pd.Timestamp(value) for value in SPECIAL_CLOSURES if pd.Timestamp(value).year == year}
    return days


def is_session(day: pd.Timestamp) -> bool:
    return day.weekday() < 5 and day.normalize() not in nyse_holidays(day.year)


def next_open(accepted: pd.Timestamp) -> pd.Timestamp:
    """The first NYSE opening strictly after acceptance. A filing at 09:30 or later waits for the next session."""
    local = accepted.tz_convert(NEW_YORK)
    day = local.normalize()
    if is_session(day.tz_localize(None)) and local < day + OPEN_TIME:
        return day + OPEN_TIME
    day = day + pd.Timedelta(days=1)
    while not is_session(day.tz_localize(None)):
        day = day + pd.Timedelta(days=1)
    return day + OPEN_TIME


def cash_price(text: str) -> float | None:
    for pattern in _PRICE:
        found = pattern.search(text)
        if found:
            return float(found.group(1))
    return None


@dataclass(frozen=True)
class Terms:
    price: float | None
    agreement: bool
    tender: bool
    stock_or_mixed: bool
    cvr: bool
    distressed: bool
    unsolicited: bool
    no_financing_condition: bool
    financing_condition: bool
    symbol: str | None
    listed_sentence: bool
    expected_close: str | None
    regulators: tuple[str, ...] = field(default_factory=tuple)


def announcement_terms(text: str) -> Terms:
    """Everything here is read from the announcement document alone, so it is known at the decision time."""
    listing = _LISTING.search(text)
    close = _CLOSE.search(text)
    return Terms(
        price=cash_price(text),
        agreement=bool(_AGREEMENT.search(text)),
        tender=bool(_TENDER.search(text)),
        stock_or_mixed=bool(_STOCK.search(text)),
        cvr=bool(_CVR.search(text)),
        distressed=bool(_DISTRESS.search(text)),
        unsolicited=bool(_UNSOLICITED.search(text)) and not bool(_AGREEMENT.search(text)),
        no_financing_condition=bool(_FINANCING.search(text)),
        financing_condition=bool(_FINANCING_CONDITION.search(text)) and not bool(_FINANCING.search(text)),
        symbol=None if listing is None else listing.group(1),
        listed_sentence=bool(_LISTING_SENTENCE.search(text)),
        expected_close=None if close is None else re.sub(r"\s+", " ", close.group(1)).strip(),
        regulators=tuple(name for name, pattern in _REGULATORS.items() if re.search(pattern, text, re.I)),
    )


def target_symbol(text: str, target_name: str) -> str | None:
    """The exchange tag that follows the target's own name, so a buyer's tag is never taken for the target's."""
    words = [word for word in re.split(r"[^A-Za-z0-9]+", target_name) if len(word) > 2 and word.upper() not in ("INC", "CORP", "THE", "LTD", "CO")]
    if not words:
        return None
    for found in _LISTING.finditer(text):
        before = text[max(0, found.start() - 90) : found.start()]
        if words[0].lower() in before.lower():
            return found.group(1)
    return None


def shares_outstanding(text: str) -> float | None:
    """Cover-page share count: the number nearest an 'outstanding' that sits in a sentence about shares, never a dollar amount."""
    head = text[:25000]
    best: tuple[int, float] | None = None
    for anchor in re.finditer(r"outstanding", head, re.I):
        low, high = max(0, anchor.start() - 260), anchor.end() + 260
        window = head[low:high]
        if not re.search(r"\bshares?\b", window, re.I):
            continue
        for number in re.finditer(r"(?<![\d,.])(\d{1,3}(?:,\d{3})+)(?![\d,]*\d)", window):
            if "$" in window[max(0, number.start() - 3) : number.start()]:
                continue
            value = float(number.group(1).replace(",", ""))
            if value < 100_000:
                continue
            distance = abs(low + number.start() - anchor.start())
            if best is None or distance < best[0]:
                best = (distance, value)
        if best is not None:
            return best[1]
    return None


def eligibility(terms: Terms, equity_value: float | None, minimum: float, maximum: float, listed_in_report: bool = False) -> tuple[str, str]:
    """Stratum and the first failed rule, from announcement-time facts and the last periodic report before it."""
    if terms.price is None:
        return "excluded", "no_cash_price"
    if not (terms.agreement or terms.tender):
        return "excluded", "no_agreement"
    if terms.unsolicited:
        return "excluded", "unsolicited"
    if terms.stock_or_mixed:
        return "excluded", "stock_or_mixed"
    if terms.cvr:
        return "excluded", "contingent_value_right"
    if terms.distressed:
        return "excluded", "distressed"
    if terms.symbol is None and not terms.listed_sentence and not listed_in_report:
        return "excluded", "listing_unconfirmed"
    if equity_value is None:
        return "excluded", "size_unknown"
    if equity_value < minimum:
        return "excluded", "below_minimum"
    if equity_value > maximum:
        return "large", "above_primary_maximum"
    return "primary", "eligible"


_ITEM_102 = re.compile(r"item\s*1\s*\.\s*0\s*2\b", re.I)
_NEXT_ITEM = re.compile(r"item\s*\d\s*\.\s*\d\s*\d\b", re.I)


def item_102_section(text: str) -> str:
    """The text under the 8-K's Item 1.02 heading, where the filer states what was terminated. Whole text if no heading is found."""
    sections = []
    for heading in _ITEM_102.finditer(text):
        rest = text[heading.end() : heading.end() + 6000]
        following = _NEXT_ITEM.search(rest)
        sections.append(rest[: following.start() if following else len(rest)])
    long_enough = [section for section in sections if len(section.strip()) > 40 and not re.search(r"incorporated\s+(?:herein\s+)?by\s+reference", section[:400], re.I)]
    return " ".join(long_enough) if long_enough else text  # An Item 1.02 that points to Item 1.01 is read in full


def classify_outcome(after: pd.DataFrame, censor: pd.Timestamp, termination_texts: Mapping[str, str]) -> dict[str, Any]:
    """Researcher view. `after` holds the target's filings accepted after the decision time, with items and accession.

    A termination needs its own text to confirm it names the deal, because item 1.02 also covers unrelated contracts.
    """
    rows = after[after["accepted"].dt.tz_convert(NEW_YORK).dt.tz_localize(None) <= censor + pd.Timedelta(days=1)].sort_values("accepted")
    completion = None
    termination = None
    for row in rows.itertuples():
        items = str(row.items or "")
        completes = (str(row.form).startswith("8-K") and any(item in items for item in _COMPLETION_ITEMS)) or str(row.form) in _COMPLETION_FORMS
        if termination is None and not completes and str(row.form) in ("8-K", "8-K/A") and "1.02" in items:
            text = item_102_section(termination_texts.get(str(row.accession), ""))
            if text and _TERMINATION.search(text) and completion is None:
                termination = row
                continue
        if completion is None and (
            (str(row.form).startswith("8-K") and any(item in items for item in _COMPLETION_ITEMS)) or str(row.form) in _COMPLETION_FORMS
        ):
            completion = row
    if termination is not None and (completion is None or termination.accepted < completion.accepted):
        text = item_102_section(termination_texts.get(str(termination.accession), ""))
        window = rows[(rows["accepted"] > termination.accepted) & (rows["accepted"] <= termination.accepted + pd.Timedelta(days=30))]
        new_agreement = any(
            str(row.form).startswith("8-K") and "1.01" in str(row.items or "") and _NEW_AGREEMENT.search(termination_texts.get(str(row.accession), ""))
            for row in window.itertuples()
        )
        found = _TERMINATION.search(text)
        nearby = text[max(0, found.start() - 600) : found.end() + 600] if found else ""
        full = termination_texts.get(str(termination.accession), "")
        same_filing = "1.01" in str(termination.items or "") and any(
            not re.search(r"previously|dated\s+as\s+of", full[max(0, hit.start() - 160) : hit.start()], re.I) for hit in _NEW_AGREEMENT.finditer(full)
        )  # 'As previously disclosed ... entered into an Agreement and Plan of Merger' describes the old deal
        topped = bool(_NEW_AGREEMENT.search(nearby)) or new_agreement or same_filing  # 'Superior Proposal' alone is defined-term boilerplate
        return {
            "outcome": "topped" if topped else "broken",
            "outcome_time": termination.accepted,
            "outcome_accession": termination.accession,
            "later_completion_time": None if completion is None else completion.accepted,
        }
    if completion is not None:
        return {"outcome": "completed", "outcome_time": completion.accepted, "outcome_accession": completion.accession, "later_completion_time": None}
    return {"outcome": "pending", "outcome_time": None, "outcome_accession": None, "later_completion_time": None}


DECISION_FIELDS = (
    "event_id", "target_cik", "target_name", "decision_time", "entry_open", "announcement_accession", "announcement_form",
    "price", "tender", "symbol", "equity_value", "stratum", "no_financing_condition", "financing_condition", "expected_close",
    "regulators", "source_url",
)


def decision_view(history: pd.DataFrame, at: pd.Timestamp) -> pd.DataFrame:
    """Investor view: rows whose source was accepted at or before `at`, with announcement fields only.

    History rows carry `available_at`. Outcome, amendment and final-price rows are dropped by time and by column.
    """
    known = history[history["available_at"] <= at]
    announcements = known[known["kind"] == "announcement"]
    return announcements.loc[:, [column for column in DECISION_FIELDS if column in announcements.columns]].reset_index(drop=True)


def retrospective_view(history: pd.DataFrame) -> pd.DataFrame:
    return history.sort_values(["event_id", "available_at"]).reset_index(drop=True)


def wilson(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    if total == 0:
        return 0.0, 1.0
    share = successes / total
    centre = (share + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(share * (1 - share) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return centre - half, centre + half


def kaplan_meier(durations: Sequence[float], observed: Sequence[bool]) -> pd.DataFrame:
    """Product-limit survival for time to resolution. Pending deals are censored at the censor date."""
    frame = pd.DataFrame({"t": durations, "e": observed}).sort_values("t")
    survival, at_risk, rows = 1.0, len(frame), []
    for time, group in frame.groupby("t"):
        events = int(group["e"].sum())
        if events:
            survival *= 1 - events / at_risk
            rows.append({"t": float(str(time)), "at_risk": at_risk, "events": events, "survival": survival})
        at_risk -= len(group)
    return pd.DataFrame(rows)


def cumulative_incidence(durations: Sequence[float], causes: Sequence[str], cause: str) -> pd.DataFrame:
    """Aalen-Johansen for one cause among competing ones ('' marks censoring). Avoids reading completion odds off completed deals only."""
    frame = pd.DataFrame({"t": durations, "c": causes}).sort_values("t")
    survival, incidence, at_risk, rows = 1.0, 0.0, len(frame), []
    for time, group in frame.groupby("t"):
        any_event = int((group["c"] != "").sum())
        this = int((group["c"] == cause).sum())
        if any_event:
            incidence += survival * this / at_risk
            survival *= 1 - any_event / at_risk
            rows.append({"t": float(str(time)), "incidence": incidence})
        at_risk -= len(group)
    return pd.DataFrame(rows)


def open_counts(starts: Sequence[pd.Timestamp], ends: Sequence[pd.Timestamp], months: pd.PeriodIndex) -> np.ndarray:
    counts = np.zeros(len(months), dtype=int)
    for start, end in zip(starts, ends, strict=True):
        first, last = pd.Timestamp(start).to_period("M"), pd.Timestamp(end).to_period("M")
        counts += np.array([(first <= month <= last) for month in months], dtype=int)
    return counts


def power_mde(open_deals: np.ndarray, hazard: float, loss: float, noise: float, shared: float, t_limit: float, power_z: float) -> float:
    held = open_deals[open_deals > 0].astype(float)
    deal_sd = math.sqrt(hazard * (1 - hazard) * loss * loss + noise * noise)
    sd = math.sqrt(shared * shared + deal_sd * deal_sd * float(np.mean(1.0 / held)))
    return (t_limit + power_z) * sd / math.sqrt(len(held)) * 12.0


def shared_break_sd(breaks: np.ndarray, open_deals: np.ndarray, hazard: float, loss: float, market: float) -> float:
    """Overdispersion of monthly break shares beyond independent deals, scaled by the assumed loss, plus market noise."""
    mask = open_deals > 0
    share = breaks[mask] / open_deals[mask]
    expected = float(np.mean(hazard * (1 - hazard) / open_deals[mask]))
    excess = max(0.0, float(np.var(share)) - expected)
    return math.sqrt(loss * loss * excess + market * market)


_QUARTER_WORDS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "1st": 1, "2nd": 2, "3rd": 3, "4th": 4}


def _without_year(year: int | None, announced: pd.Timestamp, month: int) -> pd.Timestamp:
    """With no year stated, a period ending within 30 days of the announcement is read as next year's."""
    if year is not None:
        return pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    end = pd.Timestamp(year=announced.year, month=month, day=1) + pd.offsets.MonthEnd(0)
    return end if end >= announced + pd.Timedelta(days=30) else pd.Timestamp(year=announced.year + 1, month=month, day=1) + pd.offsets.MonthEnd(0)


def expected_close_date(phrase: str | None, announced: pd.Timestamp) -> pd.Timestamp | None:
    """Latest date the announcement's own wording allows, e.g. 'second quarter of 2015' gives 2015-06-30. Unknown gives None."""
    if not phrase:
        return None
    low = phrase.lower()
    year_match = re.search(r"(20\d\d)", low)
    year = int(year_match.group(1)) if year_match else None
    quarter = re.search(r"(first|second|third|fourth|1st|2nd|3rd|4th)\s+(?:calendar\s+|fiscal\s+)?quarter", low)
    half = re.search(r"(first|second)\s+half", low)
    if quarter:
        number = _QUARTER_WORDS[quarter.group(1)]
        return _without_year(year, announced, 3 * number)
    if half:
        return _without_year(year, announced, 6 if half.group(1) == "first" else 12)
    if year is not None and re.search(r"end\s+of|by\s+year|year-end|calendar\s+year|in\s+20\d\d", low):
        return pd.Timestamp(year=year, month=12, day=31)
    if "end of the year" in low or "end of this year" in low or "year-end" in low:
        return pd.Timestamp(year=announced.year, month=12, day=31)
    return None


def business_days_between(start: pd.Timestamp, end: pd.Timestamp) -> int:
    """NYSE sessions after `start` up to and including `end`, so the same day gives 0."""
    first, last = start.normalize(), end.normalize()
    if last <= first:
        return 0
    days = pd.date_range(first + pd.Timedelta(days=1), last, freq="D")
    return sum(1 for day in days if is_session(day))


def apply_supersession(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """A new agreement for the same target ends the earlier one at the new decision time, unless the earlier one ended first.

    The earlier deal is marked 'superseded' and counted as a termination; whether it was topped needs the price, so it is kept apart.
    """
    by_target: dict[str, list[dict[str, Any]]] = {}
    for event in events:
        if event.get("decision_time") and event.get("stratum") in ("primary", "large"):
            by_target.setdefault(str(event["target_cik"]), []).append(event)
    out = {id(event): event for event in events}
    for group in by_target.values():
        group.sort(key=lambda event: pd.Timestamp(event["decision_time"]))
        for earlier, later in zip(group, group[1:], strict=False):
            ended = earlier.get("outcome_time")
            start = pd.Timestamp(later["decision_time"])
            if ended is None or pd.Timestamp(ended) > start:
                out[id(earlier)] = earlier | {"outcome": "superseded", "outcome_time": str(start), "outcome_accession": later.get("announcement_accession")}
    return [out[id(event)] for event in events]
