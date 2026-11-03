"""Forward planning with stated assumptions. It reads no market data and is not a forecast."""

from quant_research.tax.isk import TaxYear, account_tax

TAX_RATE = 0.30
QUARTERS_PER_YEAR = 4
MONTHS_PER_QUARTER = 3


def project_account(
    start: float,
    monthly_contribution: float,
    annual_return: float,
    schablon_rate: float,
    free_amount: float,
    other_savings: float,
    years: int,
    deduct_tax: bool,
) -> list[dict[str, float]]:
    """Quarter by quarter. Contributions arrive at each quarter's end. Tax falls due in the next year's second quarter.

    `other_savings` is ISK capital outside the account, so it uses up the free amount first.
    """
    rule = TaxYear(0, schablon_rate, free_amount)
    quarterly = (1.0 + annual_return) ** (1.0 / QUARTERS_PER_YEAR) - 1.0
    deposit = monthly_contribution * MONTHS_PER_QUARTER
    value = start
    rows: list[dict[str, float]] = []
    due = 0.0
    for offset in range(years):
        opening: list[float] = []
        paid_in = 0.0
        for quarter in range(QUARTERS_PER_YEAR):
            opening.append(value)
            if quarter == 1 and deduct_tax:
                value -= due
                due = 0.0
            value = value * (1.0 + quarterly) + deposit
            paid_in += deposit
        base = (sum(opening) + paid_in) / QUARTERS_PER_YEAR
        tax = account_tax(rule, base, other_savings, 0.0, TAX_RATE)
        due = tax
        rows.append({"year": float(offset + 1), "capital_base": base, "tax": tax, "tax_share": tax / base if base > 0.0 else 0.0, "end_value": value})
    return rows
