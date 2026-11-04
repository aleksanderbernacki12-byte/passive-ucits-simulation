"""SYNTHETIC data only. Fee plans are passed in; nothing here says anything about real share-class prices."""

import math

import numpy as np
import pandas as pd
import pytest

from quant_research.edge.dual_class import (
    CostScenario,
    FeePlan,
    LegMarket,
    annual_profit,
    capacity_limited_profit,
    gate_decision,
    best_plan_for_order,
    break_even_closure,
    courtage,
    entry_exit_cost,
    measure_deviation,
    required_deviation,
    round_trip_cost,
    single_switch_cost,
    spread_from_ohlc,
    usable_days,
)

MELLAN = FeePlan("Mellan", 0.00069, 69.0)
FAST = FeePlan("Fast", 0.0, 99.0)
MINI = FeePlan("Mini", 0.0025, 1.0)
FREE = FeePlan("none", 0.0, 0.0)
LIQUID = LegMarket(half_spread=0.0005, daily_turnover=100_000_000.0)
THIN = LegMarket(half_spread=0.002, daily_turnover=1_000_000.0)
SIMPLE = CostScenario("x", MELLAN, 1.0, 0.0, 0.0, 0.015)


def test_courtage_uses_minimum_below_break_point_and_rate_above() -> None:
    assert courtage(50_000.0, MELLAN) == pytest.approx(69.0)
    assert courtage(200_000.0, MELLAN) == pytest.approx(138.0)
    assert courtage(100_000.0, FAST) == pytest.approx(99.0)


def test_best_plan_depends_on_order_size() -> None:
    plans = [MINI, MELLAN, FAST]
    assert best_plan_for_order(10_000.0, plans).name == "Mini"
    assert best_plan_for_order(100_000.0, plans).name == "Mellan"
    assert best_plan_for_order(200_000.0, plans).name == "Fast"


def test_single_switch_has_two_legs_and_both_spreads() -> None:
    cost = single_switch_cost(50_000.0, THIN, LIQUID, SIMPLE)
    assert cost == pytest.approx(2 * 69.0 / 50_000.0 + 0.002 + 0.0005)


def test_round_trip_is_four_legs_and_twice_a_switch() -> None:
    cost = round_trip_cost(50_000.0, THIN, LIQUID, SIMPLE)
    assert cost == pytest.approx(4 * 69.0 / 50_000.0 + 2 * (0.002 + 0.0005))
    assert cost == pytest.approx(2 * single_switch_cost(50_000.0, THIN, LIQUID, SIMPLE))


def test_minimum_commission_makes_small_orders_much_dearer() -> None:
    small = round_trip_cost(10_000.0, LIQUID, LIQUID, SIMPLE)
    large = round_trip_cost(100_000.0, LIQUID, LIQUID, SIMPLE)
    assert small - large == pytest.approx(4 * 69.0 / 10_000.0 - 4 * 69.0 / 100_000.0)


def test_spread_multiplier_slippage_and_impact_are_added_per_leg() -> None:
    scenario = CostScenario("y", FREE, 2.0, 0.001, 0.5, 0.015)
    impact_thin = 0.5 * 0.015 * math.sqrt(50_000.0 / 1_000_000.0)
    impact_liquid = 0.5 * 0.015 * math.sqrt(50_000.0 / 100_000_000.0)
    expected = 2 * (2.0 * 0.002 + 2.0 * 0.0005 + 2 * 0.001 + impact_thin + impact_liquid)
    assert round_trip_cost(50_000.0, THIN, LIQUID, scenario) == pytest.approx(expected)


def test_impact_grows_with_order_size() -> None:
    scenario = CostScenario("y", FREE, 1.0, 0.0, 1.0, 0.015)
    assert round_trip_cost(200_000.0, THIN, THIN, scenario) > round_trip_cost(50_000.0, THIN, THIN, scenario)


def test_entering_from_cash_costs_more_than_already_owning() -> None:
    assert entry_exit_cost(50_000.0, LIQUID, SIMPLE) == pytest.approx(2 * (69.0 / 50_000.0 + 0.0005))


def test_gap_need_not_close_fully() -> None:
    assert required_deviation(0.01, 0.5) == pytest.approx(0.02)
    assert required_deviation(0.01, 1.0) == pytest.approx(0.01)
    assert break_even_closure(0.01, 0.04) == pytest.approx(0.25)
    assert break_even_closure(0.01, 0.005) == pytest.approx(2.0)
    with pytest.raises(ValueError):
        required_deviation(0.01, 0.0)


def test_annual_profit_is_capped_by_cycles_and_uses_only_profitable_episodes() -> None:
    deviations = [0.04] * 20 + [0.001] * 5
    profit = annual_profit(deviations, 1.0, 100_000.0, 0.01, 0.5, 12)
    assert profit == pytest.approx(12 * 100_000.0 * (0.5 * 0.04 - 0.01))
    assert annual_profit([0.001], 1.0, 100_000.0, 0.01, 0.5, 12) == 0.0


def test_annual_profit_divides_by_number_of_years() -> None:
    assert annual_profit([0.04] * 4, 2.0, 100_000.0, 0.01, 0.5, 12) == pytest.approx(2 * 100_000.0 * 0.01)


def test_deviation_uses_only_earlier_days() -> None:
    days = pd.bdate_range("2015-01-01", periods=30)
    ratio = pd.Series(np.full(30, 1.05), index=days)
    first = measure_deviation(ratio, 10)
    changed = ratio.copy()
    changed.iloc[20:] = 2.0
    second = measure_deviation(changed, 10)
    assert first.iloc[:20].equals(second.iloc[:20])
    assert first.iloc[15] == pytest.approx(0.0)
    assert second.iloc[20] == pytest.approx(math.log(2.0 / 1.05))


def test_deviation_is_undefined_before_the_window_fills() -> None:
    days = pd.bdate_range("2015-01-01", periods=12)
    deviation = measure_deviation(pd.Series(np.full(12, 1.0), index=days), 10)
    assert deviation.iloc[:10].isna().all()
    assert not deviation.iloc[10:].isna().any()


def test_usable_days_need_turnover_in_both_classes_and_price_grid() -> None:
    days = pd.bdate_range("2015-01-01", periods=30)
    frame = pd.DataFrame(index=days, data={"close": np.full(30, 100.0), "volume": np.full(30, 100_000.0)})
    thin = frame.copy()
    thin.iloc[25, 1] = 10.0
    mask = usable_days(frame, thin, 1_000_000.0, 0.001, 20, 0.95)
    assert not bool(mask.iloc[25])
    assert bool(mask.iloc[26])
    rescaled = frame.copy()
    rescaled["close"] = 81.2345678
    assert not usable_days(frame, rescaled, 1_000_000.0, 0.001, 20, 0.95).iloc[25:].any()


def test_spread_estimate_is_positive_for_bouncing_prices_and_zero_without_a_range() -> None:
    days = pd.bdate_range("2015-01-01", periods=120)
    flat = pd.DataFrame(index=days, data={"high": 100.0, "low": 100.0, "close": 100.0})
    assert spread_from_ohlc(flat) == pytest.approx(0.0)
    generator = np.random.default_rng(1)
    mid = 100.0 * np.exp(np.cumsum(generator.normal(0.0, 0.001, 120)))
    spread = 0.01
    close = mid * (1.0 + generator.choice([-spread / 2, spread / 2], 120))
    bouncing = pd.DataFrame(index=days, data={"high": mid * (1 + spread / 2), "low": mid * (1 - spread / 2), "close": close})
    estimate = spread_from_ohlc(bouncing)
    assert 0.005 < estimate < 0.02


def test_capacity_takes_best_gains_each_year_and_ignores_losses() -> None:
    gains = {2010: [0.01] * 20, 2011: [-0.01, 0.02]}
    assert capacity_limited_profit(gains, 100_000.0, 12, 2) == pytest.approx(100_000.0 * (12 * 0.01 + 0.02) / 2)
    assert capacity_limited_profit({2010: [-0.5]}, 100_000.0, 12, 7) == 0.0


def test_gate_decision_follows_the_locked_rule() -> None:
    assert gate_decision(optimistic_passes=False, base_passes=False) == "NO-GO"
    assert gate_decision(optimistic_passes=True, base_passes=False) == "DATA-BLOCKED"
    assert gate_decision(optimistic_passes=True, base_passes=True) == "GO"
    assert gate_decision(optimistic_passes=False, base_passes=True) == "GO"


def test_hand_calculated_round_trip_from_the_published_fee_schedule() -> None:
    nordnet = FeePlan("Mellan", 0.00069, 69.0)
    scenario = CostScenario("Bas", nordnet, 1.0, 0.0005, 0.5, 0.015)
    first = LegMarket(half_spread=0.0016, daily_turnover=100_000_000.0)
    second = LegMarket(half_spread=0.0014, daily_turnover=1_000_000_000.0)
    fee_part = 4 * 69.0 / 100_000.0
    spread_part = 2 * (0.0016 + 0.0014)
    slippage_part = 4 * 0.0005
    impact_part = 2 * 0.5 * 0.015 * (math.sqrt(0.001) + math.sqrt(0.0001))
    expected = fee_part + spread_part + slippage_part + impact_part
    assert round_trip_cost(100_000.0, first, second, scenario) == pytest.approx(expected)
    assert expected == pytest.approx(0.0115, abs=0.0005)
