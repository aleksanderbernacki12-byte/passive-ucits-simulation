"""End-to-end on SYNTHETIC data: fake downloads through snapshot, gates and a written report."""

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from quant_research.backtesting.costs import CostModel
from quant_research.backtesting.engine import BacktestConfig, run_backtest
from quant_research.data.providers import RiksbankProvider, YahooChartProvider
from quant_research.research import (
    build_research_market,
    fetch_snapshot,
    load_config,
    quality_report,
    run_baseline_research,
)
from quant_research.research_b import load_strategy_b, run_strategy_b, with_strategy_b_instruments
from quant_research.strategies.momentum import EqualWeightAvailable
from quant_research.validation.gates import evaluate_gates

ROOT = Path(__file__).resolve().parent.parent
DAYS = pd.bdate_range("2007-01-01", "2026-10-30")


def fake_downloader(url: str) -> bytes:
    """Synthetic market: random walks with a slow drift, no relation to any real instrument."""
    if "riksbank" in url:
        value = 1.0 if "SETB3M" in url else 10.0
        return json.dumps([{"date": day.strftime("%Y-%m-%d"), "value": value} for day in DAYS[::5]]).encode()
    seed = sum(ord(letter) for letter in url.split("/chart/")[1].split("?")[0])
    rng = np.random.default_rng(seed)
    close = 100.0 * np.exp(np.cumsum(rng.normal(0.0002, 0.008, len(DAYS))))
    stamps = [int(day.timestamp()) + 36_000 for day in DAYS]
    payload = {
        "chart": {
            "result": [
                {
                    "meta": {"currency": "SEK" if ".ST" in url else "EUR", "exchangeTimezoneName": "Europe/Stockholm"},
                    "timestamp": stamps,
                    "indicators": {
                        "quote": [
                            {
                                "open": close.tolist(),
                                "high": (close * 1.001).tolist(),
                                "low": (close * 0.999).tolist(),
                                "close": close.tolist(),
                                "volume": [1000] * len(DAYS),
                            }
                        ],
                        "adjclose": [{"adjclose": close.tolist()}],
                    },
                }
            ]
        }
    }
    return json.dumps(payload).encode()


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, dict[str, object]]:
    work = tmp_path_factory.mktemp("synthetic")
    config = load_config(ROOT / "config")
    folder = fetch_snapshot(
        config, work / "data", "synthetic", YahooChartProvider(fake_downloader), RiksbankProvider(fake_downloader)
    )
    return folder, config


class TestPipeline:
    def test_shipped_configuration_loads(self) -> None:
        config = load_config(ROOT / "config")
        assert len(config["research"]["instruments"]) == 5

    def test_snapshot_passes_quality_checks(self, built: tuple[Path, dict[str, object]]) -> None:
        folder, config = built
        report = quality_report(folder, config)
        assert not [issue for issues in report.values() for issue in issues if issue.severity == "error"]

    def test_research_market_stops_before_the_holdout(self, built: tuple[Path, dict[str, object]]) -> None:
        folder, config = built
        market = build_research_market(folder, config)
        assert market.calendar[-1] <= pd.Timestamp("2022-12-31")

    def test_full_run_writes_a_labelled_report_and_is_reproducible(self, built: tuple[Path, dict[str, object]], tmp_path: Path) -> None:
        folder, config = built
        first = run_baseline_research(folder, config, tmp_path / "one", label="SYNTHETIC")
        second = run_baseline_research(folder, config, tmp_path / "two", label="SYNTHETIC")
        assert first["baseline"]["metrics"] == second["baseline"]["metrics"]
        text = (tmp_path / "one" / "reports" / "strategy_a_baseline.md").read_text()
        assert "SYNTHETIC" in text
        rows = (tmp_path / "one" / "experiments" / "registry.jsonl").read_text().splitlines()
        assert len(rows) >= 9


class TestGates:
    GOOD = {
        "excess_t_value": 2.5,
        "alpha_t_value": 2.5,
        "max_drawdown": 0.2,
        "deflated_sharpe": 0.97,
        "annual_cost_share": 0.005,
        "positive_parameter_share": 0.8,
        "excess_t_value_at_stress_cost": 2.1,
        "positive_excess_train": 0.01,
        "positive_excess_validation": 0.01,
    }
    LIMITS = {
        "min_excess_t_value": 2.0,
        "min_alpha_t_value": 2.0,
        "max_drawdown": 0.25,
        "min_deflated_sharpe": 0.95,
        "max_annual_cost_share": 0.01,
        "min_positive_parameter_share": 0.67,
    }

    def test_all_pass(self) -> None:
        assert evaluate_gates(self.GOOD, self.LIMITS)["passed"] is True

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("excess_t_value", 1.99),
            ("alpha_t_value", 1.99),
            ("max_drawdown", 0.25),
            ("deflated_sharpe", 0.94),
            ("annual_cost_share", 0.011),
            ("positive_parameter_share", 0.5),
            ("excess_t_value_at_stress_cost", 1.9),
            ("positive_excess_train", -0.01),
            ("positive_excess_validation", -0.01),
        ],
    )
    def test_each_failure_rejects(self, key: str, value: float) -> None:
        assert evaluate_gates({**self.GOOD, key: value}, self.LIMITS)["passed"] is False


@pytest.fixture(scope="module")
def outcome(tmp_path_factory: pytest.TempPathFactory) -> tuple[dict[str, Any], Path, Path]:
    work = tmp_path_factory.mktemp("synthetic_b")
    config = load_config(ROOT / "config")
    settings = load_strategy_b(ROOT / "config")
    merged = with_strategy_b_instruments(config, settings)
    folder = fetch_snapshot(merged, work / "data", "synthetic", YahooChartProvider(fake_downloader), RiksbankProvider(fake_downloader))
    return run_strategy_b(folder, config, settings, work, label="SYNTHETIC"), work, folder


class TestStrategyBPipeline:
    """SYNTHETIC random walks. This exercises the pipeline and says nothing about the strategy."""

    def test_report_is_labelled_and_keeps_out_of_the_holdout(self, outcome: tuple[dict[str, Any], Path, Path]) -> None:
        summary, work, _ = outcome
        text = (work / "reports" / "strategy_b_evaluation.md").read_text()
        assert "SYNTHETIC" in text
        assert summary["holdout_used"] is False
        assert summary["research_end"] <= "2022-12-31"

    def test_every_benchmark_and_gate_is_reported(self, outcome: tuple[dict[str, Any], Path, Path]) -> None:
        summary, _, _ = outcome
        assert set(summary["measured"]) == {"strategy_b", "no_signal", "fixed_portfolio", "strategy_a", "world"}
        assert len(summary["gates"]["checks"]) == 14
        assert len(summary["grid"]) == 18

    def test_walk_forward_covers_eight_years_and_trades_only_inside_them(self, outcome: tuple[dict[str, Any], Path, Path]) -> None:
        summary, _, _ = outcome
        folds = summary["walk_forward"]["folds"]
        assert len(folds) == 8
        assert folds[0]["test_start"] == "2014-12-01" and folds[-1]["test_end"] == "2022-11-30"
        assert all(fold["train_end"] < fold["test_start"] for fold in folds)

    def test_universe_and_fixed_portfolio_match_the_frozen_definition(self, outcome: tuple[dict[str, Any], Path, Path]) -> None:
        summary, _, _ = outcome
        assert len(summary["universe"]) == 13
        assert summary["fixed_portfolio"]["weights"] == {"WORLD": 0.50, "EURO_GOVT": 0.30, "GOLD": 0.20}
        assert summary["fixed_portfolio"]["decision_months"] == [12]

    def test_gates_read_the_measures_they_name(self, outcome: tuple[dict[str, Any], Path, Path]) -> None:
        summary, _, _ = outcome
        values, measured = summary["gate_values"], summary["measured"]
        assert values["active_over_fixed_portfolio"] == measured["strategy_b"]["cagr"] - measured["fixed_portfolio"]["cagr"]
        assert values["all_in_cost_share"] == measured["strategy_b"]["all_in_annual_cost_share"]
        assert values["all_in_cost_share"] > measured["strategy_b"]["annual_cost_share"]
        doubled = next(row for row in summary["cost_stress"] if row["multiplier"] == 2.0)
        assert values["excess_t_value_at_stress_cost"] == doubled["excess_t_value"]
        assert values["excess_t_value_at_stress_cost"] != measured["strategy_b"]["excess_t_value"]
        assert values["alpha_t_value"] == summary["against_no_signal"]["alpha_t_value"]

    def test_no_signal_uses_the_same_universe_decisions_and_costs(self, outcome: tuple[dict[str, Any], Path, Path]) -> None:
        summary, _, folder = outcome
        config = load_config(ROOT / "config")
        settings = load_strategy_b(ROOT / "config")
        market = build_research_market(folder, with_strategy_b_instruments(config, settings)).select(list(summary["universe"]))
        run = run_backtest(
            market,
            EqualWeightAvailable(252, 21),
            BacktestConfig(
                50_000.0,
                CostModel(0.0005, 0.0, 0.0003, 5.0, commission_minimum_listing=3.0),
                rebalance_band=0.25,
                min_order_value=500.0,
                max_volume_share=0.10,
                start=pd.Timestamp("2010-12-01"),
                decision_months=frozenset({2, 5, 8, 11}),
            ),
        )
        assert float(run.equity.iloc[-1]) == summary["measured"]["no_signal"]["final_equity"]

    def test_a_conflicting_ticker_is_refused(self) -> None:
        config = load_config(ROOT / "config")
        settings = {"instruments": [{"id": "GOLD", "ticker": "OTHER.DE", "currency": "EUR", "asset_class": "gold", "spread_bps": 1.0}]}
        with pytest.raises(ValueError, match="means both"):
            with_strategy_b_instruments(config, settings)
