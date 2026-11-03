"""Downloads the Swedish bond fund from Yahoo and government bond yields from the Riksbank."""

import json

import pandas as pd

from src.data import parse_chart
from src.fetch_data import CHART_URL, DATA_DIR, FIRST_SECOND, LAST_SECOND, download
from src.fetch_sek_data import write_manifest

NETTO_DIR = DATA_DIR / "netto"
BOND_FUND = "XACT-OBLIGATION.ST"
YIELD_SERIES = {"SE2Y": "SEGVB2YC", "SE5Y": "SEGVB5YC", "SE10Y": "SEGVB10YC"}
RIKSBANK_URL = "https://api.riksbank.se/swea/v1/Observations/{series}/2004-01-01/2026-11-02"


def main() -> None:
    NETTO_DIR.mkdir(parents=True, exist_ok=True)
    url = CHART_URL.format(ticker=BOND_FUND, first=FIRST_SECOND, last=LAST_SECOND)
    parse_chart(json.loads(download(url))).to_csv(NETTO_DIR / f"{BOND_FUND}.csv", index=False)
    for name, series in YIELD_SERIES.items():
        rows = json.loads(download(RIKSBANK_URL.format(series=series)))
        pd.DataFrame(rows).to_csv(NETTO_DIR / f"{name}.csv", index=False)
    write_manifest(NETTO_DIR)


if __name__ == "__main__":
    main()
