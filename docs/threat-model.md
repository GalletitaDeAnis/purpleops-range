# Threat Model (MVP)

This starter kit is designed for **authorized labs** and synthetic datasets.

## Assets
- Evidence ZIPs (uploaded)
- Parsed events / findings
- Audit logs
- Credentials: DB, MinIO, Redis

## Trust boundaries
- Browser → Web container
- Web → API (HTTP)
- API → DB / MinIO / Redis
- Worker → DB / MinIO

## Key threats & mitigations (MVP)
- **Untrusted file upload**: evidence ZIP is untrusted input.
  - Mitigation: parse only expected files (`events.jsonl`), bounded size recommended, no extraction to filesystem in MVP.
- **Credential leakage**:
  - Mitigation: `.env` ignored, `.env.example` only; use secret scanning in CI.
- **Privilege escalation in containers**:
  - Mitigation: run with least privileges (future hardening), network segmentation in production.
- **Data tampering**:
  - Mitigation: SHA-256 hashing recorded; mismatch logs to audit.
- **Supply chain**:
  - Mitigation: pinned deps, CodeQL, CI checks.

## Non-goals
- This repo does not provide exploit code or instructions for compromising real networks.
