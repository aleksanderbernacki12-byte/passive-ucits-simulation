"""Explicit trading costs. The values come from configuration and are assumptions until verified."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class CostModel:
    commission_rate: float
    commission_minimum: float
    fx_rate_fee: float
    slippage_bps: float
    spread_multiplier: float = 1.0
    commission_minimum_listing: float = 0.0

    def scaled(self, multiplier: float) -> "CostModel":
        """Stress version where every cost component grows, including the spread."""
        return replace(
            self,
            commission_rate=self.commission_rate * multiplier,
            commission_minimum=self.commission_minimum * multiplier,
            fx_rate_fee=self.fx_rate_fee * multiplier,
            slippage_bps=self.slippage_bps * multiplier,
            spread_multiplier=self.spread_multiplier * multiplier,
            commission_minimum_listing=self.commission_minimum_listing * multiplier,
        )

    def price_impact(self, spread_bps: float) -> float:
        """Fraction of the quote paid to cross half the spread and absorb slippage."""
        return (spread_bps * self.spread_multiplier / 2.0 + self.slippage_bps) / 10_000.0

    def commission(self, notional_sek: float, listing_fx: float = 1.0) -> float:
        """`commission_minimum` is in SEK. `commission_minimum_listing` follows the listing currency, as IBKR's does."""
        return max(notional_sek * self.commission_rate, self.commission_minimum, self.commission_minimum_listing * listing_fx)
