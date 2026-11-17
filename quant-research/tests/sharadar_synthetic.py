"""Synthetic Sharadar-shaped tables for tests. Every licensed-looking file carries a recognisable marker.

The marker string is assembled at run time so that no committed file contains it literally."""

import os
import shutil
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

MARKER = "QR_SYNTHETIC_" + "LICENSED_MARKER"
ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class World:
    root: Path
    export: Path
    environment: dict[str, str]


def _prices(rng: np.random.Generator, days: pd.DatetimeIndex, ticker: str, first: int, last: int,
            dividends: list[tuple[int, float]], split_at: int | None) -> pd.DataFrame:
    span = days[first:last + 1]
    close = 20.0 * np.exp(np.cumsum(rng.normal(0.0, 0.02, len(span))))
    factor = np.ones(len(span))
    for position, amount in dividends:
        local = position - first
        if 0 < local < len(span):
            factor[:local] *= 1.0 - amount / close[local - 1]
    unadjusted = close.copy()
    if split_at is not None and first < split_at <= last:
        unadjusted[: split_at - first] *= 2.0
    return pd.DataFrame({"ticker": ticker, "date": span.strftime("%Y-%m-%d"), "open": close * (1.0 + rng.normal(0.0, 0.005, len(span))),
                         "high": close * 1.01, "low": close * 0.99, "close": close, "volume": rng.integers(10_000, 1_000_000, len(span)),
                         "closeadj": close * factor, "closeunadj": unadjusted, "lastupdated": "2026-11-01"})


def build_world(base: Path, *, securities: int = 60, events: int = 50) -> World:
    rng = np.random.default_rng(7)
    root = (base / "licensed").resolve()
    root.mkdir(mode=0o700)
    os.chmod(root, 0o700)
    for folder in ("sharadar", "inputs"):
        (root / folder).mkdir(mode=0o700)
    export = (base / "export").resolve()
    export.mkdir()
    days = pd.bdate_range("2008-10-01", "2011-06-30")
    tickers, prices, actions = [], [], []
    for number in range(securities):
        ticker = f"T{number:03d}"
        delisted = number % 6 == 0
        first, last = 0, (len(days) - 1 if not delisted else 300 + number)
        dividends = [(150 + number, 0.2), (400 + number, 0.25)] if number % 2 == 0 else []
        split_at = 250 + number if number % 10 == 3 else None
        prices.append(_prices(rng, days, ticker, first, last, dividends, split_at))
        for position, amount in dividends:
            if position <= last:
                actions.append({"date": days[position].strftime("%Y-%m-%d"), "action": "dividend", "ticker": ticker, "name": MARKER, "value": amount})
        if split_at is not None:
            actions.append({"date": days[split_at].strftime("%Y-%m-%d"), "action": "split", "ticker": ticker, "name": MARKER, "value": 2.0})
        if delisted:
            actions.append({"date": days[last].strftime("%Y-%m-%d"), "action": "delisted", "ticker": ticker, "name": MARKER, "value": 0.0})
        tickers.append({"table": "SEP", "permaticker": str(100000 + number), "ticker": ticker, "name": f"{MARKER} {ticker}",
                        "category": "Domestic Common Stock", "secfilings": f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={1000 + number:010d}",
                        "firstpricedate": days[first].strftime("%Y-%m-%d"), "lastpricedate": days[last].strftime("%Y-%m-%d"),
                        "isdelisted": "Y" if delisted else "N", "siccode": "2834" if number % 2 else "3571"})
    pd.DataFrame(tickers).to_csv(root / "sharadar" / "SHARADAR_TICKERS.csv", index=False)
    pd.concat(prices).to_csv(root / "sharadar" / "SHARADAR_SEP.csv", index=False)
    pd.DataFrame(actions).to_csv(root / "sharadar" / "SHARADAR_ACTIONS.csv", index=False)
    picks = rng.choice(securities, size=events)
    event_days = rng.choice(days[60:500], size=events)
    pd.DataFrame({"cik": [str(1000 + int(pick)) for pick in picks], "day": pd.DatetimeIndex(event_days).strftime("%Y-%m-%d")}).to_csv(
        root / "inputs" / "e12_events.csv", index=False)
    months = pd.period_range("2008-01", "2012-12", freq="M")
    factor_rows = "\n".join(f"{month.strftime('%Y%m')},{rng.normal(0.5, 4):.2f},{rng.normal(0, 2):.2f},{rng.normal(0, 2):.2f},0.01" for month in months)
    (root / "inputs" / "F-F_Research_Data_Factors.CSV").write_text(f"header text\n\n,Mkt-RF,SMB,HML,RF\n{factor_rows}\n\n Annual Factors\n")
    momentum_rows = "\n".join(f"{month.strftime('%Y%m')},{rng.normal(0.5, 3):.2f}" for month in months)
    (root / "inputs" / "F-F_Momentum_Factor.CSV").write_text(f"header\n\n,Mom\n{momentum_rows}\n\n Annual\n")
    shutil.copy(ROOT / "config" / "sharadar_gates.toml", root / "inputs" / "sharadar_gates.toml")
    return World(root, export, {"QR_LICENSED_ROOT": str(root)})
