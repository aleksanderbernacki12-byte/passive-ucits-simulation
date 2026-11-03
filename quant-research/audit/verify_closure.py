"""Closure check. Reruns every documented research command in a temporary folder and compares with the committed
reports, then repeats the three research runs with all data after 2022 scrambled. Nothing in the repository changes
except reports/closure_verification.json, and no new strategy or parameter is tried."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PYTHON = sys.executable
SNAPSHOTS = ("20261103T155101", "20261103T190013")
REPORTS = ("strategy_a_baseline", "strategy_b_evaluation", "portfolio_robustness")
LAST_RESEARCH_DAY = pd.Timestamp("2022-12-31")
found: dict[str, Any] = {}


def same_json(one: Path, two: Path, ignored: tuple[str, ...] = ("code_digest",)) -> list[str]:
    first, second = json.loads(one.read_text()), json.loads(two.read_text())
    if isinstance(first, list):
        return [] if first == second else ["list"]
    return [key for key in sorted(set(first) | set(second)) if key not in ignored and first.get(key) != second.get(key)]


def without_digest(path: Path) -> str:
    return re.sub(r"\*\*Kod:\*\* `[0-9a-f]+`", "**Kod:** `x`", path.read_text())


def checksums() -> dict[str, Any]:
    result: dict[str, Any] = {}
    for snapshot in SNAPSHOTS:
        folder = ROOT / "data" / "raw" / snapshot
        manifest = json.loads((folder / "manifest.json").read_text())
        listed = manifest["files"] if "files" in manifest else manifest.get("checksums", {})
        bad = [name for name, digest in listed.items() if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest]
        result[snapshot] = {"files": len(listed), "mismatches": bad}
    older = ROOT.parent / "data"
    bad_older: list[str] = []
    count = 0
    for manifest_path in (older / "MANIFEST.sha256", older / "ucits" / "MANIFEST.sha256", older / "netto" / "MANIFEST.sha256"):
        for line in manifest_path.read_text().splitlines():
            digest, name = line.split(maxsplit=1)
            count += 1
            if hashlib.sha256((manifest_path.parent / name.strip("* ")).read_bytes()).hexdigest() != digest:
                bad_older.append(name)
    result["older_files"] = {"files": count, "mismatches": bad_older}
    return result


def rerun_commands(work: Path) -> dict[str, Any]:
    root = work / "quant-research"
    (root / "experiments").mkdir(parents=True)
    (root / "reports").mkdir()
    shutil.copytree(ROOT / "config", root / "config")
    (root / "data").symlink_to(ROOT / "data")
    (work / "data").symlink_to(ROOT.parent / "data")
    environment = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
    commands = [
        ["check", SNAPSHOTS[0]],
        ["check", SNAPSHOTS[1]],
        ["baseline", SNAPSHOTS[0]],
        ["costs"],
        ["strategy-b", SNAPSHOTS[1]],
        ["portfolio"],
    ]
    ran: dict[str, int] = {}
    for command in commands:
        done = subprocess.run([PYTHON, "-W", "ignore", "-m", "quant_research.cli", "--root", str(root), *command], env=environment, capture_output=True, text=True)
        ran[" ".join(command)] = done.returncode
    compared: dict[str, Any] = {}
    for name in REPORTS:
        compared[name] = {
            "json_differences": same_json(root / "reports" / f"{name}.json", ROOT / "reports" / f"{name}.json"),
            "markdown_same": without_digest(root / "reports" / f"{name}.md") == without_digest(ROOT / "reports" / f"{name}.md"),
        }
    compared["ibkr_cost_load"] = {
        "json_differences": same_json(root / "reports" / "ibkr_cost_load.json", ROOT / "reports" / "ibkr_cost_load.json"),
        "markdown_same": (root / "reports" / "ibkr_cost_load.md").read_text() == (ROOT / "reports" / "ibkr_cost_load.md").read_text(),
    }
    audits: dict[str, Any] = {}
    for script, needs_path in (("check_strategy_a.py", False), ("check_strategy_b.py", False), ("check_portfolio.py", False), ("run_audit.py", True), ("run_audit_b.py", True)):
        done = subprocess.run([PYTHON, "-W", "ignore", str(ROOT / "audit" / script)], cwd=root, env=environment if needs_path else {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True)
        audits[script] = done.returncode
    for name, ignored in (("audit_strategy_a", ("registry_rows",)), ("audit_strategy_b", ()), ("audit_strategy_b_ledger", ()), ("audit_portfolio_ledger", ())):
        audits[f"{name}_differences"] = same_json(root / "reports" / f"{name}.json", ROOT / "reports" / f"{name}.json", ignored)
    return {"commands": ran, "reports": compared, "audits": audits}


def scramble_holdout(work: Path) -> dict[str, Any]:
    """Every array of every instrument after 2022 is rewritten, and so are the older files. Results must not move."""
    sys.path.insert(0, str(ROOT / "src"))
    from dataclasses import replace

    from quant_research import research, research_b, research_portfolio

    original = research._full_market
    rng = np.random.default_rng(2023)

    cutoff = {"day": LAST_RESEARCH_DAY}

    def scrambled(folder: Path, config: dict[str, Any]) -> tuple[Any, str]:
        market, snapshot_id = original(folder, config)
        later = market.calendar > cutoff["day"]
        changed = {}
        for name in ("open", "close", "adjusted", "volume", "fx", "dividends"):
            values = getattr(market, name).copy()
            values[later] = values[later] * rng.uniform(0.2, 5.0, values[later].shape) + 1.0
            changed[name] = values
        rates = market.rates.copy()
        rates[later] = rng.uniform(-0.5, 0.5, int(later.sum()))
        return replace(market, rates=rates, **changed), snapshot_id

    older = work / "older"
    shutil.copytree(ROOT.parent / "data", older)
    scrambled_rows = 0
    for path in [*older.glob("*.csv"), *(older / "ucits").glob("*.csv")]:
        frame = pd.read_csv(path, index_col=0, parse_dates=True)
        later_rows = frame.index > LAST_RESEARCH_DAY
        scrambled_rows += int(later_rows.sum())
        frame.loc[later_rows] = frame.loc[later_rows] * 3.0
        frame.to_csv(path)

    research._full_market = scrambled
    research_b._full_market = scrambled
    research_portfolio._full_market = scrambled
    output = work / "scrambled"
    (output / "experiments").mkdir(parents=True)
    config = research.load_config(ROOT / "config")
    settings_b = research_b.load_strategy_b(ROOT / "config")
    settings_p = research_portfolio.load_robustness(ROOT / "config")
    research.run_baseline_research(ROOT / "data" / "raw" / SNAPSHOTS[0], config, output)
    summary_b = research_b.run_strategy_b(ROOT / "data" / "raw" / SNAPSHOTS[1], config, settings_b, output)
    research_portfolio.run_portfolio_review(ROOT / "data" / "raw" / SNAPSHOTS[1], config, settings_p, ROOT / "config" / "isk_tax.toml", summary_b, older, output)
    result: dict[str, Any] = {"older_rows_scrambled": scrambled_rows}
    for name in REPORTS:
        result[name] = same_json(output / "reports" / f"{name}.json", ROOT / "reports" / f"{name}.json")
    # Control: the same scramble moved into the research period has to change the result, or the check proves nothing.
    cutoff["day"] = pd.Timestamp("2021-12-31")
    control = work / "control"
    (control / "experiments").mkdir(parents=True)
    research.run_baseline_research(ROOT / "data" / "raw" / SNAPSHOTS[0], config, control)
    result["control_scramble_inside_research_changes_strategy_a"] = bool(same_json(control / "reports" / "strategy_a_baseline.json", ROOT / "reports" / "strategy_a_baseline.json"))
    research._full_market = original
    research_b._full_market = original
    research_portfolio._full_market = original
    return result


def registry_check() -> dict[str, Any]:
    rows = [json.loads(line) for line in (ROOT / "experiments" / "registry.jsonl").read_text().splitlines()]
    later = [row["name"] for row in rows if re.search(r"20(23|24|25|26)-\d\d-\d\d", json.dumps(row["configuration"]))]
    return {"rows": len(rows), "rows_configured_with_dates_after_2022": later, "snapshots": sorted({row["snapshot_id"] for row in rows})}


def main() -> None:
    found["checksums"] = checksums()
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        found["reproduction"] = rerun_commands(work)
        found["holdout_scramble"] = scramble_holdout(work)
    found["registry"] = registry_check()
    summaries = {name: json.loads((ROOT / "reports" / f"{name}.json").read_text()) for name in REPORTS}
    found["research_ends"] = {name: summary["research_end"] for name, summary in summaries.items()}
    found["holdout_used_flags"] = {name: summary["holdout_used"] for name, summary in summaries.items()}
    found["strategy_gates_passed"] = {"strategy_a": summaries["strategy_a_baseline"]["gates"]["passed"], "strategy_b": summaries["strategy_b_evaluation"]["gates"]["passed"]}
    (ROOT / "reports" / "closure_verification.json").write_text(json.dumps(found, indent=2) + "\n")
    print(json.dumps(found, indent=2))


if __name__ == "__main__":
    main()
