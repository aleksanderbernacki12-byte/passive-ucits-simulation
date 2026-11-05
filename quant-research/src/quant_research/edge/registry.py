"""Machine-readable hypothesis registry. No status means a verified edge, on purpose."""

import json
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = (
    "id", "name", "status", "research_source", "mechanism", "universe", "signal", "entry_exit", "horizon",
    "capital_requirement", "data_prerequisites", "falsification", "validation", "experiments",
)
ALLOWED_STATUSES = frozenset(
    {
        "idea", "evidence_gathering", "data_blocked", "low_priority", "ready_for_preregistration", "testing", "rejected",
        "provisionally_supported", "forward_validation",
    }
)


def load_hypotheses(path: Path) -> dict[str, Any]:
    payload: dict[str, Any] = json.loads(path.read_text())
    return payload


def validate_hypotheses(payload: dict[str, Any]) -> None:
    seen: set[str] = set()
    for row in payload["hypotheses"]:
        for field in REQUIRED_FIELDS:
            if field not in row:
                raise ValueError(f"{row.get('id', '?')} is missing {field}")
        if row["status"] not in ALLOWED_STATUSES:
            raise ValueError(f"{row['id']} has unknown status {row['status']}")
        if row["id"] in seen:
            raise ValueError(f"duplicate id {row['id']}")
        seen.add(row["id"])
