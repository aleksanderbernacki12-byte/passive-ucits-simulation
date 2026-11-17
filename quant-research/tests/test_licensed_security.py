"""Deliberate exposure attempts with synthetic licensed data carrying a recognisable marker."""

import io
import json
import os
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from quant_research.licensed.export import ExportRefused, build_export, write_export
from quant_research.licensed.guard import LicensedAccessError, LicensedRoot, licensed_session
from quant_research.research_sharadar_gates import run_sharadar_gate
from tests.sharadar_synthetic import MARKER, ROOT, build_world


def private_root(tmp_path: Path) -> LicensedRoot:
    path = (tmp_path / "root").resolve()
    path.mkdir(mode=0o700)
    os.chmod(path, 0o700)
    (path / "data.csv").write_text(f"secret,{MARKER}\n")
    return LicensedRoot(path)


def test_direct_relative_and_escaping_paths_are_refused(tmp_path: Path) -> None:
    root = private_root(tmp_path)
    (tmp_path / "outside.csv").write_text(MARKER)
    for attempt in ("/etc/hosts", "../outside.csv", "./../outside.csv", ""):
        with pytest.raises(LicensedAccessError):
            root.resolve(attempt)
    with root.open_text("data.csv") as handle:
        assert MARKER in handle.read()


def test_symlinks_are_refused_below_and_as_the_root(tmp_path: Path) -> None:
    root = private_root(tmp_path)
    (tmp_path / "outside.csv").write_text(MARKER)
    (root.path / "link.csv").symlink_to(tmp_path / "outside.csv")
    with pytest.raises(LicensedAccessError):
        root.open_text("link.csv")
    (tmp_path / "alias").symlink_to(root.path)
    with pytest.raises(LicensedAccessError, match="symbolic"):
        LicensedRoot((tmp_path / "alias").absolute())


def test_root_must_be_private_outside_git_and_outside_forbidden_parents(tmp_path: Path) -> None:
    open_root = (tmp_path / "open").resolve()
    open_root.mkdir()
    os.chmod(open_root, 0o755)
    with pytest.raises(LicensedAccessError, match="chmod 700"):
        LicensedRoot(open_root)
    with pytest.raises(LicensedAccessError, match="Git"):
        LicensedRoot(ROOT / "src")
    root = private_root(tmp_path)
    with pytest.raises(LicensedAccessError, match="forbidden"):
        LicensedRoot(root.path, forbidden_parents=(tmp_path.resolve(),))
    with pytest.raises(LicensedAccessError, match="not set"):
        LicensedRoot.from_environment({})


def test_session_blocks_subprocess_network_and_keeps_temp_files_inside(tmp_path: Path) -> None:
    root = private_root(tmp_path)
    console = io.StringIO()
    with licensed_session(root, "probe", console):
        with pytest.raises(LicensedAccessError):
            subprocess.run(["cat", str(root.path / "data.csv")], check=False)
        with pytest.raises(LicensedAccessError):
            os.system("true")
        with pytest.raises(LicensedAccessError):
            socket.create_connection(("example.com", 443), timeout=1)
        with tempfile.NamedTemporaryFile("w", delete=False) as handle:
            handle.write(MARKER)
        assert Path(handle.name).parent == root.path / "tmp"
    assert subprocess.Popen is not None and tempfile.tempdir != str(root.path / "tmp")
    assert console.getvalue() == ""


def test_exceptions_carrying_licensed_content_reach_only_the_licensed_log(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = private_root(tmp_path)
    console = io.StringIO()
    with pytest.raises(SystemExit):
        with licensed_session(root, "boom", console):
            with root.open_text("data.csv") as handle:
                raise ValueError(f"bad row {handle.read()}")
    captured = capsys.readouterr()
    assert MARKER not in console.getvalue() + captured.out + captured.err
    assert "ValueError" in console.getvalue()
    logs = list((root.path / "logs").iterdir())
    assert len(logs) == 1 and MARKER in logs[0].read_text()


def test_corrupt_licensed_file_fails_quietly_in_the_full_runner(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    world = build_world(tmp_path, securities=12, events=5)
    sep = world.root / "sharadar" / "SHARADAR_SEP.csv"
    sep.write_text(sep.read_text().replace("2009-03-02", f"{MARKER}", 1))
    console = io.StringIO()
    with pytest.raises(SystemExit):
        run_sharadar_gate("E12", world.export, None, console=console, environment=world.environment)
    captured = capsys.readouterr()
    assert MARKER not in console.getvalue() + captured.out + captured.err
    assert not (world.export / "E12_export.json").exists()


def test_export_refuses_anything_but_allowlisted_numbers_and_words(tmp_path: Path) -> None:
    good = {"hypothesis": "E12", "P1": "pass", "sigma_m_median": 0.015}
    assert build_export(good, {"C1": "pass", "events_total": 10}, None)["evaluation"] == "not_exported_section_8"
    assert build_export(good, {"C1": "pass"}, "SHARADAR-OK-1")["C1"] == "pass"
    for research in ({**good, "ticker": "AAPL"}, {**good, "P1": MARKER}, {**good, "sigma_m_median": float("nan")},
                     {**good, "hypothesis": "E99"}, {**good, "months": True}):
        with pytest.raises(ExportRefused):
            build_export(research, {}, None)
    with pytest.raises(ExportRefused):
        build_export(good, {"gate": MARKER}, "SHARADAR-OK-1")
    with pytest.raises(ExportRefused):
        build_export(good, {}, f"{MARKER}")
    with pytest.raises(ExportRefused):
        write_export({**good, "rows": [1, 2]}, tmp_path / "x.json")
    write_export(build_export(good, {}, None), tmp_path / "ok.json")
    assert MARKER not in (tmp_path / "ok.json").read_text()


def git(repo: Path, *arguments: str) -> None:
    subprocess.run(["git", "-C", str(repo), *arguments], check=True, capture_output=True)


def test_git_staging_check_refuses_markers_vendor_tables_and_bad_exports(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    checker = [sys.executable, str(ROOT / "audit" / "check_no_licensed_data.py"), "--repo", str(repo)]
    (repo / "notes.md").write_text("plain text\n")
    git(repo, "add", "notes.md")
    assert subprocess.run(checker, capture_output=True).returncode == 0
    cases = {
        "leak.txt": f"note {MARKER}\n",
        "prices.csv": ",".join(["ticker", "date", "open", "close", "closeadj", "closeunadj"]) + "\nX,2020-01-02,1,1,1,1\n",
        "SHARADAR_SEP.csv": "anything\n",
        "quant-research/reports/sharadar/E12_export.json": json.dumps({"hypothesis": "E12", "tickers": ["X"]}),
    }
    for name, content in cases.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        git(repo, "add", name)
        result = subprocess.run(checker, capture_output=True, text=True)
        assert result.returncode == 1 and name in result.stdout and MARKER not in result.stdout
        git(repo, "rm", "-q", "--cached", name)


def test_other_account_files_are_unreadable_to_this_account() -> None:
    """The primary control: macOS permissions. /var/root belongs to root with mode 700, like the licensed account will."""
    private = Path("/var/root")
    if os.geteuid() == 0 or not private.exists():
        pytest.skip("needs a non-root user and /var/root")
    with pytest.raises(PermissionError):
        list(private.iterdir())
    result = subprocess.run(["ls", str(private)], capture_output=True, text=True)
    assert result.returncode != 0


def test_schema_check_prints_only_fixed_column_names(tmp_path: Path) -> None:
    from quant_research.research_sharadar_gates import run_schema_check

    world = build_world(tmp_path, securities=6, events=3)
    console = io.StringIO()
    assert run_schema_check(console, world.environment)
    actions = world.root / "sharadar" / "SHARADAR_ACTIONS.csv"
    actions.write_text(f"date,{MARKER},ticker,value\n")
    console = io.StringIO()
    assert not run_schema_check(console, world.environment)
    assert "missing action" in console.getvalue() and MARKER not in console.getvalue()


def test_schema_check_fails_when_secfilings_carries_no_cik(tmp_path: Path) -> None:
    import pandas as pd

    from quant_research.research_sharadar_gates import run_schema_check

    world = build_world(tmp_path, securities=6, events=3)
    console = io.StringIO()
    assert run_schema_check(console, world.environment)
    assert console.getvalue().count(": ok") == 6
    path = world.root / "sharadar" / "SHARADAR_TICKERS.csv"
    tickers = pd.read_csv(path, dtype=str)
    tickers["secfilings"] = f"https://example.invalid/{MARKER}"
    tickers.to_csv(path, index=False)
    console = io.StringIO()
    assert not run_schema_check(console, world.environment)
    assert "cik_in_secfilings: fail" in console.getvalue() and MARKER not in console.getvalue()
