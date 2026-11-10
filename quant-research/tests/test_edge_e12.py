"""E12 rules on minimised real SEC rows from 2019q1, without owner names or addresses. Holds no price or return."""

import tomllib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quant_research.edge.e12_power import bonferroni_t, calendar_minimum_effect, effective_events_fast, slots_taken
from quant_research.edge.insider_us import (
    REQUIRED_COLUMNS,
    QuarterTables,
    cluster_signals,
    earliest_order_day,
    first_reports,
    normalise_symbol,
    open_market_purchases,
    parse_original_filing,
    prices_agree,
    read_tables,
    routine_issuers,
    timing_class,
)

FIXTURES = Path(__file__).parent / "fixtures_e12"
ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="module")
def tables() -> QuarterTables:
    return read_tables({name: (FIXTURES / f"{name}.tsv").read_bytes() for name in REQUIRED_COLUMNS})


@pytest.fixture(scope="module")
def rules() -> dict[str, object]:
    purchase: dict[str, object] = tomllib.loads((ROOT / "config" / "edge_e12_signal.toml").read_text())["purchase"]
    return purchase


@pytest.fixture(scope="module")
def purchases(tables: QuarterTables, rules: dict[str, object]) -> pd.DataFrame:
    return open_market_purchases(tables, rules)[0]


def test_missing_column_stops_the_read() -> None:
    files = {name: (FIXTURES / f"{name}.tsv").read_bytes() for name in REQUIRED_COLUMNS}
    files["SUBMISSION"] = b"ACCESSION_NUMBER\tFILING_DATE\nx\ty\n"
    with pytest.raises(ValueError, match="format changed"):
        read_tables(files)


def test_real_plan_purchases_are_removed_by_footnote(purchases: pd.DataFrame, tables: QuarterTables) -> None:
    raw_symbols = set(tables.submission["ISSUERTRADINGSYMBOL"])
    assert "HY" in raw_symbols
    assert "HY" not in set(purchases["symbol"])


def test_real_private_placement_is_removed(tables: QuarterTables, rules: dict[str, object]) -> None:
    text = tables.footnotes[tables.footnotes["FOOTNOTE_TXT"].str.contains("private placement", case=False)]
    assert len(text)
    rows, _ = open_market_purchases(tables, rules)
    assert not set(text["ACCESSION_NUMBER"]) & set(rows["accession"])


def test_steps_only_ever_shrink(tables: QuarterTables, rules: dict[str, object]) -> None:
    _, steps = open_market_purchases(tables, rules)
    values = list(steps.values())
    assert values == sorted(values, reverse=True)
    assert steps["code_p"] < steps["all_transactions"]


def test_every_row_is_a_purchase_with_positive_price(purchases: pd.DataFrame) -> None:
    assert (purchases["shares"] > 0).all()
    assert (purchases["price"] > 0).all()
    assert purchases["filed"].notna().all()


def test_joint_filing_does_not_multiply_rows(tables: QuarterTables, purchases: pd.DataFrame) -> None:
    joint = tables.owner.groupby("ACCESSION_NUMBER").size()
    joint_accessions = set(joint[joint > 1].index) & set(purchases["accession"])
    for accession in joint_accessions:
        rows = purchases[purchases["accession"] == accession]
        assert rows["row"].is_unique


def test_real_amendment_repeating_an_original_counts_once(purchases: pd.DataFrame) -> None:
    kfs = purchases[purchases["symbol"] == "KFS"]
    assert (kfs["document"] == "4/A").any()
    unique = first_reports(kfs)
    assert len(unique) < len(kfs)
    keys = ["issuer_cik", "owners", "trade_date", "shares", "price"]
    assert not unique.duplicated(keys).any()


def test_first_report_keeps_the_earliest_public_date(purchases: pd.DataFrame) -> None:
    kfs = purchases[purchases["symbol"] == "KFS"]
    keys = ["issuer_cik", "owners", "trade_date", "shares", "price"]
    earliest = kfs.groupby(keys)["filed"].min().reset_index()
    merged = first_reports(kfs).merge(earliest, on=keys, suffixes=("", "_first"))
    assert (merged["filed"] == merged["filed_first"]).all()


def test_real_cluster_dates_from_the_filing_that_completes_it(purchases: pd.DataFrame) -> None:
    signals = cluster_signals(purchases, 30, 2, 91)
    ljpc = signals[signals["symbol"] == "LJPC"].iloc[0]
    assert ljpc["signal_day"] == pd.Timestamp("2019-01-09")
    assert ljpc["decisions"] >= 2


def test_mirrored_trades_at_one_issuer_are_one_decision(purchases: pd.DataFrame) -> None:
    hes = purchases[purchases["symbol"] == "HES"]
    assert hes["owners"].nunique() == 3
    assert hes[["trade_date", "shares", "price"]].drop_duplicates().shape[0] == 1
    assert cluster_signals(hes, 30, 2, 91).empty


def _trade(owner: str, filed: str, trade: str, shares: float = 100.0, accession: str = "a") -> dict[str, object]:
    return {
        "accession": accession + owner + filed, "row": "1", "issuer_cik": "1", "issuer_name": "x", "symbol": "X", "document": "4",
        "filed": pd.Timestamp(filed), "original_filing": pd.NaT, "trade_date": pd.Timestamp(trade), "shares": shares, "price": 10.0,
        "direct": "D", "owners": owner, "all_owners": owner, "roles": "Director",
    }


def test_a_filing_made_later_cannot_change_an_earlier_day() -> None:
    frame = pd.DataFrame([_trade("o1", "2019-01-02", "2019-01-01", 100.0), _trade("o2", "2019-01-20", "2019-01-18", 200.0)])
    signal = cluster_signals(frame, 30, 2, 91)
    assert list(signal["signal_day"]) == [pd.Timestamp("2019-01-20")]


def test_old_trades_fall_out_of_the_window() -> None:
    frame = pd.DataFrame([_trade("o1", "2019-01-02", "2019-01-01", 100.0), _trade("o2", "2019-03-20", "2019-03-18", 200.0)])
    assert cluster_signals(frame, 30, 2, 91).empty


def test_issuer_waits_for_the_cooldown() -> None:
    frame = pd.DataFrame(
        [
            _trade("o1", "2019-01-02", "2019-01-01", 100.0), _trade("o2", "2019-01-03", "2019-01-02", 200.0),
            _trade("o3", "2019-02-03", "2019-02-02", 300.0), _trade("o4", "2019-02-05", "2019-02-04", 400.0),
            _trade("o5", "2019-06-03", "2019-06-02", 500.0), _trade("o6", "2019-06-05", "2019-06-04", 600.0),
        ]
    )
    days = list(cluster_signals(frame, 30, 2, 91)["signal_day"])
    assert days == [pd.Timestamp("2019-01-03"), pd.Timestamp("2019-06-05")]


def test_earliest_order_is_the_next_session() -> None:
    sessions = pd.DatetimeIndex(["2019-01-02", "2019-01-03", "2019-01-07"])
    assert earliest_order_day(pd.Timestamp("2019-01-03"), sessions) == pd.Timestamp("2019-01-07")
    assert earliest_order_day(pd.Timestamp("2019-01-07"), sessions) is None


ORIGINAL = """<SEC-DOCUMENT>x
<ACCEPTANCE-DATETIME>20190212163015
ACCESSION NUMBER:\t\t0000000000-19-000001
CONFORMED SUBMISSION TYPE:\t4
FILED AS OF DATE:\t\t20190212
<XML>
<ownershipDocument>
<issuer><issuerCik>0000012345</issuerCik><issuerTradingSymbol>abc</issuerTradingSymbol></issuer>
<reportingOwner><reportingOwnerId><rptOwnerCik>0000000009</rptOwnerCik></reportingOwnerId></reportingOwner>
<nonDerivativeTable><nonDerivativeTransaction>
<transactionDate><value>2019-02-11</value></transactionDate>
<transactionCoding><transactionCode>P</transactionCode></transactionCoding>
<transactionAmounts><transactionShares><value>100</value></transactionShares><transactionPricePerShare><value>9.5</value></transactionPricePerShare></transactionAmounts>
<ownershipNature><directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature>
</nonDerivativeTransaction></nonDerivativeTable>
</ownershipDocument>
</XML>"""


def test_original_filing_gives_the_clock_time_the_bulk_file_lacks() -> None:
    filing = parse_original_filing(ORIGINAL)
    assert filing.accepted == pd.Timestamp("2019-02-12 16:30:15")
    assert filing.symbol == "ABC"
    assert filing.issuer_cik == "12345"
    assert filing.trades == (("2019-02-11", "P", 100.0, 9.5, "D"),)


def test_original_filing_rejects_other_documents() -> None:
    with pytest.raises(ValueError):
        parse_original_filing("<html>not found</html>")


@pytest.mark.parametrize(
    ("clock", "expected"),
    [("09:00", "before_open"), ("10:00", "during_session"), ("16:30", "after_close_before_530"), ("18:00", "after_530_before_10"), ("22:30", "after_10pm")],
)
def test_timing_class(clock: str, expected: str) -> None:
    assert timing_class(pd.Timestamp(f"2019-02-12 {clock}")) == expected


def test_fast_effective_events_matches_the_definition() -> None:
    days = [pd.Timestamp("2019-01-01")] * 10
    assert effective_events_fast(days, 91, 0.0) == pytest.approx(10.0)
    assert effective_events_fast(days, 91, 0.5) == pytest.approx(100.0 / 55.0)
    apart = [pd.Timestamp("2019-01-01"), pd.Timestamp("2019-12-01")]
    assert effective_events_fast(apart, 91, 0.5) == pytest.approx(2.0)
    near = [pd.Timestamp("2019-01-01"), pd.Timestamp("2019-01-31")]
    expected = 4.0 / (2.0 + 2 * 0.5 * (1.0 - 30.0 / 91.0))
    assert effective_events_fast(near, 91, 0.5) == pytest.approx(expected)


def test_calendar_limit_does_not_depend_on_event_count_and_falls_with_months() -> None:
    assert calendar_minimum_effect(200, 0.02) < calendar_minimum_effect(80, 0.02)
    assert calendar_minimum_effect(144, 0.02) == pytest.approx((2.0 + 0.8416) * 0.02 / 12.0 * 12.0)


def test_slots_turn_away_signals_in_a_crowded_month() -> None:
    days = [pd.Timestamp("2020-03-16")] * 30 + [pd.Timestamp("2020-09-01")]
    result = slots_taken(days, 5, 91)
    assert result["taken"] == 6
    assert result["share_taken"] == pytest.approx(6 / 31)
    assert 0.0 < result["share_of_days_empty"] < 1.0
    assert 0.0 < result["average_share_invested"] < 1.0


def test_bonferroni_raises_the_limit() -> None:
    assert bonferroni_t(1) == 2.0
    assert bonferroni_t(10) > bonferroni_t(3) > 2.0
    assert bonferroni_t(10) == pytest.approx(2.84, abs=0.05)
    assert np.isfinite(bonferroni_t(1000))


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("(CHFC)", "CHFC"), ("PBCE.OB", "PBCE"), ("NYSE: ABC", "ABC"), ("brk.a", "BRK-A"), (" gm ", "GM"), ("BF/B", "BF-B")],
)
def test_real_symbol_spellings_are_normalised(raw: str, expected: str) -> None:
    assert normalise_symbol(raw) == expected


def test_bulk_rounding_is_not_a_mismatch_but_a_real_difference_is() -> None:
    assert prices_agree(10.01, 10.014)
    assert not prices_agree(10.01, 10.20)


def test_routine_flag_uses_only_earlier_years() -> None:
    frame = pd.DataFrame(
        {
            "issuer_cik": ["1", "1", "1", "2"],
            "signal_day": pd.to_datetime(["2015-03-01", "2016-03-01", "2017-03-05", "2017-03-05"]),
        }
    )
    assert list(routine_issuers(frame)) == [False, False, True, False]


def test_routine_flag_ignores_other_months() -> None:
    frame = pd.DataFrame({"issuer_cik": ["1", "1", "1"], "signal_day": pd.to_datetime(["2015-03-01", "2016-06-01", "2017-03-05"])})
    assert not routine_issuers(frame).any()


def test_real_original_amendment_matches_its_bulk_row_after_rounding() -> None:
    filing = parse_original_filing((FIXTURES / "original_4a.txt").read_text())
    assert filing.form == "4/A"
    assert filing.filed == pd.Timestamp("2008-08-28")
    assert filing.accepted == pd.Timestamp("2008-08-28 14:43:34")
    assert filing.symbol == "CCE"
    day, code, shares, price, direct = filing.trades[0]
    assert (day, code, shares, direct) == ("2008-08-25", "P", 2000.0, "I")
    assert price == 17.179
    assert prices_agree(17.18, price)
    assert timing_class(filing.accepted) == "during_session"


from quant_research.edge.e12_vendor import cik_from_link, securities_by_cik, vendor_verdict  # noqa: E402


def _security(first: str, last: str, delisted: str = "N") -> dict[str, object]:
    return {"firstpricedate": first, "lastpricedate": last, "isdelisted": delisted}


def test_cik_is_read_from_the_vendor_sec_link() -> None:
    assert cik_from_link("https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000920465") == "920465"
    assert cik_from_link("") is None


def test_real_vendor_metadata_row_joins_by_cik_and_keeps_only_price_tables() -> None:
    real = pd.read_csv(FIXTURES / "sharadar_tickers_ljpc.csv", dtype=str, keep_default_na=False)
    joined = securities_by_cik(real)
    assert list(joined) == ["920465"]
    assert len(joined["920465"]) == 1


def test_delisted_issuer_inside_the_hold_counts_as_covered() -> None:
    day = pd.Timestamp("2022-06-01")
    assert vendor_verdict([_security("2012-03-01", "2022-08-19", "Y")], day) == "covered"


def test_live_series_must_outlast_the_hold() -> None:
    day = pd.Timestamp("2022-06-01")
    assert vendor_verdict([_security("2012-03-01", "2026-11-04")], day) == "covered"
    assert vendor_verdict([_security("2012-03-01", "2022-07-01")], day) == "prices_end_before_hold_without_delisting"


def test_series_starting_after_the_signal_is_not_covered() -> None:
    assert vendor_verdict([_security("2023-01-01", "2026-11-04")], pd.Timestamp("2022-06-01")) == "prices_start_after_signal"


def test_missing_issuer_is_reported_as_such() -> None:
    assert vendor_verdict([], pd.Timestamp("2022-06-01")) == "issuer_not_in_vendor"


def test_cik_gate_makes_no_request_without_a_key(tmp_path: Path) -> None:
    from quant_research.research_edge_e12 import fetch_sharadar_tickers

    with pytest.raises(PermissionError, match="not set"):
        fetch_sharadar_tickers(tmp_path, {})
    assert not (tmp_path / "data").exists()


def test_nasdaq_key_is_redacted_from_messages() -> None:
    from quant_research.edge.e10_sources import redact_credentials

    assert "abcdefgh123" not in redact_credentials("failed abcdefgh123", {"NASDAQ_DATA_LINK_API_KEY": "abcdefgh123"})
