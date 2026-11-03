"""Planning arithmetic for what a trading frequency costs. It uses price lists and assumptions, not market data."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from quant_research.backtesting.costs import CostModel


@dataclass(frozen=True)
class FrequencyCase:
    name: str
    orders_per_year: float
    order_share: float


@dataclass(frozen=True)
class OrderCost:
    commission: float
    fx_fee: float
    implicit: float

    @property
    def total(self) -> float:
        return self.commission + self.fx_fee + self.implicit


def order_cost(order_value_sek: float, costs: CostModel, spread_bps: float, listing_fx: float) -> OrderCost:
    """One foreign-listed order, in SEK."""
    return OrderCost(
        costs.commission(order_value_sek, listing_fx),
        order_value_sek * costs.fx_rate_fee,
        order_value_sek * costs.price_impact(spread_bps),
    )


def annual_load(capital: float, case: FrequencyCase, costs: CostModel, spread_bps: float, listing_fx: float) -> dict[str, float]:
    order_value = capital * case.order_share
    one = order_cost(order_value, costs, spread_bps, listing_fx)
    return {
        "orders_per_year": case.orders_per_year,
        "order_value_sek": order_value,
        "cost_per_order_sek": one.total,
        "commission_share_of_order": one.commission / order_value,
        "annual_cost_sek": case.orders_per_year * one.total,
        "annual_cost_share": case.orders_per_year * one.total / capital,
    }


def write_cost_load_report(rows: list[dict[str, Any]], settings: dict[str, Any], path: Path) -> None:
    capitals = [float(value) for value in settings["capitals_sek"]]
    profiles = list(dict.fromkeys(row["profile"] for row in rows))
    header = " | ".join(f"{profile} {capital:,.0f} kr".replace(",", " ") for profile in profiles for capital in capitals)
    lines = [
        "# Kostnadsbelastning hos IBKR per handelsfrekvens",
        "",
        f"Andel av kapitalet per år. Antaganden: {settings['eur_sek']:.0f} SEK per EUR, spread {settings['spread_bps']:.0f} punkter och slippage enligt profilen. "
        "Spread och slippage är overifierade. Marknadsdata och skatt ingår inte.",
        "",
        f"| Fall | Order per år | {header} |",
        f"|---|---:|{'---:|' * (len(profiles) * len(capitals))}",
    ]
    for case in dict.fromkeys(row["case"] for row in rows):
        selected = [row for row in rows if row["case"] == case]
        cells = " | ".join(
            f"{next(row['annual_cost_share'] for row in selected if row['profile'] == profile and row['capital'] == capital) * 100:.2f} %".replace(".", ",")
            for profile in profiles
            for capital in capitals
        )
        lines.append(f"| {case} | {selected[0]['orders_per_year']:.0f} | {cells} |")
    path.write_text("\n".join(lines) + "\n")
