"""ISK flat-rate tax: 30 % of a notional income set by the government rate of the previous November."""

from dataclasses import dataclass, field

import pandas as pd

TAX_RATE = 0.30
FLOOR = 0.0125
MARKUP_FROM_2016 = 0.0075
MARKUP_FROM_2018 = 0.01

# Published 30 November rates by year. Other years fall back on the Riksbank 10-year yield.
OFFICIAL_GOVERNMENT_RATE = {
    2016: 0.0027,
    2017: 0.0049,
    2018: 0.0051,
    2021: 0.0023,
    2023: 0.0262,
    2024: 0.0196,
    2025: 0.0255,
}


@dataclass(frozen=True)
class IskTax:
    """Effective tax per income year, and any tax-free capital that year."""

    rates: dict[int, float]
    free_amounts: dict[int, float] = field(default_factory=dict)


def schablon_rate(year: int, government_rate: float) -> float:
    """Effective tax on the capital base for an income year."""
    if year < 2016:
        return TAX_RATE * government_rate
    markup = MARKUP_FROM_2016 if year < 2018 else MARKUP_FROM_2018
    return TAX_RATE * max(government_rate + markup, FLOOR)


def isk_rates(yields: pd.Series, years: list[int]) -> dict[int, float]:
    """The rate for a year uses only data up to 30 November of the year before."""
    rates: dict[int, float] = {}
    for year in years:
        prior = year - 1
        if prior in OFFICIAL_GOVERNMENT_RATE:
            rates[year] = schablon_rate(year, OFFICIAL_GOVERNMENT_RATE[prior])
            continue
        known = yields.loc[pd.Timestamp(prior, 1, 1) : pd.Timestamp(prior, 11, 30)].dropna()
        if known.empty:
            raise ValueError(f"no government rate for income year {year}")
        rates[year] = schablon_rate(year, float(known.iloc[-1]))
    return rates
