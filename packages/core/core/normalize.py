from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Dict

def parse_ts(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(float(value), tz=timezone.utc).replace(tzinfo=None)
    if isinstance(value, str):
        # Accept ISO 8601; store naive UTC
        v = value.replace("Z", "+00:00")
        try:
            dt = datetime.fromisoformat(v)
        except ValueError:
            # fallback common format
            dt = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        if dt.tzinfo:
            dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
        return dt
    raise ValueError(f"Unsupported timestamp: {value!r}")

def normalize_event(raw: Dict[str, Any]) -> Dict[str, Any]:
    required = ["timestamp", "host", "user", "source", "event_type"]
    for k in required:
        if k not in raw:
            raise ValueError(f"Missing key: {k}")
    return {
        "timestamp": parse_ts(raw["timestamp"]),
        "host": str(raw["host"]),
        "user": str(raw["user"]),
        "source": str(raw["source"]),
        "event_type": str(raw["event_type"]),
        "details": dict(raw.get("details") or {}),
    }
