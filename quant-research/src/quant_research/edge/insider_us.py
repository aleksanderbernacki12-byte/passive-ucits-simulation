"""E12: open-market purchases and clusters from the SEC insider data sets. Holds no price and no return."""

import io
import re
import zipfile
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any
from xml.etree import ElementTree

import pandas as pd

REQUIRED_COLUMNS = {
    "SUBMISSION": ("ACCESSION_NUMBER", "FILING_DATE", "DATE_OF_ORIG_SUB", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERNAME", "ISSUERTRADINGSYMBOL"),
    "REPORTINGOWNER": ("ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP"),
    "NONDERIV_TRANS": (
        "ACCESSION_NUMBER", "NONDERIV_TRANS_SK", "SECURITY_TITLE", "TRANS_DATE", "TRANS_CODE", "EQUITY_SWAP_INVOLVED",
        "TRANS_SHARES", "TRANS_PRICEPERSHARE", "TRANS_ACQUIRED_DISP_CD", "DIRECT_INDIRECT_OWNERSHIP",
    ),
    "FOOTNOTES": ("ACCESSION_NUMBER", "FOOTNOTE_ID", "FOOTNOTE_TXT"),
}
DATE_FORMAT = "%d-%b-%Y"
_FOOTNOTE_ID = re.compile(r"F\d+")


@dataclass(frozen=True)
class QuarterTables:
    submission: pd.DataFrame
    owner: pd.DataFrame
    trans: pd.DataFrame
    footnotes: pd.DataFrame


def _records(frame: pd.DataFrame) -> list[Any]:
    return list(frame.itertuples())


def _read_table(raw: bytes, name: str) -> pd.DataFrame:
    frame = pd.read_csv(io.BytesIO(raw), sep="\t", dtype=str, keep_default_na=False, quoting=3, encoding="latin-1")
    missing = [column for column in REQUIRED_COLUMNS[name] if column not in frame.columns]
    if missing:
        raise ValueError(f"{name} lacks {missing}: the format changed, so nothing was guessed")
    return frame


def read_tables(files: Mapping[str, bytes]) -> QuarterTables:
    return QuarterTables(
        _read_table(files["SUBMISSION"], "SUBMISSION"),
        _read_table(files["REPORTINGOWNER"], "REPORTINGOWNER"),
        _read_table(files["NONDERIV_TRANS"], "NONDERIV_TRANS"),
        _read_table(files["FOOTNOTES"], "FOOTNOTES"),
    )


def read_quarter_zip(raw: bytes) -> QuarterTables:
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        return read_tables({name: archive.read(f"{name}.tsv") for name in REQUIRED_COLUMNS})


def _footnote_text(trans: pd.DataFrame, footnotes: pd.DataFrame) -> pd.Series:
    """Every footnote of a row, joined. Ids are read from all the row's *_FN columns because they are comma lists."""
    columns = [column for column in trans.columns if column.endswith("_FN")]
    if trans.empty or not columns:
        return pd.Series("", index=trans.index, dtype=str)
    lookup = {
        (row.ACCESSION_NUMBER, row.FOOTNOTE_ID): row.FOOTNOTE_TXT
        for row in _records(footnotes[footnotes["ACCESSION_NUMBER"].isin(set(trans["ACCESSION_NUMBER"]))])
    }
    texts = []
    for accession, ids in zip(trans["ACCESSION_NUMBER"], trans[columns].astype(str).agg(" ".join, axis=1), strict=True):
        found = {match for match in _FOOTNOTE_ID.findall(ids)}
        texts.append(" ".join(lookup.get((accession, footnote), "") for footnote in sorted(found)).lower())
    return pd.Series(texts, index=trans.index, dtype=str)


def open_market_purchases(tables: QuarterTables, rules: Mapping[str, Any]) -> tuple[pd.DataFrame, dict[str, int]]:
    """One row per reported transaction, never per owner, so a joint filing cannot multiply a trade."""
    steps: dict[str, int] = {"all_transactions": len(tables.trans)}
    rows = tables.trans[tables.trans["TRANS_CODE"] == rules["transaction_code"]]
    steps["code_p"] = len(rows)
    rows = rows.merge(tables.submission, on="ACCESSION_NUMBER", how="left", validate="many_to_one")
    rows = rows[rows["DOCUMENT_TYPE"].isin(rules["forms"])]
    steps["form_4_or_amendment"] = len(rows)
    rows = rows[(rows["TRANS_ACQUIRED_DISP_CD"] == rules["acquired_code"]) & ~rows["EQUITY_SWAP_INVOLVED"].isin(["1", "true"])]
    shares = pd.to_numeric(rows["TRANS_SHARES"], errors="coerce")
    price = pd.to_numeric(rows["TRANS_PRICEPERSHARE"], errors="coerce")
    rows = rows.assign(shares=shares, price=price)
    rows = rows[(rows["shares"] > 0) & (rows["price"] > float(rules["minimum_price"]))]
    steps["acquired_with_price"] = len(rows)
    title = rows["SECURITY_TITLE"].str.lower()
    rows = rows[title.str.contains(rules["equity_title"], regex=True) & ~title.str.contains(rules["excluded_title"], regex=True)]
    steps["common_equity"] = len(rows)
    rows = rows.assign(footnote_text=_footnote_text(rows, tables.footnotes))
    rows = rows[~rows["footnote_text"].str.contains(rules["excluded_footnotes"], regex=True)]
    steps["no_plan_or_offering_footnote"] = len(rows)
    owners = tables.owner.assign(counted=tables.owner["RPTOWNER_RELATIONSHIP"].str.contains("|".join(rules["counted_roles"])))
    qualified = owners[owners["counted"]].groupby("ACCESSION_NUMBER")
    joined = pd.DataFrame(
        {
            "owners": qualified["RPTOWNERCIK"].agg(lambda values: " ".join(sorted(set(values)))),
            "all_owners": owners[owners["ACCESSION_NUMBER"].isin(set(rows["ACCESSION_NUMBER"]))]
            .groupby("ACCESSION_NUMBER")["RPTOWNERCIK"]
            .agg(lambda values: " ".join(sorted(set(values)))),
            "roles": qualified["RPTOWNER_RELATIONSHIP"].agg(lambda values: ",".join(sorted(set(values)))),
        }
    )
    rows = rows.merge(joined, left_on="ACCESSION_NUMBER", right_index=True, how="inner")
    rows = rows[rows["owners"].notna()]
    steps["officer_or_director"] = len(rows)
    symbol = rows["ISSUERTRADINGSYMBOL"].str.strip().str.upper()
    rows = rows.assign(symbol=symbol)
    rows = rows[~rows["symbol"].isin(rules["invalid_symbols"])]
    steps["usable_symbol"] = len(rows)
    result = pd.DataFrame(
        {
            "accession": rows["ACCESSION_NUMBER"],
            "row": rows["NONDERIV_TRANS_SK"],
            "issuer_cik": rows["ISSUERCIK"].str.lstrip("0"),
            "issuer_name": rows["ISSUERNAME"],
            "symbol": rows["symbol"],
            "document": rows["DOCUMENT_TYPE"],
            "filed": pd.to_datetime(rows["FILING_DATE"], format=DATE_FORMAT, errors="coerce"),
            "original_filing": pd.to_datetime(rows["DATE_OF_ORIG_SUB"], format=DATE_FORMAT, errors="coerce"),
            "trade_date": pd.to_datetime(rows["TRANS_DATE"], format=DATE_FORMAT, errors="coerce"),
            "shares": rows["shares"],
            "price": rows["price"],
            "direct": rows["DIRECT_INDIRECT_OWNERSHIP"],
            "owners": rows["owners"],
            "all_owners": rows["all_owners"],
            "roles": rows["roles"],
        }
    )
    return result.dropna(subset=["filed", "trade_date"]).reset_index(drop=True), steps


def first_reports(purchases: pd.DataFrame) -> pd.DataFrame:
    """A trade counts from the first filing that showed it. A refiled row, in any later quarter, adds nothing."""
    ordered = purchases.sort_values(["filed", "accession", "row"], kind="stable")
    return ordered.drop_duplicates(["issuer_cik", "owners", "trade_date", "shares", "price"]).reset_index(drop=True)


class _Decisions:
    """Owners who filed together or reported an identical trade are treated as one decision, as known on the day."""

    def __init__(self) -> None:
        self._parent: dict[str, str] = {}
        self._trades: dict[tuple[pd.Timestamp, float, float], str] = {}

    def find(self, owner: str) -> str:
        self._parent.setdefault(owner, owner)
        while self._parent[owner] != owner:
            self._parent[owner] = self._parent[self._parent[owner]]
            owner = self._parent[owner]
        return owner

    def add_row(self, owners: Iterable[str], trade: tuple[pd.Timestamp, float, float]) -> None:
        names = list(owners)
        for other in names[1:]:
            self._parent[self.find(other)] = self.find(names[0])
        earlier = self._trades.setdefault(trade, names[0])
        self._parent[self.find(names[0])] = self.find(earlier)


def cluster_signals(purchases: pd.DataFrame, window_days: int, minimum_decisions: int, cooldown_days: int) -> pd.DataFrame:
    """Runs filing day by filing day, so a later filing cannot change what an earlier signal knew."""
    rows: list[dict[str, Any]] = []
    window = pd.Timedelta(days=window_days)
    cooldown = pd.Timedelta(days=cooldown_days)
    for issuer, group in first_reports(purchases).groupby("issuer_cik", sort=False):
        decisions = _Decisions()
        seen: list[Any] = []
        last_signal: pd.Timestamp | None = None
        for day, today in group.groupby("filed", sort=True):
            for row in _records(today):
                decisions.add_row(row.owners.split(), (row.trade_date, row.shares, row.price))
                seen.append(row)
            day_stamp = pd.Timestamp(str(day))
            recent = [row for row in seen if day_stamp - window <= row.trade_date <= day_stamp]
            groups = {decisions.find(row.owners.split()[0]) for row in recent}
            if len(groups) < minimum_decisions or (last_signal is not None and day_stamp - last_signal <= cooldown):
                continue
            last_signal = day_stamp
            prices = {(row.trade_date, row.price) for row in recent}
            rows.append(
                {
                    "issuer_cik": issuer,
                    "issuer_name": recent[-1].issuer_name,
                    "symbol": recent[-1].symbol,
                    "signal_day": day_stamp,
                    "trigger_accession": recent[-1].accession,
                    "decisions": len(groups),
                    "owners": len({owner for row in recent for owner in row.owners.split()}),
                    "dollars": float(sum(row.shares * row.price for row in recent)),
                    "last_price": float(recent[-1].price),
                    "same_day_same_price": len(prices) == 1,
                    "both_roles": any("Officer" in row.roles for row in recent) and any("Director" in row.roles for row in recent),
                    "largest_lag_days": max((row.filed - row.trade_date).days for row in recent),
                }
            )
    return pd.DataFrame(rows)


def normalise_symbol(symbol: str) -> str:
    """Filers type symbols freely: '(CHFC)', 'NYSE: ABC', 'PBCE.OB'. A class suffix such as BRK.A stays as BRK-A."""
    text = symbol.strip().upper().strip("()")
    text = re.sub(r"^(NYSE|NASDAQ|AMEX|OTC|OTCBB|NYSE MKT|NYSE AMERICAN)\s*[:\-]\s*", "", text)
    text = re.sub(r"\.(OB|PK|OTC|QB|QX)$", "", text)
    return text.replace(".", "-").replace("/", "-").strip()


def routine_issuers(events: pd.DataFrame, earlier_years: int = 3, minimum_years: int = 2) -> pd.Series:
    """True when the issuer signalled in this calendar month in enough earlier years. Uses only what was known then."""
    flags = []
    seen: dict[str, set[tuple[int, int]]] = {}
    ordered = events.sort_values("signal_day")
    for issuer, day in zip(ordered["issuer_cik"], ordered["signal_day"], strict=True):
        past = seen.setdefault(str(issuer), set())
        years = {(day.year - lag, day.month) for lag in range(1, earlier_years + 1)}
        flags.append(len(years & past) >= minimum_years)
        past.add((day.year, day.month))
    return pd.Series(flags, index=ordered.index, dtype=bool).reindex(events.index)


def prices_agree(bulk_price: float, original_price: float) -> bool:
    """The flat file holds two decimals and the filing may hold more, so a rounding difference is not a mismatch."""
    return abs(bulk_price - original_price) <= 0.00501


def earliest_order_day(signal_day: pd.Timestamp, sessions: pd.DatetimeIndex) -> pd.Timestamp | None:
    """The first open after the filing date. Safe without the clock time, because a late filing keeps or moves its date forward."""
    later = sessions[sessions > signal_day]
    return None if len(later) == 0 else pd.Timestamp(later[0])


def _text(node: ElementTree.Element | None, path: str) -> str:
    found = None if node is None else node.find(path)
    return "" if found is None or found.text is None else found.text.strip()


@dataclass(frozen=True)
class OriginalFiling:
    accession: str
    form: str
    filed: pd.Timestamp
    accepted: pd.Timestamp | None
    issuer_cik: str
    symbol: str
    owners: tuple[str, ...]
    trades: tuple[tuple[str, str, float, float, str], ...]


def parse_original_filing(raw: str) -> OriginalFiling:
    """Reads the SEC header and the ownership XML in the complete submission text file, the source of the bulk rows."""
    accession = re.search(r"ACCESSION NUMBER:\s*(\S+)", raw)
    form = re.search(r"CONFORMED SUBMISSION TYPE:\s*(\S+)", raw)
    filed = re.search(r"FILED AS OF DATE:\s*(\d{8})", raw)
    accepted = re.search(r"ACCEPTANCE-DATETIME>(\d{14})", raw)
    body = re.search(r"<ownershipDocument>.*</ownershipDocument>", raw, re.DOTALL)
    if accession is None or form is None or filed is None or body is None:
        raise ValueError("not a complete ownership submission")
    root = ElementTree.fromstring(body.group(0))
    trades = []
    for row in root.findall(".//nonDerivativeTransaction"):
        trades.append(
            (
                _text(row, "transactionDate/value")[:10],
                _text(row, "transactionCoding/transactionCode"),
                float(_text(row, "transactionAmounts/transactionShares/value") or 0.0),
                float(_text(row, "transactionAmounts/transactionPricePerShare/value") or 0.0),
                _text(row, "ownershipNature/directOrIndirectOwnership/value"),
            )
        )
    return OriginalFiling(
        accession=accession.group(1),
        form=form.group(1),
        filed=pd.Timestamp(filed.group(1)),
        accepted=None if accepted is None else pd.Timestamp(accepted.group(1)),
        issuer_cik=_text(root, "issuer/issuerCik").lstrip("0"),
        symbol=_text(root, "issuer/issuerTradingSymbol").upper(),
        owners=tuple(sorted(_text(owner, "reportingOwnerId/rptOwnerCik").zfill(10) for owner in root.findall("reportingOwner"))),
        trades=tuple(sorted(trades)),
    )


def timing_class(accepted: pd.Timestamp) -> str:
    """Times are Eastern. Tells whether the next regular open is the same or the following calendar day."""
    minutes = accepted.hour * 60 + accepted.minute
    if minutes < 9 * 60 + 30:
        return "before_open"
    if minutes < 16 * 60:
        return "during_session"
    if minutes < 17 * 60 + 30:
        return "after_close_before_530"
    if minutes < 22 * 60:
        return "after_530_before_10"
    return "after_10pm"
