import pandas as pd
import pytest

from quant_research.edge.e12_g2 import (
    document_text,
    float_group,
    identify_security,
    is_registered_fund,
    name_similarity,
    newcombe_difference,
    parse_public_float,
    pick_annual_report,
    stratified_weighted_share,
    venue_from_report,
    wilson_interval,
)

COVER_NYSE = """
Securities registered pursuant to Section 12(b) of the Act:
Title of each class  Name of each exchange on which registered
Common Stock, $0.01 par value  New York Stock Exchange
Securities registered pursuant to Section 12(g) of the Act: None
The aggregate market value of the voting stock held by non-affiliates of the registrant was approximately $1.2 billion.
"""

COVER_OTC = """
Securities registered pursuant to Section 12(b) of the Act: None
Securities registered pursuant to Section 12(g) of the Act: Common Stock, no par value
Our common stock is quoted on the OTC Bulletin Board under the symbol JUVF.
aggregate market value of the common stock held by non-affiliates was $61,234,000
"""

COVER_OLD_NASDAQ = """
Securities registered pursuant to Section 12(b) of the Act: None
Securities registered pursuant to Section 12(g) of the Act: Common Stock
Our common stock trades on the Nasdaq National Market under the symbol ABCD.
"""


def test_document_text_strips_markup_and_entities() -> None:
    assert document_text("<p>Common&nbsp;Stock</p><td>NYSE</td>") == "Common Stock NYSE"


def test_venue_from_cover_twelve_b() -> None:
    assert venue_from_report(COVER_NYSE, pd.Timestamp("2015-03-01")) == ("exchange", "cover_12b")


def test_venue_otc_after_nasdaq_became_an_exchange() -> None:
    assert venue_from_report(COVER_OTC, pd.Timestamp("2015-03-01")) == ("otc", "cover_12b_none")


def test_old_nasdaq_under_twelve_g_counts_as_exchange() -> None:
    assert venue_from_report(COVER_OLD_NASDAQ, pd.Timestamp("2006-03-01")) == ("exchange", "text_exchange_only")


def test_old_report_with_both_kinds_of_words_goes_to_review() -> None:
    text = COVER_OLD_NASDAQ + " Before 2004 the stock was quoted on the OTC Bulletin Board."
    assert venue_from_report(text, pd.Timestamp("2006-03-01")) == ("review", "text_both")


def test_old_report_without_market_words_goes_to_review() -> None:
    assert venue_from_report("Annual report. Nothing on markets.", pd.Timestamp("2006-03-01")) == ("review", "text_none")


def test_parse_public_float_units() -> None:
    assert parse_public_float(COVER_NYSE) == pytest.approx(1.2e9)
    assert parse_public_float(COVER_OTC) == pytest.approx(61_234_000.0)
    assert parse_public_float("no float sentence") is None


def test_float_groups() -> None:
    assert float_group(None) == "unknown"
    assert float_group(50e6) == "under_75m"
    assert float_group(300e6) == "75m_to_700m"
    assert float_group(2e9) == "700m_or_more"


def test_registered_fund_by_forms() -> None:
    assert is_registered_fund(["10-K", "N-CSR"], ("N-CSR",))
    assert not is_registered_fund(["10-K", "N-2"], ("N-CSR",))


def test_pick_annual_report_latest_before_signal_inside_window() -> None:
    filings = pd.DataFrame(
        {
            "form": ["10-K", "10-K", "10-Q", "10-K"],
            "filed": pd.to_datetime(["2013-03-01", "2014-03-01", "2014-05-01", "2015-03-01"]),
            "accession": ["a", "b", "c", "d"],
            "document": ["a.htm", "b.htm", "c.htm", "d.htm"],
        }
    )
    picked = pick_annual_report(filings, pd.Timestamp("2014-06-01"), ("10-K",), 550)
    assert picked is not None and picked["accession"] == "b"
    assert pick_annual_report(filings, pd.Timestamp("2012-01-01"), ("10-K",), 550) is None


def test_name_similarity_ignores_legal_suffixes() -> None:
    assert name_similarity("WESTROCK CO", "WestRock Co") == 1.0
    assert name_similarity("PEOPLES BANCORPORATION INC /SC/", "Peoples Bancorporation") == 1.0
    assert name_similarity("MEDLEY CAPITAL CORP", "McorpCX, Inc.") == 0.0


def _row(**values: str) -> dict[str, str]:
    base = {
        "table": "SEP", "permaticker": "1", "ticker": "ABC", "name": "ABC INC", "category": "Domestic Common Stock",
        "relatedtickers": "", "firstpricedate": "2000-01-03", "lastpricedate": "2026-11-09", "isdelisted": "N",
        "secfilings": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000000001",
    }
    return base | values


def _frame(*rows: dict[str, str]) -> pd.DataFrame:
    return pd.DataFrame(list(rows))


DAY = pd.Timestamp("2016-02-09")


def test_route_one_cik_and_symbol() -> None:
    result = identify_security(_frame(_row()), "1", "ABC", ("ABC Inc",), DAY, 0.5, 91)
    assert (result["verdict"], result["route"]) == ("covered", "cik_symbol")


def test_route_two_single_common_class_needs_name() -> None:
    frame = _frame(_row(ticker="XYZ"))
    assert identify_security(frame, "1", "ABC", ("ABC Inc",), DAY, 0.5, 91)["route"] == "cik_single_class"
    assert identify_security(frame, "1", "ABC", ("Other Name",), DAY, 0.5, 91)["verdict"] == "unresolved_identity"


def test_two_classes_without_symbol_match_are_unresolved() -> None:
    frame = _frame(_row(ticker="ABC.A", permaticker="1"), _row(ticker="ABC.B", permaticker="2"))
    assert identify_security(frame, "1", "ABCK", ("ABC Inc",), DAY, 0.5, 91)["verdict"] == "unresolved_class"


def test_route_three_successor_cik_by_symbol_and_name() -> None:
    frame = _frame(_row(ticker="WRK", name="WESTROCK CO", firstpricedate="2015-06-24", secfilings="CIK=0001732845"))
    result = identify_security(frame, "1636023", "WRK", ("WestRock Co",), DAY, 0.5, 91)
    assert (result["verdict"], result["route"]) == ("covered", "other_cik_symbol_name")


def test_reused_symbol_with_other_name_is_not_a_match() -> None:
    frame = _frame(_row(ticker="MCX", name="MEDLEY CAPITAL CORP", secfilings="CIK=0001490349"))
    assert identify_security(frame, "1535079", "MCX", ("McorpCX, Inc.",), DAY, 0.5, 91)["verdict"] == "not_in_vendor"


def test_related_ticker_counts_as_symbol() -> None:
    frame = _frame(_row(ticker="CASI", relatedtickers="ENMD", name="CASI PHARMACEUTICALS INC", secfilings="CIK=0001962738"))
    assert identify_security(frame, "895051", "ENMD", ("CASI Pharmaceuticals, Inc.", "ENTREMED INC"), DAY, 0.5, 91)["verdict"] == "covered"


def test_preferred_rows_are_never_the_security() -> None:
    frame = _frame(_row(category="Domestic Preferred Stock"))
    assert identify_security(frame, "1", "ABC", ("ABC Inc",), DAY, 0.5, 91)["verdict"] == "not_in_vendor"


def test_price_span_rules() -> None:
    late = _frame(_row(firstpricedate="2016-05-01"))
    assert identify_security(late, "1", "ABC", ("ABC Inc",), DAY, 0.5, 91)["verdict"] == "prices_start_after_signal"
    short = _frame(_row(lastpricedate="2016-03-01"))
    assert identify_security(short, "1", "ABC", ("ABC Inc",), DAY, 0.5, 91)["verdict"] == "prices_end_without_delisting"
    delisted = _frame(_row(lastpricedate="2016-03-01", isdelisted="Y"))
    assert identify_security(delisted, "1", "ABC", ("ABC Inc",), DAY, 0.5, 91)["verdict"] == "covered"


def test_wilson_interval_known_value() -> None:
    low, high = wilson_interval(45, 50)
    assert low == pytest.approx(0.7864, abs=1e-3)
    assert high == pytest.approx(0.9565, abs=1e-3)


def test_newcombe_difference_contains_point() -> None:
    point, low, high = newcombe_difference(57, 60, 50, 60)
    assert point == pytest.approx(57 / 60 - 50 / 60)
    assert low < point < high


def test_stratified_weighted_share() -> None:
    share, low, high = stratified_weighted_share([(100, 10, 10), (300, 5, 10)])
    assert share == pytest.approx(0.625)
    assert low < share < high


def _event(period: str, current: bool, verdict: str, venue: str = "exchange", fund: bool = False) -> dict[str, object]:
    return {
        "frame": "usable", "period": period, "current": current, "verdict": verdict, "final_venue": venue, "fund": fund,
        "float_group": "75m_to_700m",
    }


LIMITS = {
    "discontinued_point": 0.90, "discontinued_lower": 0.85, "gap_point": 0.05, "gap_upper": 0.10, "overall_weighted": 0.90,
    "size_group_floor": 0.85, "size_group_minimum_events": 30, "otc_share_max": 0.25, "unknown_venue_max": 0.10,
}


def test_evaluate_g2_fails_on_a_wide_gap_and_counts_otc() -> None:
    from quant_research.research_edge_e12_g2 import evaluate_g2

    rows = [_event("2006-2010", True, "covered") for _ in range(60)]
    rows += [_event("2006-2010", False, "covered") for _ in range(45)] + [_event("2006-2010", False, "not_in_vendor") for _ in range(10)]
    rows += [_event("2006-2010", False, "not_in_vendor", venue="otc") for _ in range(5)]
    result = evaluate_g2(rows, {"2006-2010/True": 1000, "2006-2010/False": 1000}, LIMITS)
    assert result["discontinued"]["events"] == 55
    assert not result["checks"]["discontinued_point"]
    assert result["otc_share_of_operating"]["share"] == pytest.approx(0.5 * 5 / 60)
    assert not result["passed"]


def test_evaluate_g2_passes_when_everything_is_covered() -> None:
    from quant_research.research_edge_e12_g2 import evaluate_g2

    rows = [_event("2006-2010", flag, "covered") for flag in (True, False) for _ in range(60)]
    result = evaluate_g2(rows, {"2006-2010/True": 1000, "2006-2010/False": 1000}, LIMITS)
    assert result["passed"]


def test_exact_ticker_beats_a_related_ticker_of_another_security() -> None:
    sister = _row(ticker="CCL", permaticker="7", name="CARNIVAL CORP", relatedtickers="CUK", lastpricedate="2026-11-09", secfilings="CIK=0000815097")
    own = _row(ticker="CUK", permaticker="8", name="CARNIVAL PLC", lastpricedate="2007-08-01", isdelisted="N", secfilings="CIK=0000815097")
    result = identify_security(_frame(sister, own), "1125259", "CUK", ("Carnival plc",), pd.Timestamp("2007-07-26"), 0.5, 91)
    assert result["permaticker"] == "8"
    assert result["verdict"] == "prices_end_without_delisting"
