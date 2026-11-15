"""E17-D3 rules: the definitive-agreement event, earlier proposals, cash consideration and deal structure. Pure functions on filing text and filing lists."""

import math
import re
from collections.abc import Mapping, Sequence
from typing import Any

import pandas as pd

from quant_research.edge.merger_arb import _CVR, _STOCK, NEW_YORK, business_days_between, cash_price, is_session, next_open

_MONTH = r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
DATE = _MONTH + r"\.?\s+(\d{1,2}),?\s+((?:19|20)\d\d)"
_DATE = re.compile(DATE)
_MONTH_NUMBER = {name: number for number, name in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}

_AGREEMENT_NOUN = r"(?:agreement\s+and\s+plan\s+of\s+(?:merger|reorganization)|merger\s+agreement|definitive\s+(?:merger\s+|acquisition\s+)?agreement|acquisition\s+agreement|(?:tender\s+)?offer\s+agreement|agreement\s+(?:to\s+be\s+acquired|under\s+which|pursuant\s+to\s+which|providing\s+for))"
_DEAL_CONTEXT = re.compile(r"acqui|merg|tender\s+offer|going[- ]private|purchase\s+all", re.I)
_DEFINED_PRICE = re.compile(r"(?:US)?\$\s?(\d{1,4}(?:\.\d{1,4})?)(?:\s+(?:per\s+share\s+)?in\s+cash)?[^.$]{0,60}?\(\s*(?:the\s+)?[“\"]\s*(?:Per\s+Share\s+)?(?:Company\s+)?(?:Merger\s+Consideration|Offer\s+Price|Per\s+Share\s+(?:Merger\s+)?(?:Consideration|Price))", re.I)
_NOT_DEAL_PRICE = re.compile(r"(?:up\s+to\s+(?:US)?\$\s?\d+(?:\.\d+)?)|(?:US)?\$\s?\d+(?:\.\d+)?\s+par\s+value|(?:par\s+value|conversion\s+price|exercise\s+price|strike\s+price|stated\s+value|liquidation\s+preference)[^$]{0,40}?(?:US)?\$\s?\d+(?:\.\d+)?", re.I)
# Only past or perfect tense counts: 'will enter into' and 'enter into discussions regarding a merger agreement' are what a proposal says
EXECUTED = re.compile(
    r"\b(?:entered|enters)\s+into\s+(?:a|an|the)\s+(?:definitive\s+)?" + _AGREEMENT_NOUN
    + r"|\b(?:signed|executed)\s+(?:a|an|the)\s+(?:definitive\s+)?" + _AGREEMENT_NOUN
    + r"|\b(?:reached|announced)\s+(?:a|an|the)\s+definitive\s+" + _AGREEMENT_NOUN.replace("definitive\\s+", "", 1)
    + r"|\b(?:has|have)\s+agreed\s+to\s+(?:be\s+acquired|acquire|merge)(?!\s+in\s+principle)"
    + r"|\bpursuant\s+to\s+(?:a|an|the)\s+(?:agreement\s+and\s+plan\s+of\s+merger|merger\s+agreement)"
    + r"|(?:merger\s+agreement|agreement\s+and\s+plan\s+of\s+merger)[^.]{0,60}?\bdated\s+(?:as\s+of\s+)?" + DATE,
    re.I,
)
PROPOSAL = re.compile(
    r"non-?\s?binding|preliminary\s+(?:and\s+non-?binding\s+)?proposal|proposal\s+letter|indication\s+of\s+interest|letter\s+of\s+intent"
    r"|unsolicited\s+(?:proposal|offer)|going[- ]private\s+proposal|proposal\s+to\s+acquire|proposed\s+to\s+acquire|offer\s+to\s+acquire\s+all",
    re.I,
)
NON_BINDING = re.compile(r"non-?\s?binding|preliminary|indication\s+of\s+interest|letter\s+of\s+intent|no\s+assurance|no\s+(?:legally\s+)?binding", re.I)
_ANY_PRICE = re.compile(r"(?:US)?\$\s?(\d{1,4}(?:\.\d{1,4})?)\s+(?:in\s+cash\s+)?(?:per|for\s+each)\s+(?:outstanding\s+)?(?:share|common)", re.I)
_RANGE = re.compile(r"between\s+(?:US)?\$\s?(\d{1,4}(?:\.\d{1,4})?)\s+and\s+(?:US)?\$\s?(\d{1,4}(?:\.\d{1,4})?)(?:\s+per\s+share)?", re.I)
_ADDITIONAL = re.compile(
    r"(?:plus|and)\s+(?:an?\s+)?(?:additional|contingent|deferred)\s+(?:cash\s+)?(?:consideration|payment|amount)|additional\s+consideration\s+of\s+up\s+to|plus\s+up\s+to\s+(?:US)?\$"
    r"|contingent\s+(?:payment|consideration|cash\s+payment)\s+right|contingent\s+(?:payment|consideration)|\bearn-?\s?out|milestone\s+payment",
    re.I,
)
_ECONOMIC_ADJUSTMENT = re.compile(r"depending\s+on\s+(?:the\s+)?(?:level|amount)\s+of|adjust\w*[^.]{0,120}?(?:net\s+cash|working\s+capital|closing\s+(?:cash|indebtedness|net\s+debt))|(?:net\s+cash|working\s+capital)[^.]{0,120}?adjust", re.I)
_STRONG_CONTINGENT = re.compile(r"up\s+to\s+(?:US)?\$\s?\d+(?:\.\d+)?\s+(?:in\s+cash\s+)?per\s+share|[“\"]\s*Additional\s+(?:Merger\s+)?Consideration\s*[”\"]|contingent\s+value\s+right|\bearn-?\s?out\s+(?:payment|consideration)|milestone\s+payments?\s+(?:to|for)\s+(?:the\s+)?(?:company(?:'|’)s\s+)?(?:stockholders|shareholders|holders)", re.I)
_ESCROW = re.compile(r"\bescrow|holdback|hold\s+back", re.I)
_ELECTION = re.compile(r"(?:cash|stock)\s+election|elect\s+to\s+receive", re.I)
_TENDER_PLANNED = re.compile(r"(?:will|to|shall)\s+commence\s+(?:a|an)\s+(?:all-cash\s+|cash\s+)?tender\s+offer|tender\s+offer\s+(?:will|is\s+expected\s+to)\s+(?:be\s+)?commence|commenced\s+(?:a|an)\s+(?:cash\s+)?tender\s+offer", re.I)
_VOTE_PLANNED = re.compile(r"special\s+meeting|(?:stockholder|shareholder)s?(?:'|’)?\s+(?:approval|vote)|approval\s+(?:of|by)\s+(?:the\s+)?(?:company(?:'|’)s\s+)?(?:stockholders|shareholders)", re.I)
_BACK_END = re.compile(r"251\s*\(\s*h\s*\)|short-form\s+merger|second-step\s+merger|subsequent\s+merger|back-end\s+merger|top-up\s+option|following\s+(?:the\s+)?(?:completion|consummation)\s+of\s+the\s+(?:tender\s+)?offer,?\s+[^.]{0,80}merge", re.I)
_BACKGROUND = re.compile(r"background\s+of\s+the\s+(?:merger|offer|transaction|proposed\s+merger)", re.I)
_PRESS = re.compile(r"press\s+release|publicly\s+announced|public\s+announcement|announced\s+publicly", re.I)
_BEFORE_OPEN = re.compile(r"before\s+(?:the\s+)?(?:opening|open|start|commencement)\s+of\s+(?:trading|the\s+market|the\s+stock\s+market|regular\s+trading)|prior\s+to\s+the\s+(?:opening|open|commencement)\s+of\s+(?:trading|the\s+market|the\s+stock\s+market|regular)|before\s+(?:the\s+)?market\s+open|pre-market", re.I)
_AFTER_CLOSE = re.compile(r"after\s+(?:the\s+)?(?:close|closing)\s+of\s+(?:trading|the\s+market|the\s+stock\s+market|regular\s+trading)|after\s+(?:the\s+)?market\s+(?:close|closed)|following\s+the\s+close\s+of", re.I)
_SENTENCE = re.compile(r"(?<=[.;])\s+(?=On\s|In\s|Also\s|Later\s|That\s|Following\s|After\s|Prior\s|Before\s|Shortly\s)")

HEADLINE = 2500
KEEP = ("fixed", "bounded_range")
TENDER_FORMS = ("SC TO-T", "SC TO-T/A", "SC 14D9", "SC 14D9/A")
VOTE_FORMS = ("DEFM14A", "PREM14A", "DEFM14C", "PREM14C")


def parse_date(match: re.Match[str]) -> pd.Timestamp:
    return pd.Timestamp(year=int(match.group(3)), month=_MONTH_NUMBER[match.group(1)[:3].lower()], day=int(match.group(2)))


def first_date(text: str) -> pd.Timestamp | None:
    found = _DATE.search(text)
    if found is None:
        return None
    try:
        return parse_date(found)
    except ValueError:
        return None


def _clean(text: str) -> str:
    """Par values, conversion and exercise prices are never the deal price."""
    return _NOT_DEAL_PRICE.sub(" ", text)


def deal_price(text: str) -> float | None:
    """The amount the agreement defines as the merger consideration or offer price, else the first cash price per share."""
    cleaned = _clean(text)
    defined = _DEFINED_PRICE.search(cleaned)
    if defined:
        return float(defined.group(1))
    price = cash_price(cleaned)
    if price is None:
        for loose in _ANY_PRICE.finditer(cleaned[:60000]):
            if not re.match(r"[^.]{0,30}?for\s+(?:each|every)\s+(?:US)?\$", cleaned[loose.end() : loose.end() + 60], re.I):
                return float(loose.group(1))
        receive = re.search(r"(?:right\s+to\s+receive|converted\s+into)[^$]{0,20}?(?:US)?\$\s?(\d{1,4}(?:\.\d{1,4})?)\s+in\s+cash", cleaned[:60000], re.I)
        price = float(receive.group(1)) if receive else None
    return price


def executed_deal(text: str) -> bool:
    """An executed-agreement phrase whose own sentence is about an acquisition or merger."""
    for found in EXECUTED.finditer(text):
        if _DEAL_CONTEXT.search(text[max(0, found.start() - 300) : found.end() + 300]):
            return True
    return False


def qualifies(text: str) -> bool:
    """A filing discloses the event only if it states an executed acquisition agreement and a cash price, and its lead is not a proposal."""
    if not executed_deal(text) or deal_price(text) is None:
        return False
    head = text[:HEADLINE]
    return not (PROPOSAL.search(head) and not executed_deal(head))


def proposal_terms(text: str, form: str) -> dict[str, Any] | None:
    """An earlier public proposal or unagreed offer: a proposal cue and a per-share price in the lead, without an executed agreement."""
    head = text[:6000]
    if executed_deal(text[:HEADLINE]) or not (PROPOSAL.search(head) or (form.startswith("SC TO-T") and re.search(r"tender\s+offer", head, re.I))):
        return None
    price = _ANY_PRICE.search(_clean(head))
    if price is None:
        return None
    binding: bool | None = False if NON_BINDING.search(head) else (True if form.startswith("SC TO-T") else None)
    return {"price": float(price.group(1)), "binding": binding}


def dateline(text: str) -> pd.Timestamp | None:
    """Press-release dateline: the first date in the lead that sits before a wire tag or a dash, as in 'HARBIN, China, May 8, 2020 /PRNewswire/'."""
    for found in _DATE.finditer(text[:6000]):
        after = text[found.end() : found.end() + 40]
        if re.match(r"\s*(?:/\s*PRNewswire|/\s*(?:PR|Business|Globe|Market)\s*Wire|/\s*GLOBE\s+NEWSWIRE|\(\s*(?:BUSINESS\s+WIRE|GLOBE\s+NEWSWIRE|MARKET\s+WIRE|PRNewswire)|\s*[-–—]{1,2}\s)", after, re.I):
            try:
                return parse_date(found)
            except ValueError:
                return None
    return None


_EXHIBIT_RELEASE = re.compile(r"press\s+release[^.;]{0,80}?(?:dated|issued[^.;]{0,40}?on|released\s+on)\s+(?:as\s+of\s+)?" + DATE, re.I)


def exhibit_release_dates(text: str) -> list[pd.Timestamp]:
    """Dates the filing itself gives for its press release, as in '99.1 Press Release issued by the Registrant on February 3, 2011'."""
    out = []
    for found in _EXHIBIT_RELEASE.finditer(text):
        try:
            out.append(pd.Timestamp(year=int(found.group(3)), month=_MONTH_NUMBER[found.group(1)[:3].lower()], day=int(found.group(2))))
        except ValueError:
            continue
    return out


def executed_date(text: str) -> pd.Timestamp | None:
    patterns = (
        r"(?:agreement\s+and\s+plan\s+of\s+merger|merger\s+agreement)[^.]{0,60}?\bdated\s+(?:as\s+of\s+)?" + DATE,
        r"\bOn\s+" + DATE + r"[^.]{0,250}?\b(?:entered\s+into|executed|signed)\s+(?:a|an|the)\s+(?:definitive\s+)?" + _AGREEMENT_NOUN,
    )
    for pattern in patterns:
        found = re.search(pattern, text, re.I)
        if found:
            try:
                return pd.Timestamp(year=int(found.group(3)), month=_MONTH_NUMBER[found.group(1)[:3].lower()], day=int(found.group(2)))
            except ValueError:
                continue
    return None


def _price_window(text: str, price: float | None) -> str:
    if price is None:
        return text[:HEADLINE]
    found = re.search(rf"\$\s?{re.escape(f'{price:.2f}')}(?!\d)", text) or re.search(rf"\$\s?{re.escape(f'{price:g}')}(?![\d.])", text)
    if found is None:
        return text[:HEADLINE]
    return text[max(0, found.start() - 300) : found.end() + 600]


def consideration(text: str) -> dict[str, Any]:
    """Cash consideration known at the qualifying disclosure, and the frozen treatment of anything that is not one fixed amount."""
    price = deal_price(text)
    window = _price_window(_clean(text), price)
    lead = text[:HEADLINE] + " " + window
    found_range = _RANGE.search(lead)
    out: dict[str, Any] = {"price": price, "price_high": price}
    if price is None:
        return out | {"class": "price_unparsed"}
    if _STOCK.search(lead) or _ELECTION.search(lead):
        return out | {"class": "mixed_or_election"}
    if _CVR.search(lead) or _ADDITIONAL.search(lead) or _STRONG_CONTINGENT.search(text[:60000]):
        return out | {"class": "contingent"}
    if found_range:
        low, high = sorted((float(found_range.group(1)), float(found_range.group(2))))
        width = (high - low) / low if low > 0 else math.inf
        cls = "bounded_range" if width <= 0.02 else "range_wide"
        return out | {"class": cls, "price": low, "price_high": high, "range_width": round(width, 4)}
    if _ECONOMIC_ADJUSTMENT.search(window):
        return out | {"class": "economic_adjustment"}
    if _ESCROW.search(window):
        return out | {"class": "escrow_or_holdback"}
    return out | {"class": "fixed"}


def background_section(text: str) -> str:
    """The narrative 'Background of the Merger' section: the heading occurrence followed by the most dated sentences, skipping the table of contents."""
    best, best_dates = "", 0
    for found in _BACKGROUND.finditer(text):
        chunk = text[found.end() : found.end() + 80000].lstrip(" :.-–—\n")
        dates = len(_DATE.findall(chunk[:6000]))
        if dates >= best_dates and dates > 0:
            best, best_dates = chunk, dates
    return best


def background_events(section: str) -> list[dict[str, Any]]:
    """Dated sentences that say something was made public, or that the agreement was executed."""
    events = []
    for sentence in re.split(r"(?<=\.)\s+(?=[A-Z])", section):
        found = re.match(r"\s*(?:On|Also on|Later on|Early on|In the morning of|In the evening of|Before the opening of trading on)\s+(?:or about\s+)?" + DATE, sentence, re.I)
        if not found:
            continue
        try:
            day = pd.Timestamp(year=int(found.group(3)), month=_MONTH_NUMBER[found.group(1)[:3].lower()], day=int(found.group(2)))
        except ValueError:
            continue
        lower = sentence.lower()
        public = bool(_PRESS.search(sentence)) or "schedule 13d" in lower
        kind = None
        if public and re.search(r"proposal|indication|offer\s+to\s+acquire|letter", lower) and not re.search(r"merger\s+agreement|definitive\s+agreement|plan\s+of\s+merger", lower):
            kind = "public_proposal"
        elif public and re.search(r"merger\s+agreement|definitive\s+agreement|plan\s+of\s+merger|the\s+merger|the\s+transaction|the\s+offer", lower):
            kind = "agreement_release"
        elif re.search(r"\b(?:executed|signed|entered\s+into)\b[^.]{0,80}(?:merger\s+agreement|plan\s+of\s+merger|definitive\s+agreement)", lower):
            kind = "executed"
        if kind:
            session = "before_open" if _BEFORE_OPEN.search(sentence) else "after_close" if _AFTER_CLOSE.search(sentence) else "unknown"
            events.append({"date": str(day.date()), "kind": kind, "session": session, "text": sentence[:300]})
    return events


def _local(moment: pd.Timestamp) -> pd.Timestamp:
    return moment.tz_localize(NEW_YORK) if moment.tzinfo is None else moment.tz_convert(NEW_YORK)


def executable_after_date(day: pd.Timestamp, session: str) -> pd.Timestamp:
    """First open at which a release known only by its date was surely public. 'before_open' allows that day's open; otherwise the next session."""
    local = _local(pd.Timestamp(day).normalize())
    if session == "before_open" and is_session(local.tz_localize(None)):
        return local + pd.Timedelta(hours=9, minutes=30)
    return next_open(local + pd.Timedelta(hours=23, minutes=59))


def agreement_disclosure(acceptance: pd.Timestamp, qualifying_text: str, events: Sequence[Mapping[str, Any]], executed_hint: pd.Timestamp | None) -> dict[str, Any]:
    """Earliest verified public disclosure of the executed agreement, its precision, and the earliest executable open. Contradictions give 'unresolved'."""
    accepted = _local(acceptance)
    executed = executed_hint
    for event in events:
        if event["kind"] == "executed" and executed is None:
            executed = pd.Timestamp(event["date"])
    today = accepted.tz_localize(None).normalize()
    candidates: list[tuple[pd.Timestamp, pd.Timestamp, str, str]] = [(next_open(accepted), today, "sec_acceptance", "exact")]
    release = dateline(qualifying_text)
    if release is not None and release < today:
        candidates.append((executable_after_date(release, "unknown"), release, "dateline", "date_only"))
    for stated in exhibit_release_dates(qualifying_text):
        if stated < today and today - stated <= pd.Timedelta(days=30) and (executed is None or stated >= executed):
            candidates.append((executable_after_date(stated, "unknown"), stated, "exhibit_description", "date_only"))
    for event in events:
        if event["kind"] != "agreement_release":
            continue
        day = pd.Timestamp(event["date"])
        if day < today and (executed is None or day >= executed):
            candidates.append((executable_after_date(day, event["session"]), day, "background", "date_with_session" if event["session"] != "unknown" else "date_only"))
    executable, chosen_day, source, precision = min(candidates, key=lambda item: item[0])
    out: dict[str, Any] = {
        "disclosure_date": str(chosen_day.date()), "disclosure_source": source, "precision": precision,
        "executable_open": str(executable), "sec_acceptance": str(accepted), "executed_date": None if executed is None else str(executed.date()),
        "sessions_sec_after_disclosure": business_days_between(chosen_day, accepted.tz_localize(None)),
    }
    if executed is not None and executed > accepted.tz_localize(None).normalize():
        return out | {"status": "unresolved", "reason": "executed_after_disclosure"}
    if release is not None and executed is not None and release < executed - pd.Timedelta(days=1):
        return out | {"status": "unresolved", "reason": "dateline_before_execution"}
    return out | {"status": "resolved"}


def deal_structure(forms_after: Sequence[str], qualifying_text: str, tender_text: str) -> dict[str, Any]:
    """Structure from the forms actually filed, plus what the qualifying disclosure announced and what a Swedish holder would have to do."""
    forms = set(forms_after)
    tender = bool(forms & set(TENDER_FORMS))
    vote = bool(forms & set(VOTE_FORMS))
    structure = "tender_and_vote" if tender and vote else "two_step_tender" if tender else "statutory_merger" if vote else "unknown"
    announced = "tender" if _TENDER_PLANNED.search(qualifying_text) else "vote" if _VOTE_PLANNED.search(qualifying_text) else "unknown"
    back_end = bool(_BACK_END.search(tender_text)) or bool(_BACK_END.search(qualifying_text))
    if structure == "statutory_merger":
        action = "none_cash_out_by_merger"
    elif structure in ("two_step_tender", "tender_and_vote"):
        action = "tender_optional_back_end_cash_out" if back_end else "tender_needed_back_end_unconfirmed"
    else:
        action = "unknown"
    return {"structure": structure, "tender": tender, "announced_structure": announced, "back_end_merger_stated": back_end, "holder_action": action}


def clopper_pearson_upper(errors: int, total: int, alpha: float = 0.05) -> float:
    """One-sided upper bound: the p at which seeing errors or fewer has probability alpha. Bisection, no scipy."""
    if total == 0:
        return 1.0
    if errors >= total:
        return 1.0

    def cdf(p: float) -> float:
        return sum(math.comb(total, k) * p**k * (1 - p) ** (total - k) for k in range(errors + 1))

    low, high = 0.0, 1.0
    for _ in range(100):
        middle = (low + high) / 2
        if cdf(middle) > alpha:
            low = middle
        else:
            high = middle
    return high


def max_errors_for(total: int, limit: float, alpha: float = 0.05) -> int:
    """Largest error count whose one-sided upper bound stays below the limit, or -1 if even zero errors do not."""
    allowed = -1
    for errors in range(total + 1):
        if clopper_pearson_upper(errors, total, alpha) < limit:
            allowed = errors
        else:
            break
    return allowed


# ---- Comparison with blind reviewers, frozen before any answer exists ----
REVIEWER_KEEP = ("fixed", "narrow_range")
CONTINGENT_D3 = ("contingent", "economic_adjustment", "escrow_or_holdback")
CONTINGENT_REVIEWER = ("base_plus_contingent", "cvr_or_earnout", "net_cash_or_working_capital_adjustment", "escrow_or_holdback")
UNLISTED_WORDS = ("otc", "pink", "not listed", "unlisted", "none")
D3_IN_UNIVERSE = ("tradable", "unresolved_timing", "unresolved_consideration")


def _day(value: Any) -> pd.Timestamp | None:
    if value in (None, "", "unknown", "null"):
        return None
    try:
        stamp = pd.Timestamp(str(value)[:10])
    except (ValueError, TypeError):
        return None
    return None if pd.isna(stamp) else stamp


def reviewer_keeps(answer: Mapping[str, Any]) -> bool:
    """The reviewer's facts read through the frozen D3 rules."""
    if not answer.get("deal_found") or answer.get("definitive_agreement_executed") is not True:
        return False
    if str(answer.get("exclusion_reason") or "none") != "none":
        return False
    kind = str(answer.get("consideration_type") or "unknown")
    if kind == "narrow_range":
        low, high = answer.get("cash_price_low"), answer.get("cash_price_high")
        if not isinstance(low, (int, float)) or not isinstance(high, (int, float)) or low <= 0 or (high - low) / low > 0.02:
            return False
    elif kind not in REVIEWER_KEEP:
        return False
    exchange = str(answer.get("listed_exchange") or "unknown").lower()
    return not any(word in exchange for word in UNLISTED_WORDS)


def reviewer_executable(answer: Mapping[str, Any]) -> pd.Timestamp | None:
    """Earliest executable open implied by the reviewer's chronology, by the same rules D3 uses."""
    options = []
    day = _day(answer.get("agreement_first_public_date"))
    if day is not None:
        options.append(executable_after_date(day, "before_open" if answer.get("agreement_first_public_session") == "before_open" else "unknown"))
    filing = answer.get("first_sec_filing_with_agreement") or {}
    accepted = filing.get("acceptance_time") if isinstance(filing, Mapping) else None
    if accepted:
        try:
            options.append(next_open(_local(pd.Timestamp(str(accepted)))))
        except (ValueError, TypeError):
            pass
    return min(options) if options else None


def compare_d3_case(answer: Mapping[str, Any] | None, row: Mapping[str, Any], status: str) -> dict[str, Any]:
    """One sampled case. A missing answer is recorded, and every check it would have fed counts as unsettled."""
    out: dict[str, Any] = {"event_id": row["event_id"], "d3_status": status, "answer_missing": answer is None}
    if answer is None:
        return out | {"checks": {name: "missing" for name in ("eligibility", "timing", "consideration", "tender")}}
    d3_in = status in D3_IN_UNIVERSE
    rev_in = reviewer_keeps(answer)
    checks: dict[str, str] = {"eligibility": "agree" if d3_in == rev_in else "disagree"}
    out |= {"reviewer_keeps": rev_in, "reviewer_exclusion": answer.get("exclusion_reason"), "reviewer_consideration": answer.get("consideration_type"), "d3_consideration": row["consideration"]["class"]}
    reviewer_open = reviewer_executable(answer) if answer.get("definitive_agreement_executed") is True else None
    out["reviewer_executable"] = None if reviewer_open is None else str(reviewer_open)
    if d3_in and rev_in:
        if status == "tradable" and reviewer_open is not None:
            mine = pd.Timestamp(row["executable_open"])
            out["d3_executable"] = str(mine)
            if mine < reviewer_open:
                checks["timing"], out["timing_error"] = "disagree", "early"
            else:
                late = business_days_between(reviewer_open.tz_localize(None).normalize(), mine.tz_convert(NEW_YORK).tz_localize(None))
                out["sessions_late"] = late
                checks["timing"] = "agree" if late <= 1 else "disagree"
                if late > 1:
                    out["timing_error"] = "late"
        elif status == "tradable":
            checks["timing"], out["timing_error"] = "unresolved_reviewer", "reviewer_no_date"
        elif reviewer_open is not None:
            checks["timing"], out["timing_error"] = "disagree", "missed_agreement"
        else:
            checks["timing"] = "unresolved_both"
        price = row["consideration"].get("price")
        low = answer.get("cash_price_low")
        price_ok = isinstance(price, (int, float)) and isinstance(low, (int, float)) and abs(float(price) - float(low)) < 0.005
        checks["consideration"] = "agree" if price_ok else "disagree"
    elif d3_in and answer.get("definitive_agreement_executed") is False:
        checks["timing"], out["timing_error"] = "disagree", "timed_without_agreement"
    d3_contingent = row["consideration"]["class"] in CONTINGENT_D3
    rev_contingent = str(answer.get("consideration_type")) in CONTINGENT_REVIEWER
    out["contingent_misclassified"] = d3_contingent != rev_contingent and answer.get("consideration_type") not in (None, "unknown")
    if out["contingent_misclassified"]:
        checks["consideration"] = "disagree"
    rev_structure = str(answer.get("structure") or "unknown")
    if row.get("structure") is not None and rev_structure != "unknown":
        rev_tender = rev_structure in ("two_step_tender", "tender_and_vote", "tender_without_agreement")
        checks["tender"] = "agree" if bool(row.get("tender")) == rev_tender else "disagree"
        out |= {"d3_structure": row.get("structure"), "reviewer_structure": rev_structure}
    return out | {"checks": checks}


def d3_criteria(cases: Sequence[Mapping[str, Any]], resolution: Mapping[str, Mapping[str, Any]], frozen: Mapping[str, Any], universe_unresolved_share: float, central_mde: float, median_open: float) -> dict[str, Any]:
    """Frozen D3 criteria. A disagreement counts as a D3 error unless settled 'd3'; a missing answer counts as an error everywhere."""
    def errors(stratum: str, check: str) -> list[str]:
        found = []
        for case in cases:
            if case["stratum"] != stratum:
                continue
            state = case["checks"].get(check)
            verdict = resolution.get(str(case["event_id"]), {}).get(check)
            if state == "missing" or (state == "disagree" and verdict != "d3"):
                found.append(str(case["event_id"]))
        return found

    universe = [case for case in cases if case["stratum"] == "universe"]
    excluded = [case for case in cases if case["stratum"] == "excluded"]
    early = [str(case["event_id"]) for case in universe if case.get("timing_error") == "early" and resolution.get(str(case["event_id"]), {}).get("timing") != "d3"] + [str(case["event_id"]) for case in universe if case["answer_missing"]]
    timing = errors("universe", "timing")
    unresolved = [str(case["event_id"]) for case in universe if case["checks"].get("timing") in ("unresolved_reviewer", "unresolved_both") and resolution.get(str(case["event_id"]), {}).get("timing") != "d3"]
    inclusion = [event_id for event_id in errors("universe", "eligibility")]
    exclusion = errors("excluded", "eligibility")
    n_universe, n_excluded = len(universe), len(excluded)

    def rule(found: list[str], total: int, limit: float) -> dict[str, Any]:
        allowed = max_errors_for(total, limit)
        return {"errors": found, "count": len(found), "total": total, "upper_95": round(clopper_pearson_upper(len(found), total), 4), "limit": limit, "allowed": allowed, "passed": total > 0 and len(found) <= allowed}

    limits = frozen["limits"]
    out = {
        "T1_early_signals": {"errors": early, "count": len(early), "total": n_universe, "upper_95": round(clopper_pearson_upper(len(early), n_universe), 4), "passed": n_universe > 0 and not early},
        "T2_timing_errors": rule(timing, n_universe, limits["timing"]),
        "C1_consideration": rule(errors("universe", "consideration"), n_universe, limits["consideration"]),
        "C2_tender": rule(errors("universe", "tender"), n_universe, limits["tender"]),
        "E1_incorrect_inclusions": rule(inclusion, n_universe, limits["inclusion"]),
        "E2_incorrect_exclusions": rule(exclusion, n_excluded, limits["exclusion"]),
        "U1_universe_unresolved": {"share": universe_unresolved_share, "limit": limits["universe_unresolved"], "passed": universe_unresolved_share <= limits["universe_unresolved"]},
        "U2_sample_unresolved": {"errors": unresolved, "count": len(unresolved), "total": n_universe, "limit": limits["sample_unresolved"], "passed": len(unresolved) <= limits["sample_unresolved"] * n_universe},
        "P1_power": {"central_mde": central_mde, "limit": limits["worthwhile_mde"], "median_open": median_open, "median_open_min": limits["median_open"], "passed": central_mde <= limits["worthwhile_mde"] and median_open >= limits["median_open"]},
    }
    return out


def d3_decision(criteria: Mapping[str, Mapping[str, Any]], obstacle: str | None) -> str:
    """Frozen rule. NO-GO on look-ahead or power; DATA-BLOCKED only with at most two failing data checks and a named, resolvable obstacle."""
    if all(item["passed"] for item in criteria.values()):
        return "GO TO PRICE-DATA REVIEW"
    if not criteria["T1_early_signals"]["passed"] or not criteria["P1_power"]["passed"]:
        return "NO-GO"
    failing = [name for name, item in criteria.items() if not item["passed"]]
    if len(failing) <= 2 and obstacle:
        return "DATA-BLOCKED"
    return "NO-GO"
