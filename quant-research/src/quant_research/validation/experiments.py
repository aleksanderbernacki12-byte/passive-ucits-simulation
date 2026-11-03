"""Append-only record of every run, including failures, so the number of attempts stays visible."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def file_digest(paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


class ExperimentRegistry:
    def __init__(self, path: Path) -> None:
        self.path = path

    def record(
        self,
        name: str,
        configuration: dict[str, Any],
        snapshot_id: str,
        results: dict[str, Any],
        status: str,
        note: str = "",
        code_digest: str = "",
    ) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "recorded_at": datetime.now(UTC).isoformat(),
            "name": name,
            "status": status,
            "note": note,
            "snapshot_id": snapshot_id,
            "code_digest": code_digest,
            "configuration": configuration,
            "results": results,
        }
        with self.path.open("a") as handle:
            handle.write(json.dumps(row, default=str) + "\n")

    def read(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line]

    def count_trials(self, snapshot_id: str) -> int:
        return sum(row["snapshot_id"] == snapshot_id for row in self.read())
