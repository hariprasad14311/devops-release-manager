# demo.py - script to trigger a demo PR workflow against the local agents
import httpx, time, json

pr_payload = {
    "pr_id": 57,
    "title": "Add DB migration for billing",
    "description": "This touches database layer and schema updates",
    "files_changed": 12,
    "branch": "feature/db-migration"
}

print("Starting release via coordinator...")
r = httpx.post("http://localhost:8000/start_release", json=pr_payload, timeout=20.0)
resp = r.json()
print("Coordinator response:", json.dumps(resp, indent=2))
session_id = resp["session_id"]

print("Starting monitoring for session:", session_id)
httpx.post("http://localhost:8004/start_monitoring", json={"session_id": session_id})

print("Polling session events...")
for i in range(15):
    r = httpx.get(f"http://localhost:8000/session/{session_id}")
    print(json.dumps(r.json(), indent=2))
    time.sleep(1)
