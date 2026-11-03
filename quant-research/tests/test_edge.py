"""SYNTHETIC data only. Nothing here says anything about real ex-dividend returns."""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quant_research.data.model import BAR_COLUMNS, InstrumentHistory
from quant_research.edge.ex_dividend import (
    CostCase,
    ExDividendSettings,
    build_events,
    drop_off_ratio,
    evaluate_gates,
    market_returns,
    net_return,
    on_price_grid,
    round_trip_cost,
    simulate_capital,
    year_clustered_t,
)
from quant_research.data.snapshot import load_snapshot, save_snapshot
from quant_research.edge.registry import load_hypotheses, validate_hypotheses
from quant_research.research_edge import fetch_e1, run_e1

SETTINGS = ExDividendSettings(
    first_event=pd.Timestamp("2010-01-01"),
    last_event=pd.Timestamp("2022-12-30"),
    minimum_yield=0.02,
    maximum_yield=0.25,
    minimum_median_turnover=20_000_000.0,
    turnover_window=60,
    placebo_shift_days=5,
)
BASE = CostCase(position=50_000.0, courtage_rate=0.00069, courtage_minimum=69.0, slippage=0.001)
ROOT = Path(__file__).resolve().parents[1]


def history(
    days: pd.DatetimeIndex,
    closes: np.ndarray,
    dividends: dict[str, float] | None = None,
    volume: float = 1_000_000.0,
    splits: dict[str, float] | None = None,
) -> InstrumentHistory:
    bars = pd.DataFrame({column: closes for column in BAR_COLUMNS}, index=days)
    bars["volume"] = volume
    paid = pd.Series(dividends or {}, dtype=float)
    paid.index = pd.to_datetime(paid.index)
    divided = pd.Series(splits or {}, dtype=float)
    divided.index = pd.to_datetime(divided.index)
    return InstrumentHistory(ticker="X", currency="SEK", bars=bars, dividends=paid, splits=divided)


def flat_with_dividend(days: pd.DatetimeIndex, ex_position: int, dividend: float, drop: float) -> np.ndarray:
    closes = np.full(len(days), 100.0)
    closes[ex_position:] = 100.0 - drop
    assert dividend > 0
    return closes


@pytest.fixture
def days() -> pd.DatetimeIndex:
    return pd.bdate_range("2015-01-01", periods=120)


def test_gross_return_includes_dividend_and_market_adjustment(days: pd.DatetimeIndex) -> None:
    ex = days[100]
    stock = history(days, flat_with_dividend(days, 100, 4.0, 3.0), {str(ex.date()): 4.0})
    other = history(days, 100.0 * 1.001 ** np.arange(len(days)))
    events, _ = build_events({"A": stock, "B": other}, SETTINGS)
    row = events.iloc[0]
    assert row["gross"] == pytest.approx((97.0 + 4.0 - 100.0) / 100.0)
    assert row["market"] == pytest.approx(0.001)
    assert row["abnormal"] == pytest.approx(0.01 - 0.001)
    assert row["ex_date"] == ex


def test_filter_uses_only_data_through_two_days_before_ex_date(days: pd.DatetimeIndex) -> None:
    ex_position = 100
    ex = days[ex_position]
    base = flat_with_dividend(days, ex_position, 4.0, 4.0)
    changed = base.copy()
    changed[ex_position - 1 :] = base[ex_position - 1 :] * 50.0
    other = history(days, np.full(len(days), 100.0))
    first, _ = build_events({"A": history(days, base, {str(ex.date()): 4.0}), "B": other}, SETTINGS)
    second, _ = build_events({"A": history(days, changed, {str(ex.date()): 4.0}), "B": other}, SETTINGS)
    assert len(first) == len(second) == 1
    assert first.iloc[0]["yield_signal"] == second.iloc[0]["yield_signal"]
    assert first.iloc[0]["turnover_signal"] == second.iloc[0]["turnover_signal"]


def test_low_yield_and_thin_turnover_are_filtered(days: pd.DatetimeIndex) -> None:
    ex = days[100]
    other = history(days, np.full(len(days), 100.0))
    low = history(days, np.full(len(days), 100.0), {str(ex.date()): 1.0})
    thin = history(days, np.full(len(days), 100.0), {str(ex.date()): 4.0}, volume=1_000.0)
    events, dropped = build_events({"A": low, "B": thin, "C": other}, SETTINGS)
    assert events.empty
    assert dropped["yield_below_minimum"] == 1
    assert dropped["turnover_below_minimum"] == 1


def test_split_near_ex_date_and_extreme_yield_are_excluded(days: pd.DatetimeIndex) -> None:
    ex = days[100]
    other = history(days, np.full(len(days), 100.0))
    split = history(days, np.full(len(days), 100.0), {str(ex.date()): 4.0}, splits={str(days[99].date()): 2.0})
    huge = history(days, np.full(len(days), 100.0), {str(ex.date()): 30.0})
    events, dropped = build_events({"A": split, "B": huge, "C": other}, SETTINGS)
    assert events.empty
    assert dropped["split_near_event"] == 1
    assert dropped["yield_above_maximum"] == 1


def test_events_outside_research_period_never_enter(days: pd.DatetimeIndex) -> None:
    late_days = pd.bdate_range("2022-09-01", "2023-03-31")
    ex = pd.Timestamp("2023-02-01")
    stock = history(late_days, np.full(len(late_days), 100.0), {str(ex.date()): 4.0})
    other = history(late_days, np.full(len(late_days), 100.0))
    events, dropped = build_events({"A": stock, "B": other}, SETTINGS)
    assert events.empty
    assert dropped["outside_period"] == 1


def test_rescaled_price_history_is_dropped_before_any_outcome_is_used(days: pd.DatetimeIndex) -> None:
    ex = days[100]
    other = history(days, np.full(len(days), 100.0))
    rescaled = history(days, np.full(len(days), 100.0) * 0.8123457, {str(ex.date()): 4.0})
    settings = replace(SETTINGS, price_grid=0.001, grid_window=20, grid_share=0.95)
    events, dropped = build_events({"A": rescaled, "B": other}, settings)
    assert events.empty
    assert dropped["rescaled_price"] == 1
    clean = history(days, np.full(len(days), 81.25), {str(ex.date()): 4.0})
    events, _ = build_events({"A": clean, "B": other}, settings)
    assert len(events) == 1


def test_on_grid_tolerates_float32_storage() -> None:
    assert on_price_grid(np.array([114.9000015258789, 83.37999725341797, 69.0]), 0.001).all()
    assert not on_price_grid(np.array([45.506492614746094, 20.11178970336914]), 0.001).any()


def test_market_excludes_stocks_with_ex_date_and_own_stock(days: pd.DatetimeIndex) -> None:
    ex = days[50]
    closes = {
        "A": history(days, flat_with_dividend(days, 50, 4.0, 10.0), {str(ex.date()): 4.0}),
        "B": history(days, np.full(len(days), 100.0)),
    }
    market = market_returns(closes)
    assert market.loc[ex] == pytest.approx(0.0)


def test_cost_uses_minimum_then_rate() -> None:
    assert round_trip_cost(BASE) == pytest.approx(2 * 69.0 / 50_000.0 + 2 * 0.001)
    large = CostCase(position=200_000.0, courtage_rate=0.00069, courtage_minimum=69.0, slippage=0.001)
    assert round_trip_cost(large) == pytest.approx(2 * 0.00069 + 2 * 0.001)
    assert net_return(0.01, BASE) == pytest.approx(0.01 - round_trip_cost(BASE))


def test_drop_off_ratio_is_one_when_price_falls_by_dividend() -> None:
    assert drop_off_ratio(100.0, 96.0, 4.0, 0.0) == pytest.approx(1.0)
    assert drop_off_ratio(100.0, 97.0, 4.0, 0.0) == pytest.approx(0.75)
    assert drop_off_ratio(100.0, 98.0, 4.0, 0.01) == pytest.approx(0.75)


def test_year_clustered_t_treats_a_year_as_one_observation() -> None:
    frame = pd.DataFrame(
        {
            "year": [2010] * 100 + [2011] * 2 + [2012] * 2,
            "value": [0.01] * 100 + [0.02, 0.02] + [0.03, 0.03],
        }
    )
    t_value = year_clustered_t(frame, "value")
    means = np.array([0.01, 0.02, 0.03])
    assert t_value == pytest.approx(means.mean() / (means.std(ddof=1) / np.sqrt(3)))


def test_capital_simulation_respects_slots_and_prefers_high_yield() -> None:
    events = pd.DataFrame(
        {
            "ticker": ["A", "B", "C", "D"],
            "ex_date": pd.to_datetime(["2015-05-05", "2015-05-05", "2015-05-05", "2015-05-06"]),
            "buy_date": pd.to_datetime(["2015-05-04", "2015-05-04", "2015-05-04", "2015-05-05"]),
            "yield_signal": [0.03, 0.05, 0.04, 0.06],
            "gross": [0.10, 0.01, 0.01, 0.01],
        }
    )
    result = simulate_capital(events, BASE, maximum_positions=2)
    assert list(result.trades["ticker"]) == ["B", "C"]
    expected = 2 * 50_000.0 * (0.01 - round_trip_cost(BASE))
    assert result.total_profit == pytest.approx(expected)


def test_gates_require_every_criterion() -> None:
    metrics = {
        "tickers": 40, "events": 400, "gross_t": 3.5, "net_mean": 0.002, "net_t": 2.5, "stress_mean": 0.001,
        "net_first": 0.001, "net_second": 0.001, "positive_year_share": 0.8, "slope": 0.2, "slope_t": 2.5,
        "median_drop_off": 0.9, "gross_mean": 0.006, "placebo_mean": 0.001, "placebo_t": 1.0,
        "net_trimmed": 0.001, "net_without_best_ticker": 0.001, "annual_profit": 1500.0, "drawdown": 0.05, "date_share": 1.0,
    }
    limits = {
        "minimum_tickers": 30, "minimum_events": 200, "gross_t": 3.0, "net_t": 2.0, "positive_year_share": 0.7, "slope_t": 2.0,
        "placebo_t": 2.0, "placebo_share": 0.5, "date_check_share": 0.95,
    }
    capital = {"minimum_annual_profit_sek": 1000.0, "maximum_drawdown": 0.15}
    passing = evaluate_gates(metrics, limits, capital)
    assert all(passing.values())
    for key, value in [("gross_t", 2.9), ("stress_mean", -0.1), ("placebo_t", 2.5), ("drawdown", 0.2), ("median_drop_off", 1.01)]:
        failing = evaluate_gates({**metrics, key: value}, limits, capital)
        assert not all(failing.values())


def test_registry_is_valid_and_rejects_unknown_status(tmp_path: Path) -> None:
    payload = load_hypotheses(ROOT / "experiments" / "edge_hypotheses.json")
    validate_hypotheses(payload)
    identifiers = [row["id"] for row in payload["hypotheses"]]
    assert len(set(identifiers)) == len(identifiers)
    bad = json.loads(json.dumps(payload))
    bad["hypotheses"][0]["status"] = "verified_edge"
    with pytest.raises(ValueError, match="status"):
        validate_hypotheses(bad)
    missing = json.loads(json.dumps(payload))
    del missing["hypotheses"][0]["falsification"]
    with pytest.raises(ValueError, match="falsification"):
        validate_hypotheses(missing)
    duplicated = json.loads(json.dumps(payload))
    duplicated["hypotheses"][1]["id"] = duplicated["hypotheses"][0]["id"]
    with pytest.raises(ValueError, match="duplicate"):
        validate_hypotheses(duplicated)


class FakeProvider:
    name = "fake"
    licence_note = "synthetic"

    def history(self, ticker: str, first: pd.Timestamp, last: pd.Timestamp) -> InstrumentHistory:
        if ticker == "GONE":
            raise ValueError("not found")
        days = pd.bdate_range("2022-12-01", "2023-02-28")
        return history(days, np.full(len(days), 100.0), {"2022-12-15": 3.0, "2023-02-01": 3.0})


def e1_root(tmp_path: Path) -> Path:
    (tmp_path / "config").mkdir()
    text = (ROOT / "config" / "edge_e1.toml").read_text()
    start = text.index("tickers = [")
    (tmp_path / "config" / "edge_e1.toml").write_text(text[:start] + 'tickers = ["KEPT", "GONE"]\n')
    return tmp_path


def test_fetch_stops_at_the_research_cut_off_and_records_missing_names(tmp_path: Path) -> None:
    root = e1_root(tmp_path)
    folder = fetch_e1(root, FakeProvider())
    snapshot = load_snapshot(folder)
    assert list(snapshot.histories) == ["KEPT"]
    assert snapshot.histories["KEPT"].bars.index.max() <= pd.Timestamp("2022-12-30")
    assert snapshot.histories["KEPT"].dividends.index.max() <= pd.Timestamp("2022-12-30")
    assert "GONE" in str(snapshot.manifest["sources"])


def test_evaluation_refuses_a_snapshot_with_rows_after_the_research_period(tmp_path: Path) -> None:
    root = e1_root(tmp_path)
    days = pd.bdate_range("2022-12-01", "2023-01-31")
    folder = save_snapshot(root / "data", "late", {"KEPT": history(days, np.full(len(days), 100.0))}, {}, "now")
    with pytest.raises(ValueError, match="after the research period"):
        run_e1(folder, root)
