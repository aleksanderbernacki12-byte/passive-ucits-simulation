from datetime import date
from pathlib import Path

import pytest

from quant_research.edge.e18 import (
    detect_terms,
    issuer_from_notice,
    name_key,
    parse_rights_notice,
    relative_spread,
    release_before,
    series_status,
    stratified_sample,
)
from quant_research.research_edge_e18 import _get

OLD = ("Listing of subscription rights and paid subscription Fake Konsult AB (187/10) With effect from December 8th, 2010, the subscription rights in "
       "Fake Konsult AB will be quoted on the list for Equity rights. Quotation will continue until December 17th, 2010. Instrument: Subscription "
       "rights Short name: FAKE B TR Round lot: 1 ISIN code: SE0000000001 Orderbook ID: 79237 With effect from December 8th, 2010, the paid "
       "subscription shares will be quoted on the list for Equity rights. Quotation will continue until further notice. Instrument: Paid "
       "subscription shares Short name: FAKE B BTA Round lot: 1 ISIN code: SE0000000002 Orderbook ID: 79238 For further information")
NEW = ("With effect from June 08, 2026, the subscription rights of Example Pharma AB will be traded on the list for Equity rights. Trading will "
       "continue up until and including June 17, 2026. Instrument: Subscription rights Short name: EXA TR Clearing: Bilateral settlement at "
       "Euroclear Sweden ISIN code: SE0000000003 Order book ID: 517511 Market Segment: x With effect from June 08, 2026, the paid subscription "
       "shares in Example Pharma AB will be traded on the list for Equity rights. Trading will continue up until and including June 30, 2026. "
       "Instrument: Paid subscription shares Short name: EXA BTA Clearing: Bilateral ISIN code: SE0000000004 Order book ID: 517512 Market")


def test_parser_reads_old_and_new_notice_wording() -> None:
    old = parse_rights_notice(OLD)
    assert [(i.kind, i.short_name, i.isin, i.order_book_id) for i in old] == [("TR", "FAKE B TR", "SE0000000001", "79237"), ("BTA", "FAKE B BTA", "SE0000000002", "79238")]
    assert old[0].first_day == date(2010, 12, 8) and old[0].last_day == date(2010, 12, 17) and old[1].last_day is None
    new = parse_rights_notice(NEW)
    assert [(i.kind, i.order_book_id, i.last_day) for i in new] == [("TR", "517511", date(2026, 6, 17)), ("BTA", "517512", date(2026, 6, 30))]


def test_issuer_comes_from_the_notice_sentence() -> None:
    assert issuer_from_notice(OLD) == "Fake Konsult AB"
    assert issuer_from_notice(NEW) == "Example Pharma AB"
    with pytest.raises(ValueError):
        issuer_from_notice("no issuer here")


def test_name_key_drops_legal_form() -> None:
    assert name_key("Active Biotech AB (publ)") == name_key("ACTIVE BIOTECH AB.") == "active biotech"


def test_sample_is_seeded_stable_and_capped_per_stratum() -> None:
    strata = {"listed": [f"L{i}" for i in range(40)], "delisted": ["D1", "D2"]}
    first = stratified_sample(strata, "seed", 15)
    assert first == stratified_sample({k: list(reversed(v)) for k, v in strata.items()}, "seed", 15)
    assert len(first["listed"]) == 15 and sorted(first["delisted"]) == ["D1", "D2"]
    assert first != stratified_sample(strata, "other", 15)


def test_terms_need_price_ratio_and_period_wording() -> None:
    english = ("The subscription price is SEK 2.50 per share. One (1) existing share entitles to one (1) subscription right. "
               "The subscription period runs from 8 June 2026 to 22 June 2026.")
    assert detect_terms(english).subscription_price and detect_terms(english).ratio and detect_terms(english).subscription_period
    swedish = "Teckningskursen är 1,20 kronor. Sju teckningsrätter berättigar till teckning av en ny aktie. Teckningstiden löper 1–15 juni 2026."
    evidence = detect_terms(swedish.replace("kronor", "kr"))
    assert evidence.subscription_price and evidence.ratio and evidence.subscription_period
    assert detect_terms("The board considers a rights issue.") == type(evidence)(False, False, False)


def test_series_status_separates_missing_from_never_traded() -> None:
    assert series_status(None) == "missing"
    assert series_status([{"dateTime": "2026-11-16", "close": ""}]) == "listed_no_trades"
    assert series_status([{"dateTime": "2026-11-16", "close": "0.0035"}]) == "traded"


def test_release_before_and_spread() -> None:
    assert release_before("2014-12-05 14:01:22", date(2014, 12, 8)) and not release_before("2014-12-08 08:00:00", date(2014, 12, 8))
    assert relative_spread(0.0035, 0.004) == pytest.approx(0.0005 / 0.00375)


def test_amendment_1_headline_issuer_and_numeric_dates() -> None:
    body = NEW.replace("subscription rights of Example Pharma AB", "subscription rights in Nasdaq").replace("June 08, 2026", "6/8/2026")
    headline = "Listing of subscription rights and paid subscription shares of Example Pharma AB (15/20)"
    assert issuer_from_notice(body, headline) == "Example Pharma AB"
    assert issuer_from_notice(NEW) == "Example Pharma AB"
    assert issuer_from_notice(OLD, "Listing of subscription rights and paid subscription Fake Konsult AB (187/10)") == "Fake Konsult AB"
    parsed = parse_rights_notice(body)
    assert parsed[0].first_day == date(2026, 6, 8) and parsed[0].last_day == date(2026, 6, 17)


def test_amendment_3_typo_in_notice_number_and_punctuation() -> None:
    assert issuer_from_notice("", "Listing of subscription rights and paid subscription shares in Image Systems AB (16/!2)") == "Image Systems AB"
    assert name_key("Image Systems AB (16/!2)") == "image systems 16 2"


def test_amendment_4_older_wording_and_headline_without_paid_shares() -> None:
    text = ("With effect from September 6th, 2010 the subscription rights in Elanders AB will be quoted on the list for Equity rights. Quotation will "
            "continue until September 15th, 2010. Instrument: Subscription rights Short name: ELAN TR B Round lot: 1 ISIN code: SE0003490994 Or derbook ID: 77553")
    parsed = parse_rights_notice(text)
    assert [(i.short_name, i.order_book_id, i.last_day) for i in parsed] == [("ELAN TR B", "77553", date(2010, 9, 15))]
    assert issuer_from_notice("", "Listing of subscription rights of Promore Pharma AB (107/21)") == "Promore Pharma AB"


def test_amendment_4_spaces_and_broken_ordinals_before_commas() -> None:
    text = ("With effect from March 25 th , 2011, the subscription rights in Hemtex AB will be quoted. Quotation will continue until April 5 th , 2011. "
            "Instrument: Subscription rights Short name: HEMX TR Round lot: 1 ISIN code: SE0003883412 Orderbook ID: 81249 "
            "With effect from December 5, 2013 , the subscription rights in Opus Group AB will be quoted. Quotation will continue up until and including "
            "December 16, 2013 . Instrument: Subscription rights Short name: OPUS TR Round lot: 1 Clearing x ISIN code: SE0005556917 Orderbook ID: 98619")
    parsed = parse_rights_notice(text)
    assert [(i.short_name, i.first_day, i.last_day) for i in parsed] == [
        ("HEMX TR", date(2011, 3, 25), date(2011, 4, 5)), ("OPUS TR", date(2013, 12, 5), date(2013, 12, 16))]


def test_restricted_nasdaq_api_is_never_requested(tmp_path: Path) -> None:
    with pytest.raises(PermissionError, match="api.nasdaq.com"):
        _get("https://api.nasdaq.com/api/nordic/search?searchText=x", tmp_path / "missing.json")
