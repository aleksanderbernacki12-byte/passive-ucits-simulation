"""Uncertainty and selection-bias measures. These describe evidence and do not prove an edge."""

import math
from statistics import NormalDist

import numpy as np
from numpy.typing import NDArray

EULER_MASCHERONI = 0.5772156649
NORMAL = NormalDist()
MONTHS_PER_YEAR = 12.0


def probabilistic_sharpe_ratio(sharpe: float, hurdle: float, observations: int, skewness: float, kurtosis: float) -> float:
    """Chance that the true Sharpe exceeds the hurdle. Sharpe and hurdle are per period, not annual."""
    denominator = math.sqrt(1.0 - skewness * sharpe + (kurtosis - 1.0) / 4.0 * sharpe**2)
    return NORMAL.cdf((sharpe - hurdle) * math.sqrt(observations - 1.0) / denominator)


def expected_maximum_sharpe(trials: int, trial_sharpe_variance: float) -> float:
    """The Sharpe the best of `trials` skill-free attempts would be expected to reach."""
    if trials <= 1:
        return 0.0
    first = NORMAL.inv_cdf(1.0 - 1.0 / trials)
    second = NORMAL.inv_cdf(1.0 - 1.0 / (trials * math.e))
    return math.sqrt(trial_sharpe_variance) * ((1.0 - EULER_MASCHERONI) * first + EULER_MASCHERONI * second)


def deflated_sharpe_ratio(
    sharpe: float, observations: int, skewness: float, kurtosis: float, trials: int, trial_sharpe_variance: float
) -> float:
    """Bailey and Lopez de Prado (2014): probabilistic Sharpe against the best-of-trials hurdle."""
    hurdle = expected_maximum_sharpe(trials, trial_sharpe_variance)
    return probabilistic_sharpe_ratio(sharpe, hurdle, observations, skewness, kurtosis)


def block_bootstrap_sharpe_interval(
    monthly_returns: NDArray[np.float64],
    block_months: int = 12,
    samples: int = 2_000,
    seed: int = 7,
    confidence: float = 0.90,
) -> tuple[float, float]:
    """Annualised Sharpe interval that resamples blocks, which keeps short-run dependence."""
    rng = np.random.default_rng(seed)
    count = len(monthly_returns)
    blocks = count // block_months + 1
    sharpes = np.empty(samples)
    for sample in range(samples):
        starts = rng.integers(0, count, blocks)
        rows = ((starts[:, None] + np.arange(block_months)) % count).ravel()[:count]
        drawn = monthly_returns[rows]
        deviation = float(drawn.std(ddof=1))
        sharpes[sample] = float(drawn.mean()) / deviation * math.sqrt(MONTHS_PER_YEAR) if deviation > 0.0 else 0.0
    tail = (1.0 - confidence) / 2.0
    return float(np.quantile(sharpes, tail)), float(np.quantile(sharpes, 1.0 - tail))


def block_bootstrap_sharpe_difference(
    first: NDArray[np.float64],
    second: NDArray[np.float64],
    block_months: int = 12,
    samples: int = 2_000,
    seed: int = 7,
    confidence: float = 0.90,
) -> tuple[float, float]:
    """Interval for the annualised Sharpe of `first` minus `second`, drawing the same months for both."""
    rng = np.random.default_rng(seed)
    count = len(first)
    blocks = count // block_months + 1
    differences = np.empty(samples)
    for sample in range(samples):
        starts = rng.integers(0, count, blocks)
        rows = ((starts[:, None] + np.arange(block_months)) % count).ravel()[:count]
        one, two = first[rows], second[rows]
        differences[sample] = (float(one.mean()) / float(one.std(ddof=1)) - float(two.mean()) / float(two.std(ddof=1))) * math.sqrt(MONTHS_PER_YEAR)
    tail = (1.0 - confidence) / 2.0
    return float(np.quantile(differences, tail)), float(np.quantile(differences, 1.0 - tail))
