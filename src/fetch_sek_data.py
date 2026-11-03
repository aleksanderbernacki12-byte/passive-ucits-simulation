"""Downloads UCITS fund prices from Yahoo and exchange and T-bill rates from the Riksbank."""

import hashlib
import json
from pathlib import Path

import pandas as pd

from src.data import parse_chart
from src.fetch_data import CHART_URL, DATA_DIR, FIRST_SECOND, LAST_SECOND, download

UCITS_DIR = DATA_DIR / "ucits"
FUNDS = ("IQQW.DE", "EXHA.DE", "PHAU.L", "IWDA.AS", "EUNH.DE", "4GLD.DE")
RIKSBANK_SERIES = {"USDSEK": "SEKUSDPMI", "EURSEK": "SEKEURPMI", "SSVX3M": "SETB3MBENCH"}
RIKSBANK_URL = "https://api.riksbank.se/swea/v1/Observations/{series}/2004-01-01/2026-11-02"


def write_manifest(directory: Path) -> None:
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in sorted(directory.glob("*.csv"))
    ]
    (directory / "MANIFEST.sha256").write_text("".join(lines))


def main() -> None:
    UCITS_DIR.mkdir(parents=True, exist_ok=True)
    for ticker in FUNDS:
        url = CHART_URL.format(ticker=ticker, first=FIRST_SECOND, last=LAST_SECOND)
        parse_chart(json.loads(download(url))).to_csv(UCITS_DIR / f"{ticker}.csv", index=False)
    for name, series in RIKSBANK_SERIES.items():
        rows = json.loads(download(RIKSBANK_URL.format(series=series)))
        pd.DataFrame(rows).to_csv(UCITS_DIR / f"{name}.csv", index=False)
    write_manifest(UCITS_DIR)


if __name__ == "__main__":
    main()
