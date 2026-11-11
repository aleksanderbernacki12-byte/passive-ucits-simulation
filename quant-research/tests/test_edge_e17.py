import numpy as np
import pandas as pd
import pytest

from quant_research.edge.merger_arb import (
    acceptance_in_new_york,
    announcement_terms,
    cash_price,
    classify_outcome,
    cumulative_incidence,
    decision_view,
    eligibility,
    kaplan_meier,
    next_open,
    nyse_holidays,
    open_counts,
    power_mde,
    retrospective_view,
    shared_break_sd,
    shares_outstanding,
    wilson,
)

NY = "America/New_York"


def test_edgar_acceptance_z_is_utc_not_new_york() -> None:
    # Real: Auspex SC14D9C 0001193125-15-110543, JSON 12:25:59Z, filing index page "Accepted 2015-03-30 08:25:59".
    assert acceptance_in_new_york("2015-03-30T12:25:59.000Z") == pd.Timestamp("2015-03-30 08:25:59", tz=NY)
    assert acceptance_in_new_york("2015-05-05T20:48:40.000Z") == pd.Timestamp("2015-05-05 16:48:40", tz=NY)


def test_next_open_same_day_before_the_bell_next_day_after() -> None:
    assert next_open(pd.Timestamp("2015-03-30 08:25:59", tz=NY)) == pd.Timestamp("2015-03-30 09:30", tz=NY)
    assert next_open(pd.Timestamp("2015-03-30 09:30:00", tz=NY)) == pd.Timestamp("2015-03-31 09:30", tz=NY)
    assert next_open(pd.Timestamp("2015-04-02 17:00", tz=NY)) == pd.Timestamp("2015-04-06 09:30", tz=NY)  # Good Friday 2015-04-03


def test_holiday_calendar_known_dates() -> None:
    days = nyse_holidays(2012)
    assert pd.Timestamp("2012-10-29") in days and pd.Timestamp("2012-10-30") in days
    assert pd.Timestamp("2022-06-20") in nyse_holidays(2022)
    assert pd.Timestamp("2021-12-31") not in nyse_holidays(2021)  # Saturday New Year is not moved to Friday by the NYSE
    assert pd.Timestamp("2022-12-31") not in nyse_holidays(2022)


AUSPEX = (
    "Teva Pharmaceutical Industries Ltd. (NYSE: TEVA) and Auspex Pharmaceuticals, Inc. (NASDAQ: ASPX) today announced that the companies "
    "have entered into a definitive agreement under which Teva will acquire Auspex for $101.00 per share in cash, or a total enterprise "
    "value of approximately $3.5 billion. Under the terms of the merger agreement, a subsidiary of Teva will commence a tender offer. "
    "The transaction is not subject to any financing condition and is subject to the expiration of the waiting period under the "
    "Hart-Scott-Rodino Antitrust Improvements Act. The transaction is expected to close in the second quarter of 2015."
)


def test_cash_tender_terms_from_real_wording() -> None:
    terms = announcement_terms(AUSPEX)
    assert terms.price == 101.0 and terms.agreement and terms.tender and not terms.stock_or_mixed
    assert terms.symbol == "TEVA"  # The first tag names the buyer; the listing check only needs some exchange tag in the target text
    assert terms.no_financing_condition and not terms.financing_condition and "hsr" in terms.regulators
    assert terms.expected_close is not None and terms.expected_close.startswith("second quarter of 2015")


@pytest.mark.parametrize(
    ("text", "price"),
    [
        ("holders will receive $14.00 per share in cash, without interest", 14.0),
        ("converted into the right to receive $8.50 in cash, without interest", 8.5),
        ("an offer to purchase all shares at a price of $27.25 per share, net to the seller in cash", 27.25),
        ("for $3.10 in cash for each outstanding share of common stock", 3.10),
        ("no consideration is mentioned", None),
    ],
)
def test_cash_price_patterns(text: str, price: float | None) -> None:
    assert cash_price(text) == price


def test_mixed_consideration_is_excluded() -> None:
    text = "Under the agreement, Audience stockholders will receive $2.51 in cash per share and 0.0425 shares of Knowles common stock for each share."
    terms = announcement_terms(text + " (NASDAQ: ADNC) The companies entered into a merger agreement.")
    assert terms.stock_or_mixed
    assert eligibility(terms, 100e6, 25e6, 1e9) == ("excluded", "stock_or_mixed")


def test_cvr_and_distress_and_size() -> None:
    base = "ABCD entered into a merger agreement (NASDAQ: ABCD) for $5.00 per share in cash"
    assert eligibility(announcement_terms(base + " plus one contingent value right"), 1e8, 25e6, 1e9)[1] == "contingent_value_right"
    assert eligibility(announcement_terms(base + " approved by the Bankruptcy Court under Chapter 11"), 1e8, 25e6, 1e9)[1] == "distressed"
    assert eligibility(announcement_terms(base), 2e7, 25e6, 1e9)[1] == "below_minimum"
    assert eligibility(announcement_terms(base), 2e9, 25e6, 1e9)[0] == "large"
    assert eligibility(announcement_terms(base), 3e8, 25e6, 1e9) == ("primary", "eligible")


def test_shares_from_cover_page() -> None:
    cover = "As of May 1, 2015, there were 32,456,789 shares of the registrant's common stock outstanding."
    assert shares_outstanding(cover) == 32_456_789


def _filings(rows: list[tuple[str, str, str, str]]) -> pd.DataFrame:
    return pd.DataFrame(
        [{"accession": a, "form": f, "items": i, "accepted": pd.Timestamp(t, tz=NY)} for a, f, i, t in rows]
    )


CENSOR = pd.Timestamp("2022-12-31")


def test_completion_from_item_2_01() -> None:
    after = _filings([("a1", "SC 14D9/A", "", "2015-04-20 17:00"), ("a2", "8-K", "1.02,2.01,3.01,5.01", "2015-05-05 16:48")])
    assert classify_outcome(after, CENSOR, {})["outcome"] == "completed"


def test_item_3_01_alone_is_not_completion() -> None:
    after = _filings([("a1", "8-K", "3.01", "2016-01-10 16:00")])
    assert classify_outcome(after, CENSOR, {})["outcome"] == "pending"


def test_failed_deal_is_broken_with_its_own_date() -> None:
    after = _filings([("t1", "8-K", "1.02,8.01", "2016-03-01 16:00"), ("x", "8-K", "2.02", "2016-04-01 16:00")])
    texts = {"t1": "On February 29, the Company and Parent agreed to terminate the Agreement and Plan of Merger."}
    result = classify_outcome(after, CENSOR, texts)
    assert result["outcome"] == "broken" and result["outcome_time"] == pd.Timestamp("2016-03-01 16:00", tz=NY)


def test_unrelated_item_1_02_does_not_break_a_deal() -> None:
    after = _filings([("t1", "8-K", "1.02", "2016-03-01 16:00"), ("c1", "8-K", "2.01,5.01", "2016-05-01 16:00")])
    texts = {"t1": "The Company terminated its office lease with the landlord."}
    assert classify_outcome(after, CENSOR, texts)["outcome"] == "completed"


def test_topped_by_superior_proposal() -> None:
    after = _filings([("t1", "8-K", "1.02", "2016-03-01 16:00"), ("c1", "8-K", "2.01,5.01", "2016-06-01 16:00")])
    texts = {"t1": "The Company terminated the merger agreement to accept a superior proposal from another bidder."}
    result = classify_outcome(after, CENSOR, texts)
    assert result["outcome"] == "topped" and result["later_completion_time"] is not None


def test_topped_by_new_agreement_within_30_days() -> None:
    after = _filings([("t1", "8-K", "1.02", "2016-03-01 16:00"), ("n1", "8-K", "1.01", "2016-03-15 08:00")])
    texts = {"t1": "the merger agreement was terminated", "n1": "entered into an Agreement and Plan of Merger with NewCo"}
    assert classify_outcome(after, CENSOR, texts)["outcome"] == "topped"


def test_outcome_after_censor_is_pending() -> None:
    after = _filings([("c1", "8-K", "2.01,5.01", "2023-02-01 16:00")])
    assert classify_outcome(after, CENSOR, {})["outcome"] == "pending"


def _history() -> pd.DataFrame:
    rows = [
        {"event_id": "e1", "kind": "announcement", "available_at": pd.Timestamp("2016-01-04 08:00", tz=NY), "price": 10.0, "target_cik": "1"},
        {"event_id": "e1", "kind": "amendment", "available_at": pd.Timestamp("2016-02-01 08:00", tz=NY), "price": 11.0, "target_cik": "1"},
        {"event_id": "e1", "kind": "outcome", "available_at": pd.Timestamp("2016-04-01 16:00", tz=NY), "outcome": "completed", "target_cik": "1"},
        {"event_id": "e2", "kind": "announcement", "available_at": pd.Timestamp("2016-03-01 08:00", tz=NY), "price": 5.0, "target_cik": "2"},
        {"event_id": "e2", "kind": "outcome", "available_at": pd.Timestamp("2016-05-01 16:00", tz=NY), "outcome": "broken", "target_cik": "2"},
    ]
    return pd.DataFrame(rows)


def test_decision_view_holds_no_future_rows_or_outcome_columns() -> None:
    view = decision_view(_history(), pd.Timestamp("2016-02-15", tz=NY))
    assert list(view["event_id"]) == ["e1"]
    assert "outcome" not in view.columns and "kind" not in view.columns
    assert list(view["price"]) == [10.0]  # the later amendment to 11.00 is invisible


def test_decision_view_never_contains_an_outcome_at_any_time() -> None:
    history = _history()
    for moment in pd.date_range("2015-12-01", "2016-12-31", freq="7D", tz=NY):
        view = decision_view(history, moment)
        assert "outcome" not in view.columns
        assert set(view["event_id"]) <= set(history[history["available_at"] <= moment]["event_id"])


def test_retrospective_view_keeps_everything_in_time_order() -> None:
    view = retrospective_view(_history())
    assert len(view) == 5 and view[view["event_id"] == "e1"]["kind"].tolist() == ["announcement", "amendment", "outcome"]


def test_wilson_interval_bounds() -> None:
    low, high = wilson(10, 100)
    assert 0.05 < low < 0.10 < high < 0.18


def test_kaplan_meier_censoring() -> None:
    table = kaplan_meier([1, 2, 2, 3, 4], [True, True, False, True, False])
    assert table["survival"].tolist() == pytest.approx([0.8, 0.6, 0.3])


def test_cumulative_incidence_competing_causes_sum_to_one_without_censoring() -> None:
    durations = [1, 2, 3, 4]
    causes = ["completed", "broken", "completed", "completed"]
    done = cumulative_incidence(durations, causes, "completed")["incidence"].iloc[-1]
    broken = cumulative_incidence(durations, causes, "broken")["incidence"].iloc[-1]
    assert done + broken == pytest.approx(1.0) and broken == pytest.approx(0.25)


def test_open_counts_by_month() -> None:
    months = pd.period_range("2016-01", "2016-04", freq="M")
    counts = open_counts([pd.Timestamp("2016-01-15")], [pd.Timestamp("2016-03-02")], months)
    assert counts.tolist() == [1, 1, 1, 0]


def test_power_mde_falls_with_more_deals() -> None:
    few = power_mde(np.full(180, 5), 0.02, 0.25, 0.02, 0.005, 2.0, 0.8416)
    many = power_mde(np.full(180, 40), 0.02, 0.25, 0.02, 0.005, 2.0, 0.8416)
    assert many < few


def test_shared_break_sd_is_market_floor_without_clustering() -> None:
    open_deals = np.full(120, 1000)
    breaks = np.full(120, 20)
    assert shared_break_sd(breaks, open_deals, 0.02, 0.25, 0.005) == pytest.approx(0.005)


@pytest.mark.parametrize(
    ("cover", "shares"),
    [
        # Real 2015 cover lines: Pericom 10-K, Dot Hill 10-Q, Alteva 10-Q, Dover Saddlery 10-K.
        ("As of August 28, 2015 the Registrant had outstanding 21,856,000 shares of common stock. DOCUMENTS", 21_856_000),
        ("The registrant had 62,332,870 shares of common stock, $0.001 par value, outstanding as of July 31, 2015 .", 62_332_870),
        ("The number of shares of Alteva, Inc. common stock outstanding as of August 7, 2015 was 6,000,731. Table", 6_000_731),
        (
            "aggregate market value held by non-affiliates was $19,358,107. Shares outstanding of the Registrant's common stock at March 23, 2015: 5,409,492.",
            5_409_492,
        ),
    ],
)
def test_shares_outstanding_real_cover_wordings(cover: str, shares: int) -> None:
    assert shares_outstanding(cover) == shares


def test_real_anthem_cigna_proposal_is_not_a_cash_agreement() -> None:
    # Real 425, 2015-06-22: "submitted a proposal to acquire Cigna Corporation (NYSE: CI) for $184 per share in cash and stock".
    text = "This morning, we announced that we submitted a proposal to acquire Cigna Corporation (NYSE: CI) for $184 per share in cash and stock."
    terms = announcement_terms(text)
    assert terms.stock_or_mixed and not terms.agreement


def test_agreement_needs_to_be_entered_into() -> None:
    signed = announcement_terms("Borderfree (NASDAQ: BRDR) today announced that it has entered into a definitive agreement to be acquired for $14.00 per share in cash.")
    mentioned = announcement_terms("Any merger agreement would be subject to due diligence. The offer of $14.00 per share in cash is non-binding.")
    assert signed.agreement and not mentioned.agreement


def test_expected_close_from_announcement_wording() -> None:
    from quant_research.edge.merger_arb import expected_close_date

    day = pd.Timestamp("2015-03-30")
    assert expected_close_date("second quarter of 2015", day) == pd.Timestamp("2015-06-30")
    assert expected_close_date("first half of 2016", day) == pd.Timestamp("2016-06-30")
    assert expected_close_date("the end of 2015", day) == pd.Timestamp("2015-12-31")
    assert expected_close_date("fourth quarter", day) == pd.Timestamp("2015-12-31")
    assert expected_close_date("first quarter", day) == pd.Timestamp("2016-03-31")
    assert expected_close_date("a timely manner", day) is None


def test_business_days_between_skips_weekend_and_holiday() -> None:
    from quant_research.edge.merger_arb import business_days_between

    assert business_days_between(pd.Timestamp("2015-04-02"), pd.Timestamp("2015-04-06")) == 1  # Good Friday and weekend
    assert business_days_between(pd.Timestamp("2015-04-06"), pd.Timestamp("2015-04-06")) == 0


def test_decision_fields_never_name_an_outcome() -> None:
    from quant_research.edge.merger_arb import DECISION_FIELDS

    forbidden = {"outcome", "outcome_time", "outcome_accession", "final_price", "later_completion_time", "agreement_amendments", "amendment_accessions"}
    assert not forbidden & set(DECISION_FIELDS)


def test_decision_view_drops_outcome_columns_even_when_present_on_announcement_rows() -> None:
    history = _history()
    history.loc[0, "outcome"] = "completed"  # a leaked column on an announcement row must still never reach the view
    view = decision_view(history, pd.Timestamp("2016-12-31", tz=NY))
    assert "outcome" not in view.columns


def test_episodes_split_on_a_year_gap_and_keep_forms() -> None:
    from quant_research.research_edge_e17 import episodes

    rows = pd.DataFrame(
        {
            "form": ["SC14D9C", "SC 14D9", "PREM14A", "DEFM14A"],
            "company": ["Auspex", "Auspex", "Auspex", "Auspex"],
            "cik": ["1454189"] * 4,
            "filed": ["2015-03-30", "2015-04-07", "2017-01-10", "2017-02-20"],
            "path": ["a", "b", "c", "d"],
        }
    )
    table = episodes(rows)
    assert len(table) == 2
    assert table.iloc[0]["first_discovery"] == pd.Timestamp("2015-03-30") and table.iloc[0]["forms"] == "SC 14D9,SC14D9C"
    assert table.iloc[1]["first_discovery"] == pd.Timestamp("2017-01-10")


def test_termination_of_the_merger_agreement_wording() -> None:
    after = _filings([("t1", "8-K", "1.02,8.01", "2008-05-12 16:00")])
    texts = {"t1": "Cumulus Media Inc. announced the termination of the Agreement and Plan of Merger with the investor group."}
    assert classify_outcome(after, CENSOR, texts)["outcome"] == "broken"


def test_new_agreement_supersedes_an_open_earlier_one() -> None:
    from quant_research.edge.merger_arb import apply_supersession

    first = {"event_id": "a", "target_cik": "1", "stratum": "primary", "decision_time": "2007-04-02 08:00:00-04:00", "outcome": "broken", "outcome_time": "2009-04-23 16:00:00-04:00"}
    second = {"event_id": "b", "target_cik": "1", "stratum": "primary", "decision_time": "2008-11-21 08:00:00-05:00", "outcome": "broken", "outcome_time": "2009-04-23 16:00:00-04:00", "announcement_accession": "x"}
    result = {event["event_id"]: event for event in apply_supersession([first, second])}
    assert result["a"]["outcome"] == "superseded" and result["a"]["outcome_time"].startswith("2008-11-21")
    assert result["b"]["outcome"] == "broken"


def test_earlier_deal_that_ended_first_is_untouched() -> None:
    from quant_research.edge.merger_arb import apply_supersession

    first = {"event_id": "a", "target_cik": "1", "stratum": "primary", "decision_time": "2007-04-02 08:00:00-04:00", "outcome": "broken", "outcome_time": "2008-01-10 16:00:00-05:00"}
    second = {"event_id": "b", "target_cik": "1", "stratum": "primary", "decision_time": "2008-11-21 08:00:00-05:00", "outcome": "completed", "outcome_time": "2009-04-23 16:00:00-04:00"}
    assert apply_supersession([first, second])[0]["outcome"] == "broken"


@pytest.mark.parametrize(
    "boilerplate",
    [
        # Real 8-K wording that is not a termination (Advance America, RAE Systems, ATS Medical, Neff).
        "the occurrence of any event or other circumstance that could lead to the termination of the Merger Agreement",
        "Upon termination of the Merger Agreement under specified circumstances, the Company will be required to pay Purchaser a termination fee",
        "advances up to $30.0 million from May 21, 2010 until the termination of the Merger Agreement",
        "until the earlier of (a) the Effective Time and (b) the termination of the Merger Agreement, Neff has agreed",
        "The Company may terminate the Merger Agreement under certain circumstances, including if its Board receives a superior proposal",
    ],
)
def test_termination_boilerplate_is_not_a_termination(boilerplate: str) -> None:
    after = _filings([("t1", "8-K", "1.01,1.02", "2012-04-23 16:00")])
    assert classify_outcome(after, CENSOR, {"t1": boilerplate})["outcome"] == "pending"


@pytest.mark.parametrize(
    ("text", "outcome"),
    [
        ("On March 31, 2008, Transmeridian Exploration Incorporated terminated the Agreement and Plan of Merger, by and among Parent and the Company.", "broken"),
        ("the proposal to adopt the Agreement and Plan of Merger did not receive the necessary votes. Therefore, the Merger Agreement was terminated after the Special Meeting.", "broken"),
        ("the parties determined to cease efforts to seek CFIUS clearance and entered into a Termination Agreement, pursuant to which they mutually terminated the Merger Agreement", "broken"),
        ("On May 26, 2009, SumTotal terminated the Agreement and Plan of Merger dated April 23, 2009 (the AKKR Merger Agreement) in order to enter into the Merger Agreement with Vista", "topped"),
    ],
)
def test_actual_terminations_from_real_wording(text: str, outcome: str) -> None:
    after = _filings([("t1", "8-K", "1.02,8.01", "2009-05-27 08:00")])
    assert classify_outcome(after, CENSOR, {"t1": text})["outcome"] == outcome


def test_completion_items_win_over_item_1_02_in_the_same_filing() -> None:
    after = _filings([("c1", "8-K", "1.02,2.01,3.01,5.01", "2012-04-23 16:00")])
    texts = {"c1": "In connection with the Merger, the Company terminated its credit agreement. The Merger Agreement was terminated in part."}
    assert classify_outcome(after, CENSOR, texts)["outcome"] == "completed"
