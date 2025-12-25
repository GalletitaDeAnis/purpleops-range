from __future__ import annotations
import re
from typing import Any, Dict, Tuple
from .rule_schema import Rule, Condition

def _get_field(event: Dict[str, Any], field: str) -> Any:
    if field.startswith("details."):
        cur = event.get("details") or {}
        for part in field.split(".")[1:]:
            if not isinstance(cur, dict):
                return None
            cur = cur.get(part)
        return cur
    return event.get(field)

def _match_condition(event: Dict[str, Any], c: Condition) -> Tuple[bool, str]:
    v = _get_field(event, c.field)
    op = c.op.lower()
    target = c.value

    if op == "equals":
        return (v == target, f"{c.field} == {target!r}")
    if op == "contains":
        if v is None:
            return (False, f"{c.field} contains {target!r}")
        return (str(target).lower() in str(v).lower(), f"{c.field} contains {target!r}")
    if op == "regex":
        if v is None:
            return (False, f"{c.field} =~ {target!r}")
        return (re.search(str(target), str(v), flags=re.IGNORECASE) is not None, f"{c.field} =~ {target!r}")
    if op == "in":
        try:
            return (v in target, f"{c.field} in {target!r}")
        except TypeError:
            return (False, f"{c.field} in {target!r}")
    return (False, f"unsupported op {op}")

def match_rule(event: Dict[str, Any], rule: Rule) -> Tuple[bool, str]:
    if rule.when_event_type and event.get("event_type") != rule.when_event_type:
        return (False, "event_type mismatch")
    traces = []
    for c in rule.conditions:
        ok, why = _match_condition(event, c)
        traces.append(f"{'OK' if ok else 'NO'}: {why}")
        if not ok:
            return (False, "; ".join(traces))
    return (True, "; ".join(traces))
