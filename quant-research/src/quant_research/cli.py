"""Command line entry point. There is deliberately no command that touches a broker."""

import argparse
from datetime import UTC, datetime
from pathlib import Path

from quant_research.data.providers import RiksbankProvider, YahooChartProvider
from quant_research.research import fetch_snapshot, load_config, quality_report, run_baseline_research


def main() -> None:
    parser = argparse.ArgumentParser(prog="quant-research")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch", help="download a new data snapshot")
    check = commands.add_parser("check", help="run quality checks on a snapshot")
    check.add_argument("snapshot")
    baseline = commands.add_parser("baseline", help="run Strategy A on the research period")
    baseline.add_argument("snapshot")
    arguments = parser.parse_args()

    root: Path = arguments.root
    config = load_config(root / "config")
    data_root = root / "data" / "raw"
    if arguments.command == "fetch":
        snapshot_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%S")
        print(fetch_snapshot(config, data_root, snapshot_id, YahooChartProvider(), RiksbankProvider()))
    elif arguments.command == "check":
        report = quality_report(data_root / arguments.snapshot, config)
        for name, issues in report.items():
            print(name, "ok" if not issues else "")
            for issue in issues:
                print(f"  {issue.severity:8} {issue.code:30} {issue.detail}")
    else:
        run_baseline_research(data_root / arguments.snapshot, config, root)
        print(root / "reports" / "strategy_a_baseline.md")


if __name__ == "__main__":
    main()
