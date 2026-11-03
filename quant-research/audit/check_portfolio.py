"""Recomputes the portfolio review with the separate ledger and with tax rates typed in from Skatteverket's table."""

import json
import sys
from datetime import date
from pathlib import Path

from independent_ledger import Book, Costs, Listing, fixed_weights, simulate

SNAPSHOT = Path("data/raw/20261103T190013")
SPREADS = {"WORLD": 10.0, "EURO_GOVT": 20.0, "GOLD": 15.0}
FIXED = Costs(0.0005, 0.0, 3.0, 0.0003, 5.0)
START = date(2010, 12, 1)
TAX_RATES = {2012: 0.0165, 2013: 0.0149, 2014: 0.0209, 2015: 0.0090, 2016: 0.0140, 2017: 0.0125, 2018: 0.0149, 2019: 0.0151, 2020: 0.0125, 2021: 0.0125, 2022: 0.0125}
report = json.loads(Path("reports/portfolio_robustness.json").read_text())

# The engine's calendar is the union of all 16 instruments, so the ledger reads them all but trades only the targets.
ALL = {"WORLD": 10.0, "EMERGING": 20.0, "EUROPE": 10.0, "EURO_GOVT": 20.0, "GOLD": 15.0, "US": 10.0, "EUROPE_SMALL": 20.0, "JAPAN": 15.0, "ASIA_EX_JAPAN": 20.0, "EM": 20.0, "GERMAN_GOVT": 10.0, "EURO_CORP": 15.0, "EURO_INFLATION": 15.0, "US_TREASURY": 15.0, "COMMODITIES": 20.0, "PROPERTY": 20.0}
book = Book(SNAPSHOT, [Listing(name, "EUR", spread) for name, spread in ALL.items()], date(2022, 12, 31))


def run(weights: dict[str, float], **options: object) -> object:
    band = float(options.pop("band", 0.0))  # type: ignore[arg-type]
    months = options.pop("months", {12})
    capital = float(options.pop("capital", 50_000.0))  # type: ignore[arg-type]
    return simulate(book, fixed_weights(weights), capital, FIXED, band, 500.0, 0.10, START, months, **options)  # type: ignore[arg-type]


CANDIDATE = {"WORLD": 0.50, "EURO_GOVT": 0.30, "GOLD": 0.20}
checks: dict[str, tuple[float, float]] = {}
checks["candidate"] = (run(CANDIDATE).equity[-1], report["measured"]["candidate"]["final_equity"])  # type: ignore[attr-defined]
checks["global_equity"] = (run({"WORLD": 1.0}).equity[-1], report["measured"]["global_equity"]["final_equity"])  # type: ignore[attr-defined]
checks["stock_bond_60_40"] = (run({"WORLD": 0.60, "EURO_GOVT": 0.40}).equity[-1], report["measured"]["stock_bond_60_40"]["final_equity"])  # type: ignore[attr-defined]
checks["stock_sek_bill_60_40"] = (run({"WORLD": 0.60}, cash_interest=True).equity[-1], report["measured"]["stock_sek_bill_60_40"]["final_equity"])  # type: ignore[attr-defined]
checks["sek_bill"] = (run({}, cash_interest=True).equity[-1], report["measured"]["sek_bill"]["final_equity"])  # type: ignore[attr-defined]
checks["never_rebalanced"] = (run(CANDIDATE, months=set()).equity[-1], report["rebalancing"]["never"]["final_equity"])  # type: ignore[attr-defined]
checks["quarterly"] = (run(CANDIDATE, months={3, 6, 9, 12}).equity[-1], report["rebalancing"]["quarterly"]["final_equity"])  # type: ignore[attr-defined]
checks["monthly_with_band"] = (run(CANDIDATE, months=None, band=0.25).equity[-1], report["rebalancing"]["monthly_check_with_band"]["final_equity"])  # type: ignore[attr-defined]
for row in report["grid"][::5]:
    weights = {"WORLD": row["equity"], "EURO_GOVT": row["bond"], "GOLD": row["gold"]}
    checks[f"grid_{row['equity']}_{row['gold']}"] = (run(weights).equity[-1], row["final_equity"])  # type: ignore[attr-defined]

outside = run(CANDIDATE, tax_rates=TAX_RATES, deduct_tax=False)
inside = run(CANDIDATE, tax_rates=TAX_RATES, deduct_tax=True)
hand = {year: sum(outside.quarter_values.get((year, quarter), 0.0) for quarter in (1, 4, 7, 10)) / 4.0 * TAX_RATES[year] * 0.30 for year in TAX_RATES}  # type: ignore[attr-defined]
taxes = report["taxes"]["candidate"]["50000"]
accrued_inside = sum(inside.quarter_values.get((2022, quarter), 0.0) for quarter in (1, 4, 7, 10)) / 4.0 * TAX_RATES[2022] * 0.30  # type: ignore[attr-defined]
checks["tax_outside_total"] = (sum(hand.values()), taxes["external_tax_nominal"])
checks["tax_outside_final"] = (outside.equity[-1], taxes["pre_tax_final"])  # type: ignore[attr-defined]
checks["tax_inside_after_accrued"] = (inside.equity[-1] - accrued_inside, taxes["deducted_final_after_accrued"])  # type: ignore[attr-defined]
for year, tax in hand.items():
    checks[f"tax_{year}"] = (tax, taxes["tax_by_year"][str(year)])

worst = 0.0
rows = {}
for name, (ledger, engine) in checks.items():
    rows[name] = {"ledger": ledger, "engine": engine, "difference": ledger - engine}
    worst = max(worst, abs(ledger - engine))
    print(f"{name:26} ledger {ledger:13.2f} engine {engine:13.2f} diff {ledger - engine:9.4f}")
Path("reports/audit_portfolio_ledger.json").write_text(json.dumps(rows, indent=2) + "\n")
print("largest difference", worst)
sys.exit(0 if worst < 0.01 else 1)
