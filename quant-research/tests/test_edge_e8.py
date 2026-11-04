"""E8 feasibility rules: the first capturable return, information timing and the break-even signal."""

from datetime import datetime

import pytest

from quant_research.edge.stale_nav import (
    OrderTimeline,
    breakeven_signal,
    capture_coefficient,
    first_capturable_lag,
    is_executable,
    net_gain_of_exit,
)
from quant_research.research_edge_e8 import economics_rows

COEFFICIENTS = {1: 0.127, 2: 0.119, 3: 0.043, 4: 0.014, 5: 0.021}


def timeline(signal_hour: int) -> OrderTimeline:
    return OrderTimeline(
        signal_observable=datetime(2026, 3, 2, signal_hour),
        order_cutoff=datetime(2026, 3, 2, 15),
        valuation=datetime(2026, 3, 2, 16),
    )


def test_order_after_yesterdays_nav_cannot_capture_the_execution_day_return() -> None:
    assert first_capturable_lag(nav_days_before_execution=1) == 2


def test_a_later_published_nav_pushes_the_first_capturable_lag_out() -> None:
    assert first_capturable_lag(nav_days_before_execution=2) == 3


def test_same_day_nav_is_refused_because_it_is_published_after_the_cutoff() -> None:
    with pytest.raises(ValueError):
        first_capturable_lag(nav_days_before_execution=0)


def test_capture_coefficient_leaves_out_the_lag_that_is_already_in_the_entry_price() -> None:
    assert capture_coefficient(COEFFICIENTS, first_lag=2, last_lag=5) == pytest.approx(0.197)


def test_capture_coefficient_stops_at_the_holding_horizon() -> None:
    assert capture_coefficient(COEFFICIENTS, first_lag=2, last_lag=3) == pytest.approx(0.162)


def test_signal_seen_before_the_cutoff_is_executable() -> None:
    assert is_executable(timeline(9))


def test_signal_seen_after_the_cutoff_is_rejected() -> None:
    assert not is_executable(timeline(17))


def test_signal_seen_at_the_cutoff_is_rejected_since_the_order_must_already_be_in() -> None:
    assert not is_executable(timeline(15))


def test_timeline_must_value_after_the_cutoff() -> None:
    with pytest.raises(ValueError):
        OrderTimeline(
            signal_observable=datetime(2026, 3, 2, 9),
            order_cutoff=datetime(2026, 3, 2, 15),
            valuation=datetime(2026, 3, 2, 14),
        )


def test_exit_gain_is_avoided_fall_less_carry_and_swing() -> None:
    gain = net_gain_of_exit(signal=-0.01, capture=0.2, days_out=5, annual_carry=0.0504, swing=0.001)
    assert gain == pytest.approx(0.002 - 0.001 - 0.001)


def test_breakeven_signal_grows_with_carry_days_and_swing() -> None:
    assert breakeven_signal(capture=0.2, days_out=5, annual_carry=0.0504, swing=0.0) == pytest.approx(0.005)
    assert breakeven_signal(capture=0.2, days_out=5, annual_carry=0.0504, swing=0.01) == pytest.approx(0.055)


def test_breakeven_signal_makes_the_exit_gain_exactly_zero() -> None:
    signal = breakeven_signal(capture=0.15, days_out=3, annual_carry=0.03, swing=0.002)
    assert net_gain_of_exit(-signal, 0.15, 3, 0.03, 0.002) == pytest.approx(0.0)


def test_breakeven_refuses_a_signal_without_predictive_power() -> None:
    with pytest.raises(ValueError):
        breakeven_signal(capture=0.0, days_out=5, annual_carry=0.05, swing=0.0)


def test_economics_rows_skip_a_window_that_cannot_be_captured() -> None:
    config = {
        "coefficients": {"short": {"window_last_lag": 2, "lags": {"1": 0.1, "2": 0.1}}},
        "assumptions": {"nav_days_before_execution": [1, 2], "annual_carry": [0.05], "exit_swing": [0.0]},
    }
    rows = economics_rows(config)
    assert [row["first_lag"] for row in rows] == [2]
    assert rows[0]["capture"] == pytest.approx(0.1)
    assert rows[0]["days_out"] == 1
