# evaluate.py - replay a list of PRs and collect final outcomes
import httpx, time, json

PRS = [
  {"pr_id":1, "title":"small fix","files_changed":1,"description":"minor change"},
  {"pr_id":2, "title":"db change","files_changed":12,"description":"database alter"},
  {"pr_id":3, "title":"UI tweak","files_changed":2,"description":"frontend only"},
]

results=[]
for pr in PRS:
    r = httpx.post("http://localhost:8000/start_release", json=pr, timeout=20.0)
    sid = r.json()["session_id"]
    httpx.post("http://localhost:8004/start_monitoring", json={"session_id": sid})
    final=None
    for _ in range(30):
        s = httpx.get(f"http://localhost:8000/session/{sid}").json()
        evs = s.get("events",[])
        if any(e["type"]=="canary_final" for e in evs):
            final = [e for e in evs if e["type"]=="canary_final"][-1]["payload"]
            break
        time.sleep(1)
    results.append({"pr":pr,"final":final})
print(json.dumps(results, indent=2))
