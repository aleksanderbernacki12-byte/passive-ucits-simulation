"""Swedish ISK tax by income year. Rules come from configuration and apply only to their own year."""

import tomllib
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

FIRST_RULE_RATE = 0.01
RATE_FLOOR = 0.0125
QUARTER_MONTHS = (1, 4, 7, 10)


@dataclass(frozen=True)
class TaxYear:
    income_year: int
    schablon_rate: float
    free_amount: float


@dataclass(frozen=True)
class TaxRules:
    tax_rate: float
    years: dict[int, TaxYear]
    statslaneranta: dict[int, float]
    payment_month: int
    payment_day: int

    def year(self, income_year: int) -> TaxYear:
        return self.years[income_year]


def load_tax_rules(path: Path) -> TaxRules:
    values = tomllib.loads(path.read_text())
    return TaxRules(
        float(values["tax_rate"]),
        {int(year): TaxYear(int(year), float(row["schablon_rate"]), float(row["free_amount"])) for year, row in values["years"].items()},
        {int(year): float(rate) for year, rate in values["statslaneranta_30_november"].items()},
        int(values["payment"]["month"]),
        int(values["payment"]["day"]),
    )


def statutory_rate(statslaneranta_30_november: float) -> float:
    """The rule since 2018: the November rate plus one percentage point, at least 1.25 %."""
    return max(statslaneranta_30_november + FIRST_RULE_RATE, RATE_FLOOR)


def capital_base(first: float, second: float, third: float, fourth: float, deposits: float) -> float:
    """A quarter of the four quarter-opening values plus deposits. Transfers from an own ISK are not deposits."""
    return (first + second + third + fourth + deposits) / 4.0


@dataclass(frozen=True)
class PersonTax:
    income: float
    isk_deduction: float
    other_deduction: float
    tax: float

    @property
    def deduction(self) -> float:
        return self.isk_deduction + self.other_deduction


def person_tax(year: TaxYear, isk_base: float, other_base: float, tax_rate: float) -> PersonTax:
    """One person's savings. The deduction goes to ISK first, then to insurance and PEPP savings."""
    isk_income = isk_base * year.schablon_rate
    other_income = other_base * year.schablon_rate
    ceiling = year.free_amount * year.schablon_rate
    isk_deduction = min(ceiling, isk_income)
    other_deduction = min(ceiling - isk_deduction, other_income)
    income = isk_income + other_income
    return PersonTax(income, isk_deduction, other_deduction, tax_rate * (income - isk_deduction - other_deduction))


def account_tax(year: TaxYear, account_base: float, other_isk_base: float, other_insurance_base: float, tax_rate: float) -> float:
    """The extra tax this account causes, given the person's other savings."""
    with_account = person_tax(year, account_base + other_isk_base, other_insurance_base, tax_rate).tax
    without_account = person_tax(year, other_isk_base, other_insurance_base, tax_rate).tax
    return with_account - without_account


def annual_capital_bases(equity: pd.Series, deposits: dict[pd.Timestamp, float]) -> dict[int, float]:
    """Capital base per calendar year from a daily account value. A quarter before the first value counts as zero."""
    index = pd.DatetimeIndex(equity.index)
    bases: dict[int, float] = {}
    for year in range(int(index[0].year), int(index[-1].year) + 1):
        values: list[float] = []
        for month in QUARTER_MONTHS:
            earlier = equity.loc[: pd.Timestamp(year, month, 1) - pd.Timedelta(days=1)]
            values.append(float(earlier.iloc[-1]) if len(earlier) else 0.0)
        paid_in = sum(amount for day, amount in deposits.items() if day.year == year)
        bases[year] = capital_base(values[0], values[1], values[2], values[3], paid_in)
    return bases


class IskAccount:
    """Tracks one account during a backtest and either deducts the tax from it or records it as paid from outside.

    `other_isk` and `other_insurance` are the person's other capital bases, held constant in a run.
    Create one instance per run, because it keeps state.
    """

    def __init__(
        self,
        rules: TaxRules,
        deduct_tax: bool = True,
        contributions: dict[pd.Timestamp, float] | None = None,
        other_isk: float = 0.0,
        other_insurance: float = 0.0,
        opening_deposit: float = 0.0,
    ) -> None:
        self.rules = rules
        self.deduct_tax = deduct_tax
        self.contributions = contributions or {}
        self.other_isk = other_isk
        self.other_insurance = other_insurance
        self.tax_paid: dict[int, float] = {}
        self.capital_bases: dict[int, float] = {}
        self._quarter_values: dict[int, float] = {}
        self._deposits: dict[int, float] = {}
        self._previous: pd.Timestamp | None = None
        self.opening_deposit = opening_deposit

    def _tax_for(self, year: int) -> float:
        if year not in self.rules.years:
            return 0.0
        base = sum(self._quarter_values.get(year * 10 + month, 0.0) for month in QUARTER_MONTHS) + self._deposits.get(year, 0.0)
        self.capital_bases[year] = base / 4.0
        return account_tax(self.rules.year(year), base / 4.0, self.other_isk, self.other_insurance, self.rules.tax_rate)

    def flow(self, time: pd.Timestamp, prior_equity: float) -> float:
        """Net money in (positive) or out (negative) at this session's open."""
        since = self._previous if self._previous is not None else time - pd.Timedelta(days=1)
        net = 0.0
        if self._previous is None and self.opening_deposit > 0.0:
            self._deposits[time.year] = self.opening_deposit
        for year in range(since.year, time.year + 1):
            for month in QUARTER_MONTHS:
                if since < pd.Timestamp(year, month, 1) <= time and self._previous is not None:
                    self._quarter_values[year * 10 + month] = prior_equity
            due = pd.Timestamp(year, self.rules.payment_month, self.rules.payment_day)
            if since < due <= time and self._previous is not None:
                tax = self._tax_for(year - 1)
                if year - 1 in self.rules.years:
                    self.tax_paid[year - 1] = tax
                if self.deduct_tax:
                    net -= tax
        for day, amount in self.contributions.items():
            if since < day <= time:
                net += amount
                self._deposits[day.year] = self._deposits.get(day.year, 0.0) + amount
        self._previous = time
        return net

    def accrued_tax(self) -> float:
        """Tax for the latest year that has not fallen due when the run ends."""
        if self._previous is None:
            return 0.0
        return sum(self._tax_for(year) for year in range(self._previous.year - 1, self._previous.year + 1) if year in self.rules.years and year not in self.tax_paid)
