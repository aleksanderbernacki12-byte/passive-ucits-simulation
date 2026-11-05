"""E12 power from real signal dates and assumed spreads. Holds no return."""

import math
from collections.abc import Sequence

import numpy as np
import pandas as pd

T_LIMIT = 2.0
POWER_80_Z = 0.8416


def effective_events_fast(days: Sequence[pd.Timestamp], hold_days: int, correlation: float) -> float:
    """Same overlap model as E13, using daily counts, because signal counts here are too large for a full matrix."""
    index = pd.DatetimeIndex(list(days))
    if len(index) == 0:
        return 0.0
    counts = np.bincount((index - index.min()).days.to_numpy())
    kernel = 1.0 - np.abs(np.arange(-hold_days + 1, hold_days)) / hold_days
    weighted = np.convolve(counts.astype(float), kernel, mode="same") if len(counts) >= len(kernel) else None
    if weighted is None:
        weighted = np.convolve(counts.astype(float), kernel, mode="full")[hold_days - 1 : hold_days - 1 + len(counts)]
    pairs = float((counts * weighted).sum()) - float(counts.sum())
    total = len(index)
    return total * total / (total + correlation * pairs)


def calendar_minimum_effect(months: int, monthly_sd: float, t_limit: float = T_LIMIT) -> float:
    """Yearly alpha a monthly calendar portfolio finds four times in five. Independent of how many events fill the months."""
    return (t_limit + POWER_80_Z) * monthly_sd / math.sqrt(months) * 12.0


def slots_taken(days: Sequence[pd.Timestamp], slots: int, hold_days: int) -> dict[str, float]:
    """First come, first kept, from real signal dates. Shows what a small account can hold, without any outcome."""
    ordered = sorted(pd.Timestamp(day) for day in days)
    if not ordered:
        return {"taken": 0.0, "share_taken": 0.0, "share_of_days_full": 0.0, "share_of_days_empty": 0.0, "average_share_invested": 0.0}
    releases: list[pd.Timestamp] = []
    taken = []
    hold = pd.Timedelta(days=hold_days)
    for day in ordered:
        releases = [release for release in releases if release > day]
        if len(releases) < slots:
            releases.append(day + hold)
            taken.append(day)
    calendar = pd.date_range(ordered[0], ordered[-1], freq="D")
    held = np.zeros(len(calendar), dtype=int)
    for day in taken:
        start = (day - ordered[0]).days
        held[start : start + hold_days] += 1
    return {
        "taken": float(len(taken)),
        "share_taken": len(taken) / len(ordered),
        "share_of_days_full": float((held >= slots).mean()),
        "share_of_days_empty": float((held == 0).mean()),
        "average_share_invested": float(np.minimum(held, slots).mean() / slots),
    }


def bonferroni_t(tests: int) -> float:
    """One-sided limit that keeps the chance of any false find at the level of a single t of 2."""
    if tests <= 1:
        return T_LIMIT
    level = 0.5 * math.erfc(T_LIMIT / math.sqrt(2.0)) / tests
    low, high = 0.0, 10.0
    for _ in range(80):
        middle = (low + high) / 2.0
        if 0.5 * math.erfc(middle / math.sqrt(2.0)) > level:
            low = middle
        else:
            high = middle
    return high
