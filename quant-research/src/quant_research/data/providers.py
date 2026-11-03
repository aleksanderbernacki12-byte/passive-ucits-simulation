"""Replaceable data sources. Strategies and the engine never see these, only snapshots."""

import json
import urllib.request
from collections.abc import Callable, Mapping
from typing import Any, Protocol

import pandas as pd

from quant_research.data.model import BAR_COLUMNS, InstrumentHistory

Downloader = Callable[[str], bytes]
USER_AGENT = "Mozilla/5.0"
YAHOO_URL = (
    "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    "?period1={first}&period2={last}&interval=1d&events=div%2Csplit"
)
RIKSBANK_URL = "https://api.riksbank.se/swea/v1/Observations/{series}/{first}/{last}"


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        body: bytes = response.read()
    return body


class PriceProvider(Protocol):
    name: str
    licence_note: str

    def history(self, ticker: str, first: pd.Timestamp, last: pd.Timestamp) -> InstrumentHistory: ...


class SeriesProvider(Protocol):
    name: str
    licence_note: str

    def series(self, series_id: str, first: pd.Timestamp, last: pd.Timestamp) -> pd.Series: ...


def _events(result: Mapping[str, Any], kind: str, value: Callable[[Mapping[str, Any]], float], zone: str) -> pd.Series:
    raw = result.get("events", {}).get(kind, {})
    if not raw:
        return pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    stamps = pd.to_datetime([entry["date"] for entry in raw.values()], unit="s", utc=True).tz_convert(zone)
    days = pd.DatetimeIndex(stamps.tz_localize(None).normalize())
    return pd.Series([value(entry) for entry in raw.values()], index=days, dtype=float).sort_index()


def parse_yahoo_chart(ticker: str, payload: Mapping[str, Any]) -> InstrumentHistory:
    results = payload.get("chart", {}).get("result")
    if not results:
        raise ValueError(f"no data for {ticker}")
    result = results[0]
    meta = result.get("meta", {})
    zone = str(meta.get("exchangeTimezoneName", "UTC"))
    quote = result["indicators"]["quote"][0]
    stamps = pd.to_datetime(result["timestamp"], unit="s", utc=True).tz_convert(zone)
    days = pd.DatetimeIndex(stamps.tz_localize(None).normalize(), name="date")
    bars = pd.DataFrame(
        {
            "open": pd.to_numeric(pd.Series(quote["open"], dtype=object), errors="coerce").to_numpy(float),
            "high": pd.to_numeric(pd.Series(quote["high"], dtype=object), errors="coerce").to_numpy(float),
            "low": pd.to_numeric(pd.Series(quote["low"], dtype=object), errors="coerce").to_numpy(float),
            "close": pd.to_numeric(pd.Series(quote["close"], dtype=object), errors="coerce").to_numpy(float),
            "adj_close": pd.to_numeric(
                pd.Series(result["indicators"]["adjclose"][0]["adjclose"], dtype=object), errors="coerce"
            ).to_numpy(float),
            "volume": pd.to_numeric(pd.Series(quote["volume"], dtype=object), errors="coerce").to_numpy(float),
        },
        index=days,
    )[list(BAR_COLUMNS)]
    return InstrumentHistory(
        ticker=ticker,
        currency=str(meta.get("currency", "")),
        bars=bars[bars["close"].notna()],
        dividends=_events(result, "dividends", lambda entry: float(entry["amount"]), zone),
        splits=_events(result, "splits", lambda entry: float(entry["numerator"]) / float(entry["denominator"]), zone),
    )


def parse_riksbank(rows: list[dict[str, Any]]) -> pd.Series:
    dates = pd.to_datetime([row["date"] for row in rows])
    if dates.has_duplicates:
        raise ValueError("duplicate dates in Riksbank series")
    return pd.Series([float(row["value"]) for row in rows], index=dates, dtype=float).sort_index()


class YahooChartProvider:
    name = "yahoo_chart"
    licence_note = (
        "Unofficial public endpoint without a data licence or uptime promise. "
        "Suitable for private research only; history can change between downloads."
    )

    def __init__(self, downloader: Downloader = download) -> None:
        self._download = downloader

    def history(self, ticker: str, first: pd.Timestamp, last: pd.Timestamp) -> InstrumentHistory:
        url = YAHOO_URL.format(ticker=ticker, first=int(first.timestamp()), last=int(last.timestamp()))
        return parse_yahoo_chart(ticker, json.loads(self._download(url)))


class RiksbankProvider:
    name = "riksbank_swea"
    licence_note = "Sveriges Riksbank open API. Check the current terms before redistributing."

    def __init__(self, downloader: Downloader = download) -> None:
        self._download = downloader

    def series(self, series_id: str, first: pd.Timestamp, last: pd.Timestamp) -> pd.Series:
        url = RIKSBANK_URL.format(series=series_id, first=first.strftime("%Y-%m-%d"), last=last.strftime("%Y-%m-%d"))
        return parse_riksbank(json.loads(self._download(url)))
