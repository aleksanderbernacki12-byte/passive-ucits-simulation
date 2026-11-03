"""Portfolio analysis tools on SYNTHETIC data, with expected values worked out by hand in the comments."""

import numpy as np
import pandas as pd
import pytest

from quant_research.backtesting.costs import CostModel
from quant_research.backtesting.engine import BacktestConfig, run_backtest
from quant_research.data.market import Instrument, build_market
from quant_research.reporting.attribution import pnl_by_instrument
from quant_research.reporting.capital import contribution_cost, money_weighted_return, savings_against_edge, whole_share_error
from quant_research.reporting.downside import downside_measures, monthly_returns, without_best_years, yearly_returns
from quant_research.strategies.base import StaticWeights
from quant_research.validation.robustness import advantage_verdict, frozen_fx, gold_dependence, presample_passes, static_mix_path, structure_verdict
from quant_research.validation.statistics import block_bootstrap_sharpe_difference
from tests.fixtures import EUR, SEK, history

COSTS = CostModel(0.0005, 0.0, 0.0003, 5.0, commission_minimum_listing=3.0)


class TestAttribution:
    DAYS = pd.bdate_range("2021-01-25", "2021-06-30")

    def test_parts_add_up_to_the_whole_gain(self) -> None:
        rng = np.random.default_rng(1)
        one = Instrument("A", "A", "EUR", "equity", spread_bps=10.0)
        two = Instrument("B", "B", "EUR", "bond", spread_bps=20.0)
        market = build_market(
            [one, two],
            {
                "A": history(one, self.DAYS, 100.0 * np.cumprod(1.0 + rng.normal(0.001, 0.01, len(self.DAYS))), dividends={"2021-04-15": 1.0}),
                "B": history(two, self.DAYS, 50.0 * np.cumprod(1.0 + rng.normal(0.0, 0.005, len(self.DAYS)))),
            },
            {"EUR": pd.Series(10.0, index=self.DAYS)},
            pd.Series(0.0, index=self.DAYS),
        )
        result = run_backtest(market, StaticWeights({"A": 0.5, "B": 0.3}), BacktestConfig(100_000.0, COSTS))
        parts = pnl_by_instrument(result, market, COSTS)
        assert sum(parts["instruments"].values()) - parts["commission_and_fx"] == pytest.approx(result.equity.iloc[-1] - 100_000.0)

    def test_single_holding_by_hand(self) -> None:
        # 100 shares at 100 sold at 110, no costs, dividend 2 kr a share: 1 000 + 200.
        closes = np.full(len(self.DAYS), 100.0)
        closes[self.DAYS.get_loc(pd.Timestamp("2021-03-15")) :] = 110.0
        market = build_market([SEK], {"SEKFUND": history(SEK, self.DAYS, closes, dividends={"2021-05-14": 2.0})}, {}, pd.Series(0.0, index=self.DAYS))
        free = CostModel(0.0, 0.0, 0.0, 0.0, spread_multiplier=0.0)
        result = run_backtest(market, StaticWeights({"SEKFUND": 1.0}), BacktestConfig(10_000.0, free))
        parts = pnl_by_instrument(result, market, free)
        assert parts["instruments"]["SEKFUND"] == pytest.approx(1_200.0)
        assert parts["commission_and_fx"] == 0.0


class TestDownside:
    def test_monthly_and_yearly_returns(self) -> None:
        days = pd.to_datetime(["2020-12-31", "2021-01-29", "2021-02-26", "2021-12-31", "2022-12-30"])
        equity = pd.Series([100.0, 110.0, 99.0, 120.0, 90.0], index=days)
        months = monthly_returns(equity)
        assert months.iloc[0] == pytest.approx(0.10)
        assert months.iloc[1] == pytest.approx(-0.10)
        years = yearly_returns(equity)
        assert years[2021] == pytest.approx(0.20)
        assert years[2022] == pytest.approx(-0.25)

    def test_measures_by_hand(self) -> None:
        days = pd.date_range("2020-12-31", periods=21, freq="ME")
        moves = np.array([0.02] * 20)
        moves[5] = -0.10
        moves[6] = -0.06
        equity = pd.Series(100.0 * np.concatenate(([1.0], np.cumprod(1.0 + moves))), index=days)
        other = pd.Series(100.0 * np.concatenate(([1.0], np.cumprod(1.0 + moves * 2.0))), index=days)
        found = downside_measures(equity, other)
        assert found["worst_month"] == pytest.approx(-0.10)
        # The worst 5 % of 20 months is one month.
        assert found["monthly_cvar_5"] == pytest.approx(-0.10)
        # Down months in the other series are the same two: mean own -8 % against mean other -16 %.
        assert found["downside_capture"] == pytest.approx(0.5)
        # Any 12-month window holds both falls and ten months of +2 %: 0.90 * 0.94 * 1.02 ** 10 - 1.
        assert found["worst_12_months"] == pytest.approx(0.90 * 0.94 * 1.02**10 - 1.0)

    def test_without_best_years(self) -> None:
        years = {2020: 0.10, 2021: 0.30, 2022: -0.05}
        # Removing 2021: (1.10 * 0.95) ** (1/2) - 1.
        assert without_best_years(years, 1) == pytest.approx((1.10 * 0.95) ** 0.5 - 1.0)


class TestBootstrapDifference:
    def test_identical_series_have_no_difference(self) -> None:
        values = np.random.default_rng(2).normal(0.01, 0.03, 120)
        assert block_bootstrap_sharpe_difference(values, values) == (0.0, 0.0)

    def test_sign_follows_the_first_argument(self) -> None:
        rng = np.random.default_rng(3)
        noise = rng.normal(0.0, 0.03, 240)
        low, high = block_bootstrap_sharpe_difference(noise + 0.03, noise * 1.0 + 0.0)
        assert low > 0.0 and high > low


class TestFrozenFx:
    def test_rate_stays_at_the_last_value_before_the_start(self) -> None:
        days = pd.bdate_range("2021-01-04", periods=5)
        market = build_market(
            [EUR], {"EURFUND": history(EUR, days, np.full(5, 100.0))}, {"EUR": pd.Series([10.0, 11.0, 12.0, 13.0, 14.0], index=days)}, pd.Series(0.0, index=days)
        )
        fixed = frozen_fx(market, pd.Timestamp(days[2]))
        assert fixed.fx[:, 0].tolist() == [11.0] * 5


class TestStaticMix:
    def test_annual_rebalancing_and_cost_by_hand(self) -> None:
        days = pd.to_datetime(["2020-12-31", "2021-12-31", "2022-12-30"])
        prices = pd.DataFrame({"A": [100.0, 200.0, 200.0], "B": [100.0, 100.0, 100.0]}, index=days)
        path = static_mix_path(prices, {"A": 0.5, "B": 0.5}, cost_per_side=0.0)
        # Year one: 0.5 * 2 + 0.5 = 1.5. Then rebalanced with no further change.
        assert path.iloc[1] == pytest.approx(1.5)
        assert path.iloc[2] == pytest.approx(1.5)

    def test_cost_is_charged_on_what_is_traded(self) -> None:
        days = pd.to_datetime(["2020-12-31", "2021-12-31", "2022-12-30"])
        prices = pd.DataFrame({"A": [100.0, 200.0, 200.0], "B": [100.0, 100.0, 100.0]}, index=days)
        path = static_mix_path(prices, {"A": 0.5, "B": 0.5}, cost_per_side=0.01)
        # Start: 1 % on 1.0. Value 0.99 * 1.5 = 1.485 at A 0.99, B 0.495; target 0.7425 each moves 0.495 in total at 1 %.
        assert path.iloc[0] == pytest.approx(0.99)
        assert path.iloc[1] == pytest.approx(1.485 - 0.495 * 0.01)


class TestVerdicts:
    PASS = {"neighbours": True, "instruments": True, "starts": True, "presample": True}

    def test_all_pass_without_gold_dependence(self) -> None:
        assert structure_verdict(self.PASS, False) == "robust"

    def test_all_pass_with_gold_dependence(self) -> None:
        assert structure_verdict(self.PASS, True) == "robust_region_but_gold_dependent"

    def test_one_failure(self) -> None:
        assert structure_verdict({**self.PASS, "starts": False}, False) == "partly_robust"

    def test_two_failures(self) -> None:
        assert structure_verdict({**self.PASS, "starts": False, "instruments": False}, False) == "favourable_selection"

    def test_gold_dependence_either_way(self) -> None:
        assert gold_dependence(0.20, 0.10, 0.15, 0.3333) is True
        assert gold_dependence(0.10, 0.40, 0.15, 0.3333) is True
        assert gold_dependence(0.10, 0.20, 0.15, 0.3333) is False

    def test_presample_needs_both_return_and_lower_drawdown(self) -> None:
        good = {"cagr": 0.09, "bill_cagr": 0.02, "max_drawdown": 0.13}
        assert presample_passes(good, {"max_drawdown": 0.40}) is True
        assert presample_passes({**good, "cagr": 0.01}, {"max_drawdown": 0.40}) is False
        assert presample_passes(good, {"max_drawdown": 0.10}) is False

    def test_advantage_needs_everything(self) -> None:
        good = {"alpha_t": 2.1, "bootstrap_low": 0.01, "train_sharpe_difference": 0.1, "validation_sharpe_difference": 0.1}
        assert advantage_verdict({"a": good, "b": good}, 2.0) is True
        for key, value in (("alpha_t", 1.9), ("bootstrap_low", -0.01), ("train_sharpe_difference", -0.1), ("validation_sharpe_difference", 0.0)):
            assert advantage_verdict({"a": good, "b": {**good, key: value}}, 2.0) is False


class TestCapital:
    def test_whole_share_error_by_hand(self) -> None:
        # 10 000 kr, targets 50/50, prices 3 000 and 700: 1 share (30 %) and 7 shares (49 %), 21 % cash.
        found = whole_share_error(10_000.0, {"A": 0.5, "B": 0.5}, {"A": 3_000.0, "B": 700.0})
        assert found["cash_share"] == pytest.approx(0.21)
        assert found["largest_weight_error"] == pytest.approx(0.20)

    def test_contribution_cost(self) -> None:
        # 1 000 a month invested quarterly in one fund: 4 orders at 33 kr on 12 000 kr, plus 25 bps of each 3 000.
        share = contribution_cost(1_000.0, 3, 1, 33.0, 0.0025)
        assert share == pytest.approx(33.0 / 3_000.0 + 0.0025)

    def test_money_weighted_return_by_hand(self) -> None:
        flows = {pd.Timestamp("2020-01-01"): 100.0}
        assert money_weighted_return(flows, 110.0, pd.Timestamp("2021-01-01")) == pytest.approx(0.10, abs=1e-3)
        # 100 for two years and 100 for one year at 10 %: 121 + 110.
        two = {pd.Timestamp("2020-01-01"): 100.0, pd.Timestamp("2021-01-01"): 100.0}
        assert money_weighted_return(two, 231.0, pd.Timestamp("2022-01-01")) == pytest.approx(0.10, abs=1e-3)

    def test_saving_and_edge_split(self) -> None:
        # No saving and no edge: 100 000 at 0 % stays. Edge 1 % for one year adds 1 000.
        found = savings_against_edge(100_000.0, 0.0, 0.0, 0.01, 1)
        assert found["edge_gain"] == pytest.approx(1_000.0)
        assert found["saving_gain"] == 0.0
        with_saving = savings_against_edge(0.0, 1_000.0, 0.0, 0.0, 2)
        assert with_saving["saving_gain"] == pytest.approx(24_000.0)
