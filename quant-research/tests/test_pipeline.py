"""End-to-end on SYNTHETIC data: fake downloads through snapshot, gates and a written report."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quant_research.data.providers import RiksbankProvider, YahooChartProvider
from quant_research.research import (
    build_research_market,
    fetch_snapshot,
    load_config,
    quality_report,
    run_baseline_research,
)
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
        assert len(config["research"]["instruments"]) == 5  # type: ignore[index, arg-type]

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
        assert first["baseline"]["metrics"] == second["baseline"]["metrics"]  # type: ignore[index, call-overload]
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
