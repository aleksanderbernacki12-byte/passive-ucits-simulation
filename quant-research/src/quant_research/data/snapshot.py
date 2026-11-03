"""Immutable, checksummed data snapshots, so a result can be tied to the exact data behind it."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from quant_research.data.model import BAR_COLUMNS, InstrumentHistory

MANIFEST = "manifest.json"


@dataclass(frozen=True)
class Snapshot:
    snapshot_id: str
    histories: dict[str, InstrumentHistory]
    series: dict[str, pd.Series]
    manifest: dict[str, object]


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_events(path: Path, values: pd.Series) -> None:
    pd.DataFrame({"date": pd.DatetimeIndex(values.index).strftime("%Y-%m-%d"), "value": values.to_numpy(float)}).to_csv(
        path, index=False
    )


def _read_events(path: Path) -> pd.Series:
    raw = pd.read_csv(path)
    return pd.Series(raw["value"].to_numpy(float), index=pd.to_datetime(raw["date"]), dtype=float)


def save_snapshot(
    root: Path,
    snapshot_id: str,
    histories: dict[str, InstrumentHistory],
    series: dict[str, pd.Series],
    retrieved_at: str,
    sources: dict[str, str] | None = None,
) -> Path:
    folder = root / snapshot_id
    folder.mkdir(parents=True, exist_ok=True)
    instruments: dict[str, dict[str, str]] = {}
    for instrument_id, history in histories.items():
        if history.bars.index.has_duplicates:
            raise ValueError(f"{instrument_id} has duplicate dates")
        bars = history.bars[list(BAR_COLUMNS)].copy()
        bars.index = pd.DatetimeIndex(bars.index).strftime("%Y-%m-%d")
        bars.to_csv(folder / f"{instrument_id}.csv", index_label="date")
        _write_events(folder / f"{instrument_id}.dividends.csv", history.dividends)
        _write_events(folder / f"{instrument_id}.splits.csv", history.splits)
        instruments[instrument_id] = {"ticker": history.ticker, "currency": history.currency}
    for name, values in series.items():
        _write_events(folder / f"series_{name}.csv", values)
    checksums = {path.name: _digest(path) for path in sorted(folder.glob("*.csv"))}
    manifest = {
        "snapshot_id": snapshot_id,
        "retrieved_at": retrieved_at,
        "instruments": instruments,
        "series": sorted(series),
        "sources": sources or {},
        "checksums": checksums,
    }
    (folder / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n")
    return folder


def load_snapshot(folder: Path) -> Snapshot:
    manifest = json.loads((folder / MANIFEST).read_text())
    for name, digest in manifest["checksums"].items():
        if _digest(folder / name) != digest:
            raise ValueError(f"checksum mismatch for {name}")
    histories: dict[str, InstrumentHistory] = {}
    for instrument_id, details in manifest["instruments"].items():
        raw = pd.read_csv(folder / f"{instrument_id}.csv")
        days = pd.DatetimeIndex(pd.to_datetime(raw["date"]), name="date")
        if days.has_duplicates:
            raise ValueError(f"{instrument_id} has duplicate dates")
        bars = pd.DataFrame({column: raw[column].to_numpy(float) for column in BAR_COLUMNS}, index=days)
        histories[instrument_id] = InstrumentHistory(
            ticker=details["ticker"],
            currency=details["currency"],
            bars=bars,
            dividends=_read_events(folder / f"{instrument_id}.dividends.csv"),
            splits=_read_events(folder / f"{instrument_id}.splits.csv"),
        )
    series = {name: _read_events(folder / f"series_{name}.csv") for name in manifest["series"]}
    return Snapshot(str(manifest["snapshot_id"]), histories, series, manifest)
