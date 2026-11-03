"""Loads adjusted closes and the T-bill rate, and builds the long world equity series."""

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

US_EQUITY_WEIGHT = 0.60
INTERNATIONAL_EQUITY_WEIGHT = 0.40
NEW_YORK = "America/New_York"
MAX_RATE_AGE_DAYS = 7


def parse_chart(payload: dict[str, Any]) -> pd.DataFrame:
    """Yahoo chart JSON to date, total-return adjusted close and volume."""
    result = payload["chart"]["result"][0]
    raw = pd.DataFrame(
        {
            "timestamp": result["timestamp"],
            "close": result["indicators"]["adjclose"][0]["adjclose"],
            "volume": result["indicators"]["quote"][0]["volume"],
        }
    ).dropna()
    times = pd.to_datetime(raw["timestamp"], unit="s", utc=True).dt.tz_convert(NEW_YORK)
    return pd.DataFrame(
        {"date": times.dt.strftime("%Y-%m-%d"), "close": raw["close"].astype(float), "volume": raw["volume"].astype(float)}
    ).reset_index(drop=True)


def parse_rates(raw: pd.DataFrame, calendar: pd.DatetimeIndex) -> pd.Series:
    """FRED DTB3 in percent to an annual fraction per trading day, filled forward only."""
    values = pd.Series(
        pd.to_numeric(raw["DTB3"], errors="coerce").to_numpy(float) / 100.0,
        index=pd.to_datetime(raw["observation_date"]),
    ).dropna()
    return values.reindex(values.index.union(calendar)).ffill().reindex(calendar)


def clean_closes(raw: pd.DataFrame) -> pd.Series:
    """A day with an invalid price or no volume has no usable price."""
    closes = raw["close"].to_numpy(float)
    volumes = raw["volume"].to_numpy(float)
    valid = np.isfinite(closes) & (closes > 0.0) & (volumes > 0.0)
    return pd.Series(np.where(valid, closes, np.nan), index=raw.index)


def load_closes(path: Path) -> pd.Series:
    raw = pd.read_csv(path)
    dates = pd.to_datetime(raw["date"])
    if dates.duplicated().any():
        raise ValueError(f"{path.name} has duplicate dates")
    return clean_closes(raw.set_index(dates).sort_index())


def load_ucits_close(path: Path) -> pd.Series:
    """Yahoo's volume field is empty for all of 2008 on European funds, so it cannot judge a price."""
    raw = pd.read_csv(path)
    dates = pd.to_datetime(raw["date"])
    if dates.duplicated().any():
        raise ValueError(f"{path.name} has duplicate dates")
    closes = raw["close"].to_numpy(float)
    valid = np.isfinite(closes) & (closes > 0.0)
    return pd.Series(np.where(valid, closes, np.nan), index=dates).sort_index()


def load_riksbank(path: Path) -> pd.Series:
    raw = pd.read_csv(path)
    dates = pd.to_datetime(raw["date"])
    if dates.duplicated().any():
        raise ValueError(f"{path.name} has duplicate dates")
    return pd.Series(raw["value"].to_numpy(float), index=dates).sort_index()


def to_sek(price: pd.Series, rate: pd.Series) -> pd.Series:
    """Price times the latest known SEK rate. A rate older than a week counts as missing."""
    calendar = pd.date_range(min(price.index[0], rate.index[0]), max(price.index[-1], rate.index[-1]))
    filled = rate.dropna().reindex(calendar).ffill(limit=MAX_RATE_AGE_DAYS)
    return price * filled.reindex(price.index)


def common_days(prices: pd.DataFrame) -> pd.DataFrame:
    """Only days when every market has a price, so year-end trades happen when all are open."""
    return prices.dropna()


def stitch_equity(united_states: pd.Series, international: pd.Series, world: pd.Series) -> pd.Series:
    """A fixed 60/40 mix, rebalanced daily, until the world fund starts, then the fund's returns."""
    index = united_states.index.union(international.index).union(world.index)
    first = united_states.reindex(index).to_numpy(float)
    second = international.reindex(index).to_numpy(float)
    fund = world.reindex(index).to_numpy(float)
    priced = np.flatnonzero(~np.isnan(fund))
    fund_start = int(priced[0]) if len(priced) else len(index)

    levels = np.full(len(index), np.nan)
    level = 100.0
    previous: int | None = None
    for row in range(len(index)):
        use_fund = row >= fund_start
        if use_fund:
            if np.isnan(fund[row]):
                continue
            if previous is not None and row > fund_start:
                level *= fund[row] / fund[previous]
        else:
            if np.isnan(first[row]) or np.isnan(second[row]):
                continue
            if previous is not None:
                level *= (
                    US_EQUITY_WEIGHT * first[row] / first[previous]
                    + INTERNATIONAL_EQUITY_WEIGHT * second[row] / second[previous]
                )
        levels[row] = level
        previous = row
    return pd.Series(levels, index=index)
