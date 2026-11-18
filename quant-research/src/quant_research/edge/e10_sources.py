"""E10 access to SEC and Tiingo. Tiingo calls cover metadata and session dates only: event prices have no function here."""

import gzip
import html
import http.client
import json
import re
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

import numpy as np
import pandas as pd

from quant_research.edge.spinoff import CoverageGate, coverage_gate, sec_user_agent

PRICE_CUTOFF = pd.Timestamp("2022-12-30")
UNIVERSE_START = pd.Timestamp("2016-01-01")
UNIVERSE_END = pd.Timestamp("2021-11-30")
SEC_MIN_INTERVAL_SECONDS = 0.2
SEC_RETRIES = 3
SEC_HOSTS = ("https://www.sec.gov/", "https://data.sec.gov/")
TIINGO_BASE = "https://api.tiingo.com/tiingo/daily"
TIINGO_TOKEN_VARIABLE = "TIINGO_API_TOKEN"
TIINGO_RETRIES = 2
SYMBOLS_PER_MONTH = 500
REQUESTS_PER_HOUR = 50
REQUESTS_PER_DAY = 1000
BYTES_PER_MONTH = 1_000_000_000
LISTING_DAYS_BEFORE = 30
LISTING_DAYS_AFTER = 15
EXIT_TOLERANCE_DAYS = 15
SESSION_SHARE_REQUIRED = 0.95
DOCUMENT_SAMPLE = 20
DOCUMENT_MATCHES_REQUIRED = 18
DOCUMENT_SEED = 20261104
EXIT_FORMS = ("25", "25-NSE", "15-12B", "15-12G")
PERIODIC_FORMS = ("10-K", "10-Q")
LAST_REPORT_GRACE_DAYS = 60
COMPLETION_ITEM = "2.01"
COMPLETION_WINDOW_DAYS = 180
EVENT_FORBIDDEN_COLUMNS = frozenset({"open", "high", "low", "close", "adjClose", "adjOpen", "return", "excess"})


@dataclass(frozen=True)
class Response:
    status: int
    body: bytes
    headers: Mapping[str, str] = field(default_factory=dict)


class Transport(Protocol):
    def __call__(self, url: str, headers: Mapping[str, str]) -> Response: ...


class SecAccessDenied(RuntimeError):
    """A 403 is an access decision, so it is never retried."""


class SecRateLimited(RuntimeError):
    pass


class SecError(RuntimeError):
    pass


class TiingoAccessDenied(RuntimeError):
    pass


class TiingoRateLimited(RuntimeError):
    pass


class TiingoError(RuntimeError):
    pass


class BudgetExhausted(RuntimeError):
    pass


class PriceFieldsReturned(RuntimeError):
    """Raised before the body is used, so a coverage check cannot read a price by accident."""


def redact_credentials(text: str, environment: Mapping[str, str]) -> str:
    """Last line of defence for anything printed: known values first, then anything shaped like a token."""
    cleaned = text
    for name in (TIINGO_TOKEN_VARIABLE, "SEC_USER_AGENT", "NASDAQ_DATA_LINK_API_KEY"):
        value = environment.get(name, "")
        if value:
            cleaned = cleaned.replace(value, "[hidden]")
    contact = environment.get("SEC_USER_AGENT", "").split()
    for part in contact:
        if "@" in part:
            cleaned = cleaned.replace(part, "[hidden]")
    return re.sub(r"\b[0-9a-fA-F]{40}\b", "[hidden]", cleaned)


def urllib_transport(url: str, headers: Mapping[str, str]) -> Response:
    request = urllib.request.Request(url, headers=dict(headers))
    try:
        with urllib.request.urlopen(request, timeout=120) as answer:
            return Response(answer.status, answer.read(), dict(answer.headers.items()))
    except urllib.error.HTTPError as error:
        return Response(error.code, b"", dict(error.headers.items()))
    except (OSError, http.client.HTTPException):
        return Response(503, b"")


class SecClient:
    def __init__(
        self,
        environment: Mapping[str, str],
        transport: Transport = urllib_transport,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
        min_interval: float = SEC_MIN_INTERVAL_SECONDS,
        retries: int = SEC_RETRIES,
    ) -> None:
        self._agent = sec_user_agent(environment)
        self._min_interval = max(min_interval, SEC_MIN_INTERVAL_SECONDS)
        self._retries = max(retries, 0)
        self._transport = transport
        self._clock = clock
        self._sleep = sleep
        self._last_request: float | None = None

    def _pace(self) -> None:
        if self._last_request is not None:
            wait = self._min_interval - (self._clock() - self._last_request)
            if wait > 0.0:
                self._sleep(wait)
        self._last_request = self._clock()

    def get(self, url: str) -> bytes:
        if not url.startswith(SEC_HOSTS):
            raise ValueError(f"not an SEC address: {url}")
        headers = {"User-Agent": self._agent, "Accept-Encoding": "gzip, deflate"}
        for attempt in range(self._retries + 1):
            self._pace()
            answer = self._transport(url, headers)
            if answer.status == 200:
                encoded = answer.headers.get("Content-Encoding", "") == "gzip"
                return gzip.decompress(answer.body) if encoded else answer.body
            if answer.status == 403:
                raise SecAccessDenied(f"SEC refused {url}. Stop and read the fair access rules, do not change identity")
            if answer.status not in (429, 503):
                raise SecError(f"SEC answered {answer.status} for {url}")
            if attempt < self._retries:
                self._sleep(2.0**attempt * 60.0)
        raise SecRateLimited(f"SEC kept limiting {url}")


def form_index_url(year: int, quarter: int) -> str:
    return f"https://www.sec.gov/Archives/edgar/full-index/{year}/QTR{quarter}/form.idx"


def submissions_url(cik: str) -> str:
    return f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"


def filing_url(path: str) -> str:
    return f"https://www.sec.gov/Archives/{path}"


def filing_directory(cik: str, accession: str) -> str:
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}"


def document_url(cik: str, accession: str, document: str) -> str:
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{document}"


@dataclass(frozen=True)
class Company:
    cik: str
    name: str
    tickers: tuple[str, ...]
    exchanges: tuple[str, ...]
    former_names: tuple[str, ...]
    filings: pd.DataFrame
    older_pages: tuple[str, ...] = ()


def _filing_rows(columns: Mapping[str, Any]) -> pd.DataFrame:
    for name in ("accessionNumber", "filingDate", "form", "primaryDocument", "items"):
        if name not in columns:
            raise ValueError(f"submissions response lacks filings.recent.{name}")
    return pd.DataFrame(
        {
            "accession": columns["accessionNumber"],
            "filed": pd.to_datetime(columns["filingDate"]),
            "form": columns["form"],
            "document": columns["primaryDocument"],
            "items": columns["items"],
        }
    )


def parse_submissions(payload: Mapping[str, Any]) -> Company:
    """The SEC page names these fields only loosely, so a missing one stops the run instead of reading as empty."""
    for name in ("cik", "name", "tickers", "exchanges", "formerNames", "filings"):
        if name not in payload:
            raise ValueError(f"submissions response lacks {name}")
    recent = payload["filings"].get("recent")
    if recent is None:
        raise ValueError("submissions response lacks filings.recent")
    return Company(
        cik=str(int(payload["cik"])),
        name=str(payload["name"]),
        tickers=tuple(str(ticker) for ticker in payload["tickers"]),
        exchanges=tuple(str(exchange) for exchange in payload["exchanges"] if exchange),
        former_names=tuple(str(row["name"]) for row in payload["formerNames"]),
        filings=_filing_rows(recent).sort_values("filed").reset_index(drop=True),
        older_pages=tuple(str(page["name"]) for page in payload["filings"].get("files", [])),
    )


def merge_filing_pages(company: Company, pages: list[Mapping[str, Any]]) -> Company:
    """The main response holds only the latest filings, so a busy company's listing forms sit on older pages."""
    filings = pd.concat([company.filings, *(_filing_rows(page) for page in pages)], ignore_index=True)
    return replace(company, filings=filings.sort_values("filed").reset_index(drop=True), older_pages=())


def discontinued_on(filings: pd.DataFrame, after: pd.Timestamp) -> pd.Timestamp | None:
    """Delisting form inside the permitted period, unless reports go on: then the share only moved to another exchange."""
    exits = filings[
        filings["form"].isin(EXIT_FORMS) & (filings["filed"] > after) & (filings["filed"] <= PRICE_CUTOFF)
    ]
    if exits.empty:
        return None
    first = pd.Timestamp(exits["filed"].min())
    later_reports = filings[
        filings["form"].isin(PERIODIC_FORMS) & (filings["filed"] > first + pd.Timedelta(days=LAST_REPORT_GRACE_DAYS))
    ]
    return None if len(later_reports) else first


def completion_reports(filings: pd.DataFrame, after: pd.Timestamp) -> pd.DataFrame:
    """Forms 8-K soon after registration, completed dispositions first. A later report can be a different spin-off."""
    stop = after + pd.Timedelta(days=COMPLETION_WINDOW_DAYS)
    reports = filings[(filings["form"] == "8-K") & (filings["filed"] >= after) & (filings["filed"] <= stop)]
    has_item = reports["items"].str.contains(COMPLETION_ITEM, regex=False)
    return pd.concat([reports[has_item], reports[~has_item]]).reset_index(drop=True)


def html_text(raw: str) -> str:
    without_blocks = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", raw)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", without_blocks)).split())


def registration_documents(items: Sequence[Mapping[str, str]]) -> list[str]:
    """Main form and information statement. The full submission can hold 50 MB of exhibits that say nothing here."""
    readable = [
        item for item in items if item["name"].lower().endswith((".htm", ".html", ".txt")) and str(item["size"]).isdigit()
    ]
    statements = [item["name"] for item in readable if re.search(r"ex[-_]?\s*99|exhibit[-_]?99|99[-_.]?1", item["name"].lower())]
    other = [item for item in readable if not re.search(r"ex[-_]?\d|exhibit", item["name"].lower())]
    if not statements:
        return [max(readable, key=lambda item: int(item["size"]))["name"]] if readable else []
    return [*(item["name"] for item in other), *statements]


@dataclass(frozen=True)
class RegistrationClass:
    label: str
    reason: str
    symbol: str | None
    exchange: str | None
    ratio: str | None
    parent: str | None
    symbols: tuple[str, ...] = ()


_SYMBOL = re.compile(r"(?:under|with) the (?:ticker |trading )?(?:symbol|ticker)(?: symbol)?,?\s+[\"“']\s*([A-Z][A-Z.]{0,5}?)\s*\.?\s*[\"”']")
_COUNT = r"(one|two|three|four|five|six|seven|eight|nine|ten|\d+)"
_RATIO = re.compile(rf"\b{_COUNT}(?: \(\d+\))? shares? of [^.;:]{{1,120}}? for (?:each|every) {_COUNT}(?: \(\d+\))? shares?\b")
_PARENT = re.compile(r"\b(?:holders|shareholders|stockholders) of ([A-Z][\w&.' -]{1,50}?)(?:'s|’s)? (?:common|ordinary|class)")
_MONTH_DAY = (
    r"((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4})"
)
_COMPLETED_ON = re.compile(
    rf"\bOn {_MONTH_DAY}.{{0,300}}?(?:completed|consummated|effected).{{0,300}}?(?:separation|spin-?off|distribution)"
)
_EARLIEST_EVENT = re.compile(rf"(?i:date of earliest event reported)\W{{0,5}}{_MONTH_DAY}")
_DISTRIBUTION_DAY = re.compile(rf"(?i:distribut\w*|spin-?off|separation)[^.]{{0,200}}?\b(?i:on) {_MONTH_DAY}(.{{0,80}})")


def _listing_exchange(text: str) -> str | None:
    patterns = (("AMEX", r"NYSE American|NYSE MKT"), ("NYSE", r"New York Stock Exchange|NYSE"), ("NASDAQ", r"(?i:nasdaq)"))
    found = {name: hit.start() for name, pattern in patterns if (hit := re.search(pattern, text))}
    return min(found, key=lambda name: found[name]) if found else None


def classify_registration(raw: str) -> RegistrationClass:
    """Reads only the registration text. Unclear cases go to review, because a wrong guess would change the universe."""
    text = " ".join(raw.split())
    lowered = text.lower()
    symbols = tuple(dict.fromkeys(hit[1] for hit in _SYMBOL.finditer(text)))
    ratio = _RATIO.search(text)
    parent = _PARENT.search(text)
    details = (
        symbols[0] if symbols else None,
        _listing_exchange(text),
        f"{ratio[1]} for {ratio[2]}" if ratio else None,
        parent[1].strip() if parent else None,
        symbols,
    )
    has_spin_word = bool(re.search(r"spin-?off|separation", lowered))
    has_pro_rata = bool(re.search(r"pro rata|distribut\w+ [^.]{0,120}(?:shares|common stock)", lowered))
    has_holders = bool(re.search(r"(?:holders|shareholders|stockholders) of", lowered))
    is_spin_off = has_spin_word and has_pro_rata and has_holders
    if re.search(r"(?:we are|we qualify as|qualify as) a foreign private issuer", lowered):
        return RegistrationClass("rejected_foreign", "foreign private issuer", *details)
    if re.search(r"closed-end fund|business development company", lowered) and not is_spin_off:
        return RegistrationClass("rejected_fund", "fund wording", *details)
    if re.search(r"holding company (?:reorganization|structure)", lowered) and not has_spin_word:
        return RegistrationClass("rejected_holding_reorganization", "holding company wording", *details)
    if is_spin_off:
        if re.search(r"initial public offering[^.]{0,200}(?:followed|prior to the distribution|before the distribution)", lowered):
            return RegistrationClass("review_ipo_then_distribution", "offering before distribution", *details)
        return RegistrationClass("spin_off", "spin wording, pro rata distribution, parent holders", *details)
    if has_pro_rata:
        return RegistrationClass("review_distribution_without_spin_wording", "distribution only", *details)
    return RegistrationClass("rejected_no_distribution", "no distribution to holders", *details)


def distribution_day(raw: str, completion_report: bool = False) -> pd.Timestamp | None:
    text = " ".join(raw.split())
    completed = _COMPLETED_ON.search(text)
    if completed:
        return pd.Timestamp(completed[1])
    for hit in _DISTRIBUTION_DAY.finditer(text):
        if "entered into" not in hit[2]:
            return pd.Timestamp(hit[1])
    earliest = _EARLIEST_EVENT.search(text) if completion_report else None
    return pd.Timestamp(earliest[1]) if earliest else None


@dataclass(frozen=True)
class InstrumentMatch:
    ticker: str
    exchange: str
    asset_type: str
    start: pd.Timestamp
    end: pd.Timestamp


def resolve_instrument(listing: pd.DataFrame, symbols: tuple[str, ...], day: pd.Timestamp) -> InstrumentMatch | None:
    """A ticker counts only when its start fits the event date, because symbols are reused and history moves on renames."""
    wanted = {name for symbol in symbols for name in (symbol.upper(), f"{symbol.upper()}Q")}
    rows = listing[listing["ticker"].str.upper().isin(wanted) & (listing["assetType"] != "Mutual Fund")]
    starts = pd.to_datetime(rows["startDate"], errors="coerce")
    fits = rows[
        (starts >= day - pd.Timedelta(days=LISTING_DAYS_BEFORE)) & (starts <= day + pd.Timedelta(days=LISTING_DAYS_AFTER))
    ]
    if fits.empty:
        return None
    row = fits.iloc[0]
    return InstrumentMatch(
        str(row["ticker"]), str(row["exchange"]), str(row["assetType"]), pd.Timestamp(row["startDate"]),
        pd.Timestamp(row["endDate"]),
    )


class TiingoBudget:
    """Stored on disk, because the free limits outlive one process and a long gate run resumes across days."""

    def __init__(self, path: Path, clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self._path = path
        self._clock = clock
        self._state: dict[str, Any] = (
            json.loads(path.read_text()) if path.exists() else {"month": "", "symbols": [], "bytes": 0, "requests": []}
        )

    def _save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(self._state))

    def spend(self, symbol: str) -> None:
        now = self._clock()
        month = now.strftime("%Y-%m")
        if self._state["month"] != month:
            self._state.update(month=month, symbols=[], bytes=0)
        stamps = [stamp for stamp in self._state["requests"] if now.timestamp() - stamp < 86_400.0]
        if len(stamps) >= REQUESTS_PER_DAY:
            raise BudgetExhausted("daily Tiingo request limit reached")
        if sum(now.timestamp() - stamp < 3_600.0 for stamp in stamps) >= REQUESTS_PER_HOUR:
            raise BudgetExhausted("hourly Tiingo request limit reached")
        if symbol not in self._state["symbols"] and len(self._state["symbols"]) >= SYMBOLS_PER_MONTH:
            raise BudgetExhausted("monthly Tiingo symbol limit reached")
        if self._state["bytes"] >= BYTES_PER_MONTH:
            raise BudgetExhausted("monthly Tiingo bandwidth limit reached")
        if symbol not in self._state["symbols"]:
            self._state["symbols"].append(symbol)
        self._state["requests"] = [*stamps, now.timestamp()]
        self._save()

    def add_bytes(self, size: int) -> None:
        self._state["bytes"] += size
        self._save()


class TiingoClient:
    def __init__(
        self,
        environment: Mapping[str, str],
        budget: TiingoBudget,
        control_tickers: frozenset[str] = frozenset(),
        transport: Transport = urllib_transport,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        token = environment.get(TIINGO_TOKEN_VARIABLE, "")
        if not token:
            raise ValueError(f"{TIINGO_TOKEN_VARIABLE} is not set")
        self._token = token
        self._headers = {"Authorization": f"Token {token}", "Content-Type": "application/json"}
        self._budget = budget
        self._controls = control_tickers
        self._transport = transport
        self._sleep = sleep

    def __repr__(self) -> str:
        return "TiingoClient(token hidden)"

    def _get(self, url: str, symbol: str) -> bytes | None:
        if self._token in url:
            raise ValueError("the address holds the token, so nothing was sent")
        for attempt in range(TIINGO_RETRIES + 1):
            self._budget.spend(symbol)
            answer = self._transport(url, self._headers)
            self._budget.add_bytes(len(answer.body))
            if answer.status == 200:
                return answer.body
            if answer.status == 404:
                return None
            if answer.status in (401, 403):
                raise TiingoAccessDenied(f"Tiingo refused {symbol} with {answer.status}")
            if answer.status == 429:
                raise TiingoRateLimited(f"Tiingo limited the account at {symbol}")
            if answer.status < 500:
                raise TiingoError(f"Tiingo answered {answer.status} for {symbol}")
            if attempt < TIINGO_RETRIES:
                self._sleep(2.0**attempt * 30.0)
        raise TiingoError(f"Tiingo kept failing for {symbol}")

    def metadata(self, ticker: str) -> dict[str, Any] | None:
        body = self._get(f"{TIINGO_BASE}/{ticker}", ticker)
        return None if body is None else dict(json.loads(body))

    def session_dates(self, ticker: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.DatetimeIndex | None:
        """Dates only. If the service sends price fields anyway, they are refused unread and the check stays open."""
        stop = min(end, PRICE_CUTOFF)
        url = f"{TIINGO_BASE}/{ticker}/prices?startDate={start:%Y-%m-%d}&endDate={stop:%Y-%m-%d}&columns=date&format=json"
        body = self._get(url, ticker)
        if body is None:
            return None
        rows = json.loads(body)
        if any(set(row) != {"date"} for row in rows):
            raise PriceFieldsReturned(f"Tiingo sent more than dates for {ticker}, nothing was kept")
        return pd.DatetimeIndex(pd.to_datetime([row["date"] for row in rows]).tz_localize(None))

    def control_prices(self, ticker: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame | None:
        """Capability check on frozen instruments outside the event list. Any other ticker is refused."""
        if ticker not in self._controls:
            raise PermissionError(f"{ticker} is not a control instrument")
        if end > PRICE_CUTOFF:
            raise ValueError("control prices stop at the last permitted day")
        url = f"{TIINGO_BASE}/{ticker}/prices?startDate={start:%Y-%m-%d}&endDate={end:%Y-%m-%d}&format=json"
        body = self._get(url, ticker)
        return None if body is None else pd.DataFrame(json.loads(body))


def assess_capabilities(controls: Mapping[str, pd.DataFrame | None]) -> dict[str, bool | None]:
    """Answers what the service delivers, from control instruments only. None means the control gave no data."""

    def has_data(name: str) -> pd.DataFrame | None:
        frame = controls.get(name)
        return None if frame is None or frame.empty else frame

    split = has_data("split")
    spin = has_data("spin_parent")
    delisted = has_data("delisted")
    raw_and_adjusted = None if split is None else {"close", "adjClose"} <= set(split.columns)
    split_seen = None if split is None else bool((split["splitFactor"] != 1.0).any())
    adjustment_differs = None if split is None else bool((split["close"] != split["adjClose"]).any())
    spin_seen = None if spin is None else bool((spin["splitFactor"] != 1.0).any() or (spin["divCash"] > 0.0).any())
    return {
        "original_and_adjusted_fields": raw_and_adjusted,
        "split_factor_present": split_seen,
        "adjusted_differs_from_original": adjustment_differs,
        "spin_off_shown_as_factor_or_cash": spin_seen,
        "delisted_history_served": None if delisted is None else True,
    }


def event_coverage(
    start: pd.Timestamp | None,
    end: pd.Timestamp | None,
    sessions: pd.DatetimeIndex | None,
    calendar: pd.DatetimeIndex,
    day: pd.Timestamp,
    exit_day: pd.Timestamp | None,
) -> dict[str, Any]:
    """Coverage from dates alone. A ticker in a list proves nothing until the sessions are there for the whole span."""
    if start is None or end is None:
        return {"priced": False, "exited_priced": False, "reason": "no metadata dates"}
    if not day - pd.Timedelta(days=LISTING_DAYS_BEFORE) <= start <= day + pd.Timedelta(days=LISTING_DAYS_AFTER):
        return {"priced": False, "exited_priced": False, "reason": "start does not fit the event"}
    if sessions is None or sessions.empty:
        return {"priced": False, "exited_priced": False, "reason": "no sessions delivered"}
    last = min(end, PRICE_CUTOFF)
    expected = calendar[(calendar >= day) & (calendar <= last)]
    share = len(sessions.intersection(expected)) / len(expected) if len(expected) else 0.0
    priced = share >= SESSION_SHARE_REQUIRED
    exited_priced = priced and exit_day is not None and (exit_day - end).days <= EXIT_TOLERANCE_DAYS
    reason = "" if priced else f"session share {share:.3f}"
    return {"priced": priced, "exited_priced": exited_priced, "reason": reason}


def document_sample(events: pd.DataFrame) -> pd.DataFrame:
    ordered = events.sort_values("cik").reset_index(drop=True)
    picks = np.random.default_rng(DOCUMENT_SEED).permutation(len(ordered))[:DOCUMENT_SAMPLE]
    return ordered.iloc[sorted(picks.tolist())].reset_index(drop=True)


def document_check(row: Mapping[Any, Any]) -> list[str]:
    """Symbol and date in the SEC papers against the instrument found. Differences are kept, not explained away."""
    differences = []
    symbols = {str(symbol).upper() for symbol in row["sec_symbols"]}
    if str(row["ticker"]).upper() not in symbols:
        differences.append(f"symbol {row['ticker']} not in SEC papers {sorted(symbols)}")
    start = row["vendor_start"]
    gap = None if pd.isna(start) else (pd.Timestamp(start) - pd.Timestamp(row["distribution_day"])).days
    if gap is None or not -LISTING_DAYS_BEFORE <= gap <= LISTING_DAYS_AFTER:
        differences.append(f"first vendor date {start} against distribution {row['distribution_day']}")
    return differences


@dataclass(frozen=True)
class GateResult:
    status: str
    coverage: CoverageGate
    documents_checked: int
    documents_matched: int
    unresolved_events: int


def evaluate_gate(events: pd.DataFrame, documents_checked: int, documents_matched: int, unresolved: int) -> GateResult:
    """The frozen criteria, on dates and identifiers. Price columns are an error, so returns cannot reach this function."""
    forbidden = EVENT_FORBIDDEN_COLUMNS & set(events.columns)
    if forbidden:
        raise ValueError(f"coverage input holds price columns: {sorted(forbidden)}")
    exited = events[events["exited"]]
    coverage = coverage_gate(len(events), int(events["priced"].sum()), len(exited), int(exited["exited_priced"].sum()))
    documents_passed = documents_checked >= DOCUMENT_SAMPLE and documents_matched >= DOCUMENT_MATCHES_REQUIRED
    if not (coverage.passed and documents_passed):
        status = "data_blocked"
    elif unresolved:
        status = "needs_review"
    else:
        status = "passed_stop_before_returns"
    return GateResult(status, coverage, documents_checked, documents_matched, unresolved)
