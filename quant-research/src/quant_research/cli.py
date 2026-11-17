"""Command line entry point. There is deliberately no command that touches a broker."""

import argparse
import os
import json
from datetime import UTC, datetime
from pathlib import Path

from quant_research.data.providers import RiksbankProvider, YahooChartProvider
from quant_research.research_edge import fetch_e1, run_e1, sample_e1_dates
from quant_research.research_edge_e2 import fetch_e2_gate, run_e2_gate
from quant_research.research_edge_e2_t1 import fetch_e2_t1, run_e2_t1
from quant_research.edge.e10_sources import redact_credentials
from quant_research.research_edge_e12 import (
    run_e12_census,
    run_e12_cik_gate,
    run_e12_counts,
    run_e12_ingest,
    run_e12_listing,
    run_e12_power,
    run_e12_reconcile,
)
from quant_research.research_edge_e13 import (
    run_e13_cached_series,
    run_e13_listing_gate,
    run_e13_power,
    run_e13_priority,
    run_e13_sample,
    run_e13_series,
    write_universe_report,
)
from quant_research.research_edge_e10 import (
    fetch_e10_ticker_list,
    run_e10_audit,
    run_e10_event_audit,
    run_e10_gate_until_done,
    run_e10_power_review,
    run_independent_pilot,
    run_tiingo_capabilities,
)
from quant_research.research_edge_e12_g2 import (
    draw_sample,
    run_e12_g2_classify,
    run_e12_g2_coverage,
    run_e12_g2_feasibility,
    run_e12_g2_first_gate_diagnostic,
)
from quant_research.research_edge_e12_review import run_e12_cost_review, run_e12_power_audit
from quant_research.research_edge_e17_d2 import run_e17_d2_blind_compare, run_e17_d2_bundles, run_e17_d2_k4_amendment, run_e17_d2_rules, run_e17_d2_screen, run_e17_d2_timing, run_e17_d2_universe
from quant_research.research_edge_e9 import run_e9_g1_data, run_e9_g1_sample
from quant_research.research_edge_e18 import run_e18_g0_check, run_e18_g0_sample
from quant_research.research_sharadar_events import run_e12_event_list, run_e14_event_list, run_e15_event_list, run_event_summary
from quant_research.research_sharadar_gates import run_schema_check, run_sharadar_gate
from quant_research.research_edge_e17_d3 import run_e17_d3_bundles, run_e17_d3_compare, run_e17_d3_reconstruct, run_e17_d3_sample, run_e17_d3_universe
from quant_research.research_edge_e17 import run_e17_analysis, run_e17_data_gate, run_e17_events, run_e17_execution, run_e17_recall_audit, run_e17_reclassify
from quant_research.research_edge_e4 import run_e4_audit
from quant_research.research_edge_e8 import run_e8_economics
from quant_research.research_portfolio import load_robustness, run_portfolio_review
from quant_research.research_b import load_strategy_b, run_strategy_b, with_strategy_b_instruments
from quant_research.research import fetch_snapshot, load_config, quality_report, run_baseline_research, run_cost_load


E10_COMMANDS_WITH_CREDENTIALS = (
    "edge-e10-gate", "edge-e10-capability", "edge-e13-series", "edge-e12-cik-gate", "edge-e12-g2-coverage", "edge-e12-g2-diagnostic",
)


def _run_e10_with_credentials(arguments: argparse.Namespace) -> None:
    root: Path = arguments.root
    if arguments.command == "edge-e12-cik-gate":
        print(run_e12_cik_gate(root, dict(os.environ))["frozen_gate"]["passed"])
    elif arguments.command == "edge-e12-g2-coverage":
        print(run_e12_g2_coverage(root, dict(os.environ))["gate"]["passed"])
    elif arguments.command == "edge-e12-g2-diagnostic":
        print(run_e12_g2_first_gate_diagnostic(root, dict(os.environ))["g2_verdicts"])
    elif arguments.command == "edge-e13-series":
        retired = Path.home() / ".config" / "quant-research" / "retired_tiingo.sha256"
        print(run_e13_series(root, dict(os.environ), retired)["gate"]["passed"])
    elif arguments.command == "edge-e10-gate":
        print(run_e10_gate_until_done(root, arguments.ticker_snapshot, os.environ)["status"])
    else:
        folder = root / "data" / "raw" / f"E10GATE-{arguments.ticker_snapshot.split('-')[1]}"
        print(run_tiingo_capabilities(root, folder, os.environ)["answers"])


def main() -> None:
    parser = argparse.ArgumentParser(prog="quant-research")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch", help="download a new data snapshot")
    commands.add_parser("fetch-b", help="download a new data snapshot that also holds Strategy B's instruments")
    strategy_b = commands.add_parser("strategy-b", help="run the frozen Strategy B evaluation on the research period")
    strategy_b.add_argument("snapshot")
    check = commands.add_parser("check", help="run quality checks on a snapshot")
    check.add_argument("snapshot")
    baseline = commands.add_parser("baseline", help="run Strategy A on the research period")
    baseline.add_argument("snapshot")
    commands.add_parser("portfolio", help="run the frozen review of the fixed 50/30/20 portfolio")
    commands.add_parser("costs", help="calculate the cost load of each trading frequency at IBKR")
    commands.add_parser("fetch-e1", help="download Swedish shares for E1, stopping at the end of the research period")
    e1_sample = commands.add_parser("e1-dates", help="list the frozen sample of ex-dates to verify, without any returns")
    e1_sample.add_argument("snapshot")
    e1_run = commands.add_parser("edge-e1", help="run the frozen E1 evaluation")
    e1_run.add_argument("snapshot")
    commands.add_parser("fetch-e2-gate", help="download A/B shares for the E2 cost gate, stopping at the end of 2016")
    e2_gate = commands.add_parser("e2-gate", help="run the frozen E2 cost gate, which holds no trading rule")
    e2_gate.add_argument("snapshot")
    commands.add_parser("fetch-e2-t1", help="download share classes for E2-T1, stopping at the end of 2022")
    e2_t1 = commands.add_parser("edge-e2-t1", help="run the frozen E2-T1 experiment")
    e2_t1.add_argument("snapshot")
    e4_audit = commands.add_parser("edge-e4-audit", help="audit capped FI register samples and write the cost gate")
    e4_audit.add_argument("snapshot")
    commands.add_parser("fetch-e10-tickers", help="download Tiingo's public ticker list, which holds no prices")
    e10_audit = commands.add_parser("edge-e10-audit", help="audit listing coverage and costs for E10, without returns")
    e10_audit.add_argument("snapshot")
    e10_gate = commands.add_parser("edge-e10-gate", help="run the frozen E10 coverage gate, which stops before any return")
    e10_gate.add_argument("ticker_snapshot")
    e10_pilot = commands.add_parser("edge-e10-pilot", help="check an independent event table against the ticker list")
    e10_pilot.add_argument("ticker_snapshot")
    e10_capability = commands.add_parser("edge-e10-capability", help="check Tiingo on control instruments, no events")
    e10_capability.add_argument("ticker_snapshot")
    e10_events = commands.add_parser("edge-e10-events", help="count the reviewed E10 event universe, without any request")
    e10_events.add_argument("gate_folder")
    commands.add_parser("edge-e10-power", help="write the E10 design review of statistical power, without returns")
    commands.add_parser("edge-e12-ingest", help="read SEC insider data sets 2006-2022, keeping only qualifying purchases")
    commands.add_parser("edge-e12-counts", help="count E12 cluster signals from the ingested rows, without any return")
    commands.add_parser("edge-e12-reconcile", help="check sampled bulk filings against the originals on EDGAR")
    commands.add_parser("edge-e12-listing", help="check sampled E12 signals against the public ticker list, no series")
    commands.add_parser("edge-e12-census", help="check every E12 signal against the public ticker list, no series")
    commands.add_parser("edge-e12-cik-gate", help="run the frozen E12 CIK gate on Sharadar metadata, no prices")
    commands.add_parser("edge-e12-g2-sample", help="draw the frozen E12-G2 sample from SEC signals, no vendor data")
    commands.add_parser("edge-e12-g2-classify", help="classify E12-G2 eligibility from SEC documents before any vendor join")
    commands.add_parser("edge-e12-g2-coverage", help="join E12-G2 to Sharadar metadata at security level, no prices")
    commands.add_parser("edge-e12-g2-diagnostic", help="the first gate's 96 events under the G2 identity rules, diagnosis only")
    commands.add_parser("edge-e12-g2-feasibility", help="E12-G2 counts and power from signal dates, no returns")
    commands.add_parser("edge-e17-events", help="build E17-D1 deal events from SEC filings, no prices")
    commands.add_parser("edge-e17-reclassify", help="recompute every E17 outcome from cached SEC records")
    commands.add_parser("edge-e17-recall-audit", help="measure what E17 discovery misses among terminated merger agreements")
    commands.add_parser("edge-e17-analysis", help="E17-D1 counts, time to completion and frozen gates, no prices")
    commands.add_parser("edge-e17-data-gate", help="E17 gate 3 from cached Sharadar metadata, dates only")
    commands.add_parser("edge-e17-d2-rules", help="E17-D2 frozen eligibility rules on all D1 primary deals, cached text only")
    commands.add_parser("edge-e17-d2-screen", help="E17-D2 mechanical screen of D1 completions")
    commands.add_parser("edge-e17-d2-timing", help="E17-D2 first-announcement rule, fetches earlier target filings from SEC")
    bundles = commands.add_parser("edge-e17-d2-bundles", help="E17-D2 blind-review bundles without labels")
    bundles.add_argument("out")
    blind = commands.add_parser("edge-e17-d2-blind-compare", help="E17-D2 blind answers against universe B; hashes and copies the answers first")
    blind.add_argument("answers")
    commands.add_parser("edge-e17-d2-k4-amendment", help="E17-D2 K4 recounted over every sampled B deal, versioned amendment; the D2 decision stands")
    commands.add_parser("edge-e17-d2-universe", help="E17-D2 corrected universe B, change log and criteria, no prices")
    commands.add_parser("edge-e17-d3-reconstruct", help="E17-D3 frozen event, consideration and structure rules on every D1 primary deal, fetches SEC filings, resumable")
    commands.add_parser("edge-e17-d3-universe", help="E17-D3 universe counts, unresolved share and power from the reconstruction, no prices")
    commands.add_parser("edge-e17-d3-sample", help="E17-D3 frozen validation sample; seals D3 predictions with a digest")
    d3_bundles = commands.add_parser("edge-e17-d3-bundles", help="E17-D3 blind-review bundles and instructions, no D1/D2/D3 field")
    d3_bundles.add_argument("out")
    d3_compare = commands.add_parser("edge-e17-d3-compare", help="E17-D3 blind answers against the sealed predictions and frozen criteria")
    d3_compare.add_argument("answers")
    commands.add_parser("edge-e9-g1-sample", help="E9-G1 frozen payment-date sample and 2020 candidates from the E1 survivor frame")
    e9_data = commands.add_parser("edge-e9-g1-data", help="E9-G1 free index audit and power from control months only; no signal-month return")
    e9_data.add_argument("--cost-per-round-trip", type=float, default=None)
    commands.add_parser("edge-e18-g0-sample", help="E18-G0 frozen frame and stratified sample from Nasdaq Stockholm rights notices")
    commands.add_parser("edge-e18-g0-check", help="E18-G0 free coverage of rights, BTA, share series and terms; no returns or discounts")
    commands.add_parser("sharadar-events-e12", help="E12-G3 public event list from the existing SEC insider ingestion")
    e14_events = commands.add_parser("sharadar-events-e14", help="E14-G1 public event list: initial SC 13D from EDGAR indexes and headers")
    e14_events.add_argument("--fetch-headers", action="store_true", help="fetch one EDGAR header per accession (slow, SEC rate limit)")
    commands.add_parser("sharadar-events-e15", help="E15-G1 public event list: SUE top decile from SEC financial statement data sets")
    commands.add_parser("sharadar-event-summary", help="Counts, issuer concentration, overlap and timestamp checks of the public event lists")
    commands.add_parser("sharadar-schema-check", help="Licensed account only: required column names in the bulk files (header rows only)")
    gate = commands.add_parser("sharadar-gate", help="Licensed account only: C1-C3 and placebo power P1; writes an allowlisted export")
    gate.add_argument("--hypothesis", choices=["E12", "E14", "E15"], required=True)
    gate.add_argument("--export-dir", type=Path, required=True)
    gate.add_argument("--section-8-approval", default=None, help="reference to Sharadar's written approval; without it evaluation fields stay inside")
    commands.add_parser("edge-e17-execution", help="E17 capital and cost feasibility from measured durations")
    commands.add_parser("edge-e12-cost-review", help="E12 trading cost from fee schedules and the first-come record, no returns")
    commands.add_parser("edge-e12-power-audit", help="E12 power from real position counts, analytic and simulated, no returns")
    commands.add_parser("edge-e12-power", help="write E12 power from real signal dates and assumed spreads")
    commands.add_parser("edge-e13-universe", help="validate E13 event records and write counts, without any request")
    commands.add_parser("edge-e13-sample", help="draw the frozen E13 coverage sample from SEC filings")
    commands.add_parser("edge-e13-listing", help="check the E13 sample against the public ticker list, no series")
    commands.add_parser("edge-e13-cached-series", help="read date series already cached by E10, no request")
    commands.add_parser("edge-e13-series", help="dates for the frozen sample, refused until the Tiingo key is replaced")
    commands.add_parser("edge-e13-power", help="write E13 power with real event dates and synthetic outcomes")
    commands.add_parser("edge-e13-priority", help="rank E13 against alternatives from written ranges, no backtest")
    commands.add_parser("edge-e8-economics", help="write the E8 break-even table from published coefficients")
    arguments = parser.parse_args()
    if arguments.command in E10_COMMANDS_WITH_CREDENTIALS:
        try:
            _run_e10_with_credentials(arguments)
        except Exception as error:  # A traceback could echo a credential, so only the cleaned message is printed.
            raise SystemExit(redact_credentials(f"{type(error).__name__}: {error}", os.environ)) from None
        return

    root: Path = arguments.root
    config = load_config(root / "config")
    data_root = root / "data" / "raw"
    if arguments.command == "fetch":
        snapshot_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%S")
        print(fetch_snapshot(config, data_root, snapshot_id, YahooChartProvider(), RiksbankProvider()))
    elif arguments.command == "fetch-b":
        snapshot_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%S")
        merged = with_strategy_b_instruments(config, load_strategy_b(root / "config"))
        print(fetch_snapshot(merged, data_root, snapshot_id, YahooChartProvider(), RiksbankProvider()))
    elif arguments.command == "fetch-e2-t1":
        print(fetch_e2_t1(root, YahooChartProvider()))
    elif arguments.command == "edge-e2-t1":
        run_e2_t1(data_root / arguments.snapshot, root)
        print(root / "reports" / "edge_e2_t1.md")
    elif arguments.command == "edge-e4-audit":
        run_e4_audit(root, arguments.snapshot)
        print(root / "reports" / "edge_e4_register_audit.json")
    elif arguments.command == "fetch-e10-tickers":
        print(fetch_e10_ticker_list(root))
    elif arguments.command == "edge-e10-audit":
        run_e10_audit(root, arguments.snapshot)
        print(root / "reports" / "edge_e10_data_audit.json")
    elif arguments.command == "edge-e10-pilot":
        run_independent_pilot(root, arguments.ticker_snapshot)
        print(root / "reports" / "edge_e10_independent_pilot.json")
    elif arguments.command == "edge-e10-events":
        print(run_e10_event_audit(root, arguments.gate_folder)["decision_on_minimum_events"])
    elif arguments.command == "edge-e10-power":
        run_e10_power_review(root)
        print(root / "reports" / "e10_power_review.json")
    elif arguments.command == "edge-e12-ingest":
        print(run_e12_ingest(root, dict(os.environ))["rows"])
    elif arguments.command == "edge-e12-counts":
        print(run_e12_counts(root)["variants"]["base"]["events"])
    elif arguments.command == "edge-e12-reconcile":
        print(run_e12_reconcile(root, dict(os.environ))["read"])
    elif arguments.command == "edge-e12-listing":
        print(run_e12_listing(root, dict(os.environ))["gate"]["passed"])
    elif arguments.command == "edge-e12-g2-sample":
        print(draw_sample(root)["sample_cells"])
    elif arguments.command == "edge-e12-g2-classify":
        print(run_e12_g2_classify(root, dict(os.environ))["venues"])
    elif arguments.command == "edge-e12-g2-feasibility":
        print(run_e12_g2_feasibility(root)["windows"])
    elif arguments.command == "edge-e17-events":
        print(run_e17_events(root, dict(os.environ)))
    elif arguments.command == "edge-e17-reclassify":
        print(run_e17_reclassify(root, dict(os.environ)))
    elif arguments.command == "edge-e17-recall-audit":
        print(run_e17_recall_audit(root, dict(os.environ))["recall"])
    elif arguments.command == "edge-e17-analysis":
        print(run_e17_analysis(root)["gates"])
    elif arguments.command == "edge-e17-data-gate":
        print(run_e17_data_gate(root)["passed"])
    elif arguments.command == "edge-e17-d2-rules":
        print(run_e17_d2_rules(root))
    elif arguments.command == "edge-e17-d2-screen":
        print(run_e17_d2_screen(root))
    elif arguments.command == "edge-e17-d2-timing":
        print(run_e17_d2_timing(root, dict(os.environ)))
    elif arguments.command == "edge-e17-d2-bundles":
        print(run_e17_d2_bundles(root, dict(os.environ), Path(arguments.out)))
    elif arguments.command == "edge-e17-d2-blind-compare":
        print(run_e17_d2_blind_compare(root, Path(arguments.answers))["summary"])
    elif arguments.command == "edge-e17-d2-k4-amendment":
        amendment = run_e17_d2_k4_amendment(root)
        print({reading: {key: value[key] for key in ("denominator", "counts", "before_first_public", "late_over_four_sessions", "share_late", "passed")} for reading, value in amendment["readings"].items()})
    elif arguments.command == "edge-e17-d3-reconstruct":
        print(run_e17_d3_reconstruct(root, dict(os.environ)))
    elif arguments.command == "edge-e9-g1-sample":
        print(run_e9_g1_sample(root))
    elif arguments.command == "edge-e9-g1-data":
        print(run_e9_g1_data(root, arguments.cost_per_round_trip))
    elif arguments.command == "edge-e18-g0-sample":
        print(run_e18_g0_sample(root))
    elif arguments.command == "edge-e18-g0-check":
        print(run_e18_g0_check(root))
    elif arguments.command == "sharadar-events-e12":
        print(run_e12_event_list(root))
    elif arguments.command == "sharadar-events-e14":
        print(run_e14_event_list(root, dict(os.environ), arguments.fetch_headers))
    elif arguments.command == "sharadar-events-e15":
        print(run_e15_event_list(root, dict(os.environ)))
    elif arguments.command == "sharadar-event-summary":
        print(json.dumps(run_event_summary(root), indent=1))
    elif arguments.command == "sharadar-schema-check":
        raise SystemExit(0 if run_schema_check() else 1)
    elif arguments.command == "sharadar-gate":
        run_sharadar_gate(arguments.hypothesis, arguments.export_dir, arguments.section_8_approval)
    elif arguments.command == "edge-e17-d3-universe":
        print({key: value for key, value in run_e17_d3_universe(root).items() if key != "power_grid"})
    elif arguments.command == "edge-e17-d3-sample":
        print(run_e17_d3_sample(root))
    elif arguments.command == "edge-e17-d3-bundles":
        print(run_e17_d3_bundles(root, dict(os.environ), Path(arguments.out)))
    elif arguments.command == "edge-e17-d3-compare":
        print({name: {key: value for key, value in item.items() if key != "errors"} for name, item in run_e17_d3_compare(root, Path(arguments.answers))["criteria"].items()})
    elif arguments.command == "edge-e17-d2-universe":
        print(run_e17_d2_universe(root)["K1_completeness"])
    elif arguments.command == "edge-e17-execution":
        print(run_e17_execution(root)["portfolios"])
    elif arguments.command == "edge-e12-cost-review":
        print(run_e12_cost_review(root)["records"])
    elif arguments.command == "edge-e12-power-audit":
        print(run_e12_power_audit(root)["g3_step_one"])
    elif arguments.command == "edge-e12-census":
        print(run_e12_census(root)["events"])
    elif arguments.command == "edge-e12-power":
        run_e12_power(root)
        print(root / "reports" / "e12_power.json")
    elif arguments.command == "edge-e13-universe":
        print(write_universe_report(root)["primary_events"])
    elif arguments.command == "edge-e13-sample":
        print(len(run_e13_sample(root, dict(os.environ))["sample"]))
    elif arguments.command == "edge-e13-listing":
        print(run_e13_listing_gate(root)["sample_gate"]["passed"])
    elif arguments.command == "edge-e13-cached-series":
        print(len(run_e13_cached_series(root)["rows"]))
    elif arguments.command == "edge-e13-power":
        run_e13_power(root)
        print(root / "reports" / "e13_power.json")
    elif arguments.command == "edge-e13-priority":
        run_e13_priority(root, dict(os.environ))
        print(root / "reports" / "e13_priority.json")
    elif arguments.command == "edge-e8-economics":
        run_e8_economics(root)
        print(root / "reports" / "edge_e8_economics.md")
    elif arguments.command == "fetch-e2-gate":
        print(fetch_e2_gate(root, YahooChartProvider()))
    elif arguments.command == "e2-gate":
        run_e2_gate(data_root / arguments.snapshot, root)
        print(root / "reports" / "edge_e2_gate.md")
    elif arguments.command == "fetch-e1":
        print(fetch_e1(root, YahooChartProvider()))
    elif arguments.command == "e1-dates":
        for ticker, ex_date in sample_e1_dates(data_root / arguments.snapshot, root):
            print(ticker, ex_date)
    elif arguments.command == "edge-e1":
        run_e1(data_root / arguments.snapshot, root)
        print(root / "reports" / "edge_e1_evaluation.md")
    elif arguments.command == "strategy-b":
        run_strategy_b(data_root / arguments.snapshot, config, load_strategy_b(root / "config"), root)
        print(root / "reports" / "strategy_b_evaluation.md")
    elif arguments.command == "check":
        merged = with_strategy_b_instruments(config, load_strategy_b(root / "config"))
        report = quality_report(data_root / arguments.snapshot, merged)
        for name, issues in report.items():
            print(name, "ok" if not issues else "")
            for issue in issues:
                print(f"  {issue.severity:8} {issue.code:30} {issue.detail}")
    elif arguments.command == "portfolio":
        settings = load_robustness(root / "config")
        strategy_b = json.loads((root / "reports" / "strategy_b_evaluation.json").read_text())
        run_portfolio_review(data_root / settings["snapshot"], config, settings, root / "config" / "isk_tax.toml", strategy_b, root.resolve().parent / "data", root)
        print(root / "reports" / "portfolio_robustness.md")
    elif arguments.command == "costs":
        run_cost_load(config, root)
        print(root / "reports" / "ibkr_cost_load.md")
    else:
        run_baseline_research(data_root / arguments.snapshot, config, root)
        print(root / "reports" / "strategy_a_baseline.md")


if __name__ == "__main__":
    main()
