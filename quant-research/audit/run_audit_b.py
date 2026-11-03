"""Holdout, look-ahead and repeatability checks for the frozen Strategy B run. Uses no new parameter."""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from quant_research.backtesting.engine import BacktestConfig, run_backtest
from quant_research.research import _cost_model, _full_market, _split, load_config
from quant_research.research_b import load_strategy_b, with_strategy_b_instruments
from quant_research.strategies.momentum import CrossSectionalMomentum

config = load_config(Path("config"))
settings = load_strategy_b(Path("config"))
market, _ = _full_market(Path("data/raw/20261103T190013"), with_strategy_b_instruments(config, settings))
split = _split(config)
universe = [row["id"] for row in settings["instruments"]]
base = BacktestConfig(
    50_000.0, _cost_model(config, "fixed", "ibkr_profiles"), rebalance_band=0.25, min_order_value=500.0, max_volume_share=0.10,
    start=split.research_start, decision_months=frozenset({2, 5, 8, 11}), liquidate_at_end=False,
)
strategy = CrossSectionalMomentum(252, 21, 3)
research = split.research_market(market).select(universe)
reference = run_backtest(research, strategy, base)
found: dict[str, object] = {"last_session": str(pd.Timestamp(research.calendar[-1]).date())}

rng = np.random.default_rng(23)
later = market.calendar > split.validation_end
fields = {name: getattr(market, name).copy() for name in ("open", "close", "adjusted", "volume")}
for values in fields.values():
    values[later] = values[later] * rng.uniform(0.2, 5.0, values[later].shape)
tampered = replace(market, **fields)
found["holdout_tamper_changes_result"] = not run_backtest(split.research_market(tampered).select(universe), strategy, base).equity.equals(reference.equity)

changes = 0
for cut in pd.date_range("2012-02-29", "2022-08-31", freq="13ME"):
    after = research.calendar > cut
    scrambled = research.adjusted.copy()
    scrambled[after] = scrambled[after] * rng.uniform(0.5, 2.0, scrambled[after].shape)
    equity = run_backtest(replace(research, adjusted=scrambled), strategy, base).equity
    changes += int(not equity.loc[:cut].equals(reference.equity.loc[:cut]))
found["future_scramble_changes"] = changes
found["latest_fill"] = str(max(fill.time for fill in reference.fills).date())

closed = run_backtest(research, strategy, replace(base, liquidate_at_end=True))
last_day = research.calendar[-1]
over = 0
for fill in closed.fills:
    row = int(research.calendar.searchsorted(fill.time))
    if fill.time != last_day and abs(fill.quantity) > 0.10 * research.volume[row, research.column(fill.instrument_id)]:
        over += 1
found["fills_over_volume_limit"] = over
found["lowest_cash"] = float(closed.cash.min())
found["cash_flow_error"] = float(
    50_000.0
    + sum(fill.notional - fill.commission - fill.fx_fee for fill in closed.fills if fill.quantity < 0)
    - sum(fill.notional + fill.commission + fill.fx_fee for fill in closed.fills if fill.quantity > 0)
    + closed.dividends_received
    - closed.cash.iloc[-1]
)
found["minimum_commission_sek"] = min(fill.commission for fill in closed.fills)
found["maximum_commission_sek"] = max(fill.commission for fill in closed.fills)
found["median_fill_value_sek"] = float(np.median([fill.notional for fill in closed.fills]))
summary = json.loads(Path("reports/strategy_b_evaluation.json").read_text())
folds = summary["walk_forward"]["folds"]
growth = lambda key, rows: float(np.prod([1.0 + fold[key] for fold in rows]) ** (1.0 / len(rows)) - 1.0)
found["walk_forward_yearly_without_last_fold"] = growth("return", folds[:-1])
found["no_signal_yearly_without_last_fold"] = growth("no_signal_return", folds[:-1])
found["fixed_yearly_without_last_fold"] = growth("fixed_portfolio_return", folds[:-1])
grid = summary["grid"]
found["grid_cagr_range"] = [min(row["cagr"] for row in grid), max(row["cagr"] for row in grid)]
found["grid_above_fixed_portfolio"] = sum(row["cagr"] > summary["measured"]["fixed_portfolio"]["cagr"] for row in grid)
found["grid_above_world"] = sum(row["cagr"] > summary["measured"]["world"]["cagr"] for row in grid)
found["grid_with_all_in_cost_within_limit"] = sum(row["all_in_annual_cost_share"] <= 0.01 for row in grid)
found["grid_with_drawdown_within_limit"] = sum(row["max_drawdown"] < 0.25 for row in grid)
found["grid_with_t_at_least_2"] = sum(row["excess_t_value"] >= 2.0 for row in grid)
Path("reports/audit_strategy_b.json").write_text(json.dumps(found, indent=2) + "\n")
print(json.dumps(found, indent=2))
