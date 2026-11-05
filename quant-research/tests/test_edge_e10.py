"""E10 adapters and the E4 delivery checks. Nothing here reads a return: these rules run before any outcome exists."""

import pandas as pd
import pytest

from quant_research.edge.insider import validate_price_delivery, validate_register_delivery
from quant_research.edge.spinoff import (
    HOLD_SESSIONS,
    WAIT_SESSIONS,
    classify_event_universe,
    coverage_gate,
    event_standard_error,
    events_needed,
    exits_per_year,
    first_registrations,
    holding_window,
    listed_on,
    minimum_event_decision,
    parse_form_index,
    parse_ticker_list,
    power_at,
    required_annual_excess,
    sec_user_agent,
    trade_cost,
    withholding_break_even,
)

FORM_INDEX = """Description:           Master Index of EDGAR Dissemination Feed by Form Type
Last Data Received:    March 31, 2024

Form Type   Company Name                                                  CIK         Date Filed  File Name
---------------------------------------------------------------------------------------------------------------------------------------------
10-12B      NEWCO HOLDINGS INC                                            1111111     2024-01-05  edgar/data/1111111/0001.txt
10-12B/A    NEWCO HOLDINGS INC                                            1111111     2024-02-05  edgar/data/1111111/0002.txt
10-12G      SMALL SHELL CORP                                              2222222     2024-01-06  edgar/data/2222222/0003.txt
10-12B      OLDCO SPIN CORP                                               3333333     2024-03-01  edgar/data/3333333/0004.txt
8-K         NEWCO HOLDINGS INC                                            1111111     2024-03-02  edgar/data/1111111/0005.txt
"""

TICKERS = """ticker,exchange,assetType,priceCurrency,startDate,endDate
AAA,NYSE,Stock,USD,2015-01-02,2019-06-28
AAA,NASDAQ,Stock,USD,2021-03-01,2026-11-03
BBB,NYSE,ETF,USD,2015-01-02,2026-11-03
CCC,PINK,Stock,USD,2015-01-02,2020-01-02
DDD,NASDAQ,Stock,USD,,
"""


def registers() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "record_id": ["a", "b", "c"],
            "published": pd.to_datetime(["2020-03-10 10:00", "2020-03-10 11:00", "2020-03-11 09:00"]),
            "trade_date": pd.to_datetime(["2020-03-09", "2020-03-09", "2020-03-09"]),
            "issuer_key": ["X", "X", "X"],
            "person_key": ["p", "q", "p"],
            "isin": ["SE1", "SE1", "SE1"],
            "nature": ["Förvärv", "Förvärv", "Förvärv"],
            "first_report": [True, True, True],
            "correction": [False, False, True],
            "corrects_record_id": ["", "", "a"],
            "volume": [1.0, 2.0, 1.0],
            "price": [10.0, 10.0, 11.0],
            "currency": ["SEK", "SEK", "SEK"],
            "venue": ["N", "N", "N"],
        }
    )


def prices() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "isin": ["SE1", "SE1", "SE2"],
            "session": pd.to_datetime(["2020-03-10", "2020-03-11", "2020-03-10"]),
            "open_raw": [10.0, 10.5, 5.0],
            "close_raw": [10.5, 11.0, 5.1],
            "volume": [100.0, 120.0, 10.0],
            "adjustment_factor": [1.0, 1.0, 1.0],
            "listing_status": ["listed", "listed", "delisted_acquired"],
            "terminal_value": [float("nan"), float("nan"), 6.0],
        }
    )


def test_a_clean_register_delivery_has_no_issues() -> None:
    assert validate_register_delivery(registers()) == []


def test_register_delivery_reports_missing_columns_and_does_not_invent_them() -> None:
    assert validate_register_delivery(registers().drop(columns=["corrects_record_id"])) == [
        "missing column corrects_record_id"
    ]


def test_register_delivery_rejects_a_capped_export() -> None:
    capped = pd.concat([registers().iloc[[0]]] * 1000, ignore_index=True)
    capped["record_id"] = [str(number) for number in range(1000)]
    assert "row count equals the export cap of 1000" in validate_register_delivery(capped)


def test_register_delivery_catches_a_correction_dated_with_its_original() -> None:
    frame = registers()
    frame.loc[2, "published"] = pd.Timestamp("2020-03-10 10:00")
    assert validate_register_delivery(frame) == ["1 corrections are not published after their original"]


def test_register_delivery_catches_overwritten_publication_times() -> None:
    frame = registers()
    frame["published"] = pd.Timestamp("2020-03-10")
    issues = validate_register_delivery(frame)
    assert "publication times carry no clock time" in issues


def test_register_delivery_catches_a_correction_without_its_original() -> None:
    frame = registers()
    frame.loc[2, "corrects_record_id"] = "missing"
    assert validate_register_delivery(frame) == ["1 corrections point to no delivered original"]


def test_register_delivery_catches_publication_before_the_trade() -> None:
    frame = registers()
    frame.loc[0, "trade_date"] = pd.Timestamp("2020-03-11")
    assert validate_register_delivery(frame) == ["1 rows are published before their trade date"]


def test_register_delivery_catches_duplicate_records() -> None:
    frame = registers()
    frame.loc[1, "record_id"] = "a"
    assert validate_register_delivery(frame) == ["1 duplicate record ids"]


def test_a_clean_price_delivery_has_no_issues() -> None:
    assert validate_price_delivery(prices(), {"SE1", "SE2"}) == []


def test_price_delivery_needs_every_purchased_instrument() -> None:
    assert validate_price_delivery(prices(), {"SE1", "SE2", "SE3"}) == ["1 instruments have no prices"]


def test_price_delivery_refuses_a_set_without_delisted_shares() -> None:
    frame = prices()
    frame["listing_status"] = "listed"
    frame["terminal_value"] = float("nan")
    assert validate_price_delivery(frame, {"SE1", "SE2"}) == ["no delisted instruments, so survivors only"]


def test_price_delivery_needs_a_terminal_value_for_delisted_shares() -> None:
    frame = prices()
    frame["terminal_value"] = float("nan")
    assert validate_price_delivery(frame, {"SE1", "SE2"}) == ["1 delisted instruments lack a terminal value"]


def test_price_delivery_catches_duplicates_and_non_positive_prices() -> None:
    frame = pd.concat([prices(), prices().iloc[[0]]], ignore_index=True)
    frame.loc[1, "close_raw"] = 0.0
    issues = validate_price_delivery(frame, {"SE1", "SE2"})
    assert issues == ["1 duplicate instrument sessions", "1 rows with a non-positive raw price"]


def test_form_index_parser_reads_fixed_width_rows() -> None:
    rows = parse_form_index(FORM_INDEX)
    assert len(rows) == 5
    assert rows.iloc[0].to_dict() == {
        "form": "10-12B",
        "company": "NEWCO HOLDINGS INC",
        "cik": "1111111",
        "filed": pd.Timestamp("2024-01-05"),
        "path": "edgar/data/1111111/0001.txt",
    }


def test_first_registrations_keep_the_first_exchange_registration_per_company() -> None:
    first = first_registrations(parse_form_index(FORM_INDEX))
    assert list(first["company"]) == ["NEWCO HOLDINGS INC", "OLDCO SPIN CORP"]
    assert list(first["filed"]) == [pd.Timestamp("2024-01-05"), pd.Timestamp("2024-03-01")]


def test_first_registrations_use_the_amendment_only_when_no_original_is_in_the_file() -> None:
    late_index = FORM_INDEX.replace("10-12B      NEWCO", "S-1         NEWCO")
    first = first_registrations(parse_form_index(late_index))
    assert first.iloc[0]["filed"] == pd.Timestamp("2024-02-05")


def test_sec_agent_comes_from_the_environment_and_is_never_invented() -> None:
    with pytest.raises(ValueError, match="SEC_USER_AGENT"):
        sec_user_agent({})
    with pytest.raises(ValueError, match="contact"):
        sec_user_agent({"SEC_USER_AGENT": "generic tool"})
    assert sec_user_agent({"SEC_USER_AGENT": "Name name@example.org"}) == "Name name@example.org"


def test_ticker_list_keeps_listed_us_common_stock_with_dates() -> None:
    listing = parse_ticker_list(TICKERS)
    assert list(listing["ticker"]) == ["AAA", "AAA"]


def test_a_reused_ticker_resolves_by_date() -> None:
    listing = parse_ticker_list(TICKERS)
    early = listed_on(listing, "AAA", pd.Timestamp("2018-01-02"))
    late = listed_on(listing, "AAA", pd.Timestamp("2022-01-03"))
    assert early is not None and early["exchange"] == "NYSE"
    assert late is not None and late["exchange"] == "NASDAQ"
    assert listed_on(listing, "AAA", pd.Timestamp("2020-01-02")) is None
    assert listed_on(listing, "ZZZ", pd.Timestamp("2020-01-02")) is None


def test_exit_counts_leave_out_series_still_trading() -> None:
    assert exits_per_year(parse_ticker_list(TICKERS), pd.Timestamp("2026-01-01")) == {2019: 1}


def test_the_window_is_frozen_in_sessions_and_never_uses_the_first_day() -> None:
    sessions = pd.bdate_range("2024-01-01", periods=WAIT_SESSIONS + HOLD_SESSIONS + 5)
    assert holding_window(sessions) == (sessions[WAIT_SESSIONS], sessions[WAIT_SESSIONS + HOLD_SESSIONS])


def test_a_series_ending_early_leaves_on_its_last_session() -> None:
    sessions = pd.bdate_range("2024-01-01", periods=WAIT_SESSIONS + 10)
    assert holding_window(sessions) == (sessions[WAIT_SESSIONS], sessions[-1])


def test_a_series_shorter_than_the_wait_has_no_trade() -> None:
    assert holding_window(pd.bdate_range("2024-01-01", periods=WAIT_SESSIONS)) is None


def test_trade_cost_has_courtage_exchange_spread_and_slippage_on_both_legs() -> None:
    cost = trade_cost(order=10_000.0, half_spread=0.002, stress=1.0)
    per_leg = 0.0025 + 0.0025 + 0.002 + 0.0005
    assert cost == pytest.approx(2.0 * per_leg)


def test_small_orders_pay_the_minimum_courtage() -> None:
    assert trade_cost(order=100.0, half_spread=0.0, stress=1.0) == pytest.approx(2.0 * (0.01 + 0.0025 + 0.0005))


def test_stress_scales_only_the_spread() -> None:
    gap = trade_cost(10_000.0, 0.002, 2.0) - trade_cost(10_000.0, 0.002, 1.0)
    assert gap == pytest.approx(2.0 * 0.002)


def test_hurdle_adds_the_yearly_kronor_to_the_cost() -> None:
    assert required_annual_excess(50_000.0, 5, 0.002, 1.0, 1_000.0) == pytest.approx(
        trade_cost(10_000.0, 0.002, 1.0) + 0.02
    )


def test_withholding_on_gross_proceeds_needs_a_large_gap() -> None:
    assert withholding_break_even(0.15) == pytest.approx(0.15 / 0.85)
    assert withholding_break_even(0.30) == pytest.approx(0.30 / 0.70)


def test_coverage_gate_stops_before_any_return_is_read() -> None:
    assert coverage_gate(events=200, priced=190, exited=40, exited_priced=36).passed
    assert not coverage_gate(events=100, priced=100, exited=20, exited_priced=20).passed
    assert not coverage_gate(events=200, priced=170, exited=40, exited_priced=36).passed
    assert not coverage_gate(events=200, priced=190, exited=40, exited_priced=30).passed


def test_the_standard_error_shrinks_with_events_and_grows_with_clustering() -> None:
    assert event_standard_error(100, 0.40) == pytest.approx(0.04)
    assert event_standard_error(100, 0.40, cluster_size=5.0, correlation=0.25) == pytest.approx(0.04 * 2**0.5)


def test_power_is_half_when_the_effect_sits_exactly_on_the_threshold() -> None:
    assert power_at(0.08, 100, 0.40) == pytest.approx(0.5)


def test_power_rises_with_effect_and_events() -> None:
    assert power_at(0.13, 150, 0.40) > power_at(0.04, 150, 0.40)
    assert power_at(0.04, 300, 0.40) > power_at(0.04, 150, 0.40)


def test_events_needed_reach_the_requested_power() -> None:
    needed = events_needed(0.04, 0.40, 0.80)
    assert power_at(0.04, needed, 0.40) >= 0.80
    assert power_at(0.04, needed - 1, 0.40) < 0.80


def audit_inputs() -> tuple[dict[str, dict[str, object]], dict[str, object]]:
    evidence: dict[str, dict[str, object]] = {
        "1": {"company": "Two Sources", "last": "2017-01-02", "label0": "event", "list": [["AA", "NYSE", "2017-02-01"]]},
        "2": {"company": "One Source", "last": "2017-01-02", "label0": "event", "list": []},
        "3": {"company": "Open Case", "last": "2017-01-02", "label0": "review_x", "list": []},
        "4": {"company": "Too Early", "last": "2015-08-01", "label0": "event", "list": []},
        "5": {"company": "Abandoned", "last": "2017-01-02", "label0": "review_x", "list": []},
        "6": {"company": "Not One", "last": "2017-01-02", "label0": "review_x", "list": []},
        "7": {"company": "A PERSON", "last": "2019-01-02", "label0": "rejected_no_distribution", "person_like": True},
        "8": {"company": "Text Says No", "last": "2019-01-02", "label0": "rejected_no_distribution"},
        "9": {"company": "Dated Early", "last": "2014-01-02", "label0": "outside_period"},
        "10": {"company": "Undated Early", "last": "2014-01-02", "label0": "review_x", "list": []},
    }
    review: dict[str, object] = {
        "completed": ["1", "2"],
        "unresolved": [{"cik": "3", "reason": "open"}],
        "out_of_period": [{"cik": "4", "day": "2015-09", "reason": "early"}],
        "not_completed_or_not_listed": [{"cik": "5", "reason": "abandoned"}],
        "not_a_spin_off": [{"cik": "6", "reason": "listing"}],
        "other_routes": {"S-1": ["A", "B"], "S-4": ["C"]},
        "second_record": {},
    }
    return evidence, review


def test_event_audit_places_every_company_once() -> None:
    audit = classify_event_universe(*audit_inputs())
    assert audit["registrants"] == 10
    assert audit["confirmed_two_sources"] == 1
    assert audit["confirmed_one_source"] == 1
    assert audit["unresolved"] == 1
    assert audit["verified_exclusions"] == {
        "out_of_period": 1,
        "not_completed_or_not_listed": 1,
        "not_a_spin_off": 1,
        "private_person_or_estate": 1,
        "text_has_no_distribution": 1,
        "registered_too_early": 2,
    }
    assert audit["early_without_a_date"] == 1


def test_bounds_keep_other_routes_outside_the_frozen_count() -> None:
    audit = classify_event_universe(*audit_inputs())
    assert audit["frozen_lower_bound"] == 1
    assert audit["frozen_upper_bound"] == 3
    assert audit["other_route_spin_offs_found"] == 3
    assert audit["all_route_estimate_upper"] == 6


def test_a_named_second_record_confirms_a_renamed_company() -> None:
    evidence, review = audit_inputs()
    review["second_record"] = {"2": "CRA table"}
    assert classify_event_universe(evidence, review)["confirmed_two_sources"] == 2


def test_a_company_on_two_lists_stops_the_audit() -> None:
    evidence, review = audit_inputs()
    review["completed"] = ["1", "2", "3"]
    with pytest.raises(ValueError, match="more than once"):
        classify_event_universe(evidence, review)


def test_an_unplaced_recent_company_stops_the_audit() -> None:
    evidence, review = audit_inputs()
    evidence["11"] = {"company": "Forgotten", "last": "2018-01-02", "label0": "event", "list": []}
    with pytest.raises(ValueError, match="Forgotten"):
        classify_event_universe(evidence, review)


def test_the_minimum_event_decision_follows_the_frozen_limit() -> None:
    assert minimum_event_decision(149) == "fails_minimum_events"
    assert minimum_event_decision(150) == "enough_events"
