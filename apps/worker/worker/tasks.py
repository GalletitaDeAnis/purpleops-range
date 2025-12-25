from __future__ import annotations

import io
import json
import zipfile
import hashlib
from collections import defaultdict
from typing import Any, Dict, List

from celery.utils.log import get_task_logger
from sqlmodel import select

from worker.celery_app import celery_app
from worker.db import init_db, get_session
from worker.models import Evidence, Event, Finding, AuditLog
from worker.storage import get_object_bytes

from core.normalize import normalize_event
from detection.engine import load_rules, evaluate_rules
from dfir.timeline import build_story

log = get_task_logger(__name__)

def sha256_bytes(data: bytes) -> str:
    h = hashlib.sha256()
    h.update(data)
    return h.hexdigest()

@celery_app.task(name="worker.tasks.process_evidence")
def process_evidence(evidence_id: int) -> Dict[str, Any]:
    init_db()
    rules = load_rules()
    session = get_session()

    evidence = session.get(Evidence, evidence_id)
    if not evidence:
        log.error("Evidence not found: %s", evidence_id)
        return {"ok": False, "error": "evidence_not_found"}

    try:
        evidence.status = "processing"
        session.add(evidence)
        session.add(AuditLog(case_id=evidence.case_id, action="evidence.processing", meta={"evidence_id": evidence.id}))
        session.commit()

        blob = get_object_bytes(evidence.s3_key)
        digest = sha256_bytes(blob)
        if digest != evidence.sha256:
            session.add(AuditLog(case_id=evidence.case_id, action="evidence.hash_mismatch", meta={"expected": evidence.sha256, "got": digest}))
            session.commit()
            log.warning("Hash mismatch for evidence %s", evidence_id)

        z = zipfile.ZipFile(io.BytesIO(blob))
        # Expect events.jsonl in root or under evidence/
        events_path = None
        for name in z.namelist():
            if name.endswith("events.jsonl") or name.endswith("events.json"):
                events_path = name
                break
        if not events_path:
            raise RuntimeError("No events.jsonl/events.json found in evidence zip")

        raw_events: List[Dict[str, Any]] = []
        if events_path.endswith(".jsonl"):
            for line in z.read(events_path).decode("utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                raw_events.append(json.loads(line))
        else:
            raw = json.loads(z.read(events_path).decode("utf-8"))
            if isinstance(raw, list):
                raw_events = raw
            else:
                raw_events = raw.get("events", [])

        inserted_event_ids: List[int] = []
        normalized_events: List[Dict[str, Any]] = []
        for r in raw_events:
            ev = normalize_event(r)
            normalized_events.append(ev)
            row = Event(
                case_id=evidence.case_id,
                evidence_id=evidence.id,
                timestamp=ev["timestamp"],
                host=ev["host"],
                user=ev["user"],
                source=ev["source"],
                event_type=ev["event_type"],
                details=ev["details"],
            )
            session.add(row)
            session.flush()
            inserted_event_ids.append(row.id)  # type: ignore[arg-type]
        session.commit()

        # Remove old findings for this evidence (re-run friendly)
        old = session.exec(select(Finding).where(Finding.evidence_id == evidence.id)).all()
        for f in old:
            session.delete(f)
        session.commit()

        by_rule: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"event_ids": [], "traces": [], "rule": None})
        for row_id, ev in zip(inserted_event_ids, normalized_events):
            hits = evaluate_rules(ev, rules)
            for rule, trace in hits:
                rec = by_rule[rule.rule_id]
                rec["rule"] = rule
                rec["event_ids"].append(int(row_id))
                rec["traces"].append(trace)

        for rule_id, rec in by_rule.items():
            rule = rec["rule"]
            if not rule:
                continue
            rationale = rule.rationale or "Matched rule conditions."
            # Add a short explanation trace for transparency (bounded)
            trace_preview = "; ".join(rec["traces"][:3])
            rationale_full = f"{rationale}\n\nWhy it matched (sample): {trace_preview}"
            finding = Finding(
                case_id=evidence.case_id,
                evidence_id=evidence.id,
                rule_id=rule.rule_id,
                title=rule.title,
                severity=rule.severity,
                confidence=rule.confidence,
                rationale=rationale_full,
                matched_event_ids=rec["event_ids"],
            )
            session.add(finding)
        session.commit()

        # Story mode snapshot to audit (for demo)
        story = build_story([{"event_type": e["event_type"], "details": e["details"]} for e in normalized_events])
        session.add(AuditLog(case_id=evidence.case_id, action="case.story_built", meta={"evidence_id": evidence.id, "story_len": len(story)}))
        evidence.status = "processed"
        session.add(evidence)
        session.add(AuditLog(case_id=evidence.case_id, action="evidence.processed", meta={"evidence_id": evidence.id, "events": len(normalized_events), "findings": len(by_rule)}))
        session.commit()

        return {"ok": True, "events": len(normalized_events), "findings": len(by_rule)}

    except Exception as e:
        log.exception("Processing failed for evidence %s", evidence_id)
        evidence.status = "failed"
        session.add(evidence)
        session.add(AuditLog(case_id=evidence.case_id, action="evidence.failed", meta={"evidence_id": evidence.id, "error": str(e)}))
        session.commit()
        return {"ok": False, "error": str(e)}
    finally:
        session.close()
