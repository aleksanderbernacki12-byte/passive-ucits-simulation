"""Strategy A: hold what has beaten cash over the lookback, with size based on recent volatility."""

import math

import numpy as np

from quant_research.data.market import FloatArray, MarketView

TRADING_DAYS_PER_YEAR = 252.0
DAYS_PER_YEAR = 365.0
MIN_RETURN_SHARE = 0.9
MAX_PRICE_AGE_DAYS = 5
MAX_GROSS = 1.0


class TimeSeriesMomentum:
    """Long or cash per instrument. `use_signal=False` gives the same portfolio without timing."""

    def __init__(
        self,
        lookback_days: int,
        volatility_days: int,
        risk_per_asset: float,
        max_weight: float,
        use_signal: bool = True,
        name: str = "time_series_momentum",
    ) -> None:
        self.lookback_days = lookback_days
        self.volatility_days = volatility_days
        self.risk_per_asset = risk_per_asset
        self.max_weight = max_weight
        self.use_signal = use_signal
        self.name = name

    def _cash_return(self, view: MarketView, sessions: int) -> float:
        """Compounded cash over the window, with each day's rate known the day before."""
        calendar = view.calendar[-sessions - 1 :]
        rates = view.rates()[-sessions - 1 : -1]
        days = np.diff(calendar.to_numpy()).astype("timedelta64[D]").astype(float)
        return float(np.prod(1.0 + np.nan_to_num(rates) * days / DAYS_PER_YEAR)) - 1.0

    def _weight(self, view: MarketView, prices: FloatArray) -> float | None:
        priced = np.flatnonzero(~np.isnan(prices))
        if len(priced) <= self.lookback_days:
            return None
        age = (view.at - view.calendar[int(priced[-1])]).days
        if age > MAX_PRICE_AGE_DAYS:
            return None
        series = prices[priced]
        if self.use_signal:
            total_return = float(series[-1] / series[-1 - self.lookback_days]) - 1.0
            sessions = len(prices) - 1 - int(priced[-1 - self.lookback_days])
            if total_return <= self._cash_return(view, sessions):
                return None
        returns = np.diff(np.log(series[-1 - self.volatility_days :]))
        if len(returns) < MIN_RETURN_SHARE * self.volatility_days:
            return None
        deviation = float(returns.std(ddof=1))
        if deviation == 0.0:
            return None
        return min(self.max_weight, self.risk_per_asset / (deviation * math.sqrt(TRADING_DAYS_PER_YEAR)))

    def target_weights(self, view: MarketView) -> dict[str, float]:
        weights: dict[str, float] = {}
        for instrument_id in view.instrument_ids:
            weight = self._weight(view, view.total_return_sek(instrument_id))
            if weight is not None:
                weights[instrument_id] = weight
        gross = sum(weights.values())
        if gross > MAX_GROSS:
            weights = {key: value * MAX_GROSS / gross for key, value in weights.items()}
        return weights
