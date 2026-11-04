"""E4 point-in-time rules: nothing may be known before FI published it, and later corrections stay in the future."""

import pandas as pd
import pytest

from quant_research.edge.dual_class import CostScenario, FeePlan, LegMarket
from quant_research.edge.insider import (
    EXPORT_ROW_LIMIT,
    cluster_signals,
    collapse_events,
    first_session_after,
    is_truncated,
    known_at,
    normalise_export,
    qualifying_purchases,
    required_excess,
    routine_class,
)
from quant_research.research_edge_e4 import cost_gate_rows

HEADER = (
    "Publiceringsdatum;Emittent;LEI-kod;Anmälningsskyldig;Person i ledande ställning;Befattning;Närstående;"
    "Korrigering;Beskrivning av korrigering;Är förstagångsrapportering;Är kopplad till aktieprogram;Karaktär;"
    "Instrumenttyp;Instrumentnamn;ISIN;Transaktionsdatum;Volym;Volymsenhet;Pris;Valuta;Handelsplats;Status;"
)


def row(published: str = "2020-03-10 10:00:00", person: str = "A", trade: str = "2020-03-09 00:00:00", **kw: str) -> str:
    values = {
        "corr": "", "first": "Ja", "program": "", "nature": "Förvärv", "kind": "Aktie", "volume": "1000,0",
        "unit": "Antal", "price": "12,5", "currency": "SEK", "venue": "NASDAQ STOCKHOLM AB", "status": "Aktuell",
        "isin": "SE0000000001", "associate": "",
    } | kw
    return (
        f"{published};Bolag AB;LEI1;{person};{person};VD;{values['associate']};{values['corr']};;{values['first']};"
        f"{values['program']};{values['nature']};{values['kind']};Bolag;{values['isin']};{trade};{values['volume']};"
        f"{values['unit']};{values['price']};{values['currency']};{values['venue']};{values['status']};"
    )


def frame(*rows: str) -> pd.DataFrame:
    return normalise_export("\n".join([HEADER, *rows]), salt="test")


def test_export_is_parsed_without_keeping_names() -> None:
    data = frame(row(person="Anna Andersson"))
    assert "Anna" not in " ".join(str(value) for value in data.iloc[0].to_numpy())
    assert data.loc[0, "value_sek"] == pytest.approx(12_500.0)
    assert data.loc[0, "published"] == pd.Timestamp("2020-03-10 10:00:00")


def test_person_key_is_stable_and_depends_on_the_salt() -> None:
    first = normalise_export("\n".join([HEADER, row(person="A")]), salt="one").loc[0, "person_key"]
    again = normalise_export("\n".join([HEADER, row(person="A")]), salt="one").loc[0, "person_key"]
    other = normalise_export("\n".join([HEADER, row(person="A")]), salt="two").loc[0, "person_key"]
    assert str(first) == str(again)
    assert str(first) != str(other)


def test_truncation_is_detected_at_the_export_limit() -> None:
    assert is_truncated(pd.DataFrame({"x": range(EXPORT_ROW_LIMIT)}))
    assert not is_truncated(pd.DataFrame({"x": range(EXPORT_ROW_LIMIT - 1)}))


def test_later_cancelled_or_revised_filing_still_counts_because_it_was_public_then() -> None:
    data = frame(row(status="Makulerad"), row(person="B", status="Reviderad"))
    assert len(qualifying_purchases(data)) == 2


@pytest.mark.parametrize(
    "change",
    [
        {"nature": "Teckning"},
        {"nature": "Tilldelning"},
        {"nature": "Avyttring"},
        {"kind": "Teckningsoption"},
        {"program": "Ja"},
        {"venue": "Utanför handelsplats"},
        {"price": "0,0"},
        {"unit": "Belopp"},
        {"currency": "USD"},
        {"corr": "Ja", "first": ""},
    ],
)
def test_non_market_purchases_and_corrections_are_not_signals(change: dict[str, str]) -> None:
    assert qualifying_purchases(frame(row(**change))).empty


def test_known_at_hides_filings_and_corrections_published_later() -> None:
    data = frame(row(published="2020-03-10 10:00:00"), row(published="2020-03-11 09:00:00", corr="Ja", first=""))
    assert len(known_at(data, pd.Timestamp("2020-03-10 12:00:00"))) == 1
    assert len(known_at(data, pd.Timestamp("2020-03-11 09:00:00"))) == 2


def test_events_collapse_tranches_and_keep_the_first_publication() -> None:
    data = frame(row(published="2020-03-10 10:00:00"), row(published="2020-03-10 11:00:00", price="13,0"))
    events = collapse_events(qualifying_purchases(data))
    assert len(events) == 1
    assert events.loc[0, "value_sek"] == pytest.approx(25_500.0)
    assert events.loc[0, "published"] == pd.Timestamp("2020-03-10 10:00:00")


def test_identical_rows_filed_twice_count_once() -> None:
    events = collapse_events(qualifying_purchases(frame(row(), row())))
    assert events.loc[0, "value_sek"] == pytest.approx(12_500.0)


def test_cluster_is_dated_when_the_second_person_became_public_not_when_they_traded() -> None:
    data = frame(
        row(person="A", published="2020-03-02 10:00:00", trade="2020-03-01 00:00:00"),
        row(person="B", published="2020-03-20 18:00:00", trade="2020-03-03 00:00:00"),
    )
    signals = cluster_signals(collapse_events(qualifying_purchases(data)), window_days=30, minimum_people=2)
    assert len(signals) == 1
    assert signals.loc[0, "signal_time"] == pd.Timestamp("2020-03-20 18:00:00")


def test_one_person_alone_is_no_cluster() -> None:
    data = frame(row(published="2020-03-02 10:00:00", trade="2020-03-01 00:00:00"), row(trade="2020-03-05 00:00:00"))
    assert cluster_signals(collapse_events(qualifying_purchases(data)), 30, 2).empty


def test_purchases_outside_the_window_are_no_cluster() -> None:
    data = frame(
        row(person="A", published="2020-01-02 10:00:00", trade="2020-01-01 00:00:00"),
        row(person="B", published="2020-03-20 10:00:00", trade="2020-03-19 00:00:00"),
    )
    assert cluster_signals(collapse_events(qualifying_purchases(data)), 30, 2).empty


def test_a_filing_published_during_the_session_is_tradable_only_next_session() -> None:
    assert first_session_after(pd.Timestamp("2020-03-10 10:00:00")) == pd.Timestamp("2020-03-11")


def test_a_filing_published_before_the_open_is_tradable_that_day() -> None:
    assert first_session_after(pd.Timestamp("2020-03-10 08:00:00")) == pd.Timestamp("2020-03-10")


def test_a_friday_evening_filing_is_tradable_on_monday() -> None:
    assert first_session_after(pd.Timestamp("2020-03-13 22:00:00")) == pd.Timestamp("2020-03-16")


def test_routine_needs_the_same_month_in_three_prior_years() -> None:
    history = pd.DataFrame(
        {
            "person_key": ["p"] * 3,
            "trade_date": pd.to_datetime(["2017-03-01", "2018-03-05", "2019-03-09"]),
            "published": pd.to_datetime(["2017-03-02", "2018-03-06", "2019-03-10"]),
        }
    )
    assert routine_class(history, "p", pd.Timestamp("2020-03-15")) == "routine"
    assert routine_class(history, "p", pd.Timestamp("2020-06-15")) == "opportunistic"


def test_too_short_a_history_stays_unclassified() -> None:
    history = pd.DataFrame(
        {
            "person_key": ["p", "p"],
            "trade_date": pd.to_datetime(["2018-03-05", "2019-03-09"]),
            "published": pd.to_datetime(["2018-03-06", "2019-03-10"]),
        }
    )
    assert routine_class(history, "p", pd.Timestamp("2020-03-15")) == "unclassified"


def test_routine_ignores_history_published_after_the_decision_year_began() -> None:
    history = pd.DataFrame(
        {
            "person_key": ["p"] * 3,
            "trade_date": pd.to_datetime(["2017-03-01", "2018-03-05", "2019-03-09"]),
            "published": pd.to_datetime(["2017-03-02", "2018-03-06", "2020-02-01"]),
        }
    )
    assert routine_class(history, "p", pd.Timestamp("2020-03-15")) == "unclassified"


def test_required_excess_adds_the_annual_hurdle_to_the_round_trip() -> None:
    plan = FeePlan("flat", 0.0, 100.0)
    scenario = CostScenario("x", plan, 1.0, 0.0, 0.0, 0.015)
    market = LegMarket(half_spread=0.005, daily_turnover=1e9)
    # Two legs of 1 % courtage and 0.5 % half spread, plus 1000 kr spread over 10 trades of 10000 kr.
    assert required_excess(10_000.0, 10.0, market, scenario, 1_000.0) == pytest.approx(0.03 + 0.01)


def test_required_excess_refuses_zero_trades() -> None:
    plan = FeePlan("flat", 0.0, 100.0)
    scenario = CostScenario("x", plan, 1.0, 0.0, 0.0, 0.015)
    with pytest.raises(ValueError):
        required_excess(10_000.0, 0.0, LegMarket(0.005, 1e9), scenario, 1_000.0)


def test_cost_gate_skips_orders_below_the_minimum_and_counts_trades_from_holding_time() -> None:
    config = {
        "plan": [{"name": "flat", "rate": 0.0, "minimum": 10.0}],
        "gate": {
            "capital_sek": [50_000.0],
            "positions": [5, 100],
            "hold_months": [6],
            "minimum_order_sek": 5_000.0,
            "slippage": 0.0,
            "impact_coefficient": 0.0,
            "daily_volatility": 0.02,
            "annual_hurdle_sek": 1_000.0,
        },
        "segment": [{"name": "s", "half_spread": 0.01, "daily_turnover_sek": 1e6}],
    }
    rows = cost_gate_rows(config)
    assert len(rows) == 1
    assert rows[0]["trades_per_year"] == pytest.approx(10.0)
    # Two legs: 10 kr on 10000 kr and 1 % half spread each. Hurdle: 1000 kr over 100000 kr traded.
    assert rows[0]["required_excess_per_trade"] == pytest.approx(0.022 + 0.01)


def test_filings_before_the_instrument_field_existed_are_kept_and_flagged() -> None:
    purchases = qualifying_purchases(frame(row(kind="")))
    assert len(purchases) == 1
    assert bool(purchases.iloc[0]["instrument_unverified"])


def test_a_named_share_is_not_flagged_as_unverified() -> None:
    assert not bool(qualifying_purchases(frame(row())).iloc[0]["instrument_unverified"])
