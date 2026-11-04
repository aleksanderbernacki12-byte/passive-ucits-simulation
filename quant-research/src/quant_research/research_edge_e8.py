"""Break-even table for E8. Uses published coefficients and stated assumptions, and no return data."""

import json
import tomllib
from pathlib import Path
from typing import Any

from quant_research.edge.stale_nav import breakeven_signal, capture_coefficient, first_capturable_lag


def economics_rows(config: dict[str, Any]) -> list[dict[str, Any]]:
    assumptions = config["assumptions"]
    rows: list[dict[str, Any]] = []
    for name, block in config["coefficients"].items():
        lags = {int(lag): float(value) for lag, value in block["lags"].items()}
        last_lag = int(block["window_last_lag"])
        for nav_days in assumptions["nav_days_before_execution"]:
            first_lag = first_capturable_lag(nav_days)
            if first_lag > last_lag:
                continue
            capture = capture_coefficient(lags, first_lag, last_lag)
            days_out = last_lag - first_lag + 1
            for carry in assumptions["annual_carry"]:
                for swing in assumptions["exit_swing"]:
                    rows.append(
                        {
                            "coefficients": name,
                            "nav_days_before_execution": nav_days,
                            "first_lag": first_lag,
                            "lag_one_coefficient_not_capturable": lags[1],
                            "capture": round(capture, 4),
                            "days_out": days_out,
                            "annual_carry": carry,
                            "exit_swing": swing,
                            "breakeven_one_day_fall": round(breakeven_signal(capture, days_out, carry, swing), 5),
                        }
                    )
    return rows


def _markdown(rows: list[dict[str, Any]]) -> str:
    lines = [
        "# E8: break-even for leaving a stale fund",
        "",
        "Published coefficients and stated assumptions. No Swedish NAV data and no backtest.",
        "",
        "| Coefficients | NAV known | Capture | Days out | Carry | Exit swing | One-day fall needed |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['coefficients']} | T-{row['nav_days_before_execution']} | {row['capture']:.3f} "
            f"| {row['days_out']} | {row['annual_carry']:.0%} | {row['exit_swing']:.1%} "
            f"| {row['breakeven_one_day_fall']:.2%} |"
        )
    return "\n".join(lines) + "\n"


def run_e8_economics(root: Path) -> list[dict[str, Any]]:
    config = tomllib.loads((root / "config" / "edge_e8_feasibility.toml").read_text())
    rows = economics_rows(config)
    (root / "reports" / "edge_e8_economics.json").write_text(json.dumps(rows, indent=1) + "\n")
    (root / "reports" / "edge_e8_economics.md").write_text(_markdown(rows))
    return rows
