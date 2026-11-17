"""Pre-commit check: refuse staged files that look like licensed vendor data or carry synthetic test markers.

Usage: python audit/check_no_licensed_data.py [--repo PATH]   (exit 1 and a file list on violation; file content is never printed)."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

MARKER = re.compile("QR_SYNTHETIC_" + "LICENSED_MARKER")  # split so this file does not trip its own check
VENDOR_HEADER = re.compile(r"^\s*\"?(ticker|permaticker)\"?\s*,.*\b(closeadj|closeunadj|permaticker|secfilings|lastpricedate)\b", re.I | re.M)
VENDOR_NAME = re.compile(r"SHARADAR_[A-Z0-9]+\.(csv|zip|parquet)$", re.I)
EXPORT_DIR = "reports/sharadar/"
MAX_BYTES = 5_000_000


def staged_files(repo: Path) -> list[str]:
    output = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"],
                            check=True, capture_output=True).stdout.decode()
    return [name for name in output.split("\0") if name]


def staged_blob(repo: Path, name: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), "show", f":{name}"], check=True, capture_output=True).stdout


def violations(name: str, blob: bytes) -> list[str]:
    found = []
    if VENDOR_NAME.search(name):
        found.append("vendor file name")
    if len(blob) > MAX_BYTES:
        found.append("file larger than 5 MB")
    text = blob.decode("utf-8", "replace")
    if MARKER.search(text):
        found.append("synthetic licensed marker")
    if VENDOR_HEADER.search(text):
        found.append("vendor table header")
    if name.split("quant-research/", 1)[-1].startswith(EXPORT_DIR) and name.endswith(".json"):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
        from quant_research.licensed.export import EVALUATION_FIELDS, RESEARCH_FIELDS

        allowed = set(RESEARCH_FIELDS) | set(EVALUATION_FIELDS) | {"evaluation", "section_8_approval_reference", "config_sha256"}
        try:
            keys = set(json.loads(text))
        except (json.JSONDecodeError, TypeError):
            keys = {"<not a JSON object>"}
        if keys - allowed:
            found.append("export with fields outside the allowlist")
    return found


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    repo = parser.parse_args().repo
    bad = {name: problems for name in staged_files(repo) if (problems := violations(name, staged_blob(repo, name)))}
    for name, problems in bad.items():
        print(f"refused: {name}: {', '.join(problems)}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
