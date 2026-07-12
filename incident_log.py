import json, os
from datetime import datetime, timezone

LOG_PATH = "incidents.jsonl"

def log_incident(customer_id: str, kind: str, detail: dict):
    """Append one incident as a JSON line. Immutable-append pattern:
    we never edit or delete lines, only add — this is audit-friendly."""
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "customer_id": customer_id,
        "kind": kind,          # e.g. "NUMERIC_VERIFICATION_FAILED"
        "detail": detail,
    }
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(record) + "\n")
    return record