from pathlib import Path
from typing import Any

import pandas as pd

from quant_research.research_edge_e17 import Fetcher
from quant_research.research_edge_e17_d2 import (
    UNRESOLVED,
    acceptance_bucket,
    blind_sample,
    build_universe_b,
    completeness,
    completion_screen,
    confirmed_exclusions,
    d1_category,
    d2_exclusion,
    first_announcement,
    no_signed_agreement,
)

NY = "America/New_York"
DEAL = "The Company entered into an Agreement and Plan of Merger. Holders will receive $12.50 per share in cash."


def stamp(value: str) -> pd.Timestamp:
    return pd.Timestamp(value, tz=NY)


def filings(rows: list[tuple[str, str, str, str]]) -> pd.DataFrame:
    return pd.DataFrame({"accepted": [stamp(row[0]) for row in rows], "form": [row[1] for row in rows], "items": [row[2] for row in rows], "accession": [row[3] for row in rows], "document": ["main.htm"] * len(rows)})


# Classification rules


def test_plain_cash_merger_stays() -> None:
    assert d2_exclusion(DEAL, "7372", "Our common stock is listed on the Nasdaq Global Market.") is None


def test_spac_by_sic_or_by_words() -> None:
    assert d2_exclusion(DEAL, "6770", "") == "spac"
    assert d2_exclusion("We are a blank check company. " + DEAL, "7372", "") == "spac"


def test_partial_and_issuer_offers_go_but_a_top_up_option_does_not() -> None:
    assert d2_exclusion("Parent commenced a tender offer for up to 5,000,000 shares at $12.50 per share in cash.", "7372", "") == "partial_or_issuer_offer"
    assert d2_exclusion("The Company announced a modified Dutch auction at $12.50 per share in cash.", "7372", "") == "partial_or_issuer_offer"
    top_up = "Under the tender offer the Company granted Parent a top-up option to purchase up to 3,000,000 shares. " + DEAL
    assert d2_exclusion(top_up, "7372", "") is None


def test_half_in_stock_is_mixed() -> None:
    text = "entered into a merger agreement at $2.25 per share in cash, payable half in stock and half in cash"
    assert d2_exclusion(text, "3674", "") == "mixed_consideration"


def test_contingent_payment_near_the_price_goes_but_distant_escrow_does_not() -> None:
    near = "entered into a merger agreement for $2.02 per share in cash plus a contingent cash payment right."
    assert d2_exclusion(near, "7812", "") == "contingent_payment"
    far = DEAL + " " + "x" * 900 + " The paying agent will hold funds in escrow."
    assert d2_exclusion(far, "7812", "") is None


def test_unlisted_needs_the_report_statement_and_no_symbol_tag() -> None:
    report = "There is no established public trading market for our shares."
    assert d2_exclusion(DEAL, "6798", report) == "not_listed"
    assert d2_exclusion("Acme Inc. (NASDAQ: ACME) " + DEAL, "6798", report) is None


def test_exclusion_takes_no_outcome_input() -> None:
    import inspect

    assert list(inspect.signature(d2_exclusion).parameters) == ["announcement", "sic", "annual_report", "window"]


def test_d1_category_maps_only_completions_and_never_guesses_the_rest() -> None:
    assert d1_category({"outcome": "completed", "price": 10.0, "final_price": None}) == "completed_as_agreed"
    assert d1_category({"outcome": "completed", "price": 10.0, "final_price": 10.5}) == "completed_revised"
    assert d1_category({"outcome": "topped", "price": 10.0}) == "topped"
    assert d1_category({"outcome": "pending", "price": 10.0}) == "unknown"
    assert d1_category({"outcome": "superseded", "price": 10.0}) == "unknown"


def test_a_tender_without_a_signed_agreement_is_flagged() -> None:
    assert no_signed_agreement("Parent announced its intention to commence a tender offer at $3.40 in cash per share.")
    assert not no_signed_agreement(DEAL)


def test_only_flagged_deals_can_be_removed_and_only_when_the_call_confirms() -> None:
    import pytest

    flags: dict[str, dict[str, Any]] = {"a": {"exclusion": "not_listed", "no_agreement": False}, "b": {"exclusion": None, "no_agreement": True}, "c": {"exclusion": None, "no_agreement": False}}
    assert confirmed_exclusions(flags, {"b": "no_signed_agreement"}) == {"a": None, "b": "no_signed_agreement", "c": None}
    with pytest.raises(ValueError):
        confirmed_exclusions(flags, {"c": "spac"})


# Completion screen


def test_screen_flags_asset_sale_completion_and_continued_reporting() -> None:
    table = filings(
        [
            ("2010-06-01 08:00", "8-K", "1.01", "a"),
            ("2010-09-29 17:00", "8-K", "1.02", "t"),
            ("2011-03-01 17:00", "8-K", "2.01,9.01", "c"),
            ("2011-11-10 17:00", "10-Q", "", "q"),
        ]
    )
    assert completion_screen(table, stamp("2010-06-01 08:00"), stamp("2011-03-01 17:00"), "c") == ("S1", "S2", "S4")


def test_screen_is_quiet_for_an_ordinary_closing() -> None:
    table = filings([("2010-06-01 08:00", "8-K", "1.01", "a"), ("2010-08-15 17:00", "8-K", "2.01,3.01,5.01", "c"), ("2010-08-16 09:00", "15-12B", "", "f")])
    assert completion_screen(table, stamp("2010-06-01 08:00"), stamp("2010-08-15 17:00"), "c") == ()


def test_screen_flags_a_deal_open_for_more_than_a_year() -> None:
    table = filings([("2010-06-01 08:00", "8-K", "1.01", "a"), ("2011-08-15 17:00", "25-NSE", "", "c")])
    assert completion_screen(table, stamp("2010-06-01 08:00"), stamp("2011-08-15 17:00"), "c") == ("S3",)


# Event identity


def events() -> list[dict[str, Any]]:
    out = [{"event_id": f"{number}|2015-01-01", "target_name": f"CO {number}", "outcome": "completed", "decision_time": "2015-01-02 08:00:00-05:00", "price": 10.0, "final_price": None, "tender": False, "target_cik": str(number), "symbol": "X", "outcome_time": "2015-04-01 17:00:00-04:00"} for number in range(60)]
    out += [{"event_id": f"{number}|2016-01-01", "target_name": f"NC {number}", "outcome": "pending", "decision_time": "2016-01-04 08:00:00-05:00", "price": 5.0, "final_price": None, "tender": True, "target_cik": str(number), "symbol": None, "outcome_time": None} for number in range(100, 120)]
    return out


def test_blind_sample_is_repeatable_and_avoids_earlier_hand_sets() -> None:
    hand = ["0|2015-01-01", "1|2015-01-01"]
    labels = {"CO 2": "completed", "CO 3|2015": "completed", "CO 4|2009": "completed"}
    first = blind_sample(events(), hand, labels, "seed", 10, 5)
    assert first == blind_sample(events(), hand, labels, "seed", 10, 5)
    assert len(first) == len(set(first)) == 15
    assert not {"0|2015-01-01", "1|2015-01-01", "2|2015-01-01", "3|2015-01-01"} & set(first)
    assert sum(1 for value in first if value.endswith("2016-01-01")) == 5
    assert first != blind_sample(events(), hand, labels, "other", 10, 5)


def test_universe_b_keeps_one_row_per_event_and_never_drops_unresolved() -> None:
    cases: dict[str, dict[str, Any]] = {"100|2016-01-01": {"category": "terminated", "outcome_time": "2016-05-02", "confidence": "high"}, "101|2016-01-01": {"category": "terminated", "eligible": False, "eligibility_reason": "partial_offer"}}
    exclusions: dict[str, str | None] = {"5|2015-01-01": "spac"}
    rows = build_universe_b(events(), exclusions, cases, {})
    assert [row["event_id"] for row in rows] == [event["event_id"] for event in events()]
    kept = [row for row in rows if row["in_b"]]
    assert len(kept) == 78
    assert sum(1 for row in kept if row["category"] in UNRESOLVED) == 18  # unadjudicated pending deals stay, as unknown
    removed = {row["event_id"]: (row["rule_exclusion"], row["hand_exclusion"]) for row in rows if not row["in_b"]}
    assert removed == {"5|2015-01-01": ("spac", None), "101|2016-01-01": (None, "partial_offer")}


def test_completeness_counts_unresolved_against_the_break_interval() -> None:
    rows = build_universe_b(events(), {}, {"100|2016-01-01": {"category": "terminated", "outcome_time": "2016-05-02"}}, {})
    result = completeness(rows)
    assert result["terminated"] == 1 and result["resolved"] == 61 and result["unresolved_before_2021"] == 19
    assert not result["passed"]
    assert result["break_share_if_unresolved_broken"] == 20 / 80


# Announcement timestamps and point-in-time limits


class FakeFetcher(Fetcher):
    def __init__(self, texts: dict[str, str]) -> None:
        super().__init__(Path("."), None)
        self.texts = texts

    def text(self, cik: str, accession: str, document: str) -> str:
        return self.texts.get(f"{accession}:{document}", "")

    def exhibits(self, cik: str, accession: str) -> list[str]:
        return ["ex99.htm"] if f"{accession}:ex99.htm" in self.texts else []


FORMS = ["8-K", "DEFA14A"]


def test_first_announcement_takes_the_earliest_filing_that_states_the_deal() -> None:
    table = filings([("2014-02-10 08:00", "8-K", "2.02", "r"), ("2014-02-19 07:05", "8-K", "8.01", "p"), ("2014-02-20 16:30", "8-K", "1.01", "m"), ("2014-02-27 08:00", "8-K", "2.02", "d")])
    fetcher = FakeFetcher({"r:main.htm": "Quarterly results.", "p:main.htm": "See exhibit.", "p:ex99.htm": DEAL, "m:main.htm": DEAL})
    found = first_announcement(fetcher, "1", table, stamp("2014-02-27 08:00"), 12.5, FORMS, 45)
    assert found is not None and found["accession"] == "p" and found["document"] == "ex99.htm"
    assert pd.Timestamp(found["decision_time"]) == stamp("2014-02-19 07:05")


def test_first_announcement_never_reaches_the_d1_decision_or_past_the_lookback() -> None:
    table = filings([("2013-12-01 08:00", "8-K", "8.01", "old"), ("2014-02-27 08:00", "8-K", "1.01", "d"), ("2014-03-05 08:00", "8-K", "8.01", "late")])
    fetcher = FakeFetcher({"old:main.htm": DEAL, "d:main.htm": DEAL, "late:main.htm": DEAL})
    assert first_announcement(fetcher, "1", table, stamp("2014-02-27 08:00"), 12.5, FORMS, 45) is None


def test_a_proposal_without_an_agreement_is_not_an_announcement() -> None:
    table = filings([("2014-02-19 07:05", "8-K", "8.01", "p")])
    fetcher = FakeFetcher({"p:main.htm": "The Board received an unsolicited non-binding proposal of $12.50 per share in cash."})
    assert first_announcement(fetcher, "1", table, stamp("2014-02-27 08:00"), 12.5, FORMS, 45) is None


def test_d1_price_with_an_agreement_counts_even_when_the_price_wording_is_unusual() -> None:
    table = filings([("2014-02-19 07:05", "8-K", "8.01", "p")])
    fetcher = FakeFetcher({"p:main.htm": "The Company signed a definitive agreement to be acquired; stockholders get $12.50 for every share held."})
    assert first_announcement(fetcher, "1", table, stamp("2014-02-27 08:00"), 12.5, FORMS, 45) is not None


def test_acceptance_buckets() -> None:
    assert acceptance_bucket(stamp("2014-02-19 07:05")) == "before_open"
    assert acceptance_bucket(stamp("2014-02-19 09:30")) == "session"
    assert acceptance_bucket(stamp("2014-02-19 16:00")) == "after_close"
    assert acceptance_bucket(stamp("2014-02-22 10:00")) == "weekend"


def test_universe_b_decision_time_is_an_sec_acceptance_and_entry_follows_it() -> None:
    timing = {"0|2015-01-01": {"earlier": {"decision_time": "2014-12-30 17:15:00-05:00", "accession": "x"}}}
    rows = build_universe_b(events()[:2], {}, {}, timing)
    assert rows[0]["decision_moved"] and pd.Timestamp(rows[0]["entry_open"]) == stamp("2014-12-31 09:30")
    assert not rows[1]["decision_moved"] and pd.Timestamp(rows[1]["entry_open"]) == stamp("2015-01-02 09:30")
    assert all(pd.Timestamp(row["entry_open"]) > pd.Timestamp(row["decision_time"]) for row in rows)


def test_universe_b_decision_fields_do_not_depend_on_any_outcome() -> None:
    base = events()[:3]
    changed = [event | {"outcome": "broken", "outcome_time": "2015-02-01 10:00:00-05:00", "final_price": 1.0} for event in base]
    keys = ("event_id", "decision_time", "entry_open", "price", "tender", "in_b", "rule_exclusion")
    assert [[row[key] for key in keys] for row in build_universe_b(base, {}, {}, {})] == [[row[key] for key in keys] for row in build_universe_b(changed, {}, {}, {})]


def test_hand_removed_deals_return_with_their_offer_outcome_for_the_selection_check() -> None:
    cases: dict[str, dict[str, Any]] = {"0|2015-01-01": {"eligible": False, "eligibility_reason": "not_listed", "category": "unknown", "as_if_category": "terminated"}}
    rows = build_universe_b(events()[:3], {}, cases, {})
    assert not rows[0]["in_b"] and rows[0]["as_if_category"] == "terminated"
    assert rows[1]["as_if_category"] == "completed_as_agreed"
