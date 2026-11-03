"""Pins the rebalancing rule and the performance calculations on small known examples."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.data import clean_closes, load_closes, parse_chart, parse_rates, stitch_equity
from src.metrics import calendar_returns, excess_returns, measure
from src.portfolio import rebalance_dates, simulate

DAYS = pd.to_datetime(["2023-12-28", "2023-12-29", "2024-01-02", "2024-12-30", "2024-12-31", "2025-01-02", "2025-01-03"])
HALF = {"A": 0.5, "B": 0.5}


def closes(a: list[float], b: list[float]) -> pd.DataFrame:
    return pd.DataFrame({"A": a, "B": b}, index=DAYS, dtype=float)


FLAT = closes([100.0] * 7, [100.0] * 7)


class TestRebalanceDates:
    def test_are_the_last_trading_days_of_each_year(self) -> None:
        assert list(rebalance_dates(pd.DatetimeIndex(DAYS))) == [DAYS[1], DAYS[4]]

    def test_exclude_the_final_day_of_the_data(self) -> None:
        assert list(rebalance_dates(pd.DatetimeIndex(DAYS[:5]))) == [DAYS[1]]


class TestSimulate:
    def test_first_day_buys_the_target_weights_and_pays_the_cost(self) -> None:
        result = simulate(FLAT, HALF, cost=0.001)
        assert result.equity.iloc[0] == pytest.approx(10_000.0 * 0.999)
        assert result.rebalances[0].turnover == pytest.approx(1.0)

    def test_without_rebalancing_weights_drift(self) -> None:
        prices = closes([100, 100, 100, 200, 200, 200, 200], [100] * 7)
        result = simulate(prices, HALF, cost=0.0, rebalance=False)
        assert result.equity.iloc[-1] == pytest.approx(15_000.0)
        assert len(result.rebalances) == 1
        assert result.final_weights["A"] == pytest.approx(2.0 / 3.0)

    def test_rebalancing_restores_weights_at_the_last_close_of_the_year(self) -> None:
        prices = closes([100, 100, 100, 200, 200, 200, 400], [100] * 7)
        result = simulate(prices, HALF, cost=0.0)
        event = result.rebalances[-1]
        assert event.time == DAYS[4]
        assert event.weights_before["A"] == pytest.approx(2.0 / 3.0)
        assert event.max_deviation == pytest.approx(1.0 / 6.0)
        # 15 000 split evenly at the rebalance: 7 500 in A doubles, 7 500 in B stays flat.
        assert result.equity.iloc[-1] == pytest.approx(22_500.0)

    def test_rebalance_happens_once_per_year_only(self) -> None:
        times = [event.time for event in simulate(FLAT, HALF).rebalances]
        assert times == [DAYS[0], DAYS[1], DAYS[4]]

    def test_turnover_is_one_way_and_cost_applies_to_both_sides(self) -> None:
        prices = closes([100, 100, 100, 200, 200, 200, 200], [100] * 7)
        result = simulate(prices, HALF, cost=0.001)
        event = result.rebalances[-1]
        assert event.turnover == pytest.approx(1.0 / 6.0)
        assert event.cost == pytest.approx(result.equity.loc[DAYS[3]] * (2.0 / 6.0) * 0.001)
        assert result.equity.loc[DAYS[4]] == pytest.approx(result.equity.loc[DAYS[3]] - event.cost)

    def test_weights_after_cost_are_exactly_on_target(self) -> None:
        prices = closes([100, 100, 100, 200, 200, 200, 200], [100] * 7)
        result = simulate(prices, HALF, cost=0.001)
        assert result.final_weights["A"] == pytest.approx(0.5)

    def test_later_prices_never_change_earlier_equity(self) -> None:
        prices = closes([100, 100, 100, 110, 120, 130, 140], [100, 100, 100, 90, 80, 70, 60])
        base = simulate(prices, HALF).equity
        changed = prices.copy()
        changed.loc[DAYS[5] :, "A"] = 9_999.0
        pd.testing.assert_series_equal(base.loc[: DAYS[4]], simulate(changed, HALF).equity.loc[: DAYS[4]])

    def test_missing_price_on_the_rebalance_day_waits_for_the_next_full_day(self) -> None:
        prices = closes([100, 100, 100, 200, 200, 200, 200], [100] * 7)
        prices.loc[DAYS[4], "B"] = np.nan
        result = simulate(prices, HALF, cost=0.0)
        assert result.rebalances[-1].time == DAYS[5]

    def test_missing_price_is_marked_at_the_last_known_value(self) -> None:
        prices = closes([100] * 7, [100] * 7)
        prices.loc[DAYS[3], "A"] = np.nan
        assert not simulate(prices, HALF, cost=0.0).equity.isna().any()

    def test_missing_price_on_the_first_day_is_rejected(self) -> None:
        prices = FLAT.copy()
        prices.loc[DAYS[0], "A"] = np.nan
        with pytest.raises(ValueError, match="first day"):
            simulate(prices, HALF)

    def test_weights_must_sum_to_one(self) -> None:
        with pytest.raises(ValueError, match="sum"):
            simulate(FLAT, {"A": 0.5, "B": 0.4})

    def test_weight_without_a_price_column_is_rejected(self) -> None:
        with pytest.raises(ValueError, match="price"):
            simulate(FLAT, {"A": 0.5, "C": 0.5})


class TestMeasure:
    def test_returns_drawdown_and_underwater_time(self) -> None:
        index = pd.to_datetime(["2020-01-01", "2020-07-01", "2021-01-01", "2021-07-01", "2022-01-01"])
        equity = pd.Series([100.0, 120.0, 90.0, 120.0, 121.0], index=index)
        result = measure(equity, pd.Series(0.0, index=index), 100.0)
        assert result.total_return == pytest.approx(0.21)
        assert result.cagr == pytest.approx(1.21 ** (365.25 / 731.0) - 1.0)
        assert result.max_drawdown == pytest.approx(0.25)
        assert result.max_drawdown_end == index[2]
        assert result.longest_underwater_days == 365

    def test_sharpe_uses_excess_return_over_the_rate(self) -> None:
        index = pd.bdate_range("2024-01-01", periods=4)
        equity = pd.Series([100.0, 101.0, 100.5, 102.0], index=index)
        rates = pd.Series(0.0252, index=index)
        excess = excess_returns(equity, rates)
        expected = excess.mean() / excess.std() * np.sqrt(252.0)
        assert measure(equity, rates, 100.0).sharpe == pytest.approx(expected)

    def test_excess_return_uses_the_rate_known_the_day_before(self) -> None:
        index = pd.bdate_range("2024-01-01", periods=3)
        rates = pd.Series([0.0252, 0.0504, 0.0], index=index)
        excess = excess_returns(pd.Series([100.0, 100.0, 100.0], index=index), rates)
        assert excess.tolist() == pytest.approx([-0.0001, -0.0002])

    def test_flat_account_has_zero_sharpe(self) -> None:
        index = pd.bdate_range("2024-01-01", periods=3)
        equity = pd.Series(100.0, index=index)
        assert measure(equity, pd.Series(0.0, index=index), 100.0).sharpe == 0.0

    def test_calendar_returns_chain_from_the_previous_year_end(self) -> None:
        index = pd.to_datetime(["2023-12-29", "2024-06-28", "2024-12-31", "2025-03-31"])
        result = calendar_returns(pd.Series([100.0, 90.0, 110.0, 99.0], index=index))
        assert result.loc[2024] == pytest.approx(0.10)
        assert result.loc[2025] == pytest.approx(-0.10)
        assert 2023 not in result.index

    def test_calendar_returns_can_measure_the_first_year_from_the_starting_capital(self) -> None:
        index = pd.to_datetime(["2008-01-02", "2008-12-30", "2009-12-30"])
        result = calendar_returns(pd.Series([99.0, 80.0, 88.0], index=index), initial=100.0)
        assert result.loc[2008] == pytest.approx(-0.20)
        assert result.loc[2009] == pytest.approx(0.10)


class TestData:
    def test_zero_or_missing_volume_and_bad_prices_become_missing(self) -> None:
        raw = pd.DataFrame({"close": [10.0, 11.0, 12.0, 0.0, -1.0, np.inf], "volume": [5, 0, np.nan, 5, 5, 5]})
        assert clean_closes(raw).notna().tolist() == [True, False, False, False, False, False]

    def test_duplicate_dates_are_rejected_and_order_is_fixed(self, tmp_path: Path) -> None:
        path = tmp_path / "A.csv"
        path.write_text("date,close,volume\n2024-01-03,2,1\n2024-01-02,1,1\n")
        assert load_closes(path).tolist() == [1.0, 2.0]
        path.write_text("date,close,volume\n2024-01-02,2,1\n2024-01-02,1,1\n")
        with pytest.raises(ValueError, match="duplicate"):
            load_closes(path)

    def test_stitch_uses_the_60_40_mix_until_the_fund_starts_then_the_fund(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=4)
        spy = pd.Series([100.0, 110.0, 110.0, 110.0], index=days)
        efa = pd.Series([100.0, 100.0, 100.0, 100.0], index=days)
        world = pd.Series([np.nan, np.nan, 50.0, 55.0], index=days)
        stitched = stitch_equity(spy, efa, world)
        assert stitched.iloc[1] / stitched.iloc[0] == pytest.approx(1.06)
        assert stitched.iloc[2] == pytest.approx(stitched.iloc[1])
        assert stitched.iloc[3] / stitched.iloc[2] == pytest.approx(1.10)

    def test_stitch_spans_a_day_missing_in_one_leg(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=3)
        spy = pd.Series([100.0, 105.0, 110.0], index=days)
        efa = pd.Series([100.0, np.nan, 100.0], index=days)
        stitched = stitch_equity(spy, efa, pd.Series(np.nan, index=days))
        assert np.isnan(stitched.iloc[1])
        assert stitched.iloc[2] / stitched.iloc[0] == pytest.approx(1.06)

    def test_chart_keeps_adjusted_close_and_volume(self) -> None:
        payload = {
            "chart": {
                "result": [
                    {
                        "timestamp": [1167834600, 1167921000],
                        "indicators": {
                            "quote": [{"volume": [7, None]}],
                            "adjclose": [{"adjclose": [55.0, None]}],
                        },
                    }
                ]
            }
        }
        frame = parse_chart(payload)
        assert frame.to_dict("records") == [{"date": "2007-01-03", "close": 55.0, "volume": 7.0}]

    def test_rates_are_percent_and_fill_only_forward(self) -> None:
        raw = pd.DataFrame({"observation_date": ["2024-01-01", "2024-01-03"], "DTB3": [5.0, 4.0]})
        rates = parse_rates(raw, pd.DatetimeIndex(["2024-01-02", "2024-01-03", "2024-01-04"]))
        assert rates.tolist() == pytest.approx([0.05, 0.04, 0.04])
