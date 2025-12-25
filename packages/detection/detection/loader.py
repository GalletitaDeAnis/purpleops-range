from __future__ import annotations
import yaml
from pathlib import Path
from typing import List
from .rule_schema import Rule, Condition

def load_rules(rules_dir: Path) -> List[Rule]:
    rules: List[Rule] = []
    for path in sorted(rules_dir.glob("*.yml")) + sorted(rules_dir.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        conds = [Condition(**c) for c in (data.get("conditions") or [])]
        rules.append(
            Rule(
                rule_id=data["id"],
                title=data["title"],
                description=data.get("description", ""),
                severity=data.get("severity", "medium"),
                confidence=float(data.get("confidence", 0.6)),
                when_event_type=data.get("when_event_type"),
                conditions=conds,
                rationale=data.get("rationale", ""),
                tags=data.get("tags", []),
            )
        )
    return rules
