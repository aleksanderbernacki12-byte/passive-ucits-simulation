"""Licensed-account runner for E12-G3, E14-G1 and E15-G1. Runs only inside the licensed macOS account.

All inputs are read below QR_LICENSED_ROOT through LicensedRoot. The full report stays in <root>/out. The only file written
outside the root is the allowlisted export (licensed/export.py). Console output is a fixed status line per stage."""

import hashlib
import io
import json
import sys
import tomllib
from pathlib import Path
from typing import Any, TextIO

import numpy as np
import pandas as pd

from quant_research.edge.sharadar_gates import (
    COMMON_CATEGORIES,
    Panel,
    Positions,
    adjusted_sigma,
    build_panel,
    cik_from_secfilings,
    coverage,
    distribution_consistent,
    entry_sessions,
    drop_repeats,
    effective_months,
    last_price_near_delisting,
    link_events,
    mde_annual,
    parse_french_monthly,
    placebo_power,
    positions_for,
    priced_on_entry,
    security_master,
    seeded_rng,
    split_consistent,
)
from quant_research.licensed.export import build_export, write_export
from quant_research.licensed.guard import LicensedAccessError, LicensedRoot, licensed_session

INPUTS = {
    "config": "inputs/sharadar_gates.toml",
    "factors": "inputs/F-F_Research_Data_Factors.CSV",
    "momentum": "inputs/F-F_Momentum_Factor.CSV",
    "tickers": "sharadar/SHARADAR_TICKERS.csv",
    "prices": "sharadar/SHARADAR_SEP.csv",
    "actions": "sharadar/SHARADAR_ACTIONS.csv",
}
EVENTS = {"E12": "inputs/e12_events.csv", "E14": "inputs/e14_events.csv", "E15": "inputs/e15_events.csv"}
TOLERANCE = 0.005
LAST_PRICE_SESSIONS = 5
WINDOW_DAYS = 365
PRICE_COLUMNS = ["ticker", "date", "open", "close", "closeadj", "closeunadj", "volume"]


def _read_csv(root: LicensedRoot, relative: str, **options: Any) -> pd.DataFrame:
    with root.open_text(relative) as handle:
        frame: pd.DataFrame = pd.read_csv(handle, **options)
    return frame


def _factors(root: LicensedRoot) -> pd.DataFrame:
    with root.open_text(INPUTS["factors"]) as handle:
        base = parse_french_monthly(handle.read(), ["Mkt-RF", "SMB", "HML", "RF"])
    with root.open_text(INPUTS["momentum"]) as handle:
        momentum = parse_french_monthly(handle.read(), ["Mom"])
    return base.join(momentum, how="inner")


def _events(root: LicensedRoot, hypothesis: str, first: pd.Timestamp, last: pd.Timestamp) -> tuple[pd.DataFrame, bool]:
    frame = _read_csv(root, EVENTS[hypothesis], dtype={"cik": str})
    frame["cik"] = frame["cik"].astype(str).str.lstrip("0")
    intraday = hypothesis != "E12"
    frame["signal"] = pd.to_datetime(frame["accepted"] if intraday else frame["day"])
    frame["day"] = frame["signal"].dt.normalize()
    frame = frame[(frame["day"] >= first) & (frame["day"] <= last)].reset_index(drop=True)
    return frame, intraday


def _prices(root: LicensedRoot, tickers: set[str], first: pd.Timestamp, last: pd.Timestamp) -> pd.DataFrame:
    parts = []
    with root.open_text(INPUTS["prices"]) as handle:
        for chunk in pd.read_csv(handle, usecols=PRICE_COLUMNS, chunksize=2_000_000, dtype={"ticker": str}):
            chunk["date"] = pd.to_datetime(chunk["date"])
            parts.append(chunk[chunk["ticker"].isin(tickers) & (chunk["date"] >= first) & (chunk["date"] <= last)])
    return pd.concat(parts, ignore_index=True)


def _actions_check(actions: pd.DataFrame, prices: pd.DataFrame, panel: Panel, seed: str, sample: int,
                   first: pd.Timestamp, last: pd.Timestamp) -> tuple[int, int]:
    """C2 on a seeded sample of split, dividend and spin-off rows for tickers in the panel."""
    frame = actions[actions["action"].isin(["split", "dividend", "spinoff"]) & actions["ticker"].isin(set(panel.tickers))].copy()
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame[(frame["date"] >= first) & (frame["date"] <= last)].sort_values(["ticker", "date", "action"]).reset_index(drop=True)
    if frame.empty:
        return 0, 0
    rng = seeded_rng(seed, "C2")
    picks = frame.iloc[rng.choice(len(frame), size=min(sample, len(frame)), replace=False)]
    wanted = prices[prices["ticker"].isin(set(picks["ticker"]))]
    levels: dict[tuple[str, pd.Timestamp], tuple[float, float, float]] = {
        (str(ticker), pd.Timestamp(day)): (float(close), float(unadjusted), float(adjusted))
        for ticker, day, close, unadjusted, adjusted in zip(wanted["ticker"], wanted["date"], wanted["close"], wanted["closeunadj"], wanted["closeadj"], strict=True)
    }
    passed = 0
    for ticker, day, action, amount in zip(picks["ticker"].astype(str), pd.DatetimeIndex(picks["date"]), picks["action"], picks["value"], strict=True):
        position = int(panel.days.searchsorted(day))
        if position == 0 or position >= len(panel.days) or panel.days[position] != day:
            continue
        before, after = levels.get((ticker, panel.days[position - 1])), levels.get((ticker, panel.days[position]))
        if before is None or after is None:
            continue
        if action == "split":
            ok = split_consistent(before[0], before[1], after[0], after[1], float(amount), TOLERANCE)
        else:
            ok = distribution_consistent(before[2], before[0], after[2], after[0], float(amount), TOLERANCE)
        passed += int(ok)
    return len(picks), passed


def _delisting_check(actions: pd.DataFrame, linked: pd.DataFrame, panel: Panel, last: pd.Timestamp) -> tuple[int, int]:
    """C3 for linked event securities delisted on or before the research end."""
    delistings = actions[actions["action"] == "delisted"].copy()
    delistings["date"] = pd.to_datetime(delistings["date"])
    delistings = delistings[delistings["date"] <= last].sort_values("date").drop_duplicates("ticker", keep="last")
    delisted_on = {str(ticker): pd.Timestamp(day) for ticker, day in zip(delistings["ticker"], delistings["date"], strict=True)}
    column = {ticker: number for number, ticker in enumerate(panel.tickers)}
    tickers = set(linked.loc[linked["link"] != "unlinked", "ticker"].astype(str)) & set(delisted_on) & set(column)
    passed = 0
    for ticker in tickers:
        last_index = int(panel.last_index[column[ticker]])
        if last_index < 0:
            continue
        passed += int(last_price_near_delisting(pd.Timestamp(panel.days[last_index]), delisted_on[ticker], panel.days, LAST_PRICE_SESSIONS))
    return len(tickers), passed


def evaluate(root: LicensedRoot, hypothesis: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    with root.open_text(INPUTS["config"]) as handle:
        raw_config = handle.read()
    config = tomllib.loads(raw_config)
    common, specific, checks = config["common"], config[hypothesis], config["coverage"]
    research_end = pd.Timestamp(common["research_end"])
    first_month, last_month = (pd.Period(part.strip(), "M") for part in specific["period"].split(" to "))
    first, last = first_month.start_time, min(last_month.end_time.normalize(), research_end)
    holding = int(specific["holding_sessions"])

    tickers = _read_csv(root, INPUTS["tickers"], dtype=str, keep_default_na=False)
    master = security_master(tickers)
    other_types = set(tickers.loc[~tickers["category"].isin(COMMON_CATEGORIES), "secfilings"].map(cik_from_secfilings).dropna())
    other_types -= set(master["cik"])
    del tickers
    events, intraday = _events(root, hypothesis, first, last)
    linked = link_events(events, master)
    prices = _prices(root, set(master["ticker"]), first - pd.Timedelta(days=60), research_end)
    panel = build_panel(prices, master.drop_duplicates("ticker").set_index("ticker")["sic2"], research_end)
    linked["entry"] = entry_sessions(linked["signal"], panel.days, intraday=intraday)
    if hypothesis == "E14":
        linked = drop_repeats(linked.dropna(subset=["entry"]), panel.days, "cik", holding)
    has_price = priced_on_entry(panel, linked["ticker"].astype(str), linked["entry"])
    c1 = coverage(linked, has_price, linked["cik"].isin(other_types))

    actions = _read_csv(root, INPUTS["actions"], dtype={"ticker": str})
    actions_checked, actions_passed = _actions_check(actions, prices, panel, common["sample_seed"], int(checks["actions_sample"]), first, last)
    delisted_checked, delisted_passed = _delisting_check(actions, linked, panel, research_end)
    del prices

    usable = linked[has_price & (linked["link"] != "unlinked")]
    signal = positions_for(panel, usable["ticker"].astype(str).tolist(), usable["entry"].tolist(), holding)
    power = placebo_power(panel, signal, _factors(root), portfolios=int(common["placebo_portfolios"]), seed=common["sample_seed"],
                          label=hypothesis, window_days=WINDOW_DAYS, holding=holding, block=int(common["bootstrap"]["block_months"]),
                          draws=int(common["bootstrap"]["draws"]))
    months = power.months_with_positions
    z = float(common["z_total"])
    upper_median = float(np.nanmedian(power.upper80))
    limit = float(specific["sigma_m_upper80_max"])
    rho = float(np.nanmedian(power.autocorrelation))
    months_effective = effective_months(months, rho)
    volatility_ratio = power.volatility_ratio if np.isfinite(power.volatility_ratio) else 1.0
    sigma_adjusted = adjusted_sigma(upper_median, volatility_ratio, int(specific["months"]), months_effective)
    research = {
        "hypothesis": hypothesis, "months": int(specific["months"]), "months_with_positions": months,
        "placebo_portfolios": int(len(power.sigma)), "sigma_m_median": float(np.median(power.sigma)),
        "sigma_m_p10": float(np.quantile(power.sigma, 0.1)), "sigma_m_p90": float(np.quantile(power.sigma, 0.9)),
        "sigma_m_upper80_median": upper_median, "sigma_m_upper80_limit": limit,
        "mde_annual": mde_annual(float(np.median(power.sigma)), max(months, 1), z),
        "mde_annual_upper80": mde_annual(upper_median, max(months, 1), z),
        "residual_autocorrelation_median": rho,
        "months_effective": months_effective, "issuer_repeat_share": power.repeat_share,
        "volatility_ratio": volatility_ratio, "sigma_m_adjusted": sigma_adjusted,
        "mde_annual_adjusted": mde_annual(upper_median * max(1.0, volatility_ratio), max(months_effective, 1.0), z),
        "P1": "pass" if sigma_adjusted <= limit else "fail",
    }
    c1_pass = c1.linked_share >= checks["link_min"] and c1.gap_pp <= checks["delisted_gap_max_pp"]
    c2_pass = actions_checked >= int(checks["actions_sample"]) and actions_passed >= int(checks["actions_pass_min"])
    c3_pass = delisted_checked > 0 and delisted_passed / delisted_checked >= checks["delisting_final_price_min"]
    evaluation = {
        "events_total": c1.events_total, "events_linked_share": c1.linked_share, "entry_price_share_active": c1.entry_share_active,
        "entry_price_share_delisted": c1.entry_share_delisted, "delisted_gap_pp": c1.gap_pp, "ambiguous_link_share": c1.ambiguous_share,
        "out_of_universe_share": c1.out_of_universe_share, "absent_share": c1.absent_share,
        "positions_executable": int(len(signal.security)), "mean_positions_per_month": power.mean_positions_per_month,
        "actions_checked": actions_checked, "actions_passed": actions_passed, "delisted_checked": delisted_checked,
        "delisted_last_price_share": delisted_passed / delisted_checked if delisted_checked else 0.0,
        "placebo_unmatched_share": power.unmatched_share, "placebo_fallback_share": power.fallback_share,
        "C1": "pass" if c1_pass else "fail", "C2": "pass" if c2_pass else "fail", "C3": "pass" if c3_pass else "fail",
        "gate": "pass" if (c1_pass and c2_pass and c3_pass and research["P1"] == "pass") else "fail",
    }
    provenance = {"config_sha256": hashlib.sha256(raw_config.encode()).hexdigest()}
    return research, evaluation, provenance


def run_sharadar_gate(hypothesis: str, export_dir: Path, approval_reference: str | None, console: TextIO | None = None,
                      environment: dict[str, str] | None = None) -> None:
    out = console if console is not None else sys.stdout
    if hypothesis not in EVENTS:
        raise LicensedAccessError("unknown hypothesis")
    root = LicensedRoot.from_environment(environment)
    export_dir = export_dir.resolve()
    if export_dir == root.path or root.path in export_dir.parents:
        raise LicensedAccessError("the export directory must be outside the licensed root")
    with licensed_session(root, f"sharadar-{hypothesis}", out):
        research, evaluation, provenance = evaluate(root, hypothesis)
        full = io.StringIO()
        json.dump({"research": research, "evaluation": evaluation, **provenance}, full, indent=1, sort_keys=True)
        (root.private_directory("out") / f"{hypothesis}_full.json").write_text(full.getvalue() + "\n")
        report = build_export(research, evaluation, approval_reference)
        report["config_sha256"] = provenance["config_sha256"]
        write_export(report, export_dir / f"{hypothesis}_export.json")
    out.write(f"sharadar-{hypothesis}: done; full report in the licensed out directory, allowlisted export written\n")


REQUIRED_COLUMNS = {
    "tickers": ["table", "permaticker", "ticker", "category", "secfilings", "firstpricedate", "lastpricedate", "isdelisted", "siccode"],
    "prices": PRICE_COLUMNS,
    "actions": ["date", "action", "ticker", "value"],
}


CONTENT_CHECKS = ("categories", "cik_in_secfilings", "action_codes")
REQUIRED_ACTIONS = ("split", "dividend", "delisted")
CIK_SHARE_MIN = 0.9


def run_schema_check(console: TextIO | None = None, environment: dict[str, str] | None = None) -> bool:
    """Required column names, then three content checks the gates depend on but Sharadar's documentation does not
    settle: the common-stock category strings exist, secfilings carries a CIK for at least 90 % of common-stock rows, and
    the split, dividend and delisted action codes exist. Prints only fixed names and the words ok or fail."""
    out = console if console is not None else sys.stdout
    root = LicensedRoot.from_environment(environment)
    ok = True
    with licensed_session(root, "sharadar-schema", out):
        for table, columns in REQUIRED_COLUMNS.items():
            with root.open_text(INPUTS[table]) as handle:
                header = {name.strip().strip('"') for name in handle.readline().split(",")}
            missing = [column for column in columns if column not in header]
            ok = ok and not missing
            out.write(f"{table}: {'ok' if not missing else 'missing ' + ', '.join(missing)}\n")
        if not ok:
            return False
        tickers = _read_csv(root, INPUTS["tickers"], dtype=str, keep_default_na=False, usecols=["table", "category", "secfilings"])
        common = tickers[(tickers["table"] == "SEP") & tickers["category"].isin(COMMON_CATEGORIES)]
        ciks = common["secfilings"].map(cik_from_secfilings)
        actions = set(_read_csv(root, INPUTS["actions"], dtype=str, usecols=["action"])["action"].dropna().str.strip())
        results = {"categories": len(common) > 0,
                   "cik_in_secfilings": len(common) > 0 and float(ciks.notna().mean()) >= CIK_SHARE_MIN,
                   "action_codes": all(code in actions for code in REQUIRED_ACTIONS)}
        for name in CONTENT_CHECKS:
            out.write(f"{name}: {'ok' if results[name] else 'fail'}\n")
        ok = all(results.values())
    return ok
