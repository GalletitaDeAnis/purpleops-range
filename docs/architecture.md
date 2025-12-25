# Architecture

PurpleOps Range is a **safe purple team + DFIR** starter kit that closes the loop:

**ATT&CK scenario (benign)** → **telemetry** → **detection** → **forensic timeline** → **report & lessons learned**

## Components

### Web (Next.js)
- Case list / create
- Evidence upload
- Timeline viewer
- Findings viewer

### API (FastAPI)
- Case CRUD (MVP: create/list/get)
- Evidence upload (ZIP) + SHA-256 hashing
- Timeline retrieval
- Findings retrieval
- Audit log trail (stored, exposed later)

### Worker (Celery)
- Evidence processing pipeline:
  1) download ZIP from MinIO
  2) validate hash (chain-of-custody signal)
  3) parse synthetic `events.jsonl`
  4) normalize events → DB
  5) run detections → Findings
  6) update Evidence status

### Data Plane
- Postgres: cases, evidence, events, findings, audit logs
- Redis: Celery broker/backend
- MinIO: evidence blobs

## Data Flow

1) User creates a case in the UI.
2) User uploads an evidence ZIP (synthetic dataset).
3) API stores evidence in MinIO and queues `process_evidence(evidence_id)`.
4) Worker parses and writes events, then evaluates YAML rules and creates findings.
5) UI auto-refreshes to show timeline + findings.

## Extensibility
- Add sensors/collectors: Sysmon/osquery/Zeek/Suricata
- Add correlation rules: multi-event bursts, sequences, thresholds
- Add reporting: PDF export, executive summary templates
- Add RBAC/auth: real users, teams, access policies
