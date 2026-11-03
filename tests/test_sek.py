"""Pins the SEK conversion, the UCITS data rules and the monthly Sharpe measure."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.data import common_days, load_riksbank, load_ucits_close, to_sek
from src.metrics import monthly_sharpe, monthly_volatility
from src.portfolio import simulate


class TestToSek:
    DAYS = pd.bdate_range("2024-01-01", periods=4)

    def test_multiplies_price_by_the_same_day_rate(self) -> None:
        price = pd.Series([10.0, 11.0, 12.0, 13.0], index=self.DAYS)
        fx = pd.Series([2.0, 3.0, 4.0, 5.0], index=self.DAYS)
        assert to_sek(price, fx).tolist() == pytest.approx([20.0, 33.0, 48.0, 65.0])

    def test_a_missing_rate_uses_the_last_known_and_never_a_later_one(self) -> None:
        price = pd.Series([10.0, 10.0, 10.0, 10.0], index=self.DAYS)
        fx = pd.Series([2.0, np.nan, 9.0, 9.0], index=self.DAYS)
        assert to_sek(price, fx).iloc[1] == pytest.approx(20.0)

    def test_a_rate_from_a_day_without_a_price_still_carries_forward(self) -> None:
        price = pd.Series([10.0], index=self.DAYS[2:3])
        fx = pd.Series([2.0, 3.0], index=self.DAYS[:2])
        assert to_sek(price, fx).tolist() == pytest.approx([30.0])

    def test_no_earlier_rate_gives_a_missing_value(self) -> None:
        price = pd.Series([10.0, 10.0], index=self.DAYS[:2])
        fx = pd.Series([2.0], index=self.DAYS[1:2])
        converted = to_sek(price, fx)
        assert np.isnan(converted.iloc[0]) and converted.iloc[1] == pytest.approx(20.0)

    def test_a_stale_rate_is_not_used_forever(self) -> None:
        days = pd.date_range("2024-01-01", periods=12)
        price = pd.Series(10.0, index=days)
        fx = pd.Series([2.0], index=days[:1])
        converted = to_sek(price, fx)
        assert converted.iloc[7] == pytest.approx(20.0) and np.isnan(converted.iloc[8])

    def test_a_later_rate_change_does_not_change_earlier_values(self) -> None:
        price = pd.Series([10.0, 10.0, 10.0, 10.0], index=self.DAYS)
        fx = pd.Series([2.0, 2.0, 2.0, 2.0], index=self.DAYS)
        base = to_sek(price, fx)
        fx.iloc[3] = 99.0
        pd.testing.assert_series_equal(base.iloc[:3], to_sek(price, fx).iloc[:3])


class TestUcitsData:
    def test_zero_volume_keeps_the_price_because_the_field_is_unreliable(self, tmp_path: Path) -> None:
        path = tmp_path / "A.csv"
        path.write_text("date,close,volume\n2024-01-02,10,0\n2024-01-03,11,5\n")
        assert load_ucits_close(path).tolist() == [10.0, 11.0]

    def test_invalid_prices_become_missing(self, tmp_path: Path) -> None:
        path = tmp_path / "A.csv"
        path.write_text("date,close,volume\n2024-01-02,0,5\n2024-01-03,-1,5\n2024-01-04,inf,5\n2024-01-05,3,5\n")
        assert load_ucits_close(path).notna().tolist() == [False, False, False, True]

    def test_duplicate_dates_are_rejected(self, tmp_path: Path) -> None:
        path = tmp_path / "A.csv"
        path.write_text("date,close,volume\n2024-01-02,10,1\n2024-01-02,11,1\n")
        with pytest.raises(ValueError, match="duplicate"):
            load_ucits_close(path)

    def test_riksbank_series_is_sorted_and_rejects_duplicates(self, tmp_path: Path) -> None:
        path = tmp_path / "FX.csv"
        path.write_text("date,value\n2024-01-03,2\n2024-01-02,1\n")
        assert load_riksbank(path).tolist() == [1.0, 2.0]
        path.write_text("date,value\n2024-01-02,2\n2024-01-02,1\n")
        with pytest.raises(ValueError, match="duplicate"):
            load_riksbank(path)

    def test_common_days_keep_only_days_with_every_price(self) -> None:
        days = pd.bdate_range("2024-01-01", periods=3)
        frame = pd.DataFrame({"A": [1.0, np.nan, 3.0], "B": [1.0, 2.0, 3.0]}, index=days)
        assert list(common_days(frame).index) == [days[0], days[2]]

    def test_rebalance_falls_on_the_last_day_all_markets_were_open(self) -> None:
        days = pd.to_datetime(["2023-12-28", "2023-12-29", "2024-01-02", "2024-12-30", "2024-12-31", "2025-01-02"])
        frame = pd.DataFrame(
            {"A": [100.0, 100.0, 100.0, 200.0, np.nan, 200.0], "B": [100.0] * 6}, index=days
        )
        result = simulate(common_days(frame), {"A": 0.5, "B": 0.5}, cost=0.0)
        assert result.rebalances[-1].time == pd.Timestamp("2024-12-30")


class TestMonthlyMeasures:
    INDEX = pd.to_datetime(["2024-01-02", "2024-01-31", "2024-02-29", "2024-03-29", "2024-04-30"])

    def test_sharpe_is_mean_over_deviation_of_monthly_returns_scaled_to_a_year(self) -> None:
        equity = pd.Series([100.0, 102.0, 101.0, 104.0, 106.0], index=self.INDEX)
        returns = equity.pct_change().dropna()
        expected = returns.mean() / returns.std() * np.sqrt(12.0)
        assert monthly_sharpe(equity, pd.Series(0.0, index=self.INDEX)) == pytest.approx(expected)

    def test_uses_month_ends_and_ignores_days_inside_the_month(self) -> None:
        inside = self.INDEX.append(pd.DatetimeIndex(["2024-02-15"])).sort_values()
        extra = pd.Series([100.0, 102.0, 50.0, 101.0, 104.0, 106.0], index=inside)
        equity = pd.Series([100.0, 102.0, 101.0, 104.0, 106.0], index=self.INDEX)
        rates = pd.Series(0.0, index=inside)
        assert monthly_sharpe(extra, rates) == pytest.approx(monthly_sharpe(equity, rates))

    def test_rate_is_compounded_over_calendar_days_and_subtracted(self) -> None:
        index = pd.to_datetime(["2024-01-31", "2024-02-29", "2024-03-31"])
        equity = pd.Series([100.0, 100.0, 100.0], index=index)
        # With zero account return the excess is minus the T-bill return, so it scales the deviation only.
        rates = pd.Series(0.0365, index=pd.date_range("2024-01-01", "2024-03-31"))
        first = (1.0 + 0.0365 / 365.0) ** 29 - 1.0
        second = (1.0 + 0.0365 / 365.0) ** 31 - 1.0
        values = np.array([-first, -second])
        assert monthly_sharpe(equity, rates) == pytest.approx(values.mean() / values.std(ddof=1) * np.sqrt(12.0))

    def test_rate_of_the_ending_day_is_not_used(self) -> None:
        index = pd.to_datetime(["2024-01-31", "2024-02-29", "2024-03-31"])
        equity = pd.Series([100.0, 110.0, 105.0], index=index)
        rates = pd.Series(0.02, index=pd.date_range("2024-01-01", "2024-03-31"))
        changed = rates.copy()
        changed.iloc[-1] = 5.0
        assert monthly_sharpe(equity, rates) == pytest.approx(monthly_sharpe(equity, changed))

    def test_flat_account_without_rate_has_zero_sharpe(self) -> None:
        equity = pd.Series(100.0, index=self.INDEX)
        assert monthly_sharpe(equity, pd.Series(0.0, index=self.INDEX)) == 0.0

    def test_volatility_is_monthly_deviation_scaled_to_a_year(self) -> None:
        equity = pd.Series([100.0, 102.0, 101.0, 104.0, 106.0], index=self.INDEX)
        expected = equity.pct_change().dropna().std() * np.sqrt(12.0)
        assert monthly_volatility(equity) == pytest.approx(expected)
