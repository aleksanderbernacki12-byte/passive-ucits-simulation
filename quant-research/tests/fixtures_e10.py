"""Hand-written responses. Field names follow SEC and Tiingo pages where they exist, and memory otherwise."""

import json
from collections.abc import Mapping

import pandas as pd

from quant_research.edge.e10_sources import Response

SPIN_TEXT = """Information Statement. Newco, Inc. is being separated from Parent Corp. The spin-off will be a pro rata
distribution of shares of Newco common stock to holders of Parent Corp common stock: one share of Newco common stock
for every two shares of Parent common stock. We intend to list on the New York Stock Exchange under the symbol "NEWC"."""
EIGHT_K_TEXT = "Item 2.01. Parent Corp completed the distribution of Newco to its holders on April 3, 2017."


def letter_symbol(number: int) -> str:
    return "N" + chr(65 + number // 26 // 26) + chr(65 + number // 26 % 26) + chr(65 + number % 26)


def symbol_number(symbol: str) -> int:
    return (ord(symbol[1]) - 65) * 676 + (ord(symbol[2]) - 65) * 26 + ord(symbol[3]) - 65


def submissions(
    cik: str, tickers: list[str], forms: list[tuple[str, str]], items: list[str] | None = None
) -> dict[str, object]:
    return {
        "cik": cik,
        "name": f"COMPANY {cik}",
        "tickers": tickers,
        "exchanges": ["NYSE"] * len(tickers),
        "formerNames": [{"name": "OLD NAME", "from": "2015-01-01", "to": "2016-01-01"}],
        "filings": {
            "recent": {
                "accessionNumber": [f"0000-17-{index:06d}" for index in range(len(forms))],
                "filingDate": [day for _, day in forms],
                "form": [form for form, _ in forms],
                "items": items if items is not None else ["2.01" if form == "8-K" else "" for form, _ in forms],
                "primaryDocument": [f"doc{index}.htm" for index in range(len(forms))],
            },
            "files": [],
        },
    }


class FakeNet:
    """Answers both services for a list of companies and records every address, so tests can prove what was asked."""

    def __init__(self, companies: int, exit_every: int = 5, tiingo_exit_ok: bool = True) -> None:
        self.calls: list[str] = []
        self.companies = companies
        self.exit_every = exit_every
        self.tiingo_exit_ok = tiingo_exit_ok

    def _cik(self, number: int) -> str:
        return str(1_000_000 + number)

    def _exits(self, number: int) -> bool:
        return number % self.exit_every == 0

    def index(self) -> str:
        rows = [
            f"10-12B      COMPANY {self._cik(n):<50}{self._cik(n):<12}2016-11-01  edgar/data/{self._cik(n)}/0000000000-16-000001.txt"
            for n in range(self.companies)
        ]
        return "\n".join(rows)

    def __call__(self, url: str, headers: Mapping[str, str]) -> Response:
        self.calls.append(url)
        if "form.idx" in url:
            body = self.index() if "2016/QTR4" in url else ""
            return Response(200, body.encode())
        if url.endswith("/index.json"):
            listing = {"directory": {"item": [{"name": "form10.htm", "size": "100"}, {"name": "ex99-1.htm", "size": "900"}]}}
            return Response(200, json.dumps(listing).encode())
        if url.endswith("form10.htm"):
            return Response(200, b"<p>Form 10</p>")
        if url.endswith("ex99-1.htm"):
            cik = url.split("/")[-3]
            text = SPIN_TEXT.replace("NEWC", letter_symbol(int(cik) - 1_000_000))
            return Response(200, f"<html><p>{text}</p></html>".encode())
        if "submissions/CIK" in url:
            number = int(url.split("CIK")[1].split(".")[0]) - 1_000_000
            forms = [("10-12B", "2016-11-01"), ("8-K", "2017-04-04")]
            if self._exits(number):
                forms.append(("25-NSE", "2019-06-03"))
            payload = submissions(self._cik(number), [letter_symbol(number)], forms)
            return Response(200, json.dumps(payload).encode())
        if "doc1.htm" in url:
            return Response(200, EIGHT_K_TEXT.encode())
        if url.endswith("/SPY"):
            return Response(200, json.dumps({"ticker": "SPY", "startDate": "1993-01-29", "endDate": "2022-12-30"}).encode())
        if "api.tiingo.com" in url:
            ticker = url.split("/daily/")[1].split("/")[0].split("?")[0]
            if "/prices" in url:
                assert "columns=date" in url
                last = "2022-12-30" if ticker == "SPY" or not self._exits(symbol_number(ticker)) else "2019-06-03"
                first = "2017-04-03"
                days = pd.bdate_range(first, last)
                return Response(200, json.dumps([{"date": f"{day:%Y-%m-%d}T00:00:00.000Z"} for day in days]).encode())
            number = symbol_number(ticker)
            exit_end = "2019-06-03" if self.tiingo_exit_ok else "2017-12-29"
            end = exit_end if self._exits(number) else "2022-12-30"
            metadata = {"ticker": ticker, "startDate": "2017-04-03", "endDate": end}
            return Response(200, json.dumps(metadata).encode())
        return Response(404, b"")
