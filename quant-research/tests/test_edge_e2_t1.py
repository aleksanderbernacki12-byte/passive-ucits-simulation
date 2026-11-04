"""SYNTHETIC data only. Separates what a switch adds from what the market happens to do."""

import numpy as np
import pandas as pd
import pytest

from quant_research.data.model import BAR_COLUMNS, InstrumentHistory
from quant_research.edge.dual_class import CostScenario, FeePlan, LegMarket
from quant_research.edge.switching import (
    EpisodeSettings,
    PairCosts,
    attribute_episode,
    decide_t1,
    find_owner_episodes,
    independent_clusters,
    pair_deviation,
    placebo_means,
    simulate_cash_case,
    total_return,
    year_t,
)

FREE = CostScenario("free", FeePlan("none", 0.0, 0.0), 1.0, 0.0, 0.0, 0.015)
SETTINGS = EpisodeSettings(
    median_window=20, threshold=0.02, exit_share=0.5, maximum_holding_days=10, execution_delay_days=1,
    minimum_turnover=1_000_000.0, price_grid=0.001, grid_window=5, grid_share=0.95, maximum_days_waiting=3,
    first_signal=pd.Timestamp("2015-01-01"), last=pd.Timestamp("2030-12-31"),
)


def history(days: pd.DatetimeIndex, closes: np.ndarray, dividends: dict[str, float] | None = None, volume: float = 1_000_000.0) -> InstrumentHistory:
    bars = pd.DataFrame({column: closes for column in BAR_COLUMNS}, index=days)
    bars["volume"] = volume
    paid = pd.Series(dividends or {}, dtype=float)
    paid.index = pd.to_datetime(paid.index)
    return InstrumentHistory("X", "SEK", bars, paid, pd.Series(dtype=float, index=pd.DatetimeIndex([])))


def test_a_market_rise_gives_absolute_return_but_no_incremental_return() -> None:
    days = pd.bdate_range("2015-01-01", periods=5)
    rising = np.array([100.0, 102.0, 104.0, 108.0, 110.0])
    home, other = history(days, rising), history(days, rising * 0.5)
    result = attribute_episode(home, other, days[0], days[4], market_return=0.10)
    assert result.absolute == pytest.approx(0.10)
    assert result.relative == pytest.approx(0.0)
    assert result.convergence == pytest.approx(0.0)
    assert result.market == pytest.approx(0.10)
    assert result.company_beyond_market == pytest.approx(0.0)


def test_a_falling_market_with_closing_gap_loses_absolutely_but_earns_relatively() -> None:
    days = pd.bdate_range("2015-01-01", periods=3)
    home = history(days, np.array([100.0, 90.0, 80.0]))
    other = history(days, np.array([100.0, 92.0, 84.0]))
    result = attribute_episode(home, other, days[0], days[2], market_return=-0.2)
    assert result.absolute == pytest.approx(-0.16)
    assert result.relative == pytest.approx(0.04)
    assert result.convergence == pytest.approx(np.log(100.0 / 100.0) - np.log(80.0 / 84.0))


def test_dividend_counts_in_total_return_and_splits_off_from_convergence() -> None:
    days = pd.bdate_range("2015-01-01", periods=3)
    closes = np.array([100.0, 100.0, 100.0])
    home = history(days, closes)
    other = history(days, closes, {str(days[1].date()): 2.0})
    assert total_return(other, days[0], days[2]) == pytest.approx(0.02)
    result = attribute_episode(home, other, days[0], days[2], market_return=0.0)
    assert result.relative == pytest.approx(0.02)
    assert result.convergence == pytest.approx(0.0)


def test_dividend_on_the_entry_date_belongs_to_the_seller() -> None:
    days = pd.bdate_range("2015-01-01", periods=3)
    other = history(days, np.full(3, 100.0), {str(days[0].date()): 5.0, str(days[2].date()): 1.0})
    assert total_return(other, days[0], days[2]) == pytest.approx(0.01)


def _pair(days: pd.DatetimeIndex, home_closes: np.ndarray, other_closes: np.ndarray, volume: float = 100_000.0) -> tuple[InstrumentHistory, InstrumentHistory]:
    return history(days, home_closes, volume=volume), history(days, other_closes, volume=volume)


def _gap_path(length: int, start: int, stop: int, size: float) -> tuple[pd.DatetimeIndex, np.ndarray, np.ndarray]:
    days = pd.bdate_range("2015-01-01", periods=length)
    other = np.full(length, 100.0)
    home = np.full(length, 100.0)
    home[start:stop] = np.round(100.0 * (1.0 + size), 2)
    return days, home, other


def test_owner_acts_only_when_the_class_it_owns_is_expensive() -> None:
    days, home, other = _gap_path(50, 30, 34, 0.05)
    rich, plain = _pair(days, home, other)
    episodes, _ = find_owner_episodes(rich, plain, SETTINGS, "P")
    assert len(episodes) == 1
    cheap_home, rich_other = _pair(days, other, home)
    episodes, _ = find_owner_episodes(cheap_home, rich_other, SETTINGS, "P")
    assert episodes.empty


def test_entry_is_one_day_after_the_signal_and_exit_one_day_after_closure() -> None:
    days, home, other = _gap_path(50, 30, 34, 0.05)
    episodes, _ = find_owner_episodes(*_pair(days, home, other), SETTINGS, "P")
    row = episodes.iloc[0]
    assert row["signal_date"] == days[30]
    assert row["entry_date"] == days[31]
    assert row["exit_signal_date"] == days[34]
    assert row["exit_date"] == days[35]
    assert row["relative"] == pytest.approx(101.0 / 100.0 * 100.0 / 100.0 - 1.0 + 0.0, abs=0.06)


def test_same_gap_does_not_count_again_until_it_has_gone_below_the_threshold() -> None:
    days = pd.bdate_range("2015-01-01", periods=80)
    other = np.full(80, 100.0)
    home = np.full(80, 100.0)
    home[30:70] = 105.0
    settings = EpisodeSettings(**{**SETTINGS.__dict__, "median_window": 20, "maximum_holding_days": 5})
    episodes, _ = find_owner_episodes(*_pair(days, home, other), settings, "P")
    assert len(episodes) == 1
    assert episodes.iloc[0]["ended_by"] == "time"


def test_future_prices_do_not_change_an_earlier_signal() -> None:
    days, home, other = _gap_path(50, 30, 34, 0.05)
    changed = home.copy()
    changed[31:] = 150.0
    first = pair_deviation(*_pair(days, home, other), SETTINGS)
    second = pair_deviation(*_pair(days, changed, other), SETTINGS)
    assert first.loc[: days[30]].equals(second.loc[: days[30]])


def test_thin_day_gives_no_signal() -> None:
    days, home, other = _gap_path(50, 30, 34, 0.05)
    first, second = _pair(days, home, other)
    second.bars.loc[days[30:34], "volume"] = 10.0
    episodes, _ = find_owner_episodes(first, second, SETTINGS, "P")
    assert episodes.empty


def test_rescaled_prices_give_no_signal() -> None:
    days, home, other = _gap_path(50, 30, 34, 0.05)
    episodes, _ = find_owner_episodes(*_pair(days, home * 0.8123457, other * 0.8123457), SETTINGS, "P")
    assert episodes.empty


def test_pair_costs_charge_four_legs_for_owner_and_two_for_cash() -> None:
    plan = FeePlan("flat", 0.0, 50.0)
    scenario = CostScenario("x", plan, 1.0, 0.0, 0.0, 0.015)
    costs = PairCosts(LegMarket(0.001, 1e9), LegMarket(0.002, 1e9))
    assert costs.owner_cycle(100_000.0, scenario) == pytest.approx(4 * 50.0 / 100_000.0 + 2 * 0.003)
    assert costs.cash_cycle_in_other(100_000.0, scenario) == pytest.approx(2 * 50.0 / 100_000.0 + 2 * 0.002)


def test_cash_case_keeps_market_loss_that_owner_case_would_not_show() -> None:
    days = pd.bdate_range("2015-01-01", periods=60)
    falling = 100.0 * 0.995 ** np.arange(60)
    home = np.round(falling, 2)
    other = np.round(falling, 2)
    home[30:34] = np.round(home[30:34] * 1.05, 2)
    pairs = {"P": _pair(days, home, other)}
    result = simulate_cash_case(pairs, {"P": PairCosts(LegMarket(0.0, 1e9), LegMarket(0.0, 1e9))}, FREE, 100_000.0, SETTINGS, {"P": 0.02})
    assert len(result.episodes) == 1
    row = result.episodes.iloc[0]
    assert row["absolute"] < 0.0
    assert row["versus_matched"] > row["absolute"]
    assert result.drawdown > 0.0
    assert 0.0 < result.utilization < 1.0


def test_year_t_treats_a_year_as_one_observation() -> None:
    frame = pd.DataFrame({"year": [2017] * 50 + [2018, 2019], "value": [0.01] * 50 + [0.02, 0.03]})
    means = np.array([0.01, 0.02, 0.03])
    assert year_t(frame, "value") == pytest.approx(means.mean() / (means.std(ddof=1) / np.sqrt(3)))


def test_overlapping_episodes_form_one_cluster() -> None:
    frame = pd.DataFrame(
        {
            "entry_date": pd.to_datetime(["2017-01-02", "2017-01-10", "2017-03-01"]),
            "exit_date": pd.to_datetime(["2017-01-15", "2017-01-20", "2017-03-05"]),
        }
    )
    assert independent_clusters(frame) == 2


def test_placebo_draws_keep_counts_and_are_repeatable() -> None:
    days = pd.bdate_range("2015-01-01", periods=120)
    closes = 100.0 + np.arange(120) * 0.1
    pairs = {"P": _pair(days, np.round(closes, 2), np.round(closes, 2))}
    episodes = pd.DataFrame({"pair": ["P", "P"], "holding_days": [5, 7]})
    first = placebo_means(pairs, episodes, SETTINGS, 50, 7)
    second = placebo_means(pairs, episodes, SETTINGS, 50, 7)
    assert len(first) == 50
    assert np.array_equal(first, second)
    assert first.mean() == pytest.approx(0.0)


def test_decision_needs_every_requirement() -> None:
    passing = {f"R{index}": True for index in range(1, 9)}
    assert decide_t1(passing) == "provisionally_supported"
    assert decide_t1({**passing, "R3": False}) == "rejected"
    assert decide_t1({**passing, "R1": False}) == "insufficient"
