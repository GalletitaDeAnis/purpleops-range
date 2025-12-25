from __future__ import annotations
from typing import Any, Dict, List

def build_story(events: List[Dict[str, Any]], max_items: int = 8) -> List[Dict[str, Any]]:
    """
    Very small helper to pick a 'story mode' subset from a timeline.
    Strategy (MVP):
      - Always include earliest & latest
      - Prefer events that have detection-relevant types
    """
    if not events:
        return []
    key_types = {"auth.login", "system.task_created", "process.start", "net.bytes_sent"}
    scored = []
    for i, e in enumerate(events):
        score = 0
        if e.get("event_type") in key_types:
            score += 2
        if (e.get("details") or {}).get("exfil_spike") is True:
            score += 3
        if (e.get("details") or {}).get("failure_burst") is True:
            score += 2
        scored.append((score, i, e))
    scored.sort(reverse=True, key=lambda t: (t[0], -t[1]))
    picks = {0, len(events) - 1}
    for _, i, _ in scored:
        if len(picks) >= max_items:
            break
        picks.add(i)
    return [events[i] for i in sorted(picks)]
