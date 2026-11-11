"""E12 final review runs: trading cost from the real first-come record and power from real position counts. No return is read."""

import json
import math
import tomllib
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.edge.e12_power import bonferroni_t
from quant_research.edge.e12_review import (
    analytic_minimum_effect,
    ibkr_fixed_commission,
    ibkr_tiered_commission,
    monthly_holdings,
    percent_fee,
    regulatory_on_sale,
    simulated_power,
    slot_trades,
    structural_monthly_sd,
)
from quant_research.research_edge_e12_g2 import _events, population_frames

CONFIG = "config/edge_e12_review.toml"


def _rules(root: Path) -> dict[str, Any]:
    return tomllib.loads((root / CONFIG).read_text())


def _usable(root: Path) -> pd.DataFrame:
    g2 = tomllib.loads((root / "config" / "edge_e12_g2.toml").read_text())
    return population_frames(_events(root), g2)["usable"]


def _execution_side(execution: dict[str, Any], multiplier: float) -> float:
    weights = execution["group_weights"]
    total = sum(weights.values())
    cost = 0.0
    for group, weight in weights.items():
        extra = execution["partial_fill_extra_smallest"] if group == "under_75m" else 0.0
        cost += weight / total * (execution["half_spread"][group] * multiplier + execution["slippage"] + extra)
    return cost


def _official_round_trip(broker: str, shares: int, value_usd: float, usd_sek: float, fx: str, official: dict[str, Any]) -> float:
    """Official fees in SEK for one buy and one sell, with conversion at each trade when fx is per_trade."""
    sale = regulatory_on_sale(shares, value_usd, official["sec_fee_per_dollar_sold"], official["finra_taf_per_share_sold"], official["finra_taf_cap"])
    if broker == "ibkr_fixed":
        commission = 2 * ibkr_fixed_commission(shares, value_usd, official["ibkr_fixed_per_share"], official["ibkr_fixed_minimum"])
        conversion = 2 * official["ibkr_auto_fx_markup"] * value_usd if fx == "per_trade" else 0.0
        return (commission + sale + conversion) * usd_sek
    if broker == "ibkr_fixed_manual_fx":
        commission = 2 * ibkr_fixed_commission(shares, value_usd, official["ibkr_fixed_per_share"], official["ibkr_fixed_minimum"])
        conversion = 2 * max(official["ibkr_fx_minimum_usd"], official["ibkr_fx_rate"] * value_usd) if fx == "per_trade" else 0.0
        return (commission + sale + conversion) * usd_sek
    if broker == "ibkr_tiered":
        commission = 2 * ibkr_tiered_commission(
            shares, value_usd, official["ibkr_tiered_per_share"], official["ibkr_tiered_minimum"], official["ibkr_tiered_pass_through_per_share"]
        )
        conversion = 2 * official["ibkr_auto_fx_markup"] * value_usd if fx == "per_trade" else 0.0
        return (commission + sale + conversion) * usd_sek
    value_sek = value_usd * usd_sek
    if broker == "nordnet_mini":
        commission = 2 * percent_fee(value_sek, official["nordnet_rate"], official["nordnet_minimum_sek"])
    else:
        commission = 2 * percent_fee(value_usd, official["avanza_rate"], official["avanza_minimum_usd"]) * usd_sek
    conversion = 2 * official["retail_fx_per_leg"] * value_sek if fx == "per_trade" else 0.0
    return commission + conversion + sale * usd_sek


def _yearly_conversion(broker: str, equity_sek: float, usd_sek: float, official: dict[str, Any]) -> float:
    """Whole equity converted in and out once a year, the cost when positions stay in dollars between trades."""
    if broker.startswith("ibkr"):
        return 2.0 * max(float(official["ibkr_fx_minimum_usd"]), float(official["ibkr_fx_rate"]) * equity_sek / usd_sek) * usd_sek
    return 2.0 * float(official["retail_fx_per_leg"]) * equity_sek


def run_e12_cost_review(root: Path) -> dict[str, Any]:
    rules = _rules(root)
    portfolio, official, execution = rules["portfolio"], rules["official"], rules["execution"]
    usable = _usable(root)
    days, prices = list(usable["signal_day"]), list(usable["last_price"])
    brokers = ("ibkr_fixed", "ibkr_tiered", "ibkr_fixed_manual_fx", "nordnet_mini", "avanza_mini")
    rows = []
    records = {}
    for equity, slots in zip(portfolio["equity_sek"], portfolio["slots"], strict=True):
        trades = slot_trades(days, prices, slots, portfolio["hold_calendar_days"])
        by_year: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for trade in trades:
            by_year[trade["buy"].year].append(trade)
        full_years = [year for year in sorted(by_year) if 2007 <= year <= 2021]
        round_trips = float(np.mean([len(by_year[year]) for year in full_years]))
        records[str(equity)] = {
            "slots": slots,
            "position_sek": equity / slots,
            "round_trips_per_year": round_trips,
            "round_trips_per_slot_per_year": round_trips / slots,
            "one_way_turnover_per_year": round_trips / slots,
            "average_share_invested": round_trips / slots * portfolio["hold_calendar_days"] / 365.0,
            "years": len(full_years),
        }
        for usd_sek in portfolio["usd_sek"]:
            for broker in brokers:
                for fx in ("per_trade", "yearly", "once"):
                    if broker == "ibkr_fixed_manual_fx" and fx != "per_trade":
                        continue
                    yearly_official = []
                    untradable = 0
                    for year in full_years:
                        total = 0.0
                        for trade in by_year[year]:
                            value_usd = equity / slots / usd_sek
                            shares = int(value_usd // trade["price"])
                            if shares == 0:
                                untradable += 1
                                continue
                            total += _official_round_trip(broker, shares, shares * trade["price"], usd_sek, fx, official)
                        if fx == "yearly":
                            total += _yearly_conversion(broker, equity, usd_sek, official)
                        yearly_official.append(total / equity)
                    official_share = float(np.mean(yearly_official))
                    for label, multiplier in (("low", execution["low_multiplier"]), ("central", 1.0), ("high", execution["high_multiplier"])):
                        assumed = 2 * _execution_side(execution, multiplier) * round_trips / slots
                        rows.append(
                            {
                                "equity_sek": equity, "usd_sek": usd_sek, "broker": broker, "fx": fx, "execution": label,
                                "official_share_of_equity": round(official_share, 5), "assumed_share_of_equity": round(assumed, 5),
                                "total_share_of_equity": round(official_share + assumed, 5), "untradable_trades": untradable,
                            }
                        )
    payload = {
        "note": "Signal dates and insider prices only. Equity held fixed at the start value, so costs are a share of actual equity, not of a grown balance.",
        "records": records,
        "execution_side_central": round(_execution_side(execution, 1.0), 5),
        "previous_e12_estimate": {"low": 0.048, "high": 0.084, "basis": "4 round trips a year at 1.2-2.1 % each, Nordnet or Avanza"},
        "rows": rows,
    }
    (root / "reports" / "e12_cost_review.json").write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def run_e12_power_audit(root: Path) -> dict[str, Any]:
    rules = _rules(root)
    power = rules["power"]
    usable = _usable(root)
    rng = np.random.default_rng(power["seed"])
    windows = {"2006-2022": ("2006-01-01", pd.Period("2006-01", "M"), pd.Period("2022-12", "M")), "2016-2022": ("2016-01-01", pd.Period("2016-01", "M"), pd.Period("2022-12", "M"))}
    designs = {
        "frozen_g2_three_tests_one_sided": bonferroni_t(power["frozen_tests"]),
        "single_test_two_sided_5": 1.96,
        "single_test_one_sided_5": 1.6449,
    }
    out: dict[str, Any] = {"designs": {name: round(value, 4) for name, value in designs.items()}, "windows": {}}
    for label, (start, first, last) in windows.items():
        days = [day for day in usable["signal_day"] if day >= pd.Timestamp(start)]
        counts = monthly_holdings(days, rules["portfolio"]["hold_calendar_days"], first, last).astype(float) * power["eligible_share"]
        held = counts[counts >= 1]
        inverse = float(np.mean(1.0 / held))
        grid = []
        for idiosyncratic in power["idiosyncratic_monthly_sd"]:
            for correlation in power["residual_pair_correlation"]:
                for autocorrelation in power["residual_autocorrelation"]:
                    sd = structural_monthly_sd(idiosyncratic, correlation, inverse)
                    grid.append(
                        {
                            "idiosyncratic": idiosyncratic, "pair_correlation": correlation, "autocorrelation": autocorrelation,
                            "monthly_sd": round(sd, 5),
                            "mde": {name: round(analytic_minimum_effect(sd, len(held), critical, autocorrelation), 4) for name, critical in designs.items()},
                        }
                    )
        checks = []
        critical = designs["frozen_g2_three_tests_one_sided"]
        for row in grid:
            if row["idiosyncratic"] != 0.13:
                continue
            effect = row["mde"]["frozen_g2_three_tests_one_sided"] / 12.0
            checks.append(
                {
                    "pair_correlation": row["pair_correlation"], "autocorrelation": row["autocorrelation"],
                    "analytic_mde": row["mde"]["frozen_g2_three_tests_one_sided"],
                    "simulated_power_at_analytic_mde_plain_t": simulated_power(
                        held, effect, 0.13, row["pair_correlation"], row["autocorrelation"], critical, 0, power["simulations"], rng
                    ),
                    "simulated_power_at_analytic_mde_newey_west": simulated_power(
                        held, effect, 0.13, row["pair_correlation"], row["autocorrelation"], critical, power["newey_west_lags"], power["simulations"], rng
                    ),
                }
            )
        frozen = [row["mde"]["frozen_g2_three_tests_one_sided"] for row in grid]
        central = [row["mde"]["frozen_g2_three_tests_one_sided"] for row in grid if row["idiosyncratic"] == 0.13]
        implied_g2 = analytic_minimum_effect(0.03, len(held), critical, 0.0)
        out["windows"][label] = {
            "months_with_positions": len(held),
            "mean_positions": round(float(held.mean()), 1),
            "min_positions": round(float(held.min()), 1),
            "inverse_count_mean": round(inverse, 5),
            "effective_count": round(1.0 / inverse, 1),
            "grid": grid,
            "simulation_checks": checks,
            "frozen_design_range_full_grid": [min(frozen), max(frozen)],
            "frozen_design_range_central": [min(central), max(central)],
            "g2_three_percent_reproduced": round(implied_g2, 4),
            "sd_that_reaches_five_percent": round(0.05 / analytic_minimum_effect(1.0, len(held), critical, 0.0), 5),
        }
    rule = rules["g3_rule"]
    low, high = out["windows"]["2006-2022"]["frozen_design_range_central"]
    full_high = out["windows"]["2006-2022"]["frozen_design_range_full_grid"][1]
    out["g3_step_one"] = {
        "stop": low > rule["frozen_limit"],
        "unnecessary": full_high <= rule["frozen_limit"],
        "central_crosses": low <= rule["frozen_limit"] < high,
    }
    (root / "reports" / "e12_power_audit.json").write_text(json.dumps(out, indent=1) + "\n")
    return out
