"""Data parsing, snapshots, quality checks and the market's time-consistency."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quant_research.data.market import MarketView, build_market
from quant_research.data.model import InstrumentHistory
from quant_research.data.providers import parse_riksbank, parse_yahoo_chart
from quant_research.data.quality import check_history
from quant_research.data.snapshot import load_snapshot, save_snapshot
from tests.fixtures import EUR, SEK, flat_market, history

DAYS = pd.bdate_range("2024-01-01", periods=6)


class TestParsers:
    PAYLOAD = {
        "chart": {
            "result": [
                {
                    "meta": {"currency": "EUR"},
                    "timestamp": [1704182400, 1704268800, 1704355200],
                    "events": {
                        "dividends": {"1704268800": {"amount": 2.0, "date": 1704268800}},
                        "splits": {"1704355200": {"numerator": 2.0, "denominator": 1.0, "date": 1704355200}},
                    },
                    "indicators": {
                        "quote": [
                            {
                                "open": [10.0, 11.0, None],
                                "high": [10.5, 11.5, None],
                                "low": [9.5, 10.5, None],
                                "close": [10.2, 11.2, None],
                                "volume": [100, 0, None],
                            }
                        ],
                        "adjclose": [{"adjclose": [9.2, 11.2, None]}],
                    },
                }
            ]
        }
    }

    def test_yahoo_keeps_raw_and_adjusted_prices_and_events(self) -> None:
        parsed = parse_yahoo_chart("X", self.PAYLOAD)
        assert parsed.currency == "EUR" and len(parsed.bars) == 2
        assert parsed.bars["close"].iloc[0] == 10.2 and parsed.bars["adj_close"].iloc[0] == 9.2
        assert parsed.dividends.iloc[0] == 2.0 and parsed.splits.iloc[0] == 2.0
        assert parsed.bars["volume"].iloc[1] == 0.0

    def test_yahoo_rejects_an_error_response(self) -> None:
        with pytest.raises(ValueError, match="no data"):
            parse_yahoo_chart("X", {"chart": {"result": None, "error": {"code": "Not Found"}}})

    def test_riksbank_series(self) -> None:
        parsed = parse_riksbank([{"date": "2024-01-03", "value": 11.0}, {"date": "2024-01-02", "value": 10.0}])
        assert parsed.tolist() == [10.0, 11.0]
        with pytest.raises(ValueError, match="duplicate"):
            parse_riksbank([{"date": "2024-01-02", "value": 1.0}, {"date": "2024-01-02", "value": 2.0}])


class TestSnapshot:
    def test_round_trip_keeps_every_field(self, tmp_path: Path) -> None:
        original = history(EUR, DAYS, [100, 101, 102, 103, 104, 105], dividends={"2024-01-03": 1.0})
        rates = {"EURSEK": pd.Series(11.0, index=DAYS), "T_BILL": pd.Series(0.02, index=DAYS)}
        folder = save_snapshot(tmp_path, "test", {"EURFUND": original}, rates, retrieved_at="2026-11-03T00:00:00+00:00")
        loaded = load_snapshot(folder)
        pd.testing.assert_frame_equal(loaded.histories["EURFUND"].bars, original.bars, check_freq=False, check_names=False)
        assert loaded.histories["EURFUND"].dividends.iloc[0] == 1.0
        assert loaded.histories["EURFUND"].currency == "EUR"
        assert loaded.series["EURSEK"].iloc[0] == 11.0
        assert json.loads((folder / "manifest.json").read_text())["retrieved_at"] == "2026-11-03T00:00:00+00:00"

    def test_a_changed_file_is_rejected(self, tmp_path: Path) -> None:
        original = history(EUR, DAYS, [100, 101, 102, 103, 104, 105])
        folder = save_snapshot(tmp_path, "test", {"EURFUND": original}, {}, retrieved_at="x")
        (folder / "EURFUND.csv").write_text("date,open\n")
        with pytest.raises(ValueError, match="checksum"):
            load_snapshot(folder)

    def test_duplicate_dates_are_rejected(self, tmp_path: Path) -> None:
        original = history(EUR, DAYS, [100, 101, 102, 103, 104, 105])
        twice = original.bars.iloc[[0, 0, 1]]
        with pytest.raises(ValueError, match="duplicate"):
            save_snapshot(
                tmp_path, "test", {"EURFUND": history_with(original, twice)}, {}, retrieved_at="x"
            )


def history_with(base: InstrumentHistory, bars: pd.DataFrame) -> InstrumentHistory:
    from dataclasses import replace

    return replace(base, bars=bars)


class TestQuality:
    AS_OF = pd.Timestamp("2024-01-08")

    def codes(self, bars: pd.DataFrame, as_of: pd.Timestamp | None = None) -> set[str]:
        base = history(EUR, DAYS, [100.0] * 6)
        from dataclasses import replace

        return {issue.code for issue in check_history(replace(base, bars=bars), as_of or self.AS_OF)}

    def clean(self) -> pd.DataFrame:
        return history(EUR, DAYS, [100, 101, 102, 103, 104, 105]).bars.copy()

    def test_clean_data_has_no_issues(self) -> None:
        assert self.codes(self.clean()) == set()

    def test_non_positive_price(self) -> None:
        bars = self.clean()
        bars.loc[DAYS[1], "close"] = 0.0
        assert "non_positive_price" in self.codes(bars)

    def test_missing_value(self) -> None:
        bars = self.clean()
        bars.loc[DAYS[1], "open"] = np.nan
        assert "missing_value" in self.codes(bars)

    def test_high_below_low(self) -> None:
        bars = self.clean()
        bars.loc[DAYS[1], "high"] = float(bars["low"].iloc[1]) - 1.0
        assert "inconsistent_ohlc" in self.codes(bars)

    def test_large_jump(self) -> None:
        bars = self.clean()
        bars.loc[DAYS[3] :, ["open", "high", "low", "close", "adj_close"]] = 200.0
        assert "large_jump" in self.codes(bars)

    def test_zero_volume_share(self) -> None:
        bars = self.clean()
        bars.loc[DAYS[:3], "volume"] = 0.0
        assert "zero_volume_days" in self.codes(bars)

    def test_stale_data_against_the_as_of_date(self) -> None:
        assert "stale_data" in self.codes(self.clean(), pd.Timestamp("2024-02-01"))

    def test_calendar_gap(self) -> None:
        bars = self.clean().iloc[[0, 1, 2, 3]].copy()
        bars.index = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-20", "2024-01-22"])
        assert "calendar_gap" in self.codes(bars, pd.Timestamp("2024-01-22"))

    def test_dividend_that_does_not_match_the_adjustment(self) -> None:
        good = history(EUR, DAYS, [100, 100, 100, 100, 100, 100], dividends={"2024-01-03": 1.0})
        assert not check_history(good, self.AS_OF)
        from dataclasses import replace

        bad = replace(good, dividends=pd.Series([5.0], index=pd.to_datetime(["2024-01-03"])))
        assert "dividend_adjustment_mismatch" in {issue.code for issue in check_history(bad, self.AS_OF)}


class TestMarket:
    def test_tradable_needs_a_positive_open_and_volume(self) -> None:
        item = history(SEK, DAYS, [100.0] * 6, volumes=[1, 0, 1, 1, 1, 1], opens=[100, 100, 0, 100, 100, 100])
        market = build_market([SEK], {"SEKFUND": item}, {}, pd.Series(0.0, index=DAYS))
        assert market.tradable[:, 0].tolist() == [True, False, False, True, True, True]

    def test_fx_is_filled_forward_only_and_gets_old_after_a_week(self) -> None:
        days = pd.date_range("2024-01-01", periods=12)
        fx = pd.Series([10.0, 11.0], index=days[[1, 2]])
        market = build_market([EUR], {"EURFUND": history(EUR, days, [100.0] * 12)}, {"EUR": fx}, pd.Series(0.0, index=days))
        assert np.isnan(market.fx[0, 0])
        assert market.fx[3, 0] == 11.0
        assert market.fx[9, 0] == 11.0 and np.isnan(market.fx[10, 0])

    def test_sek_instrument_has_rate_one(self) -> None:
        assert (flat_market(DAYS).fx == 1.0).all()

    def test_view_shows_nothing_after_its_date(self) -> None:
        market = flat_market(DAYS)
        view = MarketView(market, DAYS[2])
        assert len(view.total_return_sek("SEKFUND")) == 3
        assert view.calendar[-1] == DAYS[2]
        assert len(view.rates()) == 3

    def test_changing_later_prices_does_not_change_the_view(self) -> None:
        item = history(SEK, DAYS, [100, 101, 102, 103, 104, 105])
        first = build_market([SEK], {"SEKFUND": item}, {}, pd.Series(0.0, index=DAYS))
        before = MarketView(first, DAYS[2]).total_return_sek("SEKFUND").copy()
        item.bars.loc[DAYS[4], "adj_close"] = 999.0
        second = build_market([SEK], {"SEKFUND": item}, {}, pd.Series(0.0, index=DAYS))
        assert np.array_equal(before, MarketView(second, DAYS[2]).total_return_sek("SEKFUND"))

    def test_total_return_in_sek_uses_the_adjusted_close_and_the_rate(self) -> None:
        item = history(EUR, DAYS, [100.0] * 6)
        market = build_market([EUR], {"EURFUND": item}, {"EUR": pd.Series(10.0, index=DAYS)}, pd.Series(0.0, index=DAYS))
        assert MarketView(market, DAYS[0]).total_return_sek("EURFUND")[0] == 1000.0

    def test_truncation_removes_later_days(self) -> None:
        cut = flat_market(DAYS).truncated(DAYS[2])
        assert len(cut.calendar) == 3 and cut.close.shape[0] == 3
