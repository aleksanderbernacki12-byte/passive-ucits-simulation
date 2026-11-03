"""SYNTHETIC test data only. Nothing here is market data, and no result here says anything about a strategy."""

import numpy as np
import pandas as pd

from quant_research.data.market import Instrument, Market, build_market
from quant_research.data.model import InstrumentHistory

EUR = Instrument("EURFUND", "EURFUND", "EUR", "equity", spread_bps=10.0)
SEK = Instrument("SEKFUND", "SEKFUND", "SEK", "equity", spread_bps=10.0)


def history(
    instrument: Instrument,
    days: pd.DatetimeIndex,
    closes: np.ndarray | list[float],
    opens: np.ndarray | list[float] | None = None,
    volumes: np.ndarray | list[float] | None = None,
    dividends: dict[str, float] | None = None,
) -> InstrumentHistory:
    close = np.asarray(closes, dtype=float)
    open_ = close if opens is None else np.asarray(opens, dtype=float)
    volume = np.full(len(days), 1000.0) if volumes is None else np.asarray(volumes, dtype=float)
    paid = pd.Series(dividends or {}, dtype=float)
    paid.index = pd.to_datetime(paid.index)
    adjusted = close.copy()
    for raw_date, amount in paid.items():
        position = int(days.searchsorted(pd.Timestamp(str(raw_date))))
        factor = 1.0 - float(amount) / close[position - 1]
        adjusted[:position] = adjusted[:position] * factor
    return InstrumentHistory(
        ticker=instrument.ticker,
        currency=instrument.currency,
        bars=pd.DataFrame(
            {"open": open_, "high": np.maximum(open_, close), "low": np.minimum(open_, close), "close": close, "adj_close": adjusted, "volume": volume},
            index=days,
        ),
        dividends=paid,
        splits=pd.Series(dtype=float, index=pd.DatetimeIndex([])),
    )


def flat_market(
    days: pd.DatetimeIndex,
    instruments: list[Instrument] | None = None,
    price: float = 100.0,
    eur_sek: float = 10.0,
    rate: float = 0.0,
) -> Market:
    chosen = instruments or [SEK]
    return build_market(
        chosen,
        {item.instrument_id: history(item, days, np.full(len(days), price)) for item in chosen},
        {"EUR": pd.Series(eur_sek, index=days)},
        pd.Series(rate, index=days),
    )
