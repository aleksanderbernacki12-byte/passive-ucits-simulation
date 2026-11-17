"""Allowlisted export of aggregate gate results from the licensed account.

Two classes of field:
- research: power results (sigma_m, MDE). Kept as research outputs under the licence (section 10).
- evaluation: coverage and adjustment checks. These are conclusions about the data's fitness, which section 8 forbids
  disclosing to outsiders without Sharadar's written approval, so they are exported only with an approval reference.
  Position counts are evaluation fields too: with the public SEC event counts they would reveal coverage.

Every value is a number, a bool or one of a few fixed words. No ticker, name, date, identifier or free text can pass."""

import json
import math
import re
from pathlib import Path
from typing import Any

HYPOTHESES = frozenset({"E12", "E14", "E15"})
WORDS = frozenset({"pass", "fail", "not_run", "not_exported_section_8"})

RESEARCH_FIELDS: dict[str, type | tuple[type, ...]] = {
    "hypothesis": str,
    "months": int,
    "months_with_positions": int,
    "placebo_portfolios": int,
    "sigma_m_median": float,
    "sigma_m_p10": float,
    "sigma_m_p90": float,
    "sigma_m_upper80_median": float,
    "sigma_m_upper80_limit": float,
    "mde_annual": float,
    "mde_annual_upper80": float,
    "residual_autocorrelation_median": float,
    "months_effective": float,
    "issuer_repeat_share": float,
    "volatility_ratio": float,
    "sigma_m_adjusted": float,
    "mde_annual_adjusted": float,
    "P1": str,
}
EVALUATION_FIELDS: dict[str, type | tuple[type, ...]] = {
    "events_total": int,
    "events_linked_share": float,
    "entry_price_share_active": float,
    "entry_price_share_delisted": float,
    "delisted_gap_pp": float,
    "ambiguous_link_share": float,
    "out_of_universe_share": float,
    "absent_share": float,
    "positions_executable": int,
    "mean_positions_per_month": float,
    "actions_checked": int,
    "actions_passed": int,
    "delisted_checked": int,
    "delisted_last_price_share": float,
    "placebo_unmatched_share": float,
    "placebo_fallback_share": float,
    "C1": str,
    "C2": str,
    "C3": str,
    "gate": str,
}
_HYPOTHESIS = re.compile(r"E1[245]")


class ExportRefused(Exception):
    """Raised when a report contains anything outside the allowlist."""


def _check(name: str, value: Any, expected: type | tuple[type, ...]) -> None:
    if expected is float:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise ExportRefused(f"field {name} must be a finite number")
        return
    if expected is int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ExportRefused(f"field {name} must be an integer")
        return
    if expected is str:
        if not isinstance(value, str):
            raise ExportRefused(f"field {name} must be a fixed word")
        if name == "hypothesis":
            if not _HYPOTHESIS.fullmatch(value) or value not in HYPOTHESES:
                raise ExportRefused("unknown hypothesis label")
        elif value not in WORDS:
            raise ExportRefused(f"field {name} has a value outside the allowed words")
        return
    raise ExportRefused(f"field {name} has an unsupported type")


def build_export(research: dict[str, Any], evaluation: dict[str, Any], approval_reference: str | None) -> dict[str, Any]:
    """Validate and merge; evaluation fields are replaced by a marker unless a written approval reference is given."""
    for name, value in research.items():
        if name not in RESEARCH_FIELDS:
            raise ExportRefused(f"field {name} is not on the research allowlist")
        _check(name, value, RESEARCH_FIELDS[name])
    for name, value in evaluation.items():
        if name not in EVALUATION_FIELDS:
            raise ExportRefused(f"field {name} is not on the evaluation allowlist")
        _check(name, value, EVALUATION_FIELDS[name])
    report: dict[str, Any] = dict(research)
    if approval_reference:
        if not re.fullmatch(r"[A-Za-z0-9-]{4,40}", approval_reference):
            raise ExportRefused("approval reference must be 4-40 letters, digits or hyphens")
        report.update(evaluation)
        report["section_8_approval_reference"] = approval_reference
    else:
        report["evaluation"] = "not_exported_section_8"
    return report


def write_export(report: dict[str, Any], destination: Path) -> None:
    allowed = set(RESEARCH_FIELDS) | set(EVALUATION_FIELDS) | {"evaluation", "section_8_approval_reference", "config_sha256"}
    if set(report) - allowed:
        raise ExportRefused("report has fields outside the allowlist")
    if "config_sha256" in report and not re.fullmatch(r"[0-9a-f]{64}", str(report["config_sha256"])):
        raise ExportRefused("config_sha256 must be 64 hexadecimal characters")
    destination.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
