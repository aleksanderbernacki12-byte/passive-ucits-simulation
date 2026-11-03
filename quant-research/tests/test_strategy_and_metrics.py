"""Strategy A rules, performance measures with hand-calculated values, and validation tools."""

import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quant_research.backtesting.costs import CostModel
from quant_research.backtesting.engine import BacktestConfig, Fill, RoundTrip, run_backtest
from quant_research.data.market import Instrument, Market, MarketView, build_market
from quant_research.execution.simulated import (
    LIVE_TRADING_ENABLED,
    KillSwitchEngaged,
    OrderRequest,
    SimulatedBroker,
)
from quant_research.reporting.cost_load import FrequencyCase, annual_load, order_cost
from quant_research.reporting.metrics import compute_metrics, trade_statistics
from quant_research.strategies.base import StaticWeights
from quant_research.strategies.momentum import CrossSectionalMomentum, EqualWeightAvailable, ScheduledStrategy
from quant_research.validation.gates import evaluate_strategy_b_gates
from quant_research.validation.walk_forward import plan_walk_forward, select_by_training_sharpe
from quant_research.risk.limits import PortfolioLimits, check_weights
from quant_research.strategies.trend import TimeSeriesMomentum
from quant_research.validation.experiments import ExperimentRegistry, file_digest
from quant_research.validation.splits import ResearchSplit
from quant_research.validation.statistics import (
    block_bootstrap_sharpe_interval,
    deflated_sharpe_ratio,
    expected_maximum_sharpe,
    probabilistic_sharpe_ratio,
)
from tests.fixtures import SEK, history

DAYS = pd.bdate_range("2022-01-03", "2024-03-29")
AT = pd.Timestamp("2024-01-31")
A = Instrument("A", "A", "SEK", "equity")
B = Instrument("B", "B", "SEK", "equity")


def market_from(paths: dict[str, np.ndarray], rate: float = 0.0):  # type: ignore[no-untyped-def]
    instruments = [Instrument(name, name, "SEK", "equity") for name in paths]
    return build_market(
        instruments,
        {item.instrument_id: history(item, DAYS, paths[item.instrument_id]) for item in instruments},
        {},
        pd.Series(rate, index=DAYS),
    )


def trending(drift: float, deviation: float, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, 1.0, len(DAYS))
    noise = (noise - noise.mean()) / noise.std() * deviation
    return 100.0 * np.exp(np.cumsum(noise + drift))


STRATEGY = TimeSeriesMomentum(lookback_days=252, volatility_days=63, risk_per_asset=0.03, max_weight=0.30)


class TestTimeSeriesMomentum:
    def test_rising_asset_is_held_and_falling_asset_is_not(self) -> None:
        market = market_from({"A": trending(0.002, 0.01), "B": trending(-0.002, 0.01, 2)})
        weights = STRATEGY.target_weights(MarketView(market, AT))
        assert "A" in weights and "B" not in weights

    def test_size_is_risk_budget_over_volatility(self) -> None:
        path = trending(0.002, 0.02)
        market = market_from({"A": path})
        rows = int(DAYS.searchsorted(AT)) + 1
        returns = np.diff(np.log(path[: rows]))[-63:]
        expected = 0.03 / (float(returns.std(ddof=1)) * math.sqrt(252.0))
        assert STRATEGY.target_weights(MarketView(market, AT))["A"] == pytest.approx(expected)

    def test_weight_is_capped(self) -> None:
        market = market_from({"A": trending(0.002, 0.0001)})
        assert STRATEGY.target_weights(MarketView(market, AT))["A"] == pytest.approx(0.30)

    def test_total_never_exceeds_the_account(self) -> None:
        paths = {name: trending(0.002, 0.0001, seed) for seed, name in enumerate("ABCDE")}
        weights = STRATEGY.target_weights(MarketView(market_from(paths), AT))
        assert sum(weights.values()) == pytest.approx(1.0)

    def test_must_beat_the_cash_return_not_just_zero(self) -> None:
        path = trending(0.0002, 0.0005)
        assert "A" in STRATEGY.target_weights(MarketView(market_from({"A": path}), AT))
        assert "A" not in STRATEGY.target_weights(MarketView(market_from({"A": path}, rate=0.50), AT))

    def test_too_little_history_stays_in_cash(self) -> None:
        path = trending(0.002, 0.01)
        path[: int(DAYS.searchsorted(AT)) - 100] = np.nan
        assert STRATEGY.target_weights(MarketView(market_from({"A": path}), AT)) == {}

    def test_stale_price_stays_in_cash(self) -> None:
        path = trending(0.002, 0.01)
        cut = int(DAYS.searchsorted(AT))
        path[cut - 10 : cut + 1] = np.nan
        assert STRATEGY.target_weights(MarketView(market_from({"A": path}), AT)) == {}

    def test_zero_volatility_gives_no_position(self) -> None:
        path = np.full(len(DAYS), 100.0)
        path[: int(DAYS.searchsorted(AT)) - 100] = 50.0
        assert STRATEGY.target_weights(MarketView(market_from({"A": path}), AT)) == {}

    def test_ignores_everything_after_the_decision_day(self) -> None:
        path = trending(0.002, 0.01)
        before = STRATEGY.target_weights(MarketView(market_from({"A": path}), AT))
        changed = path.copy()
        changed[int(DAYS.searchsorted(AT)) + 1 :] = 1.0
        assert STRATEGY.target_weights(MarketView(market_from({"A": changed}), AT)) == before

    def test_no_signal_mode_holds_a_falling_asset(self) -> None:
        market = market_from({"B": trending(-0.002, 0.01)})
        passive = TimeSeriesMomentum(252, 63, 0.03, 0.30, use_signal=False)
        assert "B" in passive.target_weights(MarketView(market, AT))

    def test_runs_in_the_engine_without_leverage_or_shorting(self) -> None:
        market = market_from({"A": trending(0.001, 0.01), "B": trending(0.001, 0.02, 2)})
        config = BacktestConfig(50_000.0, CostModel(0.0025, 1.0, 0.0, 5.0), start=pd.Timestamp("2023-02-01"))
        result = run_backtest(market, STRATEGY, config)
        assert (result.cash >= -1e-9).all() and (result.positions >= 0).all().all() and result.fills


class TestMetrics:
    def test_values_worked_out_by_hand(self) -> None:
        days = pd.to_datetime(["2020-01-01", "2020-07-01", "2021-01-01", "2021-07-01", "2022-01-01"])
        equity = pd.Series([100.0, 120.0, 90.0, 120.0, 121.0], index=days)
        result = compute_metrics(equity, pd.Series(0.0, index=days), exposure=pd.Series(0.5, index=days), periods_per_year=2.0)
        # Total +21 % over 731 days.
        assert result["total_return"] == pytest.approx(0.21)
        assert result["cagr"] == pytest.approx(1.21 ** (365.25 / 731.0) - 1.0)
        # From 120 to 90.
        assert result["max_drawdown"] == pytest.approx(0.25)
        # Under the 120 peak from 2020-07-01 until it is regained on 2021-07-01.
        assert result["longest_drawdown_days"] == 365
        # Returns +20 %, -25 %, +33.33 %, +0.8333 %.
        returns = np.array([0.2, -0.25, 120.0 / 90.0 - 1.0, 121.0 / 120.0 - 1.0])
        assert result["annual_volatility"] == pytest.approx(returns.std(ddof=1) * math.sqrt(2.0))
        assert result["sharpe"] == pytest.approx(returns.mean() / returns.std(ddof=1) * math.sqrt(2.0))
        downside = math.sqrt((0.25**2) / 4.0)
        assert result["sortino"] == pytest.approx(returns.mean() * 2.0 / (downside * math.sqrt(2.0)))
        assert result["calmar"] == pytest.approx(result["cagr"] / 0.25)
        assert result["average_exposure"] == 0.5
        assert result["return_per_exposure"] == pytest.approx(result["cagr"] / 0.5)

    def test_sharpe_subtracts_the_rate_known_the_day_before(self) -> None:
        days = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03"])
        equity = pd.Series([100.0, 101.0, 100.0], index=days)
        rates = pd.Series([0.365, 0.0, 99.0], index=days)
        result = compute_metrics(equity, rates, exposure=pd.Series(1.0, index=days), periods_per_year=252.0)
        excess = np.array([0.01 - 0.001, 100.0 / 101.0 - 1.0])
        assert result["sharpe"] == pytest.approx(excess.mean() / excess.std(ddof=1) * math.sqrt(252.0))

    def test_flat_account_gives_zero_ratios(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=5)
        result = compute_metrics(pd.Series(100.0, index=days), pd.Series(0.0, index=days), exposure=pd.Series(0.0, index=days))
        assert result["sharpe"] == 0.0 and result["sortino"] == 0.0 and result["calmar"] == 0.0

    def test_benchmark_relative_measures(self) -> None:
        days = pd.bdate_range("2020-01-01", periods=800)
        rng = np.random.default_rng(1)
        base = rng.normal(0.0004, 0.01, len(days))
        benchmark = pd.Series(100.0 * np.cumprod(1.0 + base), index=days)
        own = pd.Series(100.0 * np.cumprod(1.0 + 0.5 * base), index=days)
        result = compute_metrics(own, pd.Series(0.0, index=days), exposure=pd.Series(0.5, index=days), benchmark=benchmark)
        assert result["beta"] == pytest.approx(0.5, abs=0.01)
        assert abs(result["alpha_t_value"]) < 1.0

    def test_trade_statistics_by_hand(self) -> None:
        when = pd.Timestamp("2024-01-02")
        trips = [RoundTrip("A", when, when, 100.0, 130.0), RoundTrip("A", when, when, 100.0, 90.0), RoundTrip("B", when, when, 100.0, 110.0)]
        fills = [Fill(when, "A", 1.0, 1.0, 100.0, 1.0, 2.0), Fill(when, "B", -1.0, 1.0, 300.0, 1.0, 0.0)]
        result = trade_statistics(trips, fills, average_equity=1_000.0, years=2.0)
        assert result["round_trips"] == 3 and result["orders"] == 2
        assert result["win_rate"] == pytest.approx(2.0 / 3.0)
        assert result["profit_factor"] == pytest.approx(40.0 / 10.0)
        assert result["average_trade_return"] == pytest.approx((0.30 - 0.10 + 0.10) / 3.0)
        assert result["annual_turnover"] == pytest.approx(400.0 / 1_000.0 / 2.0 / 2.0)
        assert result["total_costs"] == pytest.approx(4.0)


class TestStatistics:
    def test_probabilistic_sharpe_by_hand(self) -> None:
        # Normal returns: skew 0, kurtosis 3, Sharpe 0.1 per period, 100 observations, hurdle 0.
        # z = 0.1 x sqrt(99) / sqrt(1 + 0.5 x 0.01) = 0.99247.
        assert probabilistic_sharpe_ratio(0.1, 0.0, 100, 0.0, 3.0) == pytest.approx(0.8395, abs=0.001)

    def test_one_trial_leaves_the_hurdle_at_zero(self) -> None:
        plain = probabilistic_sharpe_ratio(0.1, 0.0, 100, 0.0, 3.0)
        assert deflated_sharpe_ratio(0.1, 100, 0.0, 3.0, trials=1, trial_sharpe_variance=0.01) == pytest.approx(plain)

    def test_expected_maximum_by_hand(self) -> None:
        # 100 trials, variance 1: Z(0.99) = 2.3263 and Z(1 - 1 / (100 e)) = 2.6794.
        # (1 - 0.5772) x 2.3263 + 0.5772 x 2.6794 = 2.5301.
        assert expected_maximum_sharpe(100, 1.0) == pytest.approx(2.5301, abs=0.001)

    def test_more_trials_lower_the_result(self) -> None:
        few = deflated_sharpe_ratio(0.1, 100, 0.0, 3.0, trials=3, trial_sharpe_variance=0.01)
        many = deflated_sharpe_ratio(0.1, 100, 0.0, 3.0, trials=100, trial_sharpe_variance=0.01)
        assert many < few < 0.8395

    def test_bootstrap_is_deterministic_and_brackets_the_estimate(self) -> None:
        returns = np.random.default_rng(3).normal(0.01, 0.03, 240)
        first = block_bootstrap_sharpe_interval(returns, seed=1)
        assert first == block_bootstrap_sharpe_interval(returns, seed=1)
        estimate = returns.mean() / returns.std(ddof=1) * math.sqrt(12.0)
        assert first[0] < estimate < first[1]


class TestSplit:
    SPLIT = ResearchSplit(pd.Timestamp("2010-01-01"), pd.Timestamp("2018-12-31"), pd.Timestamp("2022-12-31"), pd.Timestamp("2026-10-30"))

    def test_periods_are_chronological_and_do_not_overlap(self) -> None:
        with pytest.raises(ValueError, match="chronological"):
            ResearchSplit(pd.Timestamp("2010-01-01"), pd.Timestamp("2023-01-01"), pd.Timestamp("2022-12-31"), pd.Timestamp("2026-10-30"))

    def test_research_market_cannot_contain_holdout_days(self) -> None:
        days = pd.bdate_range("2022-12-20", "2023-01-20")
        market = build_market([SEK], {"SEKFUND": history(SEK, days, np.full(len(days), 100.0))}, {}, pd.Series(0.0, index=days))
        assert self.SPLIT.research_market(market).calendar[-1] <= pd.Timestamp("2022-12-31")

    def test_walk_forward_windows_only_look_back(self) -> None:
        windows = self.SPLIT.walk_forward(train_years=4, test_years=2)
        assert all(train_end < test_start for _, train_end, test_start, _ in windows)
        assert windows[0][0] == pd.Timestamp("2010-01-01")
        assert windows[-1][3] <= pd.Timestamp("2022-12-31")


class TestExperiments:
    def test_every_run_is_appended_including_failures(self, tmp_path: Path) -> None:
        registry = ExperimentRegistry(tmp_path / "registry.jsonl")
        registry.record("first", {"lookback": 12}, "snap", {"sharpe": 0.1}, status="completed")
        registry.record("second", {"lookback": 6}, "snap", {}, status="failed", note="missing data")
        rows = registry.read()
        assert [row["name"] for row in rows] == ["first", "second"]
        assert rows[1]["status"] == "failed" and rows[1]["note"] == "missing data"
        assert registry.count_trials("snap") == 2

    def test_digest_changes_with_the_content(self, tmp_path: Path) -> None:
        path = tmp_path / "a.txt"
        path.write_text("a")
        first = file_digest([path])
        path.write_text("b")
        assert file_digest([path]) != first


class TestRiskLimits:
    LIMITS = PortfolioLimits(max_weight=0.30, max_gross=1.0)

    def test_valid_weights_pass(self) -> None:
        assert check_weights({"A": 0.3, "B": 0.3}, self.LIMITS) == []

    def test_each_breach_is_reported(self) -> None:
        assert check_weights({"A": 0.4}, self.LIMITS) == ["A: weight 0.40 over limit 0.30"]
        assert check_weights({"A": -0.1}, self.LIMITS) == ["A: short position -0.10"]
        assert check_weights({"A": 0.3, "B": 0.3, "C": 0.3, "D": 0.3}, self.LIMITS) == ["gross 1.20 over limit 1.00"]


class TestSimulatedExecution:
    def order(self, key: str = "2024-01:A", quantity: float = 10.0) -> OrderRequest:
        return OrderRequest(client_order_id=key, instrument_id="A", quantity=quantity)

    def test_live_trading_is_off_and_there_is_no_way_to_switch_it_on(self) -> None:
        assert LIVE_TRADING_ENABLED is False

    def test_repeated_order_id_is_not_filled_twice(self) -> None:
        broker = SimulatedBroker(cash=10_000.0, prices={"A": 100.0})
        first, second = broker.submit(self.order()), broker.submit(self.order())
        assert first == second
        assert broker.positions() == {"A": 10.0}
        assert broker.cash() == pytest.approx(9_000.0)

    def test_invalid_orders_are_rejected(self) -> None:
        broker = SimulatedBroker(cash=100.0, prices={"A": 100.0})
        assert broker.submit(self.order("a", 10.0)).status == "rejected_insufficient_cash"
        assert broker.submit(self.order("b", -1.0)).status == "rejected_short"
        assert broker.submit(OrderRequest("c", "ZZZ", 1.0)).status == "rejected_unknown_instrument"
        assert broker.positions() == {}

    def test_kill_switch_stops_all_orders(self) -> None:
        broker = SimulatedBroker(cash=10_000.0, prices={"A": 100.0})
        broker.engage_kill_switch()
        with pytest.raises(KillSwitchEngaged):
            broker.submit(self.order())

    def test_reconciliation_reports_differences(self) -> None:
        broker = SimulatedBroker(cash=10_000.0, prices={"A": 100.0})
        broker.submit(self.order())
        assert broker.reconcile({"A": 10.0}) == {}
        assert broker.reconcile({"A": 8.0, "B": 1.0}) == {"A": -2.0, "B": 1.0}

    def test_state_survives_a_restart_without_refilling(self, tmp_path: Path) -> None:
        journal = tmp_path / "journal.jsonl"
        broker = SimulatedBroker(cash=10_000.0, prices={"A": 100.0}, journal=journal)
        broker.submit(self.order())
        restarted = SimulatedBroker(cash=10_000.0, prices={"A": 100.0}, journal=journal)
        assert restarted.positions() == {"A": 10.0}
        restarted.submit(self.order())
        assert restarted.positions() == {"A": 10.0} and restarted.cash() == pytest.approx(9_000.0)


class TestCostLoad:
    FIXED = CostModel(0.0005, 0.0, 0.0003, 5.0, commission_minimum_listing=3.0)

    def test_small_order_pays_the_listing_minimum(self) -> None:
        # 16 500 SEK at 11 SEK per EUR: 33 commission, 4.95 FX, and (15/2 + 5) bps = 20.625 of spread and slippage.
        load = order_cost(16_500.0, self.FIXED, spread_bps=15.0, listing_fx=11.0)
        assert load.commission == pytest.approx(33.0)
        assert load.fx_fee == pytest.approx(4.95)
        assert load.implicit == pytest.approx(20.625)
        assert load.total == pytest.approx(58.575)

    def test_large_order_pays_the_rate(self) -> None:
        assert order_cost(110_000.0, self.FIXED, 15.0, 11.0).commission == pytest.approx(55.0)

    def test_annual_load_is_orders_times_cost_over_capital(self) -> None:
        # Monthly rotation of a third of three positions: 12 * 2 * (1/3) * 3 = 24 orders of 16 500 SEK.
        result = annual_load(49_500.0, FrequencyCase("monthly", 24.0, 1.0 / 3.0), self.FIXED, 15.0, 11.0)
        assert result["orders_per_year"] == 24.0
        assert result["annual_cost_sek"] == pytest.approx(24 * 58.575)
        assert result["annual_cost_share"] == pytest.approx(24 * 58.575 / 49_500.0)

    def test_the_load_falls_with_capital_because_of_the_minimum(self) -> None:
        case = FrequencyCase("monthly", 24.0, 1.0 / 3.0)
        small = annual_load(50_000.0, case, self.FIXED, 15.0, 11.0)["annual_cost_share"]
        large = annual_load(100_000.0, case, self.FIXED, 15.0, 11.0)["annual_cost_share"]
        assert small > large


def _ranked_market(paths: dict[str, list[float]], days: pd.DatetimeIndex) -> Market:
    chosen = [Instrument(name, name, "SEK", "equity") for name in paths]
    return build_market(
        chosen,
        {item.instrument_id: history(item, days, paths[item.instrument_id]) for item in chosen},
        {},
        pd.Series(0.0, index=days),
    )


class TestCrossSectionalMomentum:
    DAYS = pd.bdate_range("2024-01-01", periods=30)

    def _rising(self, rate: float) -> list[float]:
        return [100.0 * (1.0 + rate) ** step for step in range(len(self.DAYS))]

    def test_holds_the_strongest_in_equal_parts(self) -> None:
        market = _ranked_market({"A": self._rising(0.01), "B": self._rising(0.03), "C": self._rising(0.02)}, self.DAYS)
        view = MarketView(market, pd.Timestamp(self.DAYS[-1]))
        assert CrossSectionalMomentum(20, 0, 2).target_weights(view) == {"B": 0.5, "C": 0.5}

    def test_negative_returns_are_still_held(self) -> None:
        market = _ranked_market({"A": self._rising(-0.01), "B": self._rising(-0.03)}, self.DAYS)
        view = MarketView(market, pd.Timestamp(self.DAYS[-1]))
        assert CrossSectionalMomentum(20, 0, 1).target_weights(view) == {"A": 1.0}

    def test_skipped_sessions_do_not_count(self) -> None:
        late_surge = [100.0] * 25 + [500.0] * 5
        market = _ranked_market({"A": late_surge, "B": self._rising(0.001)}, self.DAYS)
        view = MarketView(market, pd.Timestamp(self.DAYS[-1]))
        assert CrossSectionalMomentum(20, 5, 1).target_weights(view) == {"B": 1.0}
        assert CrossSectionalMomentum(20, 0, 1).target_weights(view) == {"A": 1.0}

    def test_lookback_counts_exactly_the_stated_sessions(self) -> None:
        # A rises just before the window opens, so it looks strong only if the window is one session too long.
        rise = [50.0] * 9 + [100.0] * 21
        market = _ranked_market({"A": rise, "B": [100.0] * 29 + [100.5]}, self.DAYS)
        view = MarketView(market, pd.Timestamp(self.DAYS[-1]))
        assert CrossSectionalMomentum(20, 0, 1).target_weights(view) == {"B": 1.0}

    def test_lookback_is_not_one_session_too_short(self) -> None:
        # A halves on the very first session of the window, so a window one session shorter would hide the fall.
        fall = [100.0] * 10 + [50.0] * 20
        market = _ranked_market({"A": fall, "B": [100.0] * 29 + [99.0]}, self.DAYS)
        view = MarketView(market, pd.Timestamp(self.DAYS[-1]))
        assert CrossSectionalMomentum(20, 0, 1).target_weights(view) == {"B": 1.0}

    def test_short_history_is_left_out_and_the_rest_stays_in_cash(self) -> None:
        young = [float("nan")] * 25 + [100.0, 200.0, 300.0, 400.0, 500.0]
        item = history(Instrument("Y", "Y", "SEK", "equity"), self.DAYS, young)
        for column in ("open", "high", "low", "close", "adj_close"):
            item.bars[column] = item.bars[column].where(item.bars["close"].notna())
        old = Instrument("A", "A", "SEK", "equity")
        market = build_market(
            [old, Instrument("Y", "Y", "SEK", "equity")],
            {"A": history(old, self.DAYS, self._rising(0.0)), "Y": item},
            {},
            pd.Series(0.0, index=self.DAYS),
        )
        view = MarketView(market, pd.Timestamp(self.DAYS[-1]))
        assert CrossSectionalMomentum(20, 0, 2).target_weights(view) == {"A": 0.5}

    def test_ties_break_on_the_name_so_runs_are_repeatable(self) -> None:
        market = _ranked_market({"B": self._rising(0.01), "A": self._rising(0.01)}, self.DAYS)
        view = MarketView(market, pd.Timestamp(self.DAYS[-1]))
        assert CrossSectionalMomentum(20, 0, 1).target_weights(view) == {"A": 1.0}

    def test_stale_prices_are_left_out(self) -> None:
        stale = self._rising(0.05)
        stale[-8:] = [float("nan")] * 8
        item = history(Instrument("S", "S", "SEK", "equity"), self.DAYS, stale)
        for column in ("open", "high", "low", "close", "adj_close"):
            item.bars[column] = item.bars[column].where(item.bars["close"].notna())
        old = Instrument("A", "A", "SEK", "equity")
        market = build_market(
            [old, Instrument("S", "S", "SEK", "equity")],
            {"A": history(old, self.DAYS, self._rising(0.0)), "S": item},
            {},
            pd.Series(0.0, index=self.DAYS),
        )
        view = MarketView(market, pd.Timestamp(self.DAYS[-1]))
        assert CrossSectionalMomentum(10, 0, 1).target_weights(view) == {"A": 1.0}

    def test_no_signal_version_holds_everything_ready_in_equal_parts(self) -> None:
        market = _ranked_market({"A": self._rising(-0.02), "B": self._rising(0.03)}, self.DAYS)
        view = MarketView(market, pd.Timestamp(self.DAYS[-1]))
        assert EqualWeightAvailable(20, 0).target_weights(view) == {"A": 0.5, "B": 0.5}


class TestWalkForward:
    def test_schedule_uses_the_strategy_activated_most_recently(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=10)
        market = _ranked_market({"A": [100.0] * 10}, days)
        first, second = StaticWeights({"A": 0.25}), StaticWeights({"A": 0.75})
        scheduled = ScheduledStrategy([(pd.Timestamp(days[2]), first), (pd.Timestamp(days[5]), second)])
        assert scheduled.target_weights(MarketView(market, pd.Timestamp(days[2]))) == {"A": 0.25}
        assert scheduled.target_weights(MarketView(market, pd.Timestamp(days[4]))) == {"A": 0.25}
        assert scheduled.target_weights(MarketView(market, pd.Timestamp(days[5]))) == {"A": 0.75}

    def test_schedule_refuses_a_date_before_its_first_activation(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=10)
        market = _ranked_market({"A": [100.0] * 10}, days)
        scheduled = ScheduledStrategy([(pd.Timestamp(days[5]), StaticWeights({"A": 0.5}))])
        with pytest.raises(ValueError, match="before the first"):
            scheduled.target_weights(MarketView(market, pd.Timestamp(days[1])))

    def test_selection_sees_only_the_training_window(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=60)
        rng = np.random.default_rng(3)
        noise = rng.normal(0.0, 0.002, 60)
        good_early = pd.Series(np.cumprod(1.0 + np.where(np.arange(60) < 30, 0.002, -0.01) + noise) * 100.0, index=days)
        good_late = pd.Series(np.cumprod(1.0 + np.where(np.arange(60) < 30, -0.002, 0.02) + noise) * 100.0, index=days)
        rates = pd.Series(0.0, index=days)
        chosen = select_by_training_sharpe({"early": good_early, "late": good_late}, rates, pd.Timestamp(days[0]), pd.Timestamp(days[29]))
        assert chosen == "early"

    def test_selection_ignores_later_values_entirely(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=60)
        rng = np.random.default_rng(4)
        one = pd.Series(np.cumprod(1.0 + rng.normal(0.001, 0.003, 60)) * 100.0, index=days)
        two = pd.Series(np.cumprod(1.0 + rng.normal(0.001, 0.003, 60)) * 100.0, index=days)
        rates = pd.Series(0.0, index=days)
        end = pd.Timestamp(days[29])
        before = select_by_training_sharpe({"one": one, "two": two}, rates, pd.Timestamp(days[0]), end)
        changed = two.copy()
        changed.iloc[30:] = changed.iloc[30:] * 100.0
        assert select_by_training_sharpe({"one": one, "two": changed}, rates, pd.Timestamp(days[0]), end) == before

    def test_plan_activates_on_the_last_training_session(self) -> None:
        days = pd.bdate_range("2024-01-01", "2024-03-29")
        one = pd.Series(np.linspace(100.0, 110.0, len(days)), index=days)
        window = (pd.Timestamp("2024-01-01"), pd.Timestamp("2024-01-31"), pd.Timestamp("2024-02-01"), pd.Timestamp("2024-02-29"))
        weekend = (pd.Timestamp("2024-01-01"), pd.Timestamp("2024-02-04"), pd.Timestamp("2024-02-05"), pd.Timestamp("2024-02-29"))
        rates = pd.Series(0.0, index=days)
        plan = plan_walk_forward([window, weekend], days, {"one": one}, rates)
        assert [start for start, _ in plan] == [pd.Timestamp("2024-01-31"), pd.Timestamp("2024-02-02")]

    def test_plan_is_blind_to_everything_after_each_training_window(self) -> None:
        days = pd.bdate_range("2024-01-01", "2024-06-28")
        rng = np.random.default_rng(9)
        one = pd.Series(np.cumprod(1.0 + rng.normal(0.001, 0.004, len(days))) * 100.0, index=days)
        two = pd.Series(np.cumprod(1.0 + rng.normal(0.001, 0.004, len(days))) * 100.0, index=days)
        window = (pd.Timestamp("2024-01-01"), pd.Timestamp("2024-02-29"), pd.Timestamp("2024-03-01"), pd.Timestamp("2024-03-31"))
        rates = pd.Series(0.0, index=days)
        before = plan_walk_forward([window], days, {"one": one, "two": two}, rates)
        for name, later_growth in (("one", np.linspace(1.0, 50.0, len(days))), ("two", np.linspace(1.0, 50.0, len(days)))):
            changed = {"one": one.copy(), "two": two.copy()}
            selected = changed[name]
            selected.loc["2024-03-01":] = selected.loc["2024-03-01":] * later_growth[days.searchsorted(pd.Timestamp("2024-03-01")) :]
            assert plan_walk_forward([window], days, changed, rates) == before

    def test_market_selection_keeps_each_instruments_own_data(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=3)
        first, second = Instrument("A", "A", "SEK", "equity"), Instrument("B", "B", "EUR", "equity")
        market = build_market(
            [first, second],
            {
                "A": history(first, days, [1.0, 2.0, 3.0], opens=[1.5, 2.5, 3.5], volumes=[10.0, 20.0, 30.0], dividends={"2024-01-02": 0.1}),
                "B": history(second, days, [7.0, 8.0, 9.0], opens=[7.5, 8.5, 9.5], volumes=[70.0, 80.0, 90.0], dividends={"2024-01-03": 0.2}),
            },
            {"EUR": pd.Series(11.0, index=days)},
            pd.Series(0.05, index=days),
        )
        chosen = market.select(["B"])
        assert chosen.open[:, 0].tolist() == [7.5, 8.5, 9.5] and chosen.close[:, 0].tolist() == [7.0, 8.0, 9.0]
        assert chosen.volume[:, 0].tolist() == [70.0, 80.0, 90.0] and chosen.fx[:, 0].tolist() == [11.0, 11.0, 11.0]
        assert chosen.dividends[:, 0].tolist() == [0.0, 0.0, 0.2] and chosen.adjusted[:, 0].tolist() == market.adjusted[:, 1].tolist()

    def test_market_selection_keeps_the_shared_calendar(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=5)
        market = _ranked_market({"A": [100.0] * 5, "B": [100.0] * 5}, days)
        chosen = market.select(["B"])
        assert [item.instrument_id for item in chosen.instruments] == ["B"]
        assert chosen.calendar.equals(market.calendar)
        assert chosen.close.shape == (5, 1)


class TestStrategyBGates:
    GOOD = {
        "excess_t_value": 2.5, "alpha_t_value": 2.5, "max_drawdown": 0.2, "deflated_sharpe": 0.97, "all_in_cost_share": 0.008,
        "positive_parameter_share": 0.8, "parameter_share_over_no_signal": 0.8, "excess_t_value_at_stress_cost": 2.1,
        "positive_excess_train": 0.02, "positive_excess_validation": 0.02, "active_over_fixed_portfolio": 0.01,
        "walk_forward_excess": 0.02, "walk_forward_active_over_no_signal": 0.01, "folds_over_no_signal": 0.6,
    }
    LIMITS = {
        "min_excess_t_value": 2.0, "min_alpha_t_value": 2.0, "max_drawdown": 0.25, "min_deflated_sharpe": 0.95, "max_all_in_cost_share": 0.01,
        "min_positive_parameter_share": 0.67, "min_parameter_share_over_no_signal": 0.67, "min_folds_over_no_signal": 0.5,
    }

    def test_all_pass(self) -> None:
        assert evaluate_strategy_b_gates(self.GOOD, self.LIMITS)["passed"] is True

    @pytest.mark.parametrize(
        "key,value",
        [
            ("excess_t_value", 1.9), ("alpha_t_value", 1.9), ("max_drawdown", 0.25), ("deflated_sharpe", 0.9), ("all_in_cost_share", 0.011),
            ("positive_parameter_share", 0.5), ("parameter_share_over_no_signal", 0.5), ("excess_t_value_at_stress_cost", 1.9),
            ("positive_excess_train", 0.0), ("positive_excess_validation", -0.01), ("active_over_fixed_portfolio", 0.0),
            ("walk_forward_excess", 0.0), ("walk_forward_active_over_no_signal", -0.01), ("folds_over_no_signal", 0.4),
        ],
    )
    def test_each_failure_rejects(self, key: str, value: float) -> None:
        assert evaluate_strategy_b_gates({**self.GOOD, key: value}, self.LIMITS)["passed"] is False
