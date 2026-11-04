"""E4 point-in-time rules for FI's PDMR register. Today's status is never a filter: that would look ahead."""

import hashlib
import io

import pandas as pd

from quant_research.edge.dual_class import CostScenario, LegMarket, entry_exit_cost

EXPORT_ROW_LIMIT = 1000
ROUTINE_YEARS = 3
MARKET_OPEN_HOUR = 9
OFF_MARKET_VENUE = "Utanför handelsplats"
REGISTER_DELIVERY_COLUMNS = (
    "record_id", "published", "trade_date", "issuer_key", "person_key", "isin", "nature", "first_report", "correction",
    "corrects_record_id", "volume", "price", "currency", "venue",
)
PRICE_DELIVERY_COLUMNS = (
    "isin", "session", "open_raw", "close_raw", "volume", "adjustment_factor", "listing_status", "terminal_value",
)


def normalise_export(text: str, salt: str) -> pd.DataFrame:
    """Parses one export and replaces names with a salted key, so derived data holds no names."""
    raw = pd.read_csv(io.StringIO(text), sep=";", dtype=str, keep_default_na=False, index_col=False)
    volume = pd.to_numeric(raw["Volym"].str.replace(",", ".", regex=False), errors="coerce")
    price = pd.to_numeric(raw["Pris"].str.replace(",", ".", regex=False), errors="coerce")
    names = raw["Person i ledande ställning"].str.strip().str.casefold()
    return pd.DataFrame(
        {
            "published": pd.to_datetime(raw["Publiceringsdatum"]),
            "trade_date": pd.to_datetime(raw["Transaktionsdatum"], errors="coerce"),
            "issuer_key": raw["LEI-kod"].where(raw["LEI-kod"] != "", raw["Emittent"]),
            "person_key": [hashlib.sha256(f"{salt}|{name}".encode()).hexdigest()[:16] for name in names],
            "role": raw["Befattning"].str.replace("\xa0", " ", regex=False),
            "associate": raw["Närstående"] == "Ja",
            "correction": raw["Korrigering"] == "Ja",
            "first_report": raw["Är förstagångsrapportering"] == "Ja",
            "program": raw["Är kopplad till aktieprogram"] == "Ja",
            "nature": raw["Karaktär"],
            "kind": raw["Instrumenttyp"],
            "isin": raw["ISIN"],
            "volume": volume,
            "unit": raw["Volymsenhet"],
            "price": price,
            "currency": raw["Valuta"],
            "venue": raw["Handelsplats"],
            "status": raw["Status"],
            "value_sek": volume * price,
        }
    )


def is_truncated(export: pd.DataFrame) -> bool:
    return len(export) >= EXPORT_ROW_LIMIT


def known_at(filings: pd.DataFrame, moment: pd.Timestamp) -> pd.DataFrame:
    return filings[filings["published"] <= moment]


def qualifying_purchases(filings: pd.DataFrame) -> pd.DataFrame:
    """Own-decision market purchases as first reported. Status is left out on purpose: it is known only today.

    The instrument type is blank in the sampled filings of 2016 and 2017, so those rows stay but are flagged.
    """
    keep = (
        (filings["nature"] == "Förvärv")
        & filings["kind"].isin(["Aktie", ""])
        & filings["first_report"]
        & ~filings["program"]
        & (filings["venue"] != OFF_MARKET_VENUE)
        & (filings["unit"] == "Antal")
        & (filings["currency"] == "SEK")
        & (filings["price"] > 0.0)
    )
    return filings[keep].assign(instrument_unverified=lambda rows: rows["kind"] == "")


def collapse_events(purchases: pd.DataFrame) -> pd.DataFrame:
    """One event per person, instrument and trade day. Exact refilings of a tranche count once."""
    tranches = purchases.drop_duplicates(["issuer_key", "person_key", "isin", "trade_date", "volume", "price"])
    grouped = tranches.groupby(["issuer_key", "person_key", "isin", "trade_date"], as_index=False)
    return grouped.agg(published=("published", "min"), value_sek=("value_sek", "sum"), role=("role", "first"))


def cluster_signals(events: pd.DataFrame, window_days: int, minimum_people: int) -> pd.DataFrame:
    """A cluster counts from the moment enough different people are public, and each issuer signals once per window."""
    rows: list[dict[str, object]] = []
    for issuer, group in events.sort_values("published").groupby("issuer_key"):
        last_signal: pd.Timestamp | None = None
        for position in range(len(group)):
            current = group.iloc[position]
            start = current["trade_date"] - pd.Timedelta(days=window_days)
            seen = group.iloc[: position + 1]
            inside = seen[seen["trade_date"] >= start]
            if inside["person_key"].nunique() < minimum_people:
                continue
            moment = current["published"]
            if last_signal is not None and moment - last_signal <= pd.Timedelta(days=window_days):
                continue
            rows.append({"issuer_key": issuer, "signal_time": moment, "people": inside["person_key"].nunique()})
            last_signal = moment
    return pd.DataFrame(rows, columns=["issuer_key", "signal_time", "people"])


def first_session_after(published: pd.Timestamp) -> pd.Timestamp:
    """Weekdays only: holidays need a real calendar, which a test must add. Before the open counts as that day."""
    day = published.normalize()
    if published.hour >= MARKET_OPEN_HOUR or day.weekday() >= 5:
        day += pd.Timedelta(days=1)
    while day.weekday() >= 5:
        day += pd.Timedelta(days=1)
    return day


def routine_class(history: pd.DataFrame, person_key: str, trade_day: pd.Timestamp) -> str:
    """Cohen, Malloy and Pomorski: decided at the start of the year on what had been published by then."""
    year = trade_day.year
    known = history[(history["person_key"] == person_key) & (history["published"] < pd.Timestamp(year, 1, 1))]
    prior = [year - lag for lag in range(1, ROUTINE_YEARS + 1)]
    if not all((known["trade_date"].dt.year == past).any() for past in prior):
        return "unclassified"
    same_month = known[known["trade_date"].dt.month == trade_day.month]
    if all((same_month["trade_date"].dt.year == past).any() for past in prior):
        return "routine"
    return "opportunistic"


def required_excess(
    order: float, trades_per_year: float, market: LegMarket, scenario: CostScenario, annual_hurdle: float
) -> float:
    """Gross excess a trade must earn against its benchmark to cover the round trip and the yearly hurdle in kronor."""
    if trades_per_year <= 0.0:
        raise ValueError("a strategy without trades cannot clear a hurdle")
    return entry_exit_cost(order, market, scenario) + annual_hurdle / (trades_per_year * order)


def validate_register_delivery(filings: pd.DataFrame) -> list[str]:
    """Checks a full register before use. It reports gaps and never fills them, since a guessed row would look real."""
    missing = [column for column in REGISTER_DELIVERY_COLUMNS if column not in filings.columns]
    if missing:
        return [f"missing column {column}" for column in missing]
    issues: list[str] = []
    if len(filings) == EXPORT_ROW_LIMIT:
        issues.append(f"row count equals the export cap of {EXPORT_ROW_LIMIT}")
    duplicates = int(filings["record_id"].duplicated().sum())
    if duplicates:
        issues.append(f"{duplicates} duplicate record ids")
    if (filings["published"] == filings["published"].dt.normalize()).all():
        issues.append("publication times carry no clock time")
    early = int((filings["published"].dt.normalize() < filings["trade_date"]).sum())
    if early:
        issues.append(f"{early} rows are published before their trade date")
    originals = filings.drop_duplicates("record_id").set_index("record_id")["published"]
    corrections = filings[filings["correction"]]
    original_times = corrections["corrects_record_id"].map(originals)
    orphans = int(original_times.isna().sum())
    if orphans:
        issues.append(f"{orphans} corrections point to no delivered original")
    not_later = int((corrections["published"] <= original_times).sum())
    if not_later:
        issues.append(f"{not_later} corrections are not published after their original")
    return issues


def validate_price_delivery(prices: pd.DataFrame, purchased_instruments: set[str]) -> list[str]:
    """A price set without delisted shares fails outright: those are the outcomes a survivor sample hides."""
    missing = [column for column in PRICE_DELIVERY_COLUMNS if column not in prices.columns]
    if missing:
        return [f"missing column {column}" for column in missing]
    issues: list[str] = []
    absent = len(purchased_instruments - set(prices["isin"]))
    if absent:
        issues.append(f"{absent} instruments have no prices")
    delisted = prices[prices["listing_status"].str.startswith("delisted")]
    if delisted.empty:
        issues.append("no delisted instruments, so survivors only")
    unresolved = int(delisted.groupby("isin")["terminal_value"].max().isna().sum())
    if unresolved:
        issues.append(f"{unresolved} delisted instruments lack a terminal value")
    duplicates = int(prices.duplicated(["isin", "session"]).sum())
    if duplicates:
        issues.append(f"{duplicates} duplicate instrument sessions")
    non_positive = int(((prices["open_raw"] <= 0.0) | (prices["close_raw"] <= 0.0)).sum())
    if non_positive:
        issues.append(f"{non_positive} rows with a non-positive raw price")
    return issues
