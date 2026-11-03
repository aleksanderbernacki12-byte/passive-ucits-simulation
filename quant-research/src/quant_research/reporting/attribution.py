"""Splits the account's gain per instrument in SEK, so that the parts add up exactly to the whole."""

from typing import Any

import numpy as np
import pandas as pd

from quant_research.backtesting.costs import CostModel
from quant_research.backtesting.engine import BacktestResult
from quant_research.data.market import BASE_CURRENCY, Market


def pnl_by_instrument(result: BacktestResult, market: Market, costs: CostModel) -> dict[str, Any]:
    """Price and dividend gain per instrument after spread and slippage. Commission and FX fees stand apart."""
    marks = pd.DataFrame(market.close).ffill().to_numpy(float)
    fx = pd.DataFrame(market.fx).ffill().to_numpy(float)
    rows = market.calendar.get_indexer(pd.DatetimeIndex(result.equity.index))
    held = result.positions.to_numpy(float)
    gains: dict[str, float] = {}
    for column, instrument in enumerate(market.instruments):
        name = instrument.instrument_id
        fee = costs.fx_rate_fee if instrument.currency != BASE_CURRENCY else 0.0
        paid = float(np.sum(held[:-1, column] * market.dividends[rows[1:], column] * fx[rows[1:], column] * (1.0 - fee)))
        flow = sum(-np.sign(fill.quantity) * fill.notional for fill in result.fills if fill.instrument_id == name)
        closing = float(held[-1, column] * marks[rows[-1], column] * fx[rows[-1], column]) if held[-1, column] > 0.0 else 0.0
        gains[name] = float(flow) + paid + closing
    return {"instruments": gains, "commission_and_fx": result.total_costs}
