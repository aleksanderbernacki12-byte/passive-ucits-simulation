"""Aligned market arrays, and the view that gives a strategy only what was known on a given day."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from quant_research.data.model import InstrumentHistory

BASE_CURRENCY = "SEK"
MAX_FX_AGE_DAYS = 7
FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class Instrument:
    instrument_id: str
    ticker: str
    currency: str
    asset_class: str
    spread_bps: float = 20.0
    fractional: bool = False


@dataclass(frozen=True)
class Market:
    instruments: tuple[Instrument, ...]
    calendar: pd.DatetimeIndex
    open: FloatArray
    close: FloatArray
    adjusted: FloatArray
    volume: FloatArray
    fx: FloatArray
    dividends: FloatArray
    rates: FloatArray

    @property
    def tradable(self) -> NDArray[np.bool_]:
        """An order can only meet a real price on a day with reported trading and a known rate."""
        valid_open = np.nan_to_num(self.open) > 0.0
        return valid_open & (np.nan_to_num(self.volume) > 0.0) & ~np.isnan(self.fx)

    def column(self, instrument_id: str) -> int:
        for position, instrument in enumerate(self.instruments):
            if instrument.instrument_id == instrument_id:
                return position
        raise ValueError(f"unknown instrument {instrument_id}")

    def select(self, instrument_ids: list[str]) -> "Market":
        """The same calendar with fewer instruments, so strategies on different universes stay comparable."""
        columns = [self.column(instrument_id) for instrument_id in instrument_ids]
        return Market(
            tuple(self.instruments[column] for column in columns),
            self.calendar,
            self.open[:, columns],
            self.close[:, columns],
            self.adjusted[:, columns],
            self.volume[:, columns],
            self.fx[:, columns],
            self.dividends[:, columns],
            self.rates,
        )

    def truncated(self, end: pd.Timestamp) -> "Market":
        """Removes everything after `end`, which is how the final holdout stays out of research."""
        rows = int(self.calendar.searchsorted(end, side="right"))
        return Market(
            self.instruments,
            self.calendar[:rows],
            self.open[:rows],
            self.close[:rows],
            self.adjusted[:rows],
            self.volume[:rows],
            self.fx[:rows],
            self.dividends[:rows],
            self.rates[:rows],
        )


def _aligned_fx(rate: pd.Series, calendar: pd.DatetimeIndex) -> FloatArray:
    clean = rate.dropna()
    daily = pd.date_range(min(clean.index[0], calendar[0]), max(clean.index[-1], calendar[-1]))
    filled = clean.reindex(daily).ffill(limit=MAX_FX_AGE_DAYS)
    return filled.reindex(calendar).to_numpy(float)


def build_market(
    instruments: list[Instrument],
    histories: dict[str, InstrumentHistory],
    fx_rates: dict[str, pd.Series],
    cash_rate: pd.Series,
) -> Market:
    """`fx_rates` holds SEK per unit of each foreign currency, and `cash_rate` an annual fraction."""
    all_days: pd.DatetimeIndex = pd.DatetimeIndex([])
    for instrument in instruments:
        all_days = all_days.union(pd.DatetimeIndex(histories[instrument.instrument_id].bars.index))
    calendar = pd.DatetimeIndex(all_days)
    shape = (len(calendar), len(instruments))
    fields = {name: np.full(shape, np.nan) for name in ("open", "close", "adj_close", "volume")}
    fx = np.full(shape, np.nan)
    dividends = np.zeros(shape)
    for column, instrument in enumerate(instruments):
        history = histories[instrument.instrument_id]
        rows = calendar.get_indexer(pd.DatetimeIndex(history.bars.index))
        for name, values in fields.items():
            values[rows, column] = history.bars[name].to_numpy(float)
        fx[:, column] = 1.0 if instrument.currency == BASE_CURRENCY else _aligned_fx(fx_rates[instrument.currency], calendar)
        for raw_date, amount in history.dividends.items():
            row = calendar.get_indexer(pd.DatetimeIndex([pd.Timestamp(str(raw_date))]))[0]
            if row >= 0:
                dividends[row, column] = float(amount)
    for name in ("close", "adj_close"):
        values = fields[name]
        values[np.nan_to_num(values, nan=1.0) <= 0.0] = np.nan
    rate = cash_rate.reindex(cash_rate.index.union(calendar)).ffill().reindex(calendar).to_numpy(float)
    return Market(
        tuple(instruments),
        calendar,
        fields["open"],
        fields["close"],
        fields["adj_close"],
        fields["volume"],
        fx,
        dividends,
        rate,
    )


class MarketView:
    """A strategy's whole world: data up to and including the close of `at`, and nothing later."""

    def __init__(self, market: Market, at: pd.Timestamp) -> None:
        self._market = market
        self.at = at
        self._rows = int(market.calendar.searchsorted(at, side="right"))

    @property
    def calendar(self) -> pd.DatetimeIndex:
        return self._market.calendar[: self._rows]

    @property
    def instrument_ids(self) -> list[str]:
        return [instrument.instrument_id for instrument in self._market.instruments]

    def total_return_sek(self, instrument_id: str) -> FloatArray:
        """Dividend-adjusted price in SEK. A value is missing when that day had no price or rate."""
        column = self._market.column(instrument_id)
        return self._market.adjusted[: self._rows, column] * self._market.fx[: self._rows, column]

    def rates(self) -> FloatArray:
        return self._market.rates[: self._rows]
