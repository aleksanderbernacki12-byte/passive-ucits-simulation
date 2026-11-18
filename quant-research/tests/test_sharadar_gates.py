import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quant_research.edge.sec_signals import (
    e14_events,
    first_reported_eps,
    header_url,
    initial_13d_candidates,
    parse_sec_header,
    quarterly_eps,
    standardized_surprise,
    top_decile_trailing,
)
from quant_research.edge.sharadar_gates import (
    Positions,
    adjusted_sigma,
    build_panel,
    carry_over_pairs,
    coverage,
    daily_portfolio,
    distribution_consistent,
    draw_from_cells,
    drop_repeats,
    effective_months,
    entry_sessions,
    last_price_near_delisting,
    link_events,
    mde_annual,
    parse_french_monthly,
    placebo_power,
    prepare_cells,
    residual_sigma,
    security_master,
    split_consistent,
    total_z,
    trailing_volatility,
)
from quant_research.research_sharadar_gates import run_sharadar_gate
from tests.sharadar_synthetic import MARKER, build_world


def master_rows() -> pd.DataFrame:
    return pd.DataFrame([
        {"table": "SEP", "permaticker": "1", "ticker": "OLD1", "category": "Domestic Common Stock", "secfilings": "x?CIK=0000000011",
         "firstpricedate": "2005-01-03", "lastpricedate": "2009-12-31", "isdelisted": "Y", "siccode": "2834"},
        {"table": "SEP", "permaticker": "2", "ticker": "REUSE", "category": "Domestic Common Stock", "secfilings": "x?CIK=0000000022",
         "firstpricedate": "2010-03-01", "lastpricedate": "2022-12-30", "isdelisted": "N", "siccode": "3571"},
        {"table": "SEP", "permaticker": "3", "ticker": "A", "category": "Domestic Common Stock Secondary Class", "secfilings": "x?CIK=0000000033",
         "firstpricedate": "2000-01-03", "lastpricedate": "2022-12-30", "isdelisted": "N", "siccode": "6021"},
        {"table": "SEP", "permaticker": "4", "ticker": "B", "category": "Domestic Common Stock Primary Class", "secfilings": "x?CIK=0000000033",
         "firstpricedate": "2001-01-03", "lastpricedate": "2022-12-30", "isdelisted": "N", "siccode": "6021"},
        {"table": "SFP", "permaticker": "5", "ticker": "FUND", "category": "ETF", "secfilings": "x?CIK=0000000044",
         "firstpricedate": "2001-01-03", "lastpricedate": "2022-12-30", "isdelisted": "N", "siccode": ""},
    ])


def test_identity_links_on_cik_and_date_never_on_ticker() -> None:
    master = security_master(master_rows())
    events = pd.DataFrame({"cik": ["11", "11", "22", "33", "44"],
                           "day": pd.to_datetime(["2008-05-01", "2011-05-01", "2011-05-01", "2011-05-01", "2011-05-01"])})
    linked = link_events(events, master)
    assert linked["ticker"].iloc[0] == "OLD1" and pd.isna(linked["ticker"].iloc[1])
    assert linked["link"].tolist() == ["linked", "unlinked", "linked", "ambiguous", "unlinked"]
    assert linked["ticker"].iloc[3] == "B"
    assert bool(linked["delisted"].iloc[0]) and linked["sic2"].iloc[2] == 35


def test_entry_sessions_respect_the_open_and_filing_days() -> None:
    calendar = pd.bdate_range("2020-01-06", "2020-01-17")
    stamps = pd.Series(pd.to_datetime(["2020-01-07 09:00", "2020-01-07 09:31", "2020-01-11 10:00"]))
    assert entry_sessions(stamps, calendar, intraday=True).dt.strftime("%m-%d").tolist() == ["01-07", "01-08", "01-13"]
    assert entry_sessions(pd.Series(pd.to_datetime(["2020-01-07"])), calendar, intraday=False).iloc[0] == pd.Timestamp("2020-01-08")


def test_repeats_within_the_holding_window_are_dropped() -> None:
    calendar = pd.bdate_range("2020-01-01", periods=200)
    events = pd.DataFrame({"cik": ["1", "1", "1", "2"], "entry": calendar[[0, 10, 70, 10]]})
    kept = drop_repeats(events, calendar, "cik", 63)
    assert sorted(kept["entry"].tolist()) == sorted([calendar[0], calendar[70], calendar[10]])


def test_coverage_separates_link_rate_and_delisted_gap() -> None:
    linked = pd.DataFrame({"link": ["linked", "linked", "linked", "unlinked"], "delisted": [False, True, True, None]})
    result = coverage(linked, pd.Series([True, True, False, False]))
    assert result.linked_share == 0.5 and result.entry_share_active == 1.0 and result.entry_share_delisted == 0.5
    assert result.gap_pp == pytest.approx(50.0)


def test_coverage_drops_only_unlinked_events_known_as_another_security_type() -> None:
    linked = pd.DataFrame({"link": ["linked", "linked", "unlinked", "unlinked"], "delisted": [False, False, None, None]})
    fund = pd.Series([False, True, True, False])
    result = coverage(linked, pd.Series([True, True, False, False]), fund)
    assert result.linked_share == pytest.approx(2 / 3) and result.out_of_universe_share == 0.25
    assert result.absent_share == pytest.approx(1 / 3)


def test_corporate_action_checks() -> None:
    assert split_consistent(10.0, 20.0, 10.2, 10.2, 2.0, 0.005)
    assert not split_consistent(10.0, 20.0, 10.2, 10.2, 3.0, 0.005)
    assert distribution_consistent(9.8, 10.0, 10.0, 10.0, 0.2, 0.005)
    assert not distribution_consistent(9.8, 10.0, 10.0, 10.0, 0.5, 0.005)
    calendar = pd.bdate_range("2020-01-01", periods=30)
    assert last_price_near_delisting(calendar[20], calendar[24], calendar, 5)
    assert not last_price_near_delisting(calendar[10], calendar[24], calendar, 5)


def tiny_prices() -> pd.DataFrame:
    days = pd.bdate_range("2022-11-01", "2023-01-31")
    rows = []
    for ticker, start in (("X", 100.0), ("Y", 50.0)):
        close = start * (1.0 + 0.01 * np.arange(len(days)))
        rows.append(pd.DataFrame({"ticker": ticker, "date": days, "open": close * 0.99, "close": close, "closeadj": close,
                                  "closeunadj": close, "volume": 1000.0}))
    return pd.concat(rows, ignore_index=True)


def test_panel_cuts_the_holdout_and_portfolio_uses_open_on_entry() -> None:
    panel = build_panel(tiny_prices(), pd.Series({"X": 28, "Y": 35}), pd.Timestamp("2022-12-30"))
    assert panel.days.max() == pd.Timestamp("2022-12-30")
    positions = Positions(np.array([0]), np.array([30]), np.array([32]))
    daily, count = daily_portfolio(panel, positions)
    assert count[30:33].tolist() == [1.0, 1.0, 1.0] and np.isnan(daily[29])
    assert daily[30] == pytest.approx(1.0 / 0.99 - 1.0, rel=1e-5)
    assert daily[31] == pytest.approx(panel.close_to_close[31, 0], rel=1e-6)
    assert set(np.unique(panel.size_group[25:])) == {2, 4}


def test_residual_sigma_and_mde_reproduce_frozen_numbers() -> None:
    rng = np.random.default_rng(1)
    months = pd.period_range("2006-01", periods=204, freq="M")
    factors = pd.DataFrame(rng.normal(0, 0.04, (204, 4)), index=months, columns=["Mkt-RF", "SMB", "HML", "Mom"]).assign(RF=0.001)
    noise = rng.normal(0, 0.02, 204)
    portfolio = pd.Series(0.001 + factors[["Mkt-RF", "SMB", "HML", "Mom"]].to_numpy() @ np.array([1.0, 0.5, -0.2, 0.1]) + noise, index=months)
    sigma, residuals = residual_sigma(portfolio, factors)
    assert sigma == pytest.approx(0.02, rel=0.15) and len(residuals) == 204
    assert total_z(0.05 / 3, 0.8) == pytest.approx(3.236, abs=1e-3)
    assert mde_annual(0.0182, 204, 3.236) == pytest.approx(0.0495, abs=5e-4)


def test_placebos_match_cells_exclude_signal_names_and_are_deterministic(tmp_path: Path) -> None:
    world = build_world(tmp_path)
    prices = pd.read_csv(world.root / "sharadar" / "SHARADAR_SEP.csv")
    tickers = pd.read_csv(world.root / "sharadar" / "SHARADAR_TICKERS.csv", dtype=str)
    sic = security_master(tickers).set_index("ticker")["sic2"]
    panel = build_panel(prices, sic, pd.Timestamp("2022-12-30"))
    signal = Positions(np.array([1, 2, 3]), np.array([100, 120, 140]), np.array([162, 182, 202]))
    cells = prepare_cells(panel, signal, 365)
    for number, (start, length) in enumerate(zip(cells.offsets, cells.lengths, strict=True)):
        cell = cells.flat[start:start + length]
        assert not set(cell) & {1, 2, 3}
        if length:
            assert set(panel.size_group[signal.start[number] - 1][cell]) == {panel.size_group[signal.start[number] - 1][signal.security[number]]}
    months = pd.period_range("2008-01", "2012-12", freq="M")
    factors = pd.DataFrame(0.0, index=months, columns=["Mkt-RF", "SMB", "HML", "Mom"]).assign(RF=0.0)
    factors[:] = np.random.default_rng(3).normal(0, 0.03, factors.shape)
    first = placebo_power(panel, signal, factors, portfolios=5, seed="s", label="E12", window_days=365, holding=63, block=3, draws=50)
    second = placebo_power(panel, signal, factors, portfolios=5, seed="s", label="E12", window_days=365, holding=63, block=3, draws=50)
    assert np.array_equal(first.sigma, second.sigma) and first.months_with_positions >= 4


def test_placebo_keeps_one_name_through_overlapping_signals_of_one_issuer(tmp_path: Path) -> None:
    world = build_world(tmp_path)
    prices = pd.read_csv(world.root / "sharadar" / "SHARADAR_SEP.csv")
    tickers = pd.read_csv(world.root / "sharadar" / "SHARADAR_TICKERS.csv", dtype=str)
    panel = build_panel(prices, security_master(tickers).set_index("ticker")["sic2"], pd.Timestamp("2022-12-30"))
    signal = Positions(np.array([1, 1, 1, 2]), np.array([100, 130, 400, 130]), np.array([162, 192, 462, 192]))
    later, earlier = carry_over_pairs(signal)
    assert later.tolist() == [1] and earlier.tolist() == [0]
    cells = prepare_cells(panel, signal, 365)
    rng = np.random.default_rng(0)
    carried = 0
    for _ in range(20):
        placebo = draw_from_cells(panel, signal, cells, rng, 63, (later, earlier))
        first = placebo.security[placebo.start == 100]
        second = placebo.security[placebo.start == 130]
        if first.size and panel.last_index[first[0]] >= 130:
            assert first[0] in second.tolist()
            carried += 1
    assert carried > 0


def test_volatility_window_ends_before_the_signal_day() -> None:
    panel = build_panel(tiny_prices(), pd.Series({"X": 28, "Y": 35}), pd.Timestamp("2022-12-30"))
    entry = 40
    calm = trailing_volatility(panel, Positions(np.array([0]), np.array([entry]), np.array([entry])), window=20, gap=2)
    panel.close_to_close[entry - 1:entry + 1, 0] = np.array([0.5, -0.5], dtype=panel.close_to_close.dtype)
    assert np.array_equal(calm, trailing_volatility(panel, Positions(np.array([0]), np.array([entry]), np.array([entry])), window=20, gap=2))
    panel.close_to_close[entry - 2, 0] = 0.5
    assert trailing_volatility(panel, Positions(np.array([0]), np.array([entry]), np.array([entry])), window=20, gap=2)[0] > calm[0]


def test_power_corrections_only_raise_sigma() -> None:
    assert effective_months(200, 0.0) == 200 and effective_months(200, -0.3) == 200
    assert effective_months(200, 0.2) == pytest.approx(200 * 0.8 / 1.2)
    assert adjusted_sigma(0.015, 0.8, 204, 204.0) == pytest.approx(0.015)
    assert adjusted_sigma(0.015, 1.2, 204, 204.0) == pytest.approx(0.018)
    assert adjusted_sigma(0.015, float("nan"), 204, 102.0) == pytest.approx(0.015 * np.sqrt(2))
    assert mde_annual(adjusted_sigma(0.0182, 1.0, 204, 136.0), 204, 3.236) == pytest.approx(mde_annual(0.0182, 136, 3.236))


def test_french_parser_stops_at_annual_block() -> None:
    text = "intro\n\n,Mkt-RF,SMB,HML,RF\n200601,1.00,2.00,-1.00,0.10\n200602,0.50,0.00,0.00,0.10\n\n Annual Factors\n2006,1,1,1,1\n"
    frame = parse_french_monthly(text, ["Mkt-RF", "SMB", "HML", "RF"])
    assert len(frame) == 2 and frame["Mkt-RF"].iloc[0] == pytest.approx(0.01)


def test_end_to_end_gate_runs_on_synthetic_data_and_exports_only_allowlisted_fields(tmp_path: Path) -> None:
    world = build_world(tmp_path)
    console = io.StringIO()
    run_sharadar_gate("E12", world.export, None, console=console, environment=world.environment)
    exported = (world.export / "E12_export.json").read_text()
    report = json.loads(exported)
    assert MARKER not in exported and MARKER not in console.getvalue()
    assert report["evaluation"] == "not_exported_section_8" and "C1" not in report
    assert report["placebo_portfolios"] == 200 and report["P1"] in {"pass", "fail"}
    assert "mean_positions_per_month" not in report and "positions_executable" not in report
    assert report["sigma_m_adjusted"] >= report["sigma_m_upper80_median"] and report["months_effective"] <= report["months_with_positions"]
    assert report["P1"] == ("pass" if report["sigma_m_adjusted"] <= report["sigma_m_upper80_limit"] else "fail")
    assert len(report["config_sha256"]) == 64
    full = json.loads((world.root / "out" / "E12_full.json").read_text())
    assert full["evaluation"]["actions_checked"] > 0 and full["evaluation"]["actions_passed"] == full["evaluation"]["actions_checked"]
    assert full["evaluation"]["delisted_checked"] > 0 and full["evaluation"]["delisted_last_price_share"] == 1.0


HEADER = """<SEC-HEADER>
<ACCEPTANCE-DATETIME>20190102163015
<TYPE>SC 13D
<SUBJECT-COMPANY>
<COMPANY-DATA>
<CIK>0000012345
</COMPANY-DATA>
</SUBJECT-COMPANY>
<FILED-BY>
<COMPANY-DATA>
<CIK>0000099999
</COMPANY-DATA>
</FILED-BY>
"""


def test_13d_header_candidates_and_self_filings() -> None:
    parsed = parse_sec_header(HEADER)
    assert parsed["accepted"] == pd.Timestamp("2019-01-02 16:30:15") and parsed["subject_cik"] == "12345" and parsed["filer_ciks"] == "99999"
    index = pd.DataFrame({"form": ["SC 13D", "SC 13D/A", "SC 13D"], "path": ["edgar/data/1/0000000001-19-000001.txt",
                          "edgar/data/1/0000000001-19-000002.txt", "edgar/data/2/0000000001-19-000001.txt"]})
    assert initial_13d_candidates(index)["accession"].tolist() == ["0000000001-19-000001"]
    assert header_url("edgar/data/1/0000000001-19-000001.txt").endswith("000000000119000001/0000000001-19-000001.hdr.sgml")
    headers = pd.DataFrame([{**parsed, "accession": "a"}, {**parse_sec_header(HEADER.replace("0000099999", "0000012345")), "accession": "b"}])
    assert e14_events(headers, pd.Timestamp("2010-01-01"), pd.Timestamp("2022-12-30"))["cik"].tolist() == ["12345"]


def test_eps_is_first_reported_and_q4_is_derived() -> None:
    subs = pd.DataFrame({"adsh": ["q1", "q2", "q3", "k", "q1r"], "cik": "7", "form": ["10-Q", "10-Q", "10-Q", "10-K", "10-Q"],
                         "period": ["20200331", "20200630", "20200930", "20201231", "20200331"], "fy": "2020",
                         "fp": ["Q1", "Q2", "Q3", "FY", "Q1"], "accepted": ["2020-05-01 16:00", "2020-08-01 16:00", "2020-11-01 16:00",
                                                                           "2021-02-20 16:00", "2021-05-01 16:00"]})
    nums = pd.DataFrame({"adsh": ["q1", "q1", "q2", "q3", "k", "q1r"], "tag": ["EarningsPerShareBasic", "EarningsPerShareDiluted",
                         "EarningsPerShareDiluted", "EarningsPerShareDiluted", "EarningsPerShareDiluted", "EarningsPerShareDiluted"],
                         "uom": "USD", "ddate": ["20200331", "20200331", "20200630", "20200930", "20201231", "20200331"],
                         "qtrs": ["1", "1", "1", "1", "4", "1"], "value": [0.12, 0.10, 0.2, 0.3, 1.0, 9.9], "segments": "", "coreg": ""})
    first = first_reported_eps(subs, nums)
    assert first.set_index("fp").loc["Q1", "eps"] == pytest.approx(0.10)
    quarterly = quarterly_eps(first)
    assert quarterly.set_index("fp").loc["FY", "eps"] == pytest.approx(0.4)
    undated = first.copy()
    undated.loc[undated["fp"] == "Q2", "fy"] = None
    assert "Q2" not in set(quarterly_eps(undated)["fp"])


def test_sue_needs_full_history_and_decile_uses_only_earlier_months() -> None:
    rows = [{"cik": "1", "fy": 2010 + q // 4, "fp": ["Q1", "Q2", "Q3", "FY"][q % 4], "accepted": pd.Timestamp("2010-05-01") + pd.DateOffset(months=3 * q),
             "eps": 0.1 * q + (0.05 if q % 3 else -0.05)} for q in range(16)]
    quarterly = quarterly_eps(pd.DataFrame(rows).assign(form="10-Q"))
    surprises = standardized_surprise(quarterly, history=8)
    assert len(surprises) == 16 - 4 - 8
    rng = np.random.default_rng(2)
    base = pd.DataFrame({"cik": "c", "accepted": pd.to_datetime("2015-01-01") + pd.to_timedelta(rng.integers(0, 150, 600), unit="D"),
                         "sue": rng.normal(0, 1, 600)})
    picked = top_decile_trailing(base, months=3)
    future = pd.concat([base, pd.DataFrame({"cik": ["z"], "accepted": [pd.Timestamp("2015-05-30")], "sue": [1e9]})], ignore_index=True)
    early = picked[picked["accepted"] < pd.Timestamp("2015-05-01")]
    again = top_decile_trailing(future, months=3)
    assert early["threshold"].tolist() == again[again["accepted"] < pd.Timestamp("2015-05-01")]["threshold"].tolist()


def test_event_summary_counts_repeats_overlap_and_late_timestamps() -> None:
    from quant_research.research_sharadar_events import summarize_events

    frame = pd.DataFrame({"cik": ["1", "1", "2", "3"],
                          "accepted": ["2019-01-02 16:31:00", "2019-01-10 10:00:00", "2019-01-05 08:00:00", "2019-06-03 18:00:00"]})
    result = summarize_events(frame, "accepted", 63, "2019-01-01", "2019-12-31")
    assert result["rows"] == 4 and result["issuers"] == 3 and result["same_issuer_within_holding"] == 1
    assert result["weekend_share"] == 0.25 and result["after_1730_share"] == 0.25 and result["before_0930_share"] == 0.25
    assert result["issuer_effective_n"] == pytest.approx(16 / 6) and result["months"] == 12
