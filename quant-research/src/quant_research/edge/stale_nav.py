"""E8 feasibility rules. A published NAV is not an executable price: the order fills at a later, unknown NAV."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

TRADING_DAYS = 252


@dataclass(frozen=True)
class OrderTimeline:
    signal_observable: datetime
    order_cutoff: datetime
    valuation: datetime

    def __post_init__(self) -> None:
        if self.valuation <= self.order_cutoff:
            raise ValueError("forward pricing requires valuation after the cutoff")


def is_executable(timeline: OrderTimeline) -> bool:
    return timeline.signal_observable < timeline.order_cutoff


def first_capturable_lag(nav_days_before_execution: int) -> int:
    """Lag from signal day to the first return the investor owns; the execution-day return is in the entry price."""
    if nav_days_before_execution < 1:
        raise ValueError("the execution-day NAV is unknown when the order is placed")
    return nav_days_before_execution + 1


def capture_coefficient(coefficients: Mapping[int, float], first_lag: int, last_lag: int) -> float:
    return sum(coefficients[lag] for lag in range(first_lag, last_lag + 1))


def net_gain_of_exit(signal: float, capture: float, days_out: int, annual_carry: float, swing: float) -> float:
    """Gain against holding through a fall: avoided predicted loss, less carry given up and any exit swing."""
    return -signal * capture - days_out * annual_carry / TRADING_DAYS - swing


def breakeven_signal(capture: float, days_out: int, annual_carry: float, swing: float) -> float:
    if capture <= 0.0:
        raise ValueError("a capture coefficient of zero can never pay")
    return (days_out * annual_carry / TRADING_DAYS + swing) / capture
