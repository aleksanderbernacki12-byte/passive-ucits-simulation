"""Revision of the frozen Strategy A run. Every check reads the research period only, except the tamper check,
which rewrites holdout data in memory without looking at it and requires the result not to change."""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from quant_research.backtesting.engine import BacktestConfig, run_backtest
from quant_research.data.market import Market
from quant_research.research import _cost_model, _full_market, _split, load_config
from quant_research.strategies.trend import TimeSeriesMomentum

SNAPSHOT = Path("data/raw/20261103T155101")
config = load_config(Path("config"))
market, _ = _full_market(SNAPSHOT, config)
split = _split(config)
research = split.research_market(market)
account = config["research"]["account"]
settings = BacktestConfig(
    float(account["initial_capital_sek"]),
    _cost_model(config, "api_flat_fee"),
    rebalance_band=float(account["rebalance_band"]),
    min_order_value=float(account["min_order_value_sek"]),
    max_volume_share=float(account["max_volume_share"]),
    start=split.research_start,
)
strategy = TimeSeriesMomentum(252, 63, 0.03, 0.30)
base = run_backtest(research, strategy, settings)
found: dict[str, object] = {}

# The holdout must not be able to reach research results.
rng = np.random.default_rng(11)
rows = market.calendar > split.validation_end
tampered_open, tampered_close, tampered_adj = market.open.copy(), market.close.copy(), market.adjusted.copy()
for values in (tampered_open, tampered_close, tampered_adj):
    values[rows] = values[rows] * rng.uniform(0.2, 5.0, values[rows].shape)
tampered = replace(market, open=tampered_open, close=tampered_close, adjusted=tampered_adj)
after = run_backtest(split.research_market(tampered), strategy, settings)
found["holdout_tamper_changes_result"] = not base.equity.equals(after.equity)
found["last_research_session"] = str(pd.Timestamp(research.calendar[-1]).date())
found["latest_fill"] = str(max(fill.time for fill in base.fills).date())

# Look-ahead on real data: cutting the future away must leave every earlier day exactly as it was.
differences = []
for cut in pd.date_range("2012-06-29", "2022-06-30", freq="2YE"):
    open_ended = replace(settings, liquidate_at_end=False)
    full = run_backtest(research, strategy, open_ended).equity
    cut_run = run_backtest(research.truncated(pd.Timestamp(cut)), strategy, open_ended).equity
    shared = full.loc[: cut_run.index[-1]]
    differences.append(float((shared - cut_run).abs().max()))
found["truncation_max_difference"] = max(differences)

# Scramble returns after each cut as well: the signal at a date must depend on nothing later.
view_changes = 0
for cut in pd.date_range("2013-01-31", "2022-11-30", freq="11ME"):
    later = research.calendar > cut
    scrambled = research.adjusted.copy()
    scrambled[later] = scrambled[later] * rng.uniform(0.5, 2.0, scrambled[later].shape)
    altered: Market = replace(research, adjusted=scrambled)
    before = run_backtest(research, strategy, replace(settings, liquidate_at_end=False)).equity.loc[:cut]
    changed = run_backtest(altered, strategy, replace(settings, liquidate_at_end=False)).equity.loc[:cut]
    view_changes += int(not before.equals(changed))
found["future_scramble_changes"] = view_changes

# SEK accounting: cash plus marked positions, and the whole money flow, must add up.
marks = pd.DataFrame(research.close).ffill().to_numpy(float)
fx = pd.DataFrame(research.fx).ffill().to_numpy(float)
first = int(research.calendar.searchsorted(split.research_start))
values = base.positions.to_numpy(float) * marks[first:] * fx[first:]
identity = (base.cash + np.nansum(values, axis=1) - base.equity).abs().max()
found["equity_identity_max_error"] = float(identity)
bought = sum(fill.notional + fill.commission + fill.fx_fee for fill in base.fills if fill.quantity > 0)
sold = sum(fill.notional - fill.commission - fill.fx_fee for fill in base.fills if fill.quantity < 0)
found["cash_flow_error"] = float(settings.initial_capital + sold - bought + base.dividends_received - base.cash.iloc[-1])
found["lowest_cash"] = float(base.cash.min())
found["position_flow_error"] = float(
    max(abs(sum(fill.quantity for fill in base.fills if fill.instrument_id == name)) for name in base.positions.columns)
)
found["fractional_shares"] = sum(fill.quantity != round(fill.quantity) for fill in base.fills)

# Volume limit: no fill above 10 % of the day's volume, except the closing liquidation at the end.
over = 0
split_orders = 0
last_day = research.calendar[-1]
for fill in base.fills:
    column = research.column(fill.instrument_id)
    row = int(research.calendar.searchsorted(fill.time))
    if fill.time != last_day and abs(fill.quantity) > 0.10 * research.volume[row, column]:
        over += 1
for name in base.positions.columns:
    days = sorted(fill.time for fill in base.fills if fill.instrument_id == name)
    split_orders += sum((after_day - before_day).days <= 4 for before_day, after_day in zip(days, days[1:]))
found["fills_over_volume_limit"] = over
found["fills_following_a_partial_fill"] = split_orders
found["partial_fill_extra_commission_upper_bound_sek"] = split_orders * 33.0

# Costs: rebuild every fill's charges from the quote, in SEK.
errors = []
for fill in base.fills:
    column = research.column(fill.instrument_id)
    row = int(research.calendar.searchsorted(fill.time))
    instrument = research.instruments[column]
    quote = research.open[row, column] if fill.time != last_day else marks[row, column]
    rate = research.fx[row, column] if not np.isnan(research.fx[row, column]) else fx[row, column]
    impact = (instrument.spread_bps / 2 + 5.0) / 10_000
    price = quote * (1 + impact if fill.quantity > 0 else 1 - impact)
    notional = abs(fill.quantity) * price * rate
    errors += [abs(fill.price - price), abs(fill.notional - notional), abs(fill.commission - 33.0), abs(fill.fx_fee - notional * 0.0003)]
found["fill_rebuild_max_error"] = float(max(errors))

# Data: how much depends on Yahoo's opening prices, which are the weakest field.
fills_on_odd_open = 0
for fill in base.fills:
    column = research.column(fill.instrument_id)
    row = int(research.calendar.searchsorted(fill.time))
    prior = marks[row - 1, column]
    if fill.time != last_day and abs(research.open[row, column] / prior - 1.0) > 0.03:
        fills_on_odd_open += 1
found["fills_with_open_gap_over_3pct"] = fills_on_odd_open
at_close = run_backtest(replace(research, open=np.where(np.isnan(research.close), research.open, research.close)), strategy, settings)
found["final_equity"] = float(base.equity.iloc[-1])
found["final_equity_if_filled_at_close"] = float(at_close.equity.iloc[-1])

years = (base.equity.index[-1] - base.equity.index[0]).days / 365.25
found["explicit_cost_share"] = base.total_costs / float(base.equity.mean()) / years
found["all_in_cost_share"] = (base.total_costs + base.total_implicit_costs) / float(base.equity.mean()) / years
registry = [json.loads(line) for line in Path("experiments/registry.jsonl").read_text().splitlines()]
found["registry_rows"] = len(registry)
found["registry_rows_after_research_end"] = sum(
    "2023" in json.dumps(row["configuration"]) or row["results"].get("research_end", "") > "2022-12-31" for row in registry
)
holdout_report = json.loads(Path("reports/strategy_a_baseline.json").read_text())
found["report_holdout_used"] = holdout_report["holdout_used"]
found["report_research_end"] = holdout_report["research_end"]

Path("reports").mkdir(exist_ok=True)
Path("reports/audit_strategy_a.json").write_text(json.dumps(found, indent=2, default=str) + "\n")
print(json.dumps(found, indent=2, default=str))
