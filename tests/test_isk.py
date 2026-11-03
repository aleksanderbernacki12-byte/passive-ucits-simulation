"""Pins the ISK tax rules, the tax payments in the simulation and the Swedish bond index."""

import numpy as np
import pandas as pd
import pytest

from src.bonds import bond_price, chain_series, synthetic_bond_index
from src.isk import IskTax, isk_rates, schablon_rate
from src.portfolio import simulate

DAYS = pd.to_datetime(
    ["2023-12-28", "2023-12-29", "2024-01-02", "2024-04-02", "2024-07-01", "2024-10-01", "2024-12-30", "2024-12-31", "2025-01-02"]
)
RATES = {2023: 0.01, 2024: 0.01, 2025: 0.01}


def flat(value: float = 100.0) -> pd.DataFrame:
    return pd.DataFrame({"A": value, "B": value}, index=DAYS, dtype=float)


HALF = {"A": 0.5, "B": 0.5}


class TestSchablonRate:
    @pytest.mark.parametrize(
        ("year", "government_rate", "expected"),
        [
            (2012, 0.0162, 0.0162 * 0.30),
            (2015, 0.0090, 0.0090 * 0.30),
            (2016, 0.0065, 0.0140 * 0.30),
            (2017, 0.0027, 0.0125 * 0.30),
            (2018, 0.0049, 0.0149 * 0.30),
            (2022, 0.0023, 0.0125 * 0.30),
            (2024, 0.0262, 0.0362 * 0.30),
            (2026, 0.0255, 0.0355 * 0.30),
        ],
    )
    def test_follows_the_rule_of_each_period(self, year: int, government_rate: float, expected: float) -> None:
        assert schablon_rate(year, government_rate) == pytest.approx(expected)

    def test_rule_has_no_floor_before_2016(self) -> None:
        assert schablon_rate(2015, 0.0) == 0.0

    def test_official_rate_wins_over_the_market_yield(self) -> None:
        yields = pd.Series([0.05], index=pd.to_datetime(["2023-11-30"]))
        assert isk_rates(yields, [2024])[2024] == pytest.approx(0.0362 * 0.30)

    def test_year_without_an_official_rate_uses_the_last_yield_of_november(self) -> None:
        yields = pd.Series([0.02, 0.03, 0.09], index=pd.to_datetime(["2012-11-29", "2012-11-30", "2012-12-03"]))
        assert isk_rates(yields, [2013])[2013] == pytest.approx(0.03 * 0.30)

    def test_year_without_any_yield_is_rejected(self) -> None:
        with pytest.raises(ValueError, match="2013"):
            isk_rates(pd.Series(dtype=float, index=pd.DatetimeIndex([])), [2013])


class TestTaxPayments:
    def test_capital_base_is_deposit_plus_later_quarter_starts_over_four(self) -> None:
        result = simulate(flat(), HALF, cost=0.0, tax=IskTax(RATES))
        first, second = result.taxes[0], result.taxes[1]
        assert first.year == 2023
        # 2023: the deposit only, because no quarter starts after it within the year.
        assert first.capital_base == pytest.approx(10_000.0 / 4.0)
        # 2024: all four quarter starts, each worth the account after the 2023 tax.
        assert second.capital_base == pytest.approx(10_000.0 - first.amount)

    def test_tax_is_the_rate_times_the_base_and_leaves_the_account(self) -> None:
        result = simulate(flat(), HALF, cost=0.0, tax=IskTax(RATES))
        first = result.taxes[0]
        assert first.amount == pytest.approx(first.capital_base * 0.01)
        assert result.equity.loc[DAYS[1]] == pytest.approx(10_000.0 - first.amount)

    def test_the_final_day_pays_the_running_year(self) -> None:
        result = simulate(flat(), HALF, cost=0.0, tax=IskTax(RATES))
        assert result.taxes[-1].year == 2025
        assert result.equity.iloc[-1] < result.equity.iloc[-2]

    def test_tax_is_also_paid_without_rebalancing(self) -> None:
        result = simulate(flat(), HALF, cost=0.0, rebalance=False, tax=IskTax(RATES))
        assert len(result.taxes) == 3 and len(result.rebalances) == 1

    def test_paying_the_tax_keeps_the_weights(self) -> None:
        prices = flat()
        prices.loc[DAYS[3] :, "A"] = 150.0
        result = simulate(prices, HALF, cost=0.0, rebalance=False, tax=IskTax(RATES))
        assert result.final_weights["A"] == pytest.approx(0.6)

    def test_free_amount_lowers_the_base_and_never_goes_negative(self) -> None:
        taxed = simulate(flat(), HALF, cost=0.0, tax=IskTax(RATES, free_amounts={2024: 4_000.0}))
        assert taxed.taxes[1].amount == pytest.approx((taxed.taxes[1].capital_base - 4_000.0) * 0.01)
        none = simulate(flat(), HALF, cost=0.0, tax=IskTax(RATES, free_amounts={2024: 1e9}))
        assert none.taxes[1].amount == 0.0

    def test_missing_rate_is_rejected(self) -> None:
        with pytest.raises(ValueError, match="2023"):
            simulate(flat(), HALF, tax=IskTax({2024: 0.01, 2025: 0.01}))

    def test_quarter_value_is_the_close_before_the_quarter_starts(self) -> None:
        prices = flat()
        prices.loc[DAYS[3], ["A", "B"]] = 200.0
        result = simulate(prices, HALF, cost=0.0, tax=IskTax({2023: 0.0, 2024: 0.0, 2025: 0.0}))
        # 2024-04-02 is the last close before the third quarter, so only that value is high.
        assert result.taxes[1].capital_base == pytest.approx((10_000.0 + 10_000.0 + 20_000.0 + 10_000.0) / 4.0)

    def test_later_prices_never_change_earlier_tax(self) -> None:
        base = simulate(flat(), HALF, tax=IskTax(RATES))
        prices = flat()
        prices.loc[DAYS[8], "A"] = 999.0
        changed = simulate(prices, HALF, tax=IskTax(RATES))
        assert base.taxes[1].amount == pytest.approx(changed.taxes[1].amount)

    def test_no_tax_setting_keeps_the_old_result(self) -> None:
        assert simulate(flat(), HALF, cost=0.0).equity.iloc[-1] == pytest.approx(10_000.0)
        assert simulate(flat(), HALF, cost=0.0).taxes == []


class TestBondIndex:
    DAYS = pd.date_range("2024-01-01", periods=3, freq="D")

    def test_par_bond_at_its_own_yield_is_worth_one(self) -> None:
        assert bond_price(0.03, 0.03, 5.0) == pytest.approx(1.0)

    def test_price_works_at_zero_and_negative_yields(self) -> None:
        assert bond_price(0.01, 0.0, 5.0) == pytest.approx(1.05)
        assert bond_price(0.0, -0.005, 5.0) > 1.0

    def test_unchanged_yield_earns_only_the_carry_minus_the_fee(self) -> None:
        index = synthetic_bond_index(pd.Series(0.0365, index=self.DAYS), maturity=5.0, annual_fee=0.0)
        assert index.iloc[1] / index.iloc[0] - 1.0 == pytest.approx(0.0365 / 365.0)
        with_fee = synthetic_bond_index(pd.Series(0.0365, index=self.DAYS), maturity=5.0, annual_fee=0.0365)
        assert with_fee.iloc[1] / with_fee.iloc[0] == pytest.approx(1.0)

    def test_rising_yield_loses_about_the_duration(self) -> None:
        yields = pd.Series([0.02, 0.03, 0.03], index=self.DAYS)
        index = synthetic_bond_index(yields, maturity=5.0, annual_fee=0.0)
        assert index.iloc[1] / index.iloc[0] - 1.0 == pytest.approx(-0.046, abs=0.003)

    def test_missing_yield_spans_the_gap_and_stays_missing(self) -> None:
        yields = pd.Series([0.0365, np.nan, 0.0365], index=self.DAYS)
        index = synthetic_bond_index(yields, maturity=5.0, annual_fee=0.0)
        assert np.isnan(index.iloc[1])
        assert index.iloc[2] / index.iloc[0] - 1.0 == pytest.approx(2.0 * 0.0365 / 365.0)

    def test_later_yields_do_not_change_earlier_values(self) -> None:
        yields = pd.Series([0.02, 0.03, 0.03], index=self.DAYS)
        base = synthetic_bond_index(yields, maturity=5.0, annual_fee=0.0)
        yields.iloc[2] = 0.09
        changed = synthetic_bond_index(yields, maturity=5.0, annual_fee=0.0)
        assert changed.iloc[1] == pytest.approx(base.iloc[1])


class TestChainSeries:
    DAYS = pd.date_range("2024-01-01", periods=4, freq="D")

    def test_follows_the_first_series_then_the_returns_of_the_second(self) -> None:
        first = pd.Series([100.0, 110.0, 121.0, 133.1], index=self.DAYS)
        second = pd.Series([np.nan, 50.0, 55.0, 66.0], index=self.DAYS)
        chained = chain_series(first, second, self.DAYS[2])
        assert chained.tolist() == pytest.approx([100.0, 110.0, 121.0, 145.2])

    def test_switch_without_a_price_is_rejected(self) -> None:
        first = pd.Series([100.0, 110.0, 121.0, 133.1], index=self.DAYS)
        second = pd.Series([np.nan, np.nan, np.nan, 66.0], index=self.DAYS)
        with pytest.raises(ValueError, match="switch"):
            chain_series(first, second, self.DAYS[2])
