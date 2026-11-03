"""Compares the separate ledger with the frozen Strategy A baseline, day by day."""

import json
import sys
from datetime import date
from pathlib import Path

from independent_ledger import Book, Costs, Listing, simulate, trend_weights

SNAPSHOT = Path("data/raw/20261103T155101")
LISTINGS = [
    Listing("WORLD", "EUR", 10.0),
    Listing("EMERGING", "EUR", 20.0),
    Listing("EUROPE", "EUR", 10.0),
    Listing("EURO_GOVT", "EUR", 20.0),
    Listing("GOLD", "EUR", 15.0),
]

book = Book(SNAPSHOT, LISTINGS, date(2022, 12, 31))
ledger = simulate(
    book,
    trend_weights(252, 63, 0.03, 0.30),
    50_000.0,
    Costs(0.0, 33.0, 0.0, 0.0003, 5.0),
    0.25,
    500.0,
    0.10,
    date(2010, 12, 1),
)
report = json.loads(Path("reports/strategy_a_baseline.json").read_text())["baseline"]["metrics"]
result = {
    "ledger_final_equity": ledger.equity[-1],
    "reported_final_equity": report["final_equity"],
    "difference": ledger.equity[-1] - report["final_equity"],
    "ledger_orders": len(ledger.fills),
    "reported_orders": report["orders"],
    "ledger_commission_and_fx": ledger.commission + ledger.fx_fees,
    "reported_costs": report["total_costs"],
    "ledger_spread_and_slippage": ledger.implicit,
    "ledger_dividends": ledger.dividends,
    "reported_dividends": report["dividends_received"],
    "ledger_lowest_cash": min(ledger.cash),
}
print(json.dumps(result, indent=2))
sys.exit(0 if abs(result["difference"]) < 0.01 else 1)
