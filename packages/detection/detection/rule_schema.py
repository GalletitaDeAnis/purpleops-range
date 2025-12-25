from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

@dataclass
class Condition:
    field: str              # e.g., "event_type" or "details.process_name"
    op: str                 # equals|contains|regex|in
    value: Any

@dataclass
class Rule:
    rule_id: str
    title: str
    description: str = ""
    severity: str = "medium"
    confidence: float = 0.6
    when_event_type: Optional[str] = None
    conditions: List[Condition] = field(default_factory=list)
    rationale: str = ""
    tags: List[str] = field(default_factory=list)
