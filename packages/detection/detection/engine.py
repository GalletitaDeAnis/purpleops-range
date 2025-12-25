from __future__ import annotations
from pathlib import Path
from typing import Any, Dict, List, Tuple
from .loader import load_rules as _load_rules
from .matcher import match_rule
from .rule_schema import Rule

DEFAULT_RULES_DIR = Path(__file__).parent / "rules"

def load_rules(rules_dir: Path | None = None) -> List[Rule]:
    return _load_rules(rules_dir or DEFAULT_RULES_DIR)

def evaluate_rules(event: Dict[str, Any], rules: List[Rule]) -> List[Tuple[Rule, str]]:
    hits = []
    for r in rules:
        ok, trace = match_rule(event, r)
        if ok:
            hits.append((r, trace))
    return hits
