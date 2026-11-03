"""The strategy interface: market view in, target weights out. Strategies never touch orders."""

from typing import Protocol

from quant_research.data.market import MarketView


class Strategy(Protocol):
    name: str

    def target_weights(self, view: MarketView) -> dict[str, float]: ...


class StaticWeights:
    """Fixed target weights, used for benchmarks and tests."""

    def __init__(self, weights: dict[str, float], name: str = "static") -> None:
        self.weights = weights
        self.name = name

    def target_weights(self, view: MarketView) -> dict[str, float]:
        return dict(self.weights)
