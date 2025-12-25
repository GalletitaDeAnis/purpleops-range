# PurpleOps Range (Starter Kit)

**PurpleOps Range** is a safe, portfolio-grade **Purple Team + DFIR** project:
- **Scenario-driven ATT&CK emulation (benign/synthetic)**
- **Telemetry normalization + timeline**
- **Rule-based detections (Sigma-like YAML) + IOC matching**
- **Case management + chain-of-custody hashing**
- **Reports + post-mortem learning**

> ⚠️ **Safety & ethics:** This repo intentionally avoids offensive exploitation and does not provide instructions to compromise real systems.
> Scenarios generate **synthetic logs** and focus on **detection + forensics** in authorized labs.

---

## Architecture (high-level)

- **Web:** Next.js dashboard (cases, evidence upload, timeline, findings)
- **API:** FastAPI (cases/evidence/events/findings/audit)
- **Worker:** Celery jobs (unzip, hash, parse, detect, report)
- **DB:** PostgreSQL
- **Queue/Cache:** Redis
- **Storage:** MinIO (S3-compatible)
- **Rules:** YAML detection rules (Sigma-like)
- **Scenarios:** ATT&CK-mapped, safe emulation specs + demo datasets

See: `docs/architecture.md`

---

## Quickstart (Docker)

1) Copy env:
```bash
cp .env.example .env
```

2) Start:
```bash
make up
```

3) Open:
- Web UI: http://localhost:3000
- API docs: http://localhost:8080/docs

4) Generate demo evidence zips:
```bash
make demo
```

5) Seed demo cases into the platform (optional):
```bash
make seed
```

---

## Demo scenarios (safe)

- `S01-auth-anomaly` — suspicious login patterns (ATT&CK: T1078, T1110)
- `S02-persistence-sim` — simulated persistence indicators (ATT&CK: T1053.005, T1547)
- `S03-discovery-sim` — benign discovery telemetry (ATT&CK: T1087, T1082)
- `S04-exfil-sim` — synthetic exfil-like spikes (ATT&CK: T1041)

---

## What recruiters should see

- Strong DFIR fundamentals (timeline, custody, reporting)
- Purple teaming mindset (ATT&CK scenarios → detections → lessons learned)
- Engineering maturity (monorepo structure, CI, docker-compose, tests, docs)

---

## Repo map

- `apps/api` — FastAPI service
- `apps/worker` — Celery worker
- `apps/web` — Next.js UI
- `packages/*` — shared libs (core, detection, dfir)
- `scenarios/*` — scenario definitions
- `datasets/` — demo evidence zips created by scripts
- `docs/` — architecture, threat model, ATT&CK mapping, chain-of-custody

---

## License
MIT (see `LICENSE`)
