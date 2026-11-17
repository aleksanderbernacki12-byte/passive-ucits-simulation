"""Access guard for the licensed-data root: path checks, no symlinks, no network, no subprocesses, quiet failures."""

import contextlib
import os
import socket
import stat
import subprocess
import sys
import tempfile
import traceback
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NoReturn, TextIO

ROOT_VARIABLE = "QR_LICENSED_ROOT"


class LicensedAccessError(Exception):
    """Raised for refused access. Messages never contain licensed content."""


def _has_symlink_component(path: Path) -> bool:
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        if current.is_symlink():
            return True
    return False


def _inside_git_worktree(path: Path) -> bool:
    return any((parent / ".git").exists() for parent in (path, *path.parents))


class LicensedRoot:
    """The only directory licensed files may be read from or written to."""

    def __init__(self, path: Path, *, forbidden_parents: tuple[Path, ...] = ()) -> None:
        if not path.is_absolute():
            raise LicensedAccessError("licensed root must be an absolute path")
        if _has_symlink_component(path):
            raise LicensedAccessError("licensed root must not contain symbolic links")
        if not path.is_dir():
            raise LicensedAccessError("licensed root does not exist")
        if _inside_git_worktree(path):
            raise LicensedAccessError("licensed root must not be inside a Git working tree")
        for parent in forbidden_parents:
            if path == parent or parent in path.parents:
                raise LicensedAccessError("licensed root is inside a forbidden directory")
        info = path.stat()
        if info.st_uid != os.getuid():
            raise LicensedAccessError("licensed root must be owned by the running account")
        if stat.S_IMODE(info.st_mode) & 0o077:
            raise LicensedAccessError("licensed root must not be accessible to group or others (chmod 700)")
        self.path = path

    @classmethod
    def from_environment(cls, environment: dict[str, str] | None = None, *, forbidden_parents: tuple[Path, ...] = ()) -> "LicensedRoot":
        value = (environment if environment is not None else dict(os.environ)).get(ROOT_VARIABLE, "")
        if not value:
            raise LicensedAccessError(f"{ROOT_VARIABLE} is not set")
        return cls(Path(value), forbidden_parents=forbidden_parents)

    def resolve(self, relative: str) -> Path:
        """A file path below the root; absolute paths, '..' and symlinks anywhere below the root are refused."""
        candidate = Path(relative)
        if candidate.is_absolute() or ".." in candidate.parts or not candidate.parts:
            raise LicensedAccessError("only plain relative paths below the licensed root are allowed")
        current = self.path
        for part in candidate.parts:
            current = current / part
            if current.is_symlink():
                raise LicensedAccessError("symbolic links are refused below the licensed root")
        return current

    def open_text(self, relative: str) -> TextIO:
        path = self.resolve(relative)
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            os.close(descriptor)
            raise LicensedAccessError("only regular files can be opened")
        return os.fdopen(descriptor, "r", encoding="utf-8", newline="")

    def private_directory(self, relative: str) -> Path:
        path = self.resolve(relative)
        path.mkdir(mode=0o700, parents=True, exist_ok=True)
        os.chmod(path, 0o700)
        return path


def _refuse(*_: Any, **__: Any) -> NoReturn:
    raise LicensedAccessError("network and subprocess access are disabled while licensed data is loaded")


@contextlib.contextmanager
def licensed_session(root: LicensedRoot, stage: str, stdout: TextIO | None = None) -> Iterator[None]:
    """Run code that touches licensed data: temp files inside the root, no network, no subprocess, sanitized failures.

    On any exception the full traceback is written to <root>/logs only; the console gets the stage and exception type."""
    console = stdout if stdout is not None else sys.stdout
    saved_tempdir = tempfile.tempdir
    saved: list[tuple[Any, str, Any]] = [
        (socket.socket, "connect", socket.socket.connect),
        (socket.socket, "connect_ex", socket.socket.connect_ex),
        (socket, "create_connection", socket.create_connection),
        (socket, "getaddrinfo", socket.getaddrinfo),
        (subprocess, "Popen", subprocess.Popen),
        (os, "system", os.system),
    ]
    tempfile.tempdir = str(root.private_directory("tmp"))
    for owner, name, _ in saved:
        setattr(owner, name, _refuse)
    try:
        yield
    except BaseException as error:
        logs = root.private_directory("logs")
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        (logs / f"{stage}-{stamp}.log").write_text("".join(traceback.format_exception(error)))
        console.write(f"{stage}: failed ({type(error).__name__}); details only in the licensed log directory\n")
        raise SystemExit(2) from None
    finally:
        for owner, name, original in saved:
            setattr(owner, name, original)
        tempfile.tempdir = saved_tempdir


def run_guarded(root: LicensedRoot, stage: str, action: Callable[[], None]) -> None:
    with licensed_session(root, stage):
        action()
