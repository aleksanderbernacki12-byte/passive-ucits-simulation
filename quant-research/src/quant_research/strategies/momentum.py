"""Strategy B: hold the strongest instruments over a lookback, with the most recent sessions left out."""

from bisect import bisect_right

import numpy as np
import pandas as pd

from quant_research.data.market import FloatArray, MarketView
from quant_research.strategies.base import Strategy

MAX_PRICE_AGE_DAYS = 5


def _known_prices(view: MarketView, prices: FloatArray, needed: int) -> FloatArray | None:
    """The priced sessions, or nothing when the history is too short or the latest price too old."""
    priced = np.flatnonzero(~np.isnan(prices))
    if len(priced) <= needed:
        return None
    if (view.at - view.calendar[int(priced[-1])]).days > MAX_PRICE_AGE_DAYS:
        return None
    return prices[priced]


class CrossSectionalMomentum:
    """Equal weight in the `top_n` best, always invested when enough instruments are ready. Ties go by name."""

    def __init__(self, lookback_days: int, skip_days: int, top_n: int, name: str = "cross_sectional_momentum") -> None:
        self.lookback_days = lookback_days
        self.skip_days = skip_days
        self.top_n = top_n
        self.name = name

    def target_weights(self, view: MarketView) -> dict[str, float]:
        strengths: list[tuple[float, str]] = []
        for instrument_id in view.instrument_ids:
            series = _known_prices(view, view.total_return_sek(instrument_id), self.lookback_days + self.skip_days)
            if series is None:
                continue
            latest = float(series[-1 - self.skip_days])
            base = float(series[-1 - self.skip_days - self.lookback_days])
            strengths.append((latest / base - 1.0, instrument_id))
        best = sorted(strengths, key=lambda item: (-item[0], item[1]))[: self.top_n]
        return {instrument_id: 1.0 / self.top_n for _, instrument_id in best}


class EqualWeightAvailable:
    """The same universe and history rule as Strategy B, without the ranking."""

    def __init__(self, lookback_days: int, skip_days: int, name: str = "equal_weight_available") -> None:
        self.needed = lookback_days + skip_days
        self.name = name

    def target_weights(self, view: MarketView) -> dict[str, float]:
        ready = [
            instrument_id
            for instrument_id in view.instrument_ids
            if _known_prices(view, view.total_return_sek(instrument_id), self.needed) is not None
        ]
        return {instrument_id: 1.0 / len(ready) for instrument_id in ready}


class ScheduledStrategy:
    """Switches between strategies at fixed sessions, which is how walk-forward parameters reach the engine."""

    def __init__(self, schedule: list[tuple[pd.Timestamp, Strategy]], name: str = "scheduled") -> None:
        self.starts = [start for start, _ in schedule]
        self.strategies = [strategy for _, strategy in schedule]
        self.name = name

    def target_weights(self, view: MarketView) -> dict[str, float]:
        position = bisect_right(self.starts, view.at) - 1
        if position < 0:
            raise ValueError("decision date is before the first activation")
        return self.strategies[position].target_weights(view)
