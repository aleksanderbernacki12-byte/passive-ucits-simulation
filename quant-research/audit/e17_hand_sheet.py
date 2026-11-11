"""Write the E17-D1 hand-review sheet for the seeded sample. Reads cached SEC text only; prints, never edits results."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "src")
from quant_research.research_edge_e17 import load_events  # noqa: E402

ROOT = Path(".")
DOCS = ROOT / "data/raw/E17SEC/docs"


def doc(accession: str, name: str | None) -> str:
    for path in DOCS.glob(f"{accession}_*"):
        if name is None or re.sub(r"[^\w.-]", "_", name) in path.name:
            return path.read_text()
    return ""


def around(text: str, pattern: str, width: int = 260) -> str:
    found = re.search(pattern, text, re.I)
    return "" if found is None else re.sub(r"\s+", " ", text[max(0, found.start() - width) : found.end() + width])


analysis = json.loads((ROOT / "reports/e17_d1_analysis.json").read_text())
events = {event["event_id"]: event for event in load_events(ROOT)}
for number, event_id in enumerate(analysis["hand_sample_ids"], 1):
    event = events[event_id]
    text = doc(event["announcement_accession"], event.get("announcement_document"))
    print(f"===== {number}. {event_id} {event['target_name']}")
    print(f"  decision {event['decision_time']} form {event['announcement_form']} price {event['price']} symbol {event.get('symbol')} tag {event.get('first_exchange_tag')} report-listed {event.get('listed_in_report')}")
    print(f"  equity {event.get('equity_value')} tender {event.get('tender')} outcome {event.get('outcome')} at {event.get('outcome_time')} final {event.get('final_price')}")
    print(f"  HEAD: {re.sub(r'\\s+', ' ', text[:700])}")
    print(f"  PRICE: {around(text, re.escape(str(event['price']).rstrip('0').rstrip('.')))}")
    if event.get("outcome_accession"):
        outcome = doc(event["outcome_accession"], None)
        print(f"  OUTCOME: {around(outcome, r'terminat|completed|consummat|right to receive', 300)}")
