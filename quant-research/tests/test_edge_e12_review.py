import numpy as np
import pandas as pd
import pytest

from quant_research.edge.e12_review import (
    analytic_minimum_effect,
    ibkr_fixed_commission,
    ibkr_tiered_commission,
    monthly_holdings,
    newey_west_t,
    percent_fee,
    regulatory_on_sale,
    simulated_power,
    slot_trades,
    structural_monthly_sd,
)


def test_ibkr_fixed_minimum_and_cap() -> None:
    assert ibkr_fixed_commission(50, 1000.0) == 1.0
    assert ibkr_fixed_commission(1000, 20000.0) == pytest.approx(5.0)
    assert ibkr_fixed_commission(1000, 50.0) == pytest.approx(0.5)


def test_ibkr_tiered_adds_pass_through() -> None:
    assert ibkr_tiered_commission(100, 2000.0, 0.0035, 0.35, 0.0032) == pytest.approx(0.35 + 0.32)


def test_percent_fee_minimum() -> None:
    assert percent_fee(1000.0, 0.0025, 9.0) == 9.0
    assert percent_fee(10000.0, 0.0025, 9.0) == pytest.approx(25.0)


def test_regulatory_on_sale_caps_taf() -> None:
    assert regulatory_on_sale(100, 1_000_000.0, 0.0000206, 0.000195, 9.79) == pytest.approx(20.6 + 0.0195)
    assert regulatory_on_sale(10_000_000, 1.0, 0.0, 0.000195, 9.79) == pytest.approx(9.79)


def test_slot_trades_first_come_and_release() -> None:
    days = pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-03", "2020-04-15"])
    trades = slot_trades(list(days), [10.0, 20.0, 30.0, 40.0], slots=2, hold_days=91)
    assert [trade["price"] for trade in trades] == [10.0, 20.0, 40.0]
    assert trades[0]["sell"] == pd.Timestamp("2020-04-01")


def test_monthly_holdings_counts_overlap() -> None:
    counts = monthly_holdings([pd.Timestamp("2020-01-15")], 91, pd.Period("2020-01", "M"), pd.Period("2020-06", "M"))
    assert list(counts) == [1, 1, 1, 1, 0, 0]


def test_structural_sd_limits() -> None:
    assert structural_monthly_sd(0.13, 0.0, 1.0) == pytest.approx(0.13)
    assert structural_monthly_sd(0.13, 0.01, 0.0) == pytest.approx(0.013)


def test_analytic_minimum_effect_matches_e12_formula() -> None:
    assert analytic_minimum_effect(0.03, 201, 2.4344, 0.0, 0.8416) == pytest.approx((2.4344 + 0.8416) * 0.03 / 201**0.5 * 12)


def test_autocorrelation_inflates_minimum_effect() -> None:
    assert analytic_minimum_effect(0.02, 200, 2.0, 0.1, 0.8416) > analytic_minimum_effect(0.02, 200, 2.0, 0.0, 0.8416)


def test_newey_west_t_on_constant_mean() -> None:
    rng = np.random.default_rng(1)
    series = 0.01 + rng.normal(0, 0.01, 4000)
    assert newey_west_t(series, 3) == pytest.approx(0.01 / (0.01 / 4000**0.5), rel=0.15)


def test_simulated_power_near_80_percent_at_analytic_effect() -> None:
    counts = np.full(200, 150)
    sd = structural_monthly_sd(0.13, 0.01, 1 / 150)
    effect = analytic_minimum_effect(sd, 200, 2.0, 0.0, 0.8416) / 12
    power = simulated_power(counts, effect, 0.13, 0.01, 0.0, 2.0, 0, 1500, np.random.default_rng(7))
    assert power == pytest.approx(0.80, abs=0.05)
