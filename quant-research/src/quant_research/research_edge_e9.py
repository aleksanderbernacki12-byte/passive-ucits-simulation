"""E9-G1 runners: free index data, payment-date sample frame, power. See docs/E9_G1_PREREGISTRATION.md."""

import json
import tomllib
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from quant_research.data.providers import YahooChartProvider
from quant_research.edge.e9 import (
    analytic_mde,
    autocorrelation,
    bootstrap_mde,
    bootstrap_statistic_sd,
    control_returns,
    draw_per_year,
    net_alpha,
    plausible_effect,
    seeded_order,
    variance_ratio,
)

CONFIG = Path("config") / "edge_e9_g1.toml"
RAW = Path("data") / "raw" / "E9"
NASDAQ_INDEXES = ("OMXS30", "OMXS30GI", "OMXSPI", "OMXSGI")
FIRST, LAST = "2008-11-17", "2022-12-30"
E1_FRAME = Path("data") / "raw" / "E1-20261103T233356"


def _config(root: Path) -> dict[str, Any]:
    return tomllib.loads((root / CONFIG).read_text())


def _nasdaq_index(symbol: str) -> pd.Series:
    body = urllib.parse.urlencode({"id": symbol, "startDate": f"{FIRST}T00:00:00.000", "endDate": f"{LAST}T00:00:00.000", "timeOfDay": "EOD"}).encode()
    request = urllib.request.Request("https://indexes.nasdaqomx.com/Index/HistoryChartData", data=body, headers={"User-Agent": "Mozilla/5.0", "X-Requested-With": "XMLHttpRequest"})
    with urllib.request.urlopen(request, timeout=120) as response:
        rows = json.loads(response.read())
    dates = pd.to_datetime([row["x"] for row in rows], unit="ms").normalize()
    return pd.Series([float(row["y"]) for row in rows], index=dates, name=symbol).sort_index()


def load_series(root: Path) -> dict[str, pd.Series]:
    """Index closes and the Yahoo cross-checks, cached under data/raw/E9."""
    folder = root / RAW
    folder.mkdir(parents=True, exist_ok=True)
    out: dict[str, pd.Series] = {}
    for symbol in NASDAQ_INDEXES:
        path = folder / f"{symbol}.csv"
        if not path.exists():
            _nasdaq_index(symbol).to_csv(path, header=True)
        out[symbol] = pd.read_csv(path, index_col=0, parse_dates=True).iloc[:, 0]
    provider = YahooChartProvider()
    for ticker in ("^OMX", "XACT-OMXS30.ST"):
        name = ticker.replace("^", "Y_")
        path, dividend_path = folder / f"{name}.csv", folder / f"{name}.dividends.csv"
        if not path.exists():
            history = provider.history(ticker, pd.Timestamp("2007-01-01"), pd.Timestamp("2023-01-01"))
            history.bars["close"].to_csv(path, header=True)
            history.dividends.rename("value").to_csv(dividend_path, header=True)
        series = pd.read_csv(path, index_col=0, parse_dates=True).iloc[:, 0]
        series.index = pd.DatetimeIndex(series.index).tz_localize(None).normalize()
        out[name] = series[(series.index >= pd.Timestamp(FIRST)) & (series.index <= pd.Timestamp(LAST))]
        dividends = pd.read_csv(dividend_path, index_col=0, parse_dates=True).iloc[:, 0] if dividend_path.exists() else pd.Series(dtype=float)
        dividends.index = pd.DatetimeIndex(dividends.index).tz_localize(None).normalize() if len(dividends) else dividends.index
        out[f"{name}_dividends"] = dividends
    return out


def index_audit(series: dict[str, pd.Series]) -> dict[str, Any]:
    sessions = series["OMXSPI"].index.union(series["Y_OMX"].index)
    coverage = {symbol: round(float(sessions.isin(series[symbol].index).mean()), 4) for symbol in NASDAQ_INDEXES}
    common = series["OMXS30"].index.intersection(series["Y_OMX"].index)
    gap = (series["OMXS30"].loc[common] / series["Y_OMX"].loc[common] - 1.0).abs()
    etf = series["XACT-OMXS30.ST"]
    season = (series["OMXS30"].index >= "2009-01-01")
    omx_sessions = series["OMXS30"].index[season]
    etf_coverage = float(omx_sessions.isin(etf.index).mean())
    joint = etf.index.intersection(series["OMXS30GI"].index)
    etf_return = np.log(etf.loc[joint]).diff()
    index_return = np.log(series["OMXS30GI"].loc[joint]).diff()
    difference = (etf_return - index_return).dropna()
    yearly = difference.groupby(difference.index.year).sum()
    dividends = series["XACT-OMXS30.ST_dividends"]
    return {
        "first": {symbol: str(series[symbol].index.min().date()) for symbol in NASDAQ_INDEXES + ("Y_OMX", "XACT-OMXS30.ST")},
        "last": {symbol: str(series[symbol].index.max().date()) for symbol in NASDAQ_INDEXES + ("Y_OMX", "XACT-OMXS30.ST")},
        "sessions_union": int(len(sessions)),
        "coverage": coverage,
        "D1_coverage_passed": all(value >= 0.99 for value in coverage.values()),
        "omx_yahoo_common": int(len(common)),
        "omx_yahoo_within_010pct": round(float((gap <= 0.001).mean()), 4),
        "omx_yahoo_max_gap": round(float(gap.max()), 5),
        "D1_agreement_passed": bool((gap <= 0.001).mean() >= 0.99),
        "etf_coverage_2009_2022": round(etf_coverage, 4),
        "D2_passed": etf_coverage >= 0.99,
        "etf_minus_gi_daily_sd": round(float(difference.std()), 5),
        "etf_minus_gi_annualised_te": round(float(difference.std() * np.sqrt(252)), 4),
        "etf_minus_gi_by_year": {int(year): round(float(value), 4) for year, value in yearly.items()},
        "etf_distributions": {str(pd.Timestamp(str(date)).date()): float(value) for date, value in dividends.items()},
    }


def annual_dividend_yield(series: dict[str, pd.Series]) -> dict[int, float]:
    """Planning magnitude only: full-year gross minus price index return. Never a daily signal."""
    out = {}
    for year in range(2009, 2023):
        gross, price = series["OMXSGI"], series["OMXSPI"]
        before = gross.index[gross.index < f"{year}-01-01"]
        if not len(before):
            continue
        start = before[-1]
        end = gross.index[gross.index <= f"{year}-12-31"][-1]
        out[year] = float(gross.loc[end] / gross.loc[start] - price.loc[end] / price.loc[start])
    return out


def power_analysis(root: Path, series: dict[str, pd.Series], cost_per_round_trip: float | None) -> dict[str, Any]:
    rules = _config(root)
    power = rules["power"]
    months = rules["period"]["control_months"]
    controls = control_returns(series["OMXSPI"][series["OMXSPI"].index >= "2009-01-01"], months)
    values = controls.to_numpy()
    sigma = float(values.std(ddof=1))
    ratio = variance_ratio(values, 10)
    k, window = int(power["K"]), 85
    yields = annual_dividend_yield(series)
    annual_yield = float(np.mean(list(yields.values())))
    grid = []
    for years in (14, 7):
        mde = analytic_mde(sigma, k, window, years, ratio)
        sd = bootstrap_statistic_sd(values, k, window, years, 10, 4000, 20261116 + years)
        grid.append({"years": years, "analytic_mde": round(mde, 5), "bootstrap_mde": round(bootstrap_mde(sd, years), 5)})
    effects = [{"beta": beta, "share": share, "effect_per_day": round(plausible_effect(beta, annual_yield, share, k), 5)} for beta in power["plausible_beta"] for share in power["concentration_share"]]
    central = plausible_effect(float(power["plausible_beta_central"]), annual_yield, float(power["concentration_central"]), k)
    mde_full = max(grid[0]["analytic_mde"], grid[0]["bootstrap_mde"])
    out: dict[str, Any] = {
        "control_returns": int(len(values)),
        "sigma_daily": round(sigma, 5),
        "ar1": round(autocorrelation(values, 1), 4),
        "variance_ratio_10": round(ratio, 3),
        "annual_dividend_yield_by_year": {year: round(value, 4) for year, value in yields.items()},
        "annual_dividend_yield_mean": round(annual_yield, 4),
        "mde": grid,
        "plausible_effects": effects,
        "central_effect_per_day": round(central, 5),
        "P1_passed": mde_full <= central,
        "mde_over_central_effect": round(mde_full / central, 2),
    }
    if cost_per_round_trip is not None:
        round_trips = int(rules["economics"]["round_trips_per_year"])
        net = net_alpha(central, k, round_trips, cost_per_round_trip)
        out.update({"cost_per_round_trip": cost_per_round_trip, "net_alpha_central": round(net, 5), "E1_passed": net >= 0.01,
                    "net_sek_50k": round(net * 50_000), "net_sek_100k": round(net * 100_000)})
    return out


def payment_frame(root: Path) -> pd.DataFrame:
    rows = []
    for path in sorted((root / E1_FRAME).glob("*.dividends.csv")):
        ticker = path.name.removesuffix(".dividends.csv")
        frame = pd.read_csv(path, parse_dates=["date"])
        for date, value in zip(frame["date"], frame["value"]):
            rows.append({"ticker": ticker, "ex_date": pd.Timestamp(date).tz_localize(None).normalize(), "yahoo_amount": float(value)})
    return pd.DataFrame(rows)


def run_e9_g1_sample(root: Path) -> dict[str, Any]:
    rules = _config(root)["validation"]
    frame = payment_frame(root)
    first, last = rules["years"]
    sample = draw_per_year(frame, rules["seed"], int(rules["per_year"]), int(first), int(last))
    spring = frame[frame["ex_date"].dt.month.isin([3, 4, 5, 6])]
    had_2019 = spring[spring["ex_date"].dt.year == 2019].groupby("ticker")["yahoo_amount"].sum()
    had_2020 = spring[spring["ex_date"].dt.year == 2020].groupby("ticker")["yahoo_amount"].sum()
    candidates = sorted(ticker for ticker in had_2019.index if had_2020.get(ticker, 0.0) < 0.5 * had_2019[ticker])
    checked = seeded_order(candidates, rules["seed"])[:10]
    sample.assign(ex_date=sample["ex_date"].dt.date.astype(str)).to_csv(root / "reports" / "e9_g1_payment_sample.csv", index=False)
    result = {"frame_events": int(len(frame)), "frame_tickers": int(frame["ticker"].nunique()), "sample": int(len(sample)),
              "candidates_2020": candidates, "checked_2020": checked}
    (root / "reports" / "e9_g1_sample.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def run_e9_g1_data(root: Path, cost_per_round_trip: float | None) -> dict[str, Any]:
    series = load_series(root)
    result = {"index_audit": index_audit(series), "power": power_analysis(root, series, cost_per_round_trip)}
    (root / "reports" / "e9_g1_data.json").write_text(json.dumps(result, indent=2, default=str) + "\n")
    return result
