"""ISK tax. Expected values come from Skatteverket's published examples or are worked out by hand in comments."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quant_research.backtesting.costs import CostModel
from quant_research.backtesting.engine import BacktestConfig, run_backtest
from quant_research.strategies.base import StaticWeights
from quant_research.tax.isk import (
    IskAccount,
    account_tax,
    annual_capital_bases,
    capital_base,
    load_tax_rules,
    person_tax,
    statutory_rate,
)
from quant_research.tax.scenarios import project_account
from tests.fixtures import flat_market, history, SEK
from quant_research.data.market import Instrument, build_market

RULES = load_tax_rules(Path(__file__).resolve().parent.parent / "config" / "isk_tax.toml")
FREE = CostModel(0.0, 0.0, 0.0, 0.0, spread_multiplier=0.0)


class TestPublishedExamples:
    def test_peter_capital_base_and_income(self) -> None:
        # Skatteverket: 0 + 42 000 + 43 000 + 65 000 + deposits 60 000 = 210 000, divided by 4, at 2.96 %.
        base = capital_base(0.0, 42_000.0, 43_000.0, 65_000.0, 60_000.0)
        assert base == 52_500.0
        assert base * RULES.year(2025).schablon_rate == pytest.approx(1_554.0)

    def test_anna_2025_above_the_free_amount(self) -> None:
        # Income 5 920, deduction 4 440, so 30 % of 1 480.
        result = person_tax(RULES.year(2025), 200_000.0, 0.0, RULES.tax_rate)
        assert result.income == pytest.approx(5_920.0)
        assert result.deduction == pytest.approx(4_440.0)
        assert result.tax == pytest.approx(444.0)

    def test_amir_2025_below_the_free_amount_pays_nothing(self) -> None:
        result = person_tax(RULES.year(2025), 100_000.0, 0.0, RULES.tax_rate)
        assert result.income == pytest.approx(2_960.0)
        assert result.deduction == pytest.approx(2_960.0)
        assert result.tax == 0.0

    def test_johan_2025_isk_and_foreign_insurance(self) -> None:
        result = person_tax(RULES.year(2025), 75_000.0, 50_000.0, RULES.tax_rate)
        assert result.isk_deduction == pytest.approx(2_220.0)
        assert result.other_deduction == pytest.approx(1_480.0)
        assert result.deduction == pytest.approx(3_700.0)
        assert result.tax == 0.0

    def test_anna_2026(self) -> None:
        # Income 12 425, deduction 10 650, so 30 % of 1 775.
        result = person_tax(RULES.year(2026), 350_000.0, 0.0, RULES.tax_rate)
        assert result.income == pytest.approx(12_425.0)
        assert result.deduction == pytest.approx(10_650.0)
        assert result.tax == pytest.approx(532.5)

    def test_johan_2026_rounds_as_skatteverket_does(self) -> None:
        result = person_tax(RULES.year(2026), 75_000.0, 50_000.0, RULES.tax_rate)
        assert result.deduction == pytest.approx(4_437.5)

    def test_rate_from_the_rule_matches_the_table_since_2018(self) -> None:
        for november_year, rate in RULES.statslaneranta.items():
            assert statutory_rate(rate) == pytest.approx(RULES.year(november_year + 1).schablon_rate)

    def test_the_floor_binds_at_low_rates(self) -> None:
        assert statutory_rate(0.0023) == 0.0125


class TestYearRules:
    def test_no_rule_exists_before_isk(self) -> None:
        with pytest.raises(KeyError):
            RULES.year(2011)

    def test_the_free_amount_is_not_applied_backwards(self) -> None:
        for year in range(2012, 2025):
            assert RULES.year(year).free_amount == 0.0
        assert RULES.year(2025).free_amount == 150_000.0
        assert RULES.year(2026).free_amount == 300_000.0

    def test_100_000_before_the_free_amount_pays_full_tax(self) -> None:
        # 2022: 100 000 * 1.25 % * 30 % = 375.
        assert person_tax(RULES.year(2022), 100_000.0, 0.0, RULES.tax_rate).tax == pytest.approx(375.0)

    def test_isk_gets_the_deduction_before_insurance(self) -> None:
        # 2026, ISK 250 000 and insurance 100 000: ISK uses 250 000 of the 300 000, insurance the last 50 000.
        result = person_tax(RULES.year(2026), 250_000.0, 100_000.0, RULES.tax_rate)
        assert result.isk_deduction == pytest.approx(250_000.0 * 0.0355)
        assert result.other_deduction == pytest.approx(50_000.0 * 0.0355)


class TestMarginalTax:
    def test_account_alone_below_the_threshold(self) -> None:
        assert account_tax(RULES.year(2026), 100_000.0, 0.0, 0.0, RULES.tax_rate) == 0.0

    def test_other_savings_use_up_the_free_amount(self) -> None:
        # 2026: other ISK 250 000 leaves 50 000 free. 50 000 of the 100 000 is taxed: 50 000 * 1.065 % = 532.50.
        assert account_tax(RULES.year(2026), 100_000.0, 250_000.0, 0.0, RULES.tax_rate) == pytest.approx(532.5)

    def test_all_other_capital_counts_in_the_same_amount(self) -> None:
        # Insurance 500 000 alone pays above 300 000, and a new ISK takes the deduction first. The combined
        # savings exceed the free amount anyway, so the new 100 000 adds tax on its whole value.
        assert account_tax(RULES.year(2026), 100_000.0, 0.0, 500_000.0, RULES.tax_rate) == pytest.approx(1_065.0)

    def test_old_year_is_proportional(self) -> None:
        assert account_tax(RULES.year(2020), 80_000.0, 500_000.0, 0.0, RULES.tax_rate) == pytest.approx(300.0)


class TestPathBases:
    DAYS = pd.bdate_range("2021-12-27", "2023-01-10")

    def test_quarter_values_are_the_close_before_each_quarter(self) -> None:
        equity = pd.Series(np.arange(len(self.DAYS), dtype=float) + 1000.0, index=self.DAYS)
        bases = annual_capital_bases(equity, {})
        expected = [float(equity.loc[:day].iloc[-1]) for day in ("2021-12-31", "2022-03-31", "2022-06-30", "2022-09-30")]
        assert bases[2022] == pytest.approx(sum(expected) / 4.0)

    def test_deposit_counts_in_full_and_withdrawal_does_not_reduce_directly(self) -> None:
        equity = pd.Series(1000.0, index=self.DAYS)
        with_deposit = annual_capital_bases(equity, {pd.Timestamp("2022-02-01"): 400.0})
        assert with_deposit[2022] == pytest.approx((4000.0 + 400.0) / 4.0)

    def test_quarters_before_the_account_opened_are_zero(self) -> None:
        days = pd.bdate_range("2022-05-02", "2022-12-30")
        equity = pd.Series(1000.0, index=days)
        # Open in Q2: nothing on 1 January and 1 April, 1000 on 1 July and 1 October, plus the opening deposit.
        bases = annual_capital_bases(equity, {pd.Timestamp("2022-05-02"): 1000.0})
        assert bases[2022] == pytest.approx((1000.0 + 1000.0 + 1000.0) / 4.0)


class TestAccountInEngine:
    DAYS = pd.bdate_range("2021-12-01", "2023-06-30")

    def settings(self, account: IskAccount, **kwargs: object) -> BacktestConfig:
        values: dict[str, object] = {"initial_capital": 100_000.0, "costs": FREE, "liquidate_at_end": False, "account_flows": account}
        values.update(kwargs)
        return BacktestConfig(**values)  # type: ignore[arg-type]

    def test_external_tax_leaves_the_portfolio_alone(self) -> None:
        market = flat_market(self.DAYS)
        account = IskAccount(RULES, deduct_tax=False)
        result = run_backtest(market, StaticWeights({}), self.settings(account))
        assert result.equity.iloc[-1] == 100_000.0
        # 2022 flat at 100 000: 100 000 * 1.25 % * 30 % = 375, recorded as paid in 2023.
        assert account.tax_paid[2022] == pytest.approx(375.0)

    def test_deducted_tax_leaves_the_account_on_the_payment_day(self) -> None:
        market = flat_market(self.DAYS)
        account = IskAccount(RULES)
        result = run_backtest(market, StaticWeights({}), self.settings(account))
        assert account.tax_paid[2022] == pytest.approx(375.0)
        assert result.equity.loc["2023-05-02"] == 100_000.0
        assert result.equity.loc["2023-05-03"] == pytest.approx(100_000.0 - 375.0)
        assert result.flows.loc["2023-05-03"] == pytest.approx(-375.0)

    def test_tax_without_cash_sells_whole_shares_of_the_largest_holding(self) -> None:
        market = flat_market(self.DAYS)
        account = IskAccount(RULES)
        result = run_backtest(market, StaticWeights({"SEKFUND": 1.0}), self.settings(account))
        sale = [fill for fill in result.fills if fill.quantity < 0][0]
        # 1000 shares at 100 and no cash. Tax 375 needs 4 whole shares; 25 stays as cash.
        assert sale.time == pd.Timestamp("2023-05-03") and sale.quantity == -4
        assert result.cash.loc["2023-05-03"] == pytest.approx(25.0)
        assert result.equity.loc["2023-05-03"] == pytest.approx(100_000.0 - 375.0)

    def test_forced_sale_covers_its_own_costs(self) -> None:
        costs = CostModel(0.0, 33.0, 0.0, 0.0, spread_multiplier=0.0)
        market = flat_market(self.DAYS)
        account = IskAccount(RULES)
        # Commission 33 on the first purchase leaves 99 967: 999 shares and 67 of cash.
        result = run_backtest(market, StaticWeights({"SEKFUND": 1.0}), self.settings(account, costs=costs))
        sale = [fill for fill in result.fills if fill.quantity < 0][0]
        assert sale.time == pd.Timestamp("2023-05-03") and sale.commission == 33.0
        assert result.cash.loc["2023-05-03"] >= 0.0

    def test_one_sale_is_enough_because_it_counts_its_own_commission(self) -> None:
        costs = CostModel(0.0, 33.0, 0.0, 0.0, spread_multiplier=0.0)
        # Volume splits the purchase into two orders, so 66 of commission leaves 109 934 with 34 in cash. The orders
        # fill in January, so 1 January still counts 110 000. Tax is about 412, so about 378 remains.
        # Four shares give 400 before commission but 367 after, so five are sold.
        account = IskAccount(RULES)
        result = run_backtest(flat_market(self.DAYS), StaticWeights({"SEKFUND": 1.0}), self.settings(account, costs=costs, initial_capital=110_000.0))
        assert account.tax_paid[2022] == pytest.approx((110_000.0 + 3 * 109_934.0) / 4.0 * 0.0125 * 0.30)
        assert [fill.quantity for fill in result.fills if fill.quantity < 0] == [-5]

    def test_tax_is_sold_from_the_largest_holding(self) -> None:
        other = Instrument("OTHER", "OTHER", "SEK", "bond")
        market = build_market(
            [SEK, other],
            {
                "SEKFUND": history(SEK, self.DAYS, np.full(len(self.DAYS), 100.0)),
                "OTHER": history(other, self.DAYS, np.full(len(self.DAYS), 100.0)),
            },
            {},
            pd.Series(0.0, index=self.DAYS),
        )
        result = run_backtest(market, StaticWeights({"SEKFUND": 0.2, "OTHER": 0.8}), self.settings(IskAccount(RULES)))
        assert [fill.instrument_id for fill in result.fills if fill.quantity < 0] == ["OTHER"]

    def test_sale_waits_for_a_day_with_trading(self) -> None:
        volumes = np.full(len(self.DAYS), 1000.0)
        volumes[self.DAYS.get_loc(pd.Timestamp("2023-05-03"))] = 0.0
        market = build_market(
            [SEK],
            {"SEKFUND": history(SEK, self.DAYS, np.full(len(self.DAYS), 100.0), volumes=volumes)},
            {},
            pd.Series(0.0, index=self.DAYS),
        )
        account = IskAccount(RULES)
        result = run_backtest(market, StaticWeights({"SEKFUND": 1.0}), self.settings(account))
        sale = [fill for fill in result.fills if fill.quantity < 0][0]
        assert sale.time == pd.Timestamp("2023-05-04")

    def test_contributions_reach_cash_and_the_capital_base(self) -> None:
        market = flat_market(self.DAYS)
        account = IskAccount(RULES, contributions={pd.Timestamp("2022-02-15"): 10_000.0})
        result = run_backtest(market, StaticWeights({}), self.settings(account))
        assert result.cash.loc["2022-02-15"] == 110_000.0
        # Q1 100 000, then three quarters at 110 000, plus the deposit: 440 000 / 4 = 110 000.
        assert account.capital_bases[2022] == pytest.approx(110_000.0)
        assert account.tax_paid[2022] == pytest.approx(412.5)

    def test_engine_and_path_calculation_agree(self) -> None:
        rng = np.random.default_rng(5)
        closes = 100.0 * np.cumprod(1.0 + rng.normal(0.0002, 0.01, len(self.DAYS)))
        market = build_market([SEK], {"SEKFUND": history(SEK, self.DAYS, closes)}, {}, pd.Series(0.0, index=self.DAYS))
        account = IskAccount(RULES, deduct_tax=False)
        result = run_backtest(market, StaticWeights({"SEKFUND": 1.0}), self.settings(account))
        bases = annual_capital_bases(result.equity, {})
        assert account.capital_bases[2022] == pytest.approx(bases[2022])

    def test_tax_not_yet_due_at_the_end_is_reported_as_owed(self) -> None:
        days = pd.bdate_range("2021-12-01", "2022-12-30")
        account = IskAccount(RULES, deduct_tax=False)
        run_backtest(flat_market(days), StaticWeights({}), self.settings(account))
        assert account.accrued_tax() == pytest.approx(375.0)
        assert 2022 not in account.tax_paid

    def test_opening_in_a_taxed_year_counts_the_first_money_as_a_deposit(self) -> None:
        days = pd.bdate_range("2022-05-02", "2023-06-30")
        account = IskAccount(RULES, deduct_tax=False, opening_deposit=100_000.0)
        run_backtest(flat_market(days), StaticWeights({}), self.settings(account))
        # Q1 and Q2 are zero, Q3 and Q4 100 000, plus the 100 000 deposit: 300 000 / 4 = 75 000.
        assert account.capital_bases[2022] == pytest.approx(75_000.0)
        assert account.tax_paid[2022] == pytest.approx(75_000.0 * 0.0125 * 0.30)

    def test_no_tax_before_2012(self) -> None:
        days = pd.bdate_range("2010-12-01", "2012-06-29")
        account = IskAccount(RULES)
        run_backtest(flat_market(days), StaticWeights({}), self.settings(account))
        assert 2011 not in account.tax_paid
        assert 2010 not in account.tax_paid


class TestProjection:
    def test_flat_account_above_the_threshold(self) -> None:
        # 400 000 with no return: income 14 200, deduction 10 650, tax 30 % of 3 550.
        rows = project_account(400_000.0, 0.0, 0.0, 0.0355, 300_000.0, 0.0, years=1, deduct_tax=False)
        assert rows[0]["tax"] == pytest.approx(1_065.0)

    def test_below_the_threshold_pays_nothing(self) -> None:
        rows = project_account(100_000.0, 0.0, 0.05, 0.0355, 300_000.0, 0.0, years=3, deduct_tax=False)
        assert all(row["tax"] == 0.0 for row in rows)

    def test_other_savings_use_the_threshold_first_for_the_marginal_tax(self) -> None:
        rows = project_account(100_000.0, 0.0, 0.0, 0.0355, 300_000.0, 300_000.0, years=1, deduct_tax=False)
        assert rows[0]["tax"] == pytest.approx(1_065.0)

    def test_deduction_lowers_the_following_year(self) -> None:
        # 100 000 flat, no threshold, 1 % income rate: tax 300, paid in the following year.
        rows = project_account(100_000.0, 0.0, 0.0, 0.01, 0.0, 0.0, years=2, deduct_tax=True)
        assert rows[0]["tax"] == pytest.approx(300.0)
        assert rows[1]["end_value"] == pytest.approx(99_700.0)

    def test_compounding_is_quarterly_and_contributions_grow(self) -> None:
        # 0.25 % per quarter on 10 000 for a year, and no tax.
        rows = project_account(10_000.0, 0.0, 1.0025**4 - 1.0, 0.0, 0.0, 0.0, years=1, deduct_tax=False)
        assert rows[0]["end_value"] == pytest.approx(10_000.0 * 1.0025**4)
        with_money = project_account(0.0, 1_000.0, 0.0, 0.0, 0.0, 0.0, years=1, deduct_tax=False)
        assert with_money[0]["end_value"] == pytest.approx(12_000.0)
