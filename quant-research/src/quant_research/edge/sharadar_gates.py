"""E12-G3, E14-G1, E15-G1: identity, data checks C1-C3 and placebo power P1. Pure functions, no file or network access.

Frozen protocol: config/sharadar_gates.toml and docs/SHARADAR_GATES_PREREGISTRATION.md, with the pre-data amendments in
docs/E12_E14_E15_GATE_READINESS.md. Nothing here computes a return for a signal event: signal events only supply entry
days, holding lengths and matching cells for placebo portfolios. Placebo dispersion is the null distribution of a portfolio
built the same way without skill, not the residual volatility of the untested strategy."""

import hashlib
import re
from collections.abc import Sequence
from dataclasses import dataclass
from statistics import NormalDist

import numpy as np
import pandas as pd

COMMON_CATEGORIES = ("Domestic Common Stock", "Domestic Common Stock Primary Class", "Domestic Common Stock Secondary Class")
SIZE_GROUPS = 5
SIZE_WINDOW = 21


def seeded_rng(seed: str, label: str) -> np.random.Generator:
    digest = hashlib.sha256(f"{seed}|{label}".encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "big"))


def cik_from_secfilings(url: str) -> str | None:
    match = re.search(r"CIK=0*(\d+)", url or "")
    return match.group(1) if match else None


def security_master(tickers: pd.DataFrame, categories: Sequence[str] = COMMON_CATEGORIES) -> pd.DataFrame:
    """One row per Sharadar security with CIK, validity window, delisting flag and two-digit SIC."""
    frame = tickers[(tickers["table"] == "SEP") & tickers["category"].isin(categories)].copy()
    frame["cik"] = frame["secfilings"].map(cik_from_secfilings)
    frame["first"] = pd.to_datetime(frame["firstpricedate"], errors="coerce")
    frame["last"] = pd.to_datetime(frame["lastpricedate"], errors="coerce")
    frame["delisted"] = frame["isdelisted"].astype(str).str.upper().eq("Y")
    frame["sic2"] = pd.to_numeric(frame["siccode"], errors="coerce").floordiv(100)
    frame["primary"] = frame["category"].str.contains("Primary")
    frame = frame.dropna(subset=["cik", "first", "last"])
    return frame[["permaticker", "ticker", "cik", "first", "last", "delisted", "sic2", "primary"]].reset_index(drop=True)


def link_events(events: pd.DataFrame, master: pd.DataFrame) -> pd.DataFrame:
    """Link (cik, day) to the security valid that day; ties go to the primary class, then the earliest listing.

    Adds ticker, permaticker, delisted, sic2 and link in {'linked', 'ambiguous', 'unlinked'}; tickers alone never link."""
    candidates = events.reset_index().merge(master, on="cik", how="left")
    valid = candidates[(candidates["first"] <= candidates["day"]) & (candidates["last"] >= candidates["day"])]
    counts = valid.groupby("index").size()
    chosen = valid.sort_values(["index", "primary", "first", "permaticker"], ascending=[True, False, True, True]).drop_duplicates("index")
    out = events.copy()
    for column in ("ticker", "permaticker", "delisted", "sic2"):
        out[column] = chosen.set_index("index")[column].reindex(out.index)
    out["link"] = np.where(out.index.isin(counts.index), np.where(counts.reindex(out.index).fillna(0) > 1, "ambiguous", "linked"), "unlinked")
    return out


def entry_sessions(signals: pd.Series, calendar: pd.DatetimeIndex, *, intraday: bool) -> pd.Series:
    """Entry session for each signal.

    intraday=False: the first session after the signal date (E12, filing date known only by day).
    intraday=True: signals are naive New York local times; before 09:30 on a session day enter that day's open, else the next session."""
    days = pd.DatetimeIndex(calendar).sort_values()
    stamps = pd.to_datetime(signals)
    dates = pd.DatetimeIndex(stamps.dt.normalize())
    if intraday:
        before_open = ((stamps.dt.hour * 60 + stamps.dt.minute) < 9 * 60 + 30).to_numpy()
        positions = np.where(before_open, days.searchsorted(dates, side="left"), days.searchsorted(dates, side="right"))
    else:
        positions = days.searchsorted(dates, side="right")
    result = pd.Series(pd.NaT, index=signals.index, dtype="datetime64[ns]")
    inside = positions < len(days)
    result[inside] = days[positions[inside]]
    return result


def drop_repeats(events: pd.DataFrame, calendar: pd.DatetimeIndex, key: str, sessions: int) -> pd.DataFrame:
    """Keep the first event per key; later events within `sessions` sessions of the kept one are dropped."""
    index = {day: number for number, day in enumerate(pd.DatetimeIndex(calendar).sort_values())}
    kept: list[object] = []
    last_kept: dict[str, int] = {}
    ordered = events.sort_values("entry", kind="stable")
    for row_index, entry, value in zip(ordered.index, ordered["entry"], ordered[key], strict=True):
        position = index.get(entry)
        if position is None:
            continue
        previous = last_kept.get(str(value))
        if previous is None or position - previous >= sessions:
            kept.append(row_index)
            last_kept[str(value)] = position
    return events.loc[kept]


@dataclass(frozen=True)
class Coverage:
    events_total: int
    linked_share: float
    ambiguous_share: float
    entry_share_active: float
    entry_share_delisted: float
    gap_pp: float


def coverage(linked: pd.DataFrame, has_price: pd.Series) -> Coverage:
    """C1: share of all events linked and priced on the entry day; entry-day price share among linked events by
    later-delisted status. `has_price` is aligned to `linked` and False for unlinked events."""
    total = len(linked)
    usable = linked["link"] != "unlinked"
    priced = has_price.reindex(linked.index).fillna(False).astype(bool)
    delisted = linked["delisted"].fillna(False).astype(bool)
    active = priced[usable & ~delisted]
    gone = priced[usable & delisted]
    share_active = float(active.mean()) if len(active) else 0.0
    share_gone = float(gone.mean()) if len(gone) else 0.0
    return Coverage(total, float((priced & usable).sum()) / total if total else 0.0,
                    float((linked["link"] == "ambiguous").mean()) if total else 0.0, share_active, share_gone,
                    100.0 * (share_active - share_gone))


def priced_on_entry(panel: "Panel", tickers: pd.Series, entries: pd.Series) -> pd.Series:
    column = {ticker: number for number, ticker in enumerate(panel.tickers)}
    out = pd.Series(False, index=tickers.index)
    for row_index, ticker, entry in zip(tickers.index, tickers, entries, strict=True):
        if ticker not in column or pd.isna(entry):
            continue
        day = int(panel.days.searchsorted(entry))
        if day < len(panel.days) and panel.days[day] == entry:
            out[row_index] = bool(np.isfinite(panel.open_to_close[day, column[ticker]]))
    return out


def split_consistent(close_before: float, unadjusted_before: float, close_after: float, unadjusted_after: float,
                     ratio: float, tolerance: float) -> bool:
    """C2 split: the split-adjustment factor jumps by the split ratio across the split day (either orientation)."""
    if min(close_before, unadjusted_before, close_after, unadjusted_after, ratio) <= 0.0:
        return False
    jump = (close_before / unadjusted_before) / (close_after / unadjusted_after)
    return any(abs(jump / target - 1.0) <= tolerance for target in (ratio, 1.0 / ratio))


def distribution_consistent(adjusted_before: float, close_before: float, adjusted_after: float, close_after: float,
                            amount: float, tolerance: float) -> bool:
    """C2 dividend or spin-off: the total-return factor changes by 1 - amount / previous close across the ex-day."""
    if min(adjusted_before, close_before, adjusted_after, close_after) <= 0.0 or amount < 0.0 or amount >= close_before:
        return False
    jump = (adjusted_before / close_before) / (adjusted_after / close_after)
    expected = 1.0 - amount / close_before
    return abs(jump / expected - 1.0) <= tolerance


def last_price_near_delisting(last_price_day: pd.Timestamp, delisting_day: pd.Timestamp, calendar: pd.DatetimeIndex, sessions: int) -> bool:
    """C3: the last close lies within `sessions` sessions before or on the delisting day."""
    days = pd.DatetimeIndex(calendar).sort_values()
    if pd.isna(last_price_day) or pd.isna(delisting_day) or last_price_day > delisting_day:
        return False
    gap = days.searchsorted(delisting_day, side="right") - days.searchsorted(last_price_day, side="right")
    return int(gap) <= sessions


@dataclass(frozen=True)
class Panel:
    """Dense daily panel for the universe: close-to-close and open-to-close returns, size group, SIC group."""
    days: pd.DatetimeIndex
    tickers: pd.Index
    close_to_close: np.ndarray
    open_to_close: np.ndarray
    size_group: np.ndarray
    sic2: np.ndarray
    last_index: np.ndarray


def build_panel(prices: pd.DataFrame, sic2: pd.Series, research_end: pd.Timestamp) -> Panel:
    """prices: ticker, date, open, close, closeadj, closeunadj, volume. Rows after research_end are dropped first.

    Size group: quintile of the trailing 21-session median dollar volume (closeunadj x volume), the day before use."""
    frame = prices[pd.to_datetime(prices["date"]) <= research_end]
    dates = pd.to_datetime(frame["date"])
    days = pd.DatetimeIndex(sorted(dates.unique()))
    tickers = pd.Index(sorted(frame["ticker"].astype(str).unique()))
    rows = days.get_indexer(pd.DatetimeIndex(dates))
    columns = tickers.get_indexer(pd.Index(frame["ticker"].astype(str)))

    def matrix(name: str) -> np.ndarray:
        values = np.full((len(days), len(tickers)), np.nan, dtype=np.float32)
        values[rows, columns] = frame[name].to_numpy(dtype=np.float32)
        return values

    adjusted = matrix("closeadj")
    close_to_close = np.full_like(adjusted, np.nan)
    close_to_close[1:] = adjusted[1:] / adjusted[:-1] - 1.0
    close = matrix("close")
    with np.errstate(invalid="ignore", divide="ignore"):
        open_to_close = close / matrix("open") - 1.0
    dollars = pd.DataFrame(matrix("closeunadj") * matrix("volume"), index=days, columns=tickers)
    del close
    dollars = dollars.rolling(SIZE_WINDOW, min_periods=SIZE_WINDOW).median()
    ranks = dollars.rank(axis=1, pct=True).to_numpy()
    with np.errstate(invalid="ignore"):
        size_group = np.where(np.isnan(ranks), -1, np.minimum(np.floor(ranks * SIZE_GROUPS - 1e-12), SIZE_GROUPS - 1))
    present = ~np.isnan(adjusted)
    last_index = np.where(present.any(axis=0), len(days) - 1 - np.argmax(present[::-1], axis=0), -1)
    sic = sic2.reindex(tickers).fillna(-1).astype(int).to_numpy()
    return Panel(days, tickers, close_to_close, open_to_close, size_group.astype(np.int16), sic, last_index.astype(np.int64))


@dataclass(frozen=True)
class Positions:
    security: np.ndarray
    start: np.ndarray
    end: np.ndarray


def positions_for(panel: Panel, tickers: Sequence[str], entries: Sequence[pd.Timestamp], holding: int) -> Positions:
    """Positions held from the entry session for `holding` sessions, cut at the security's last price."""
    column = {ticker: number for number, ticker in enumerate(panel.tickers)}
    security, start, end = [], [], []
    for ticker, entry in zip(tickers, entries, strict=True):
        if ticker not in column or pd.isna(entry):
            continue
        day = int(panel.days.searchsorted(entry))
        if day >= len(panel.days) or panel.days[day] != entry:
            continue
        sec = column[ticker]
        stop = min(day + holding - 1, int(panel.last_index[sec]))
        if stop >= day:
            security.append(sec)
            start.append(day)
            end.append(stop)
    return Positions(np.array(security, dtype=np.int64), np.array(start, dtype=np.int64), np.array(end, dtype=np.int64))


def daily_portfolio(panel: Panel, positions: Positions) -> tuple[np.ndarray, np.ndarray]:
    """Equal-weight daily return of all open positions and the number open each day; entry day uses open-to-close."""
    lengths = positions.end - positions.start + 1
    if lengths.size == 0:
        return np.full(len(panel.days), np.nan), np.zeros(len(panel.days))
    offsets = np.arange(lengths.sum()) - np.repeat(np.cumsum(lengths) - lengths, lengths)
    days = np.repeat(positions.start, lengths) + offsets
    securities = np.repeat(positions.security, lengths)
    values = np.where(offsets == 0, panel.open_to_close[days, securities], panel.close_to_close[days, securities])
    values = np.nan_to_num(values, nan=0.0)
    total = np.bincount(days, weights=values, minlength=len(panel.days))
    count = np.bincount(days, minlength=len(panel.days)).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(count > 0, total / count, np.nan), count


def monthly_returns(days: pd.DatetimeIndex, daily: np.ndarray) -> pd.Series:
    series = pd.Series(daily, index=days).dropna()
    months = pd.DatetimeIndex(series.index).to_period("M")
    return series.groupby(months).apply(lambda values: float(np.prod(1.0 + values.to_numpy()) - 1.0))


def residual_sigma(portfolio: pd.Series, factors: pd.DataFrame) -> tuple[float, np.ndarray]:
    """Monthly Carhart residual standard deviation (degrees of freedom corrected) and the residual series."""
    joined = pd.concat([portfolio.rename("portfolio"), factors], axis=1, join="inner").dropna()
    excess = joined["portfolio"].to_numpy() - joined["RF"].to_numpy()
    design = np.column_stack([np.ones(len(joined)), joined[["Mkt-RF", "SMB", "HML", "Mom"]].to_numpy()])
    coefficients, *_ = np.linalg.lstsq(design, excess, rcond=None)
    residuals = excess - design @ coefficients
    dof = max(len(residuals) - design.shape[1], 1)
    return float(np.sqrt(residuals @ residuals / dof)), residuals


def block_bootstrap_upper(residuals: np.ndarray, rng: np.random.Generator, block: int, draws: int, quantile: float) -> float:
    """Moving-block bootstrap of the residual standard deviation; returns the requested upper quantile."""
    size = len(residuals)
    if size < block:
        return float("nan")
    starts = rng.integers(0, size - block + 1, size=(draws, int(np.ceil(size / block))))
    picks = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(draws, -1)[:, :size]
    sample = residuals[picks]
    return float(np.quantile(sample.std(axis=1, ddof=1), quantile))


def autocorrelation(residuals: np.ndarray) -> float:
    if len(residuals) < 3:
        return float("nan")
    return float(np.corrcoef(residuals[:-1], residuals[1:])[0, 1])


def total_z(alpha_two_sided: float, power: float) -> float:
    normal = NormalDist()
    return normal.inv_cdf(1.0 - alpha_two_sided / 2.0) + normal.inv_cdf(power)


def mde_annual(sigma_monthly: float, months: int, z: float) -> float:
    return z * sigma_monthly * 12.0 / float(np.sqrt(months))


def excluded_mask(panel: Panel, signal_columns: np.ndarray, signal_days: np.ndarray, day: int, window_days: int) -> np.ndarray:
    """Securities with any signal within +-window_days calendar days of `day` are not eligible placebos."""
    mask = np.zeros(len(panel.tickers), dtype=bool)
    if signal_columns.size == 0:
        return mask
    when = panel.days[day]
    times = panel.days[signal_days]
    near = np.abs((times - when).days) <= window_days
    mask[signal_columns[near]] = True
    return mask


@dataclass(frozen=True)
class Cells:
    """For each signal position, the eligible placebo securities, stored flat with offsets."""
    flat: np.ndarray
    offsets: np.ndarray
    lengths: np.ndarray
    fallback: int


def prepare_cells(panel: Panel, signal: Positions, window_days: int) -> Cells:
    """Eligible: priced on the entry day, size group known the day before, no signal within +-window_days, same size
    group (day before entry) and SIC group; same size group only when that cell is empty (counted as fallback)."""
    by_day: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    chunks: list[np.ndarray] = []
    fallback = 0
    for sec, day in zip(signal.security, signal.start, strict=True):
        day = int(day)
        if day == 0:
            chunks.append(np.empty(0, dtype=np.int64))
            continue
        if day not in by_day:
            alive = np.isfinite(panel.open_to_close[day])
            eligible = alive & (panel.size_group[day - 1] >= 0) & ~excluded_mask(panel, signal.security, signal.start, day, window_days)
            columns = np.flatnonzero(eligible)
            by_day[day] = (columns, panel.size_group[day - 1][columns], panel.sic2[columns])
        columns, sizes, sics = by_day[day]
        same_size = sizes == panel.size_group[day - 1][sec]
        cell = columns[same_size & (sics == panel.sic2[sec])]
        if cell.size == 0:
            cell = columns[same_size]
            fallback += int(cell.size > 0)
        chunks.append(cell.astype(np.int64))
    lengths = np.array([chunk.size for chunk in chunks], dtype=np.int64)
    offsets = np.concatenate([[0], np.cumsum(lengths)[:-1]]).astype(np.int64) if lengths.size else np.empty(0, dtype=np.int64)
    flat = np.concatenate(chunks) if chunks else np.empty(0, dtype=np.int64)
    return Cells(flat, offsets, lengths, fallback)


def draw_from_cells(panel: Panel, signal: Positions, cells: Cells, rng: np.random.Generator, holding: int) -> Positions:
    matched = cells.lengths > 0
    picks = cells.flat[cells.offsets[matched] + np.floor(rng.random(int(matched.sum())) * cells.lengths[matched]).astype(np.int64)]
    starts = signal.start[matched]
    ends = np.minimum(starts + holding - 1, panel.last_index[picks])
    keep = ends >= starts
    return Positions(picks[keep], starts[keep], ends[keep])


@dataclass(frozen=True)
class PowerResult:
    sigma: np.ndarray
    upper80: np.ndarray
    autocorrelation: np.ndarray
    months_with_positions: int
    mean_positions_per_month: float
    unmatched_share: float
    fallback_share: float


def placebo_power(panel: Panel, signal: Positions, factors: pd.DataFrame, *, portfolios: int, seed: str, label: str,
                  window_days: int, holding: int, block: int, draws: int) -> PowerResult:
    rng = seeded_rng(seed, label)
    sigma, upper, rho = [], [], []
    _, signal_count = daily_portfolio(panel, signal)
    months_with_positions = int(pd.Series(signal_count > 0, index=panel.days).groupby(panel.days.to_period("M")).any().sum())
    monthly_count = pd.Series(signal_count, index=panel.days).groupby(panel.days.to_period("M")).mean()
    cells = prepare_cells(panel, signal, window_days)
    unmatched_total = int((cells.lengths == 0).sum()) * portfolios
    for _ in range(portfolios):
        daily, _ = daily_portfolio(panel, draw_from_cells(panel, signal, cells, rng, holding))
        value, residuals = residual_sigma(monthly_returns(panel.days, daily), factors)
        sigma.append(value)
        upper.append(block_bootstrap_upper(residuals, rng, block, draws, 0.80))
        rho.append(autocorrelation(residuals))
    attempts = max(portfolios * len(signal.security), 1)
    return PowerResult(np.array(sigma), np.array(upper), np.array(rho), months_with_positions,
                       float(monthly_count[monthly_count > 0].mean()) if (monthly_count > 0).any() else 0.0, unmatched_total / attempts,
                       cells.fallback / max(len(signal.security), 1))


def parse_french_monthly(text: str, columns: Sequence[str]) -> pd.DataFrame:
    """Monthly rows (YYYYMM, percent) of a Ken French CSV; stops at the first non-monthly block."""
    rows = []
    started = False
    for line in text.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if re.fullmatch(r"\d{6}", parts[0]) and len(parts) >= len(columns) + 1:
            started = True
            rows.append([pd.Period(f"{parts[0][:4]}-{parts[0][4:]}", "M"), *(float(value) / 100.0 for value in parts[1:len(columns) + 1])])
        elif started and parts[0] and not re.fullmatch(r"\d{6}", parts[0]):
            break
    frame = pd.DataFrame(rows, columns=["month", *columns])
    return frame.set_index("month")
