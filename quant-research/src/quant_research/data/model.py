"""Raw data types shared by providers, snapshots and quality checks."""

from dataclasses import dataclass

import pandas as pd

BAR_COLUMNS = ("open", "high", "low", "close", "adj_close", "volume")


@dataclass(frozen=True)
class InstrumentHistory:
    """Daily bars in the listing currency.

    `open`, `high`, `low` and `close` are traded prices adjusted for splits but not dividends, so they
    are what an order would meet. `adj_close` is also adjusted for dividends, so it measures total return.
    """

    ticker: str
    currency: str
    bars: pd.DataFrame
    dividends: pd.Series
    splits: pd.Series
