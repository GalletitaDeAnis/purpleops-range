#!/usr/bin/env python3
"""Generate synthetic evidence zips for safe purple-team demo.

Output: datasets/*.zip
Each zip contains:
  - meta.json
  - events.jsonl

The events are synthetic and *do not* represent real compromise instructions.
"""

from __future__ import annotations
import json
import os
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets"
OUT.mkdir(exist_ok=True)

def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")

def write_zip(path: Path, meta: dict, events: list[dict]) -> None:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("meta.json", json.dumps(meta, indent=2))
        z.writestr("events.jsonl", "\n".join(json.dumps(e) for e in events) + "\n")

def case01_auth_persist() -> tuple[dict, list[dict]]:
    now = datetime.now(timezone.utc)
    host = "WS-COCH-01"
    user = "paolo"
    ip = "10.0.0.55"

    events = []
    t = now - timedelta(minutes=25)

    # Simulated auth failures
    for i in range(6):
        events.append({
            "timestamp": iso(t + timedelta(seconds=i*12)),
            "host": host, "user": user, "source": "auth", "event_type": "auth.login",
            "details": {"result": "failure", "reason": "invalid_password", "src_ip": ip}
        })
    # Mark the last one as a "burst" to support the MVP rule engine
    events[-1]["details"]["failure_burst"] = True

    # Successful login
    t2 = t + timedelta(minutes=4)
    events.append({
        "timestamp": iso(t2),
        "host": host, "user": user, "source": "auth", "event_type": "auth.login",
        "details": {"result": "success", "src_ip": ip}
    })

    # Persistence indicator: scheduled task created from user-writable path
    t3 = t2 + timedelta(minutes=6)
    events.append({
        "timestamp": iso(t3),
        "host": host, "user": user, "source": "sysmon", "event_type": "system.task_created",
        "details": {"task_name": "UpdateCheck", "run_path": "C:\\Users\\paolo\\AppData\\Roaming\\UpdateCheck.exe"}
    })

    meta = {
        "case": "case01-auth-persist",
        "scenario_ids": ["S01-auth-anomaly", "S02-persistence-sim"],
        "host": host,
        "notes": "Synthetic demo: auth failure burst then scheduled task persistence indicator."
    }
    return meta, events

def case02_discovery_exfil() -> tuple[dict, list[dict]]:
    now = datetime.now(timezone.utc)
    host = "SRV-FILES-01"
    user = "svc-ops"
    events = []
    t = now - timedelta(minutes=40)

    # Discovery commands (benign simulation)
    cmds = ["whoami.exe", "systeminfo.exe", "ipconfig.exe"]
    for i, cmd in enumerate(cmds):
        events.append({
            "timestamp": iso(t + timedelta(minutes=i*2)),
            "host": host, "user": user, "source": "sysmon", "event_type": "process.start",
            "details": {"process_name": cmd, "cmdline": cmd}
        })

    # Normal outbound transfer
    t2 = t + timedelta(minutes=10)
    events.append({
        "timestamp": iso(t2),
        "host": host, "user": user, "source": "netflow", "event_type": "net.bytes_sent",
        "details": {"dst": "198.51.100.20", "bytes_sent": 1200000, "exfil_spike": False}
    })

    # Spike marker (synthetic)
    t3 = t2 + timedelta(minutes=8)
    events.append({
        "timestamp": iso(t3),
        "host": host, "user": user, "source": "netflow", "event_type": "net.bytes_sent",
        "details": {"dst": "198.51.100.20", "bytes_sent": 85000000, "exfil_spike": True}
    })

    meta = {
        "case": "case02-discovery-exfil",
        "scenario_ids": ["S03-discovery-sim", "S04-exfil-sim"],
        "host": host,
        "notes": "Synthetic demo: discovery commands then outbound transfer spike marker."
    }
    return meta, events

def main() -> None:
    cases = [
        ("demo_case01_auth_persist.zip", case01_auth_persist),
        ("demo_case02_discovery_exfil.zip", case02_discovery_exfil),
    ]
    for filename, fn in cases:
        meta, events = fn()
        out = OUT / filename
        write_zip(out, meta, events)
        print(f"Wrote {out} with {len(events)} events.")

if __name__ == "__main__":
    main()
