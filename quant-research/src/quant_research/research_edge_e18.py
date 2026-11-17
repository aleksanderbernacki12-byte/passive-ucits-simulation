"""E18-G0 runners: frozen frame and sample from Nasdaq Stockholm exchange notices, then free-source coverage. No returns, no discounts.

See docs/E18_G0_PREREGISTRATION.md. Sources are the Nasdaq news archive and the public api.nasdaq.com instrument search and chart
download that nasdaq.com itself uses, called with an honest client name. No authentication, no inferred instrument identifiers."""

import html
import json
import re
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from quant_research.edge.e18 import (
    ListedInstrument,
    detect_terms,
    issuer_from_notice,
    name_key,
    parse_rights_notice,
    relative_spread,
    release_before,
    series_status,
    stratified_sample,
)

CONFIG = Path("config") / "edge_e18_g0.toml"
NOTICES = Path("data") / "raw" / "NEXTCAND" / "nasdaq_rights_listing_notices_20261116.json"
RAW = Path("data") / "raw" / "E18"
CLIENT = "quant-research-feasibility/0.1"
RESTRICTED_HOST = "api.nasdaq.com"
NEWS = "https://api.news.eu.nasdaq.com/news/query.action"
SEARCH = "https://api.nasdaq.com/api/nordic/search"
CHART = "https://api.nasdaq.com/api/nordic/instruments/{identifier}/chart/download"
TERM_QUERIES = ("subscription price", "teckningskurs", "rights issue", "företrädesemission", "nyemission", "prospectus", "prospekt")


def _config(root: Path) -> dict[str, Any]:
    return tomllib.loads((root / CONFIG).read_text())


def _get(url: str, cache: Path | None = None) -> str:
    if cache is not None and cache.exists():
        return cache.read_text()
    if urllib.parse.urlparse(url).hostname == RESTRICTED_HOST:
        raise PermissionError(f"{RESTRICTED_HOST} disallows automated access (robots.txt); see docs/E18_RAW_DATA_CLEANUP.md")
    request =urllib.request.Request(url, headers={"User-Agent": CLIENT, "Accept": "application/json, text/html"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                body: str = response.read().decode("utf-8", "replace")
            break
        except urllib.error.HTTPError as error:
            # Amendment 2: api.nasdaq.com answers transient 400s under load; a throttled call must not be scored as missing data.
            if attempt == 3 or error.code not in (400, 429, 500, 502, 503, 504):
                raise
            time.sleep(10.0 * (attempt + 1))
    time.sleep(1.0)
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(body)
    return body


def _plain(page: str) -> str:
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())


def _news(root: Path, **parameters: str) -> list[dict[str, Any]]:
    query = {"type": "json", "showCompany": "true", "displayLanguage": "en", "timeZone": "CET", "dir": "DESC", "limit": "200", "start": "0"}
    query.update(parameters)
    key = re.sub(r"[^A-Za-z0-9]+", "_", "_".join(f"{k}-{v}" for k, v in sorted(parameters.items())))[:180]
    payload = json.loads(_get(f"{NEWS}?{urllib.parse.urlencode(query)}", root / RAW / "news" / f"{key}.json"))
    items: list[dict[str, Any]] = payload["results"].get("item", []) or []
    return items


def _search(root: Path, text: str) -> list[dict[str, Any]]:
    key = re.sub(r"[^A-Za-z0-9]+", "_", text)[:120]
    payload = json.loads(_get(f"{SEARCH}?{urllib.parse.urlencode({'searchText': text})}", root / RAW / "search" / f"{key}.json"))
    found: list[dict[str, Any]] = []
    for group in payload.get("data") or []:
        for instrument in group.get("instruments", []):
            found.append({**instrument, "group": group.get("group", "")})
    return found


def _chart(root: Path, identifier: str, first: date, last: date) -> tuple[str | None, list[dict[str, str]] | None]:
    query = urllib.parse.urlencode({"assetClass": "SHARES", "fromDate": first.isoformat(), "toDate": last.isoformat(), "lang": "en"})
    try:
        payload = json.loads(_get(f"{CHART.format(identifier=identifier)}?{query}", root / RAW / "chart" / f"{identifier}_{first}_{last}.json"))
    except urllib.error.HTTPError:
        return None, None
    data = payload.get("data")
    if not data:
        return None, None
    isin: str | None = (data.get("chartData") or {}).get("isin")
    charts = data.get("charts")
    if not charts:
        return isin, None
    rows: list[dict[str, str]] = charts["rows"]
    return isin, rows


def _listed_share(root: Path, issuer: str) -> dict[str, Any] | None:
    """Frozen rule: a current instrument in a 'Shares' group whose cleaned name equals, or begins with, the cleaned issuer name (or vice versa)."""
    target = name_key(issuer)
    for instrument in _search(root, target):
        candidate = name_key(str(instrument.get("fullName", "")))
        if str(instrument["group"]).startswith("Shares") and candidate and (candidate.startswith(target) or target.startswith(candidate)):
            return instrument
    return None


def run_e18_g0_sample(root: Path) -> str:
    config = _config(root)
    first_year, last_year = config["frame"]["first_year"], config["frame"]["last_year"]
    notices = json.loads((root / NOTICES).read_text())
    frame: list[dict[str, Any]] = []
    excluded: list[dict[str, str]] = []
    for notice in notices:
        headline = notice["headline"].lower()
        year = int(notice["releaseTime"][:4])
        if not (notice.get("company", "").startswith("Nasdaq Stockholm") and headline.startswith("listing of") and "subscription right" in headline
                and "unit" not in headline and "First North" not in (notice.get("cnsCategory") or "") and first_year <= year <= last_year):
            continue
        text = _plain(_get(notice["messageUrl"], root / RAW / "notices" / f"{notice['disclosureId']}.html"))
        instruments = parse_rights_notice(text)
        rights = [instrument for instrument in instruments if instrument.kind == "TR"]
        try:
            issuer = issuer_from_notice(text, notice["headline"])
        except ValueError:
            issuer = ""
        if len(rights) != 1 or not issuer:
            excluded.append({"disclosure": str(notice["disclosureId"]), "headline": notice["headline"], "reason": f"rights blocks {len(rights)}, issuer {'found' if issuer else 'missing'}"})
            continue
        share = _listed_share(root, issuer)
        frame.append({"id": str(notice["disclosureId"]), "release_time": notice["releaseTime"], "issuer": issuer,
                      "instruments": [{**asdict(instrument), "first_day": instrument.first_day.isoformat(),
                                       "last_day": instrument.last_day.isoformat() if instrument.last_day else None} for instrument in instruments],
                      "stratum": "listed" if share else "delisted", "current_share": share})
    strata = {name: [row["id"] for row in frame if row["stratum"] == name] for name in ("listed", "delisted")}
    chosen = stratified_sample(strata, config["sample"]["seed"], config["sample"]["per_stratum"])
    sample = [row for row in frame if row["id"] in {identifier for members in chosen.values() for identifier in members}]
    report = {"frame_size": len(frame), "strata": {name: len(members) for name, members in strata.items()}, "excluded": excluded,
              "sample": sorted(sample, key=lambda row: (row["stratum"], row["release_time"]))}
    (root / "reports" / "e18_g0_sample.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    return json.dumps({key: report[key] for key in ("frame_size", "strata")} | {"excluded": len(excluded), "sampled": len(sample)})


def _instrument(row: dict[str, Any], kind: str) -> ListedInstrument | None:
    for item in row["instruments"]:
        if item["kind"] == kind:
            return ListedInstrument(item["kind"], item["short_name"], item["isin"], item["order_book_id"], date.fromisoformat(item["first_day"]),
                                    date.fromisoformat(item["last_day"]) if item["last_day"] else None)
    return None


def _find_series(root: Path, instrument: ListedInstrument, first: date, last: date) -> dict[str, Any]:
    """Documented route only: today's public search by ISIN, then by short name; the series must carry the notice ISIN."""
    for text in (instrument.isin, instrument.short_name):
        for candidate in _search(root, text):
            if candidate.get("isin") == instrument.isin or candidate.get("symbol") == instrument.short_name:
                isin, rows = _chart(root, str(candidate["orderbookId"]), first, last)
                return _describe(rows, isin, instrument.isin, str(candidate["orderbookId"]))
    return {"status": "missing", "route": "not in public search", "isin_match": None}


def _number(text: str) -> float:
    return float(text.replace(",", ""))


def _describe(rows: list[dict[str, str]] | None, isin: str | None, expected_isin: str, identifier: str) -> dict[str, Any]:
    status = series_status(rows)
    traded = [row for row in rows or [] if row.get("close", "").strip()]
    quoted = [row for row in traded if row.get("bid", "").strip() and row.get("ask", "").strip()]
    last3 = sorted(quoted, key=lambda row: row["dateTime"])[-3:]
    spread = (sorted(relative_spread(_number(row["bid"]), _number(row["ask"])) for row in last3)[len(last3) // 2] if last3 else None)
    return {"closing_spread_last3": spread, "status": status, "route": identifier, "isin_match": None if isin is None else isin == expected_isin, "rows": len(rows or []),
            "traded_rows": len(traded), "volume_observable": any(row.get("totalVolume", "").strip() for row in traded),
            "bid_ask_observable": any(row.get("bid", "").strip() and row.get("ask", "").strip() for row in traded)}


def _terms(root: Path, issuer: str, first_day: date, lookback_days: int, max_texts: int) -> dict[str, Any]:
    names = list(dict.fromkeys([issuer, issuer.rstrip("."), re.sub(r"\s*\(publ\)", "", issuer), f"{re.sub(r'\s*\(publ\)', '', issuer)} (publ)"]))
    releases: dict[str, dict[str, Any]] = {}
    company_found = False
    for name in names:
        for query in TERM_QUERIES:
            items = _news(root, company=name, freeText=query)
            company_found = company_found or bool(items)
            for item in items:
                if release_before(item["releaseTime"], first_day) and not release_before(item["releaseTime"], first_day - timedelta(days=lookback_days)):
                    releases[str(item["disclosureId"])] = item
        if company_found:
            break
    best = {"subscription_price": False, "ratio": False, "subscription_period": False}
    both: str | None = None
    for item in sorted(releases.values(), key=lambda release: release["releaseTime"], reverse=True)[:max_texts]:
        evidence = detect_terms(_plain(_get(item["messageUrl"], root / RAW / "releases" / f"{item['disclosureId']}.html")))
        for field, value in asdict(evidence).items():
            best[field] = best[field] or value
        if evidence.subscription_price and evidence.ratio and both is None:
            both = f"{item['releaseTime']} {item['headline'][:120]}"
    return {"company_in_archive": company_found, "releases_in_window": len(releases), **best, "price_and_ratio_in_one_release": both}


def run_e18_g0_check(root: Path) -> str:
    config = _config(root)
    sample = json.loads((root / "reports" / "e18_g0_sample.json").read_text())["sample"]
    gates = config["gates"]
    results = []
    for row in sample:
        right = _instrument(row, "TR")
        assert right is not None and right.last_day is not None
        window = (right.first_day - timedelta(days=7), right.last_day + timedelta(days=7))
        paid = _instrument(row, "BTA")
        share = row["current_share"]
        share_result: dict[str, Any] = {"status": "missing", "route": "issuer not in public search", "isin_match": None}
        if share:
            share_isin, share_rows = _chart(root, str(share["orderbookId"]), *window)
            share_result = _describe(share_rows, share_isin, str(share.get("isin")), str(share["orderbookId"]))
        results.append({"id": row["id"], "issuer": row["issuer"], "stratum": row["stratum"], "first_day": right.first_day.isoformat(),
                        "TR": _find_series(root, right, *window),
                        "BTA": _find_series(root, paid, paid.first_day, paid.first_day + timedelta(days=90)) if paid else {"status": "not_listed"},
                        "share": share_result,
                        "terms": _terms(root, row["issuer"], right.first_day, config["terms"]["lookback_days"], config["terms"]["max_texts"])})
    count = len(results)
    delisted = [result for result in results if result["stratum"] == "delisted"]

    def share_of(rows: list[dict[str, Any]], test: Any) -> int:
        return sum(1 for result in rows if test(result))

    measured = {
        "D1_TR_series": share_of(results, lambda r: r["TR"]["status"] == "traded"),
        "D1_TR_series_delisted": share_of(delisted, lambda r: r["TR"]["status"] == "traded"),
        "D2_share_series": share_of(results, lambda r: r["share"]["status"] == "traded"),
        "D2_share_series_delisted": share_of(delisted, lambda r: r["share"]["status"] == "traded"),
        "D3_BTA_series": share_of(results, lambda r: r["BTA"]["status"] in ("traded", "listed_no_trades")),
        "D4_volume": share_of(results, lambda r: bool(r["TR"].get("volume_observable"))),
        "D5_bid_ask": share_of(results, lambda r: bool(r["TR"].get("bid_ask_observable"))),
        "D6_terms_before_trading": share_of(results, lambda r: r["terms"]["price_and_ratio_in_one_release"] is not None),
        "D7_issuer_subscription_period": share_of(results, lambda r: r["terms"]["subscription_period"]),
        "D8_isin_mismatches": share_of(results, lambda r: any(r[k].get("isin_match") is False for k in ("TR", "BTA", "share"))),
    }
    passed = {
        "D1": measured["D1_TR_series"] >= gates["series_min"] and measured["D1_TR_series_delisted"] >= gates["delisted_min"],
        "D2": measured["D2_share_series"] >= gates["series_min"] and measured["D2_share_series_delisted"] >= gates["delisted_min"],
        "D3": measured["D3_BTA_series"] >= gates["series_min"],
        "D4": measured["D4_volume"] >= gates["series_min"],
        "D5": measured["D5_bid_ask"] >= gates["series_min"],
        "D6": measured["D6_terms_before_trading"] >= gates["terms_min"],
        "D7": measured["D7_issuer_subscription_period"] >= gates["terms_min"],
        "D8": measured["D8_isin_mismatches"] == 0,
    }
    spreads = [result["TR"]["closing_spread_last3"] for result in results if result["TR"].get("closing_spread_last3") is not None]
    median_spread = sorted(spreads)[len(spreads) // 2] if spreads else None
    if not all(passed.values()):
        decision = "DATA_BLOCKED"
    elif median_spread is not None and median_spread > gates["max_median_tr_spread"]:
        decision = "NO_GO"
    else:
        decision = "GO_TO_G1_DESIGN"
    report = {"sample_size": count, "delisted_in_sample": len(delisted), "measured": measured, "passed": passed,
              "E1_median_tr_closing_spread_last3": median_spread, "decision_rule_outcome": decision, "results": results}
    (root / "reports" / "e18_g0_check.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    return json.dumps({"measured": measured, "passed": passed, "decision_rule_outcome": decision}, ensure_ascii=False)
