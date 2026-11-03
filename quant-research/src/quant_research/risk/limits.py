"""Portfolio limits that any order path must pass, also in future paper trading."""

from dataclasses import dataclass

TOLERANCE = 1e-9


@dataclass(frozen=True)
class PortfolioLimits:
    max_weight: float
    max_gross: float


def check_weights(weights: dict[str, float], limits: PortfolioLimits) -> list[str]:
    """Returns every breach in words. An empty list means the weights are allowed."""
    breaches: list[str] = []
    for instrument_id, weight in weights.items():
        if weight < 0.0:
            breaches.append(f"{instrument_id}: short position {weight:.2f}")
        elif weight > limits.max_weight + TOLERANCE:
            breaches.append(f"{instrument_id}: weight {weight:.2f} over limit {limits.max_weight:.2f}")
    gross = sum(max(weight, 0.0) for weight in weights.values())
    if gross > limits.max_gross + TOLERANCE:
        breaches.append(f"gross {gross:.2f} over limit {limits.max_gross:.2f}")
    return breaches
