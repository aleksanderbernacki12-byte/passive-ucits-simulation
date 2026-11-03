"""Downloads ETF and T-bill history from public sources and records checksums."""

import hashlib
import json
import urllib.request
from pathlib import Path

import pandas as pd

from src.data import parse_chart

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TICKERS = ("SPY", "EFA", "URTH", "IEF", "GLD")
FIRST_SECOND = int(pd.Timestamp("2001-01-01", tz="UTC").timestamp())
LAST_SECOND = int(pd.Timestamp("2026-11-03", tz="UTC").timestamp())
CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?period1={first}&period2={last}&interval=1d&events=div%2Csplit"
RATE_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3"
USER_AGENT = "Mozilla/5.0"


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        body: bytes = response.read()
    return body


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    for ticker in TICKERS:
        url = CHART_URL.format(ticker=ticker, first=FIRST_SECOND, last=LAST_SECOND)
        parse_chart(json.loads(download(url))).to_csv(DATA_DIR / f"{ticker}.csv", index=False)
    (DATA_DIR / "DTB3.csv").write_bytes(download(RATE_URL))
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in sorted(DATA_DIR.glob("*.csv"))
    ]
    (DATA_DIR / "MANIFEST.sha256").write_text("".join(lines))


if __name__ == "__main__":
    main()
