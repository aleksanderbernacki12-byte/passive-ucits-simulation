"""Total-return index of a constant-maturity government bond, built from daily yields."""

import numpy as np
import pandas as pd

DAYS_PER_YEAR = 365.0
NEAR_ZERO_YIELD = 1e-9


def bond_price(coupon: float, market_yield: float, maturity: float) -> float:
    """Price per 1 of face value for an annual coupon bond at the given yield."""
    if abs(market_yield) < NEAR_ZERO_YIELD:
        return 1.0 + coupon * maturity
    discount = float((1.0 + market_yield) ** -maturity)
    return coupon * (1.0 - discount) / market_yield + discount


def synthetic_bond_index(yields: pd.Series, maturity: float, annual_fee: float) -> pd.Series:
    """Each period holds a new par bond: it earns the yield and revalues at the next yield."""
    values = yields.to_numpy(float)
    dates = pd.DatetimeIndex(yields.index)
    levels = np.full(len(values), np.nan)
    level = 100.0
    previous: int | None = None
    for row, value in enumerate(values):
        if np.isnan(value):
            continue
        if previous is not None:
            days = (dates[row] - dates[previous]).days
            coupon = values[previous]
            change = bond_price(coupon, value, maturity) - 1.0
            level *= 1.0 + change + (coupon - annual_fee) * days / DAYS_PER_YEAR
        levels[row] = level
        previous = row
    return pd.Series(levels, index=yields.index)


def chain_series(first: pd.Series, second: pd.Series, switch: pd.Timestamp) -> pd.Series:
    """The first series up to and including the switch day, then the second series' returns."""
    start_first = first.reindex([switch]).to_numpy(float)[0]
    start_second = second.reindex([switch]).to_numpy(float)[0]
    if np.isnan(start_first) or np.isnan(start_second):
        raise ValueError("both series need a price on the switch day")
    scale = float(start_first / start_second)
    later = second.loc[second.index > switch] * scale
    return pd.Series(pd.concat([first.loc[first.index <= switch], later]))
