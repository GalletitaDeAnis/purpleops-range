from __future__ import annotations
import os
from pathlib import Path
import httpx
import time
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DATASETS = ROOT / "datasets"

API_URL = os.getenv("SEED_API_URL", "http://api:8080")

def ensure_datasets():
    DATASETS.mkdir(exist_ok=True)
    # generate if missing
    expected = [DATASETS / "demo_case01_auth_persist.zip", DATASETS / "demo_case02_discovery_exfil.zip"]
    if all(p.exists() for p in expected):
        return
    # Use python in container (this script runs inside api container), so call generator directly
    gen = ROOT / "scripts" / "generate_demo_cases.py"
    rc = subprocess.call([sys.executable, str(gen)])
    if rc != 0:
        raise RuntimeError("Failed to generate demo datasets")

def wait_api():
    for _ in range(40):
        try:
            r = httpx.get(f"{API_URL}/health", timeout=2.0)
            if r.status_code == 200:
                return
        except Exception:
            pass
        time.sleep(1)
    raise RuntimeError("API not reachable for seeding")

def create_case(client: httpx.Client, name: str, description: str) -> int:
    r = client.post(f"{API_URL}/cases", json={"name": name, "description": description})
    r.raise_for_status()
    return int(r.json()["id"])

def upload_evidence(client: httpx.Client, case_id: int, zip_path: Path):
    with zip_path.open("rb") as f:
        files = {"file": (zip_path.name, f, "application/zip")}
        r = client.post(f"{API_URL}/cases/{case_id}/evidence", files=files)
        r.raise_for_status()
        return r.json()

def main():
    ensure_datasets()
    wait_api()
    with httpx.Client(timeout=20.0) as client:
        c1 = create_case(client, "Demo Case 01 — Auth + Persistence", "Synthetic: auth failure burst then scheduled task persistence indicator.")
        upload_evidence(client, c1, DATASETS / "demo_case01_auth_persist.zip")

        c2 = create_case(client, "Demo Case 02 — Discovery + Exfil Spike", "Synthetic: discovery commands then outbound transfer spike marker.")
        upload_evidence(client, c2, DATASETS / "demo_case02_discovery_exfil.zip")

    print("Seeded 2 demo cases. Open the web UI at http://localhost:3000")

if __name__ == "__main__":
    main()
