"""E13 feasibility: universe records, coverage sampling, power and research ranking. Holds no price and no return."""

import hashlib
import math
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import pandas as pd

CLASSES = (
    "conventional_pro_rata",
    "partial_stake_first_listing",
    "split_off_exchange",
    "reverse_morris_trust",
    "carve_out_then_distribution",
    "stake_in_listed_company",
    "corporate_reorganization",
    "non_tradable_or_otc",
    "non_us_primary_listing",
    "partnership_or_other_instrument",
)
EXIT_FORMS = ("25", "25-NSE", "15-12B", "15-12G", "15-15D")
PERIODIC_FORMS = ("10-K", "10-Q", "20-F")
LAST_REPORT_GRACE_DAYS = 120
ACQUIRED_WINDOW_DAYS = 45
START_EARLY_DAYS = 45
START_LATE_DAYS = 15
END_TOLERANCE_DAYS = 15
LISTED_SNAPSHOT_GRACE_DAYS = 30
T_LIMIT = 2.0
POWER_80_Z = 0.8416
COVERED = "covered"


def validate_universe(rows: Sequence[Mapping[str, Any]]) -> None:
    """Primary means one economic transaction type, so nothing else can be marked primary to add sample."""
    seen: set[str] = set()
    for row in rows:
        if row["id"] in seen:
            raise ValueError(f"{row['id']} listed twice")
        seen.add(str(row["id"]))
        if row["class"] not in CLASSES:
            raise ValueError(f"unknown class {row['class']}")
        if row["primary"] and row["class"] != "conventional_pro_rata":
            raise ValueError(f"{row['id']} is primary but not a conventional pro-rata spin-off")
        if not str(row["reason"]).strip():
            raise ValueError(f"{row['id']} has no reason")


def assign_status(filings: pd.DataFrame, day: pd.Timestamp) -> tuple[str, pd.Timestamp | None]:
    """Outcome class from SEC filings only, so a vendor's list cannot decide which company counts as a survivor."""
    after = filings[filings["filed"] > day]
    exits = after[after["form"].isin(EXIT_FORMS)]
    first_exit = None if exits.empty else pd.Timestamp(exits["filed"].min())
    reports = after[after["form"] == "8-K"]
    bankrupt = reports["items"].str.contains("1.03", regex=False).any()
    if first_exit is None:
        return ("bankrupt", None) if bankrupt else ("listed", None)
    later = after[
        after["form"].isin(PERIODIC_FORMS) & (after["filed"] > first_exit + pd.Timedelta(days=LAST_REPORT_GRACE_DAYS))
    ]
    if len(later) and not bankrupt:
        return "listed", None
    if bankrupt:
        return "bankrupt", first_exit
    window = pd.Timedelta(days=ACQUIRED_WINDOW_DAYS)
    near = reports[(reports["filed"] >= first_exit - window) & (reports["filed"] <= first_exit + window)]
    if near["items"].str.contains("2.01", regex=False).any() or near["items"].str.contains("5.01", regex=False).any():
        return "acquired", first_exit
    return "delisted_other", first_exit


def _sample_key(seed: str, identifier: str) -> str:
    return hashlib.sha256(f"{seed}:{identifier}".encode()).hexdigest()


def stratified_sample(rows: Sequence[Mapping[str, Any]], seed: str, per_stratum: int) -> list[str]:
    """Hash order, so the pick follows from the seed and the identifiers, with no way to see or steer it by result."""
    strata = sorted({stratum for row in rows for stratum in row["strata"]})
    chosen: set[str] = set()
    for stratum in strata:
        members = sorted(
            (str(row["id"]) for row in rows if stratum in row["strata"]), key=lambda value: _sample_key(seed, value)
        )
        chosen.update(members[:per_stratum])
    return sorted(chosen, key=lambda value: _sample_key(seed, value))


def match_listing(
    listing: pd.DataFrame, symbols: Sequence[str], day: pd.Timestamp, exit_day: pd.Timestamp | None
) -> dict[str, Any]:
    """Symbols are tried in a fixed order and an alias is reported as one, so no instrument is swapped in silently."""
    snapshot_end = pd.to_datetime(listing["endDate"], errors="coerce").max()
    worst = "missing"
    for position, symbol in enumerate(symbols):
        rows = listing[listing["ticker"].str.upper() == symbol.upper()]
        for _, row in rows.iterrows():
            start, end = pd.to_datetime(row["startDate"], errors="coerce"), pd.to_datetime(row["endDate"], errors="coerce")
            if pd.isna(start) or pd.isna(end):
                continue
            if start < day - pd.Timedelta(days=START_EARLY_DAYS):
                worst = "reused_symbol_only" if worst == "missing" else worst
                continue
            if start > day + pd.Timedelta(days=START_LATE_DAYS):
                worst = "starts_late"
                continue
            needed = (
                snapshot_end - pd.Timedelta(days=LISTED_SNAPSHOT_GRACE_DAYS)
                if exit_day is None
                else exit_day - pd.Timedelta(days=END_TOLERANCE_DAYS)
            )
            if end < needed:
                worst = "ends_early"
                continue
            return {
                "verdict": COVERED,
                "symbol": symbol,
                "alias_used": position > 0,
                "start": f"{start:%Y-%m-%d}",
                "end": f"{end:%Y-%m-%d}",
                "exchange": str(row["exchange"]),
                "asset_type": str(row["assetType"]),
            }
    return {"verdict": worst, "symbol": None, "alias_used": False}


def evaluate_listing_gate(
    rows: Sequence[Mapping[str, Any]], overall_limit: float, exited_limit: float, gap_limit: float
) -> dict[str, Any]:
    def share(group: Sequence[Mapping[str, Any]]) -> float | None:
        return sum(row["verdict"] == COVERED for row in group) / len(group) if group else None

    listed = [row for row in rows if row["status"] == "listed"]
    exited = [row for row in rows if row["status"] != "listed"]
    overall, listed_share, exited_share = share(rows), share(listed), share(exited)
    gap = None if listed_share is None or exited_share is None else listed_share - exited_share
    passed = (
        overall is not None
        and exited_share is not None
        and gap is not None
        and overall >= overall_limit
        and exited_share >= exited_limit
        and gap <= gap_limit
    )
    return {
        "events": len(rows),
        "overall": overall,
        "listed": listed_share,
        "exited": exited_share,
        "exited_events": len(exited),
        "survivor_gap": gap,
        "passed": passed,
    }


def capture_recapture(first_list: int, second_list: int, both: int) -> float:
    """Lincoln-Petersen. Biased low when both lists favour the same large companies, so it is a floor, not an estimate."""
    if both <= 0:
        raise ValueError("the lists have no overlap")
    return first_list * second_list / both


def overlap_share(first: pd.Timestamp, second: pd.Timestamp, hold_days: int) -> float:
    return max(0.0, 1.0 - abs((second - first).days) / hold_days)


def _correlations(
    days: Sequence[pd.Timestamp], parents: Sequence[str], hold_days: int, market: float, same_parent: float
) -> np.ndarray:
    count = len(days)
    matrix = np.eye(count)
    for i in range(count):
        for j in range(i + 1, count):
            shared = overlap_share(days[i], days[j], hold_days)
            value = market * shared + (same_parent * shared if parents[i] == parents[j] else 0.0)
            matrix[i, j] = matrix[j, i] = min(value, 0.95)
    return matrix


def effective_events(
    days: Sequence[pd.Timestamp], parents: Sequence[str], hold_days: int, market: float, same_parent: float
) -> float:
    """Dependence is scaled by how long two holdings overlap, using real event dates instead of a guessed cluster size."""
    matrix = _correlations(days, parents, hold_days, market, same_parent)
    count = len(days)
    return float(count * count / matrix.sum())


def _normal_cdf(value: float) -> float:
    return 0.5 * (1.0 + math.erf(value / math.sqrt(2.0)))


def net_power(gross_effect: float, cost: float, effective: float, event_sd: float) -> float:
    """Chance of showing an excess above cost, not only above zero, which is what makes an edge tradable."""
    return _normal_cdf((gross_effect - cost) / (event_sd / math.sqrt(effective)) - T_LIMIT)


def falsifiable_effect(effective: float, event_sd: float) -> float:
    """Smallest net effect a null result rules out four times in five: below this, a negative result says nothing."""
    return (T_LIMIT + POWER_80_Z) * event_sd / math.sqrt(effective)


def heavy_tail_study(
    days: Sequence[pd.Timestamp],
    parents: Sequence[str],
    event_sd: float,
    gross_effect: float,
    cost: float,
    hold_days: int,
    market: float,
    same_parent: float,
    generator: np.random.Generator,
    runs: int,
) -> dict[str, float]:
    """Synthetic lognormal outcomes, never real ones, to see how skew and winners change the test."""
    count = len(days)
    matrix = _correlations(days, parents, hold_days, market, same_parent)
    values, vectors = np.linalg.eigh(matrix)
    root = vectors * np.sqrt(np.clip(values, 0.0, None))
    sigma = math.sqrt(math.log(1.0 + event_sd**2))
    latent = generator.standard_normal((runs, count)) @ root.T
    outcomes = np.exp(sigma * latent - 0.5 * sigma**2) - 1.0 + gross_effect - cost
    means = outcomes.mean(axis=1)
    sds = outcomes.std(axis=1, ddof=1)
    design = float(matrix.sum() / count)
    plain_t = means / (sds / math.sqrt(count))
    adjusted_t = means / (sds * math.sqrt(design / count))
    ordered = np.sort(outcomes, axis=1)
    top_three = ordered[:, -3:].sum(axis=1)
    positive = means > 0
    shares = top_three[positive] / (means[positive] * count) if positive.any() else np.array([0.0])
    without_top = ordered[:, :-3]
    without_mean = without_top.mean(axis=1)
    without_t = without_mean / (without_top.std(axis=1, ddof=1) * math.sqrt(design / (count - 3)))
    significant = adjusted_t >= T_LIMIT
    return {
        "reject_rate": float(significant.mean()),
        "false_positive": float(significant.mean()) if gross_effect == cost else float("nan"),
        "false_positive_ignoring_dependence": float((plain_t >= T_LIMIT).mean()) if gross_effect == cost else float("nan"),
        "ci_half_width": float(1.96 * np.median(sds) * math.sqrt(design / count)),
        "median_of_means": float(np.median(means)),
        "top_three_share_of_positive_mean": float(np.median(shares)),
        "share_of_significant_lost_without_top_three": (
            float((without_t[significant] < T_LIMIT).mean()) if significant.any() else float("nan")
        ),
        "median_event_outcome": float(np.median(outcomes)),
        "design_effect": design,
    }


def resolution_probability(
    effect_low: float,
    effect_high: float,
    prior_low: float,
    prior_high: float,
    events: float,
    event_sd: float,
    cost: float,
    worthwhile: float,
    generator: np.random.Generator,
    draws: int,
) -> dict[str, float]:
    """A clear answer means the 95 % interval clears cost, or lies wholly below cost plus a net gain worth trading for."""
    prior = generator.uniform(prior_low, prior_high, draws) if prior_high > 0 else np.zeros(draws)
    real = generator.random(draws) < prior
    truth = np.where(real, generator.uniform(effect_low, effect_high, draws), 0.0)
    error = event_sd / math.sqrt(events)
    estimate = truth + generator.standard_normal(draws) * error
    edge = estimate - T_LIMIT * error > cost
    no_edge = estimate + T_LIMIT * error < cost + worthwhile
    return {"edge": float(edge.mean()), "no_edge": float(no_edge.mean()), "resolved": float((edge | no_edge).mean())}


def rank_candidates(
    rows: Sequence[Mapping[str, Any]], generator: np.random.Generator, draws: int
) -> dict[str, dict[str, float]]:
    """Expected tradable answers per research hour. Every input is a range, so ranking shows how far it depends on them."""
    scores = np.zeros((draws, len(rows)))
    for position, row in enumerate(rows):
        effect = generator.uniform(row["effect_low"], row["effect_high"], draws)
        prior = generator.uniform(row["prior_low"], row["prior_high"], draws)
        data = generator.uniform(row["data_low"], row["data_high"], draws)
        hours = generator.uniform(row["hours_low"], row["hours_high"], draws)
        distance = (effect - row["cost"]) / (row["sd"] / math.sqrt(row["events"])) - T_LIMIT
        power = 0.5 * (1.0 + np.vectorize(math.erf)(distance / math.sqrt(2.0)))
        net = np.clip(effect - row["cost"], 0.0, None)
        scores[:, position] = data * prior * power * net * row.get("turns_per_year", 1.0) / hours
    first = scores.argmax(axis=1)
    return {
        str(row["id"]): {
            "share_first": float((first == position).mean()) if row["data_high"] > 0 else 0.0,
            "median_score_per_100_hours": float(np.median(scores[:, position]) * 100.0),
            "low_score_per_100_hours": float(np.quantile(scores[:, position], 0.1) * 100.0),
            "high_score_per_100_hours": float(np.quantile(scores[:, position], 0.9) * 100.0),
        }
        for position, row in enumerate(rows)
    }


def series_continuity(sessions: pd.DatetimeIndex, calendar: pd.DatetimeIndex, day: pd.Timestamp) -> dict[str, Any]:
    """Dates from the distribution to the series end against a market calendar. Holds no prices."""
    held = sessions[sessions >= day]
    if len(held) == 0:
        return {"sessions": 0, "share": 0.0, "first": None, "last": None}
    expected = calendar[(calendar >= held.min()) & (calendar <= held.max())]
    return {
        "sessions": len(held),
        "share": len(held) / len(expected) if len(expected) else 0.0,
        "first": f"{held.min():%Y-%m-%d}",
        "last": f"{held.max():%Y-%m-%d}",
    }


def required_series_guard(retired_digest: str, current_digest: str) -> bool:
    """Series calls need a credential that differs from the exposed one."""
    return bool(retired_digest) and retired_digest != current_digest
