"""Finds problems in raw data. Errors stop a run; warnings are reported and handled by explicit rules."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from quant_research.data.model import InstrumentHistory

ERROR = "error"
WARNING = "warning"
MAX_CALENDAR_GAP_DAYS = 7
MAX_DATA_AGE_DAYS = 7
LARGE_JUMP = 0.20
DIVIDEND_TOLERANCE = 0.002


@dataclass(frozen=True)
class QualityIssue:
    severity: str
    code: str
    detail: str


def _dividend_issues(history: InstrumentHistory) -> list[QualityIssue]:
    issues: list[QualityIssue] = []
    bars = history.bars
    factor = (bars["adj_close"] / bars["close"]).to_numpy(float)
    closes = bars["close"].to_numpy(float)
    index = pd.DatetimeIndex(bars.index)
    for raw_date, raw_amount in history.dividends.items():
        date = pd.Timestamp(str(raw_date))
        row = int(index.searchsorted(date))
        if row == 0 or row >= len(index):
            continue
        implied = 1.0 - factor[row - 1] / factor[row]
        stated = float(raw_amount) / closes[row - 1]
        if abs(implied - stated) > DIVIDEND_TOLERANCE:
            issues.append(
                QualityIssue(
                    WARNING,
                    "dividend_adjustment_mismatch",
                    f"{date.date()}: stated {stated:.4f}, adjustment implies {implied:.4f}",
                )
            )
    return issues


def check_history(history: InstrumentHistory, as_of: pd.Timestamp) -> list[QualityIssue]:
    bars = history.bars
    issues: list[QualityIssue] = []
    index = pd.DatetimeIndex(bars.index)
    if index.has_duplicates:
        issues.append(QualityIssue(ERROR, "duplicate_dates", f"{int(index.duplicated().sum())} rows"))
    if not index.is_monotonic_increasing:
        issues.append(QualityIssue(ERROR, "unsorted_dates", "dates are out of order"))
    prices = bars[["open", "high", "low", "close", "adj_close"]].to_numpy(float)
    missing = int(np.isnan(prices).any(axis=1).sum())
    if missing:
        issues.append(QualityIssue(WARNING, "missing_value", f"{missing} rows"))
    non_positive = int((np.nan_to_num(prices, nan=1.0) <= 0.0).any(axis=1).sum())
    if non_positive:
        issues.append(QualityIssue(WARNING, "non_positive_price", f"{non_positive} rows"))
    high, low = bars["high"].to_numpy(float), bars["low"].to_numpy(float)
    inconsistent = int(np.sum(np.nan_to_num(high - low) < -1e-9))
    if inconsistent:
        issues.append(QualityIssue(WARNING, "inconsistent_ohlc", f"{inconsistent} rows"))
    adjusted = bars["adj_close"].dropna()
    jumps = adjusted.pct_change().abs().dropna()
    large = jumps[jumps > LARGE_JUMP]
    if not large.empty:
        first = pd.Timestamp(str(large.index[0])).date()
        issues.append(QualityIssue(WARNING, "large_jump", f"{len(large)} days over {LARGE_JUMP:.0%}, first {first}"))
    zero_volume = int((np.nan_to_num(bars["volume"].to_numpy(float)) <= 0.0).sum())
    if zero_volume:
        issues.append(QualityIssue(WARNING, "zero_volume_days", f"{zero_volume} of {len(bars)} rows"))
    if len(index) > 1:
        largest_gap = int(index.to_series().diff().max().days)
        if largest_gap > MAX_CALENDAR_GAP_DAYS:
            issues.append(QualityIssue(WARNING, "calendar_gap", f"largest gap {largest_gap} days"))
    if len(index) and (as_of - index[-1]).days > MAX_DATA_AGE_DAYS:
        issues.append(QualityIssue(WARNING, "stale_data", f"last bar {index[-1].date()}"))
    if len(history.splits):
        issues.append(QualityIssue(WARNING, "split_event", f"{len(history.splits)} splits, prices are split-adjusted"))
    issues.extend(_dividend_issues(history))
    return issues
