"""E13 feasibility rules. Nothing here reads a return: these rules run before any outcome exists."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quant_research.research_edge_e13 import count_form_rows, credential_digest, run_e13_series
from quant_research.edge.e13 import (
    assign_status,
    capture_recapture,
    effective_events,
    evaluate_listing_gate,
    falsifiable_effect,
    heavy_tail_study,
    match_listing,
    net_power,
    overlap_share,
    rank_candidates,
    required_series_guard,
    resolution_probability,
    series_continuity,
    stratified_sample,
    validate_universe,
)

DAY = pd.Timestamp("2018-06-01")


def filings(*rows: tuple[str, str, str]) -> pd.DataFrame:
    return pd.DataFrame(
        {"form": [r[0] for r in rows], "filed": pd.to_datetime([r[1] for r in rows]), "items": [r[2] for r in rows]}
    )


def listing(*rows: tuple[str, str, str]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "ticker": [r[0] for r in rows],
            "startDate": [r[1] for r in rows],
            "endDate": [r[2] for r in rows],
            "exchange": ["NYSE"] * len(rows),
            "assetType": ["Stock"] * len(rows),
        }
    )


def test_universe_rejects_a_merged_company_marked_as_primary() -> None:
    rows = [{"id": "x", "class": "reverse_morris_trust", "primary": True, "reason": "merged at distribution"}]
    with pytest.raises(ValueError, match="primary"):
        validate_universe(rows)


def test_universe_requires_a_reason_for_every_record() -> None:
    with pytest.raises(ValueError, match="reason"):
        validate_universe([{"id": "x", "class": "split_off_exchange", "primary": False, "reason": ""}])


def test_universe_rejects_duplicates() -> None:
    row = {"id": "x", "class": "split_off_exchange", "primary": False, "reason": "exchange offer"}
    with pytest.raises(ValueError, match="twice"):
        validate_universe([row, row])


def test_status_prefers_bankruptcy_over_later_delisting() -> None:
    rows = filings(("8-K", "2019-01-01", "1.03,9.01"), ("25-NSE", "2019-02-01", ""), ("10-K", "2018-12-01", ""))
    status, exit_day = assign_status(rows, DAY)
    assert status == "bankrupt"
    assert exit_day == pd.Timestamp("2019-02-01")


def test_status_finds_acquired_from_completion_report_near_exit() -> None:
    rows = filings(("8-K", "2019-02-01", "2.01,5.01,9.01"), ("25", "2019-02-02", ""))
    assert assign_status(rows, DAY)[0] == "acquired"


def test_status_other_delisting_without_merger_or_bankruptcy() -> None:
    rows = filings(("15-12B", "2019-02-02", ""))
    assert assign_status(rows, DAY)[0] == "delisted_other"


def test_status_listed_when_reports_continue_after_exchange_move() -> None:
    rows = filings(("25-NSE", "2019-02-02", ""), ("10-K", "2020-03-01", ""))
    assert assign_status(rows, DAY) == ("listed", None)


def test_sample_is_repeatable_and_capped_per_stratum() -> None:
    rows = [{"id": str(i), "strata": ["listed"] + (["bankrupt"] if i < 3 else [])} for i in range(30)]
    first = stratified_sample(rows, "seed", 5)
    assert first == stratified_sample(list(reversed(rows)), "seed", 5)
    assert sum(1 for row in rows if row["id"] in first and "bankrupt" in row["strata"]) >= 3
    assert len(first) <= 10
    assert first != stratified_sample(rows, "other", 5)


def test_match_accepts_series_that_runs_to_the_exit() -> None:
    result = match_listing(listing(("ABC", "2018-05-20", "2020-01-10")), ("ABC",), DAY, pd.Timestamp("2020-01-15"))
    assert result["verdict"] == "covered"
    assert result["alias_used"] is False


def test_match_marks_an_alias_instead_of_treating_it_as_the_same_symbol() -> None:
    result = match_listing(listing(("NEW", "2018-06-01", "2026-10-30")), ("OLD", "NEW"), DAY, None)
    assert result["verdict"] == "covered"
    assert result["alias_used"] is True


def test_match_refuses_a_reused_symbol_that_started_years_earlier() -> None:
    result = match_listing(listing(("ABC", "2005-01-03", "2009-01-05")), ("ABC",), DAY, None)
    assert result["verdict"] == "reused_symbol_only"


def test_match_flags_late_start_and_early_end() -> None:
    late = match_listing(listing(("ABC", "2018-09-01", "2026-10-30")), ("ABC",), DAY, None)
    early = match_listing(listing(("ABC", "2018-06-01", "2018-09-01")), ("ABC",), DAY, pd.Timestamp("2020-01-01"))
    assert late["verdict"] == "starts_late"
    assert early["verdict"] == "ends_early"


def test_match_reports_missing_and_stale_listed_company() -> None:
    assert match_listing(listing(("XYZ", "2018-06-01", "2026-10-30")), ("ABC",), DAY, None)["verdict"] == "missing"
    stale = match_listing(listing(("ABC", "2018-06-01", "2019-01-01"), ("XYZ", "2018-06-01", "2026-10-30")), ("ABC",), DAY, None)
    assert stale["verdict"] == "ends_early"


def test_gate_fails_on_survivor_gap_even_when_total_is_high() -> None:
    rows = [{"status": "listed", "verdict": "covered"}] * 18 + [
        {"status": "acquired", "verdict": "covered"},
        {"status": "acquired", "verdict": "missing"},
    ]
    gate = evaluate_listing_gate(rows, 0.90, 0.85, 0.10)
    assert gate["overall"] == pytest.approx(0.95)
    assert gate["passed"] is False
    assert gate["survivor_gap"] == pytest.approx(0.5)


def test_gate_passes_when_all_limits_hold() -> None:
    rows = [{"status": "listed", "verdict": "covered"}] * 10 + [{"status": "bankrupt", "verdict": "covered"}] * 10
    assert evaluate_listing_gate(rows, 0.90, 0.85, 0.10)["passed"] is True


def test_capture_recapture_estimates_the_unseen() -> None:
    assert capture_recapture(80, 60, 50) == pytest.approx(96.0)


def test_capture_recapture_refuses_empty_overlap() -> None:
    with pytest.raises(ValueError):
        capture_recapture(5, 5, 0)


def test_overlap_share_is_one_for_same_day_and_zero_after_hold() -> None:
    assert overlap_share(pd.Timestamp("2018-01-01"), pd.Timestamp("2018-01-01"), 365) == 1.0
    assert overlap_share(pd.Timestamp("2018-01-01"), pd.Timestamp("2019-06-01"), 365) == 0.0
    assert 0.4 < overlap_share(pd.Timestamp("2018-01-01"), pd.Timestamp("2018-07-01"), 365) < 0.6


def test_effective_events_fall_with_dependence() -> None:
    days = [pd.Timestamp("2018-01-01")] * 10
    parents = [str(i) for i in range(10)]
    assert effective_events(days, parents, 365, 0.0, 0.0) == pytest.approx(10.0)
    assert effective_events(days, parents, 365, 0.5, 0.0) == pytest.approx(100.0 / 55.0)
    same = effective_events(days, ["p"] * 2 + parents[2:], 365, 0.0, 0.5)
    assert same < 10.0


def test_net_power_counts_cost_against_the_effect() -> None:
    assert net_power(0.06, 0.04, 100.0, 0.4) < net_power(0.06, 0.0, 100.0, 0.4)
    assert net_power(0.04, 0.04, 100.0, 0.4) == pytest.approx(0.0228, abs=0.001)


def test_falsifiable_effect_shrinks_with_more_events() -> None:
    assert falsifiable_effect(400.0, 0.4) < falsifiable_effect(100.0, 0.4)
    assert falsifiable_effect(100.0, 0.4) == pytest.approx(2 * 0.04 + 0.8416 * 0.04, abs=1e-3)


def test_heavy_tail_study_keeps_size_near_nominal_under_independence() -> None:
    days = [pd.Timestamp("2018-01-01") + pd.Timedelta(days=30 * i) for i in range(60)]
    parents = [str(i) for i in range(60)]
    result = heavy_tail_study(days, parents, 0.5, 0.0, 0.0, 365, 0.0, 0.0, np.random.default_rng(1), 1500)
    assert result["false_positive"] < 0.06
    assert 0.0 <= result["top_three_share_of_positive_mean"]
    assert "ci_half_width" in result


def test_heavy_tail_study_shows_inflated_size_when_dependence_is_ignored() -> None:
    days = [pd.Timestamp("2018-01-01")] * 60
    parents = [str(i) for i in range(60)]
    result = heavy_tail_study(days, parents, 0.5, 0.0, 0.0, 365, 0.2, 0.0, np.random.default_rng(1), 1500)
    assert result["false_positive_ignoring_dependence"] > 0.2
    assert result["false_positive"] < result["false_positive_ignoring_dependence"]


def test_rank_uses_blockers_and_is_not_won_by_a_blocked_candidate() -> None:
    open_row = {"id": "open", "events": 400.0, "sd": 0.4, "cost": 0.02, "effect_low": 0.03, "effect_high": 0.06,
                "prior_low": 0.1, "prior_high": 0.3, "data_low": 0.9, "data_high": 1.0, "hours_low": 20, "hours_high": 40}
    blocked = {**open_row, "id": "blocked", "data_low": 0.0, "data_high": 0.0}
    result = rank_candidates([open_row, blocked], np.random.default_rng(1), 500)
    assert result["open"]["share_first"] == 1.0
    assert result["blocked"]["share_first"] == 0.0


def test_series_guard_refuses_a_retired_credential() -> None:
    assert required_series_guard("abc", "abc") is False
    assert required_series_guard("abc", "def") is True
    assert required_series_guard("", "def") is False


def test_series_continuity_counts_gaps_after_the_distribution_only() -> None:
    calendar = pd.bdate_range("2018-05-01", "2018-06-29")
    sessions = calendar[(calendar >= pd.Timestamp("2018-05-10")) & (calendar != pd.Timestamp("2018-06-13"))]
    result = series_continuity(sessions, calendar, DAY)
    assert result["first"] == "2018-06-01"
    assert result["share"] == pytest.approx(20 / 21)


def test_series_continuity_with_no_sessions_after_the_distribution() -> None:
    calendar = pd.bdate_range("2018-05-01", "2018-06-29")
    assert series_continuity(calendar[:3], calendar, DAY)["sessions"] == 0


def test_series_step_stops_before_any_call_while_the_credential_is_unchanged(tmp_path: Path) -> None:
    retired = tmp_path / "retired.sha256"
    retired.write_text(credential_digest("old value"))
    with pytest.raises(PermissionError, match="not been replaced"):
        run_e13_series(tmp_path, {"TIINGO_API_TOKEN": "old value"}, retired)
    assert not (tmp_path / "data").exists()


def test_series_step_stops_when_no_retired_record_exists(tmp_path: Path) -> None:
    with pytest.raises(PermissionError):
        run_e13_series(tmp_path, {"TIINGO_API_TOKEN": "x"}, tmp_path / "none")


def test_form_rows_are_counted_by_exact_form() -> None:
    text = "SC 13D           ACME 1 2019-01-01 x\nSC 13D/A         ACME 1 2019-01-01 x\n4                ACME\n"
    assert count_form_rows([text], ("SC 13D", "4")) == {"SC 13D": 1, "4": 1}


def test_resolution_rewards_a_tight_interval_over_a_wide_one() -> None:
    generator = np.random.default_rng(3)
    tight = resolution_probability(0.0, 0.02, 0.0, 0.0, 2000.0, 0.2, 0.012, 0.0075, generator, 20000)
    wide = resolution_probability(0.0, 0.02, 0.0, 0.0, 50.0, 0.45, 0.03, 0.03, generator, 20000)
    assert tight["no_edge"] > 0.9
    assert wide["no_edge"] < 0.3
    assert tight["edge"] == pytest.approx(0.0, abs=0.01)


def test_resolution_finds_a_large_real_edge() -> None:
    generator = np.random.default_rng(3)
    result = resolution_probability(0.05, 0.05, 1.0, 1.0, 2000.0, 0.2, 0.012, 0.0075, generator, 20000)
    assert result["edge"] > 0.99
