import math

import numpy as np
import pandas as pd

from quant_research.edge.e9 import (
    analytic_mde,
    bootstrap_mde,
    bootstrap_statistic_sd,
    control_returns,
    draw_per_year,
    net_alpha,
    payment_by_rule,
    plausible_effect,
    t_cdf,
    t_quantile,
    variance_ratio,
)


def test_t_distribution_matches_known_quantiles() -> None:
    assert abs(t_quantile(0.975, 13) - 2.1604) < 1e-3
    assert abs(t_quantile(0.80, 13) - 0.8702) < 1e-3
    assert abs(t_cdf(0.0, 5) - 0.5) < 1e-12
    assert abs(t_quantile(0.975, 10_000) - 1.96) < 1e-2


def test_payment_rule_counts_sessions_after_record_date() -> None:
    sessions = pd.DatetimeIndex(["2019-04-04", "2019-04-05", "2019-04-08", "2019-04-09", "2019-04-10", "2019-04-11"])
    assert payment_by_rule(pd.Timestamp("2019-04-05"), sessions) == pd.Timestamp("2019-04-10")


def test_control_returns_never_include_signal_months() -> None:
    dates = pd.bdate_range("2015-01-01", "2016-12-31")
    close = pd.Series(np.exp(np.linspace(0, 1, len(dates))), index=dates)
    returns = control_returns(close, [7, 8, 9, 10, 11, 12, 1, 2])
    assert not pd.DatetimeIndex(returns.index).month.isin([3, 4, 5, 6]).any()
    assert len(returns) > 0


def test_draw_per_year_is_reproducible_and_stratified() -> None:
    events = pd.DataFrame({"ticker": [f"T{i % 7}" for i in range(60)], "ex_date": list(pd.date_range("2010-01-05", periods=30, freq="7D")) + list(pd.date_range("2011-01-05", periods=30, freq="7D"))})
    first = draw_per_year(events, "seed", 3, 2010, 2011)
    second = draw_per_year(events, "seed", 3, 2010, 2011)
    assert first.equals(second)
    assert first["ex_date"].dt.year.value_counts().to_dict() == {2010: 3, 2011: 3}


def test_mde_scales_with_years_and_dependence() -> None:
    base = analytic_mde(0.01, 8, 85, 14, 1.0)
    assert math.isclose(analytic_mde(0.01, 8, 85, 14, 4.0), 2 * base, rel_tol=1e-9)
    assert analytic_mde(0.01, 8, 85, 7, 1.0) > base
    expected = (2.1604 + 0.8702) * 0.01 * math.sqrt(1 / 8 + 1 / 77) / math.sqrt(14)
    assert abs(base - expected) < 1e-5


def test_bootstrap_agrees_with_analytic_under_independence() -> None:
    values = np.random.default_rng(1).normal(0, 0.01, 4000)
    sd = bootstrap_statistic_sd(values, 8, 85, 14, 10, 3000, 2)
    analytic = analytic_mde(0.01, 8, 85, 14, 1.0)
    assert abs(bootstrap_mde(sd, 14) / analytic - 1) < 0.1


def test_variance_ratio_detects_positive_autocorrelation() -> None:
    noise = np.random.default_rng(3).normal(size=5000)
    ar = np.empty_like(noise)
    ar[0] = noise[0]
    for index in range(1, len(noise)):
        ar[index] = 0.5 * ar[index - 1] + noise[index]
    assert variance_ratio(ar) > 1.5
    assert abs(variance_ratio(noise) - 1) < 0.2


def test_effect_and_net_alpha_units() -> None:
    effect = plausible_effect(60, 0.035, 0.5, 8)
    assert math.isclose(effect, 60 * 0.035 * 0.5 / 8 / 100)
    assert math.isclose(net_alpha(effect, 8, 4, 0.002), 8 * effect - 0.008)
