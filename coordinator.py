# coordinator.py - routes release flows and keeps session state
from fastapi import FastAPI, BackgroundTasks
import httpx, asyncio
from common import new_session, append_event, SESSIONS
import uvicorn

app = FastAPI()

AGENT_URLS = {
    "triage": "http://localhost:8001",
    "test_runner": "http://localhost:8002",
    "canary": "http://localhost:8003",
    "monitor": "http://localhost:8004",
}

@app.post("/start_release")
async def start_release(payload: dict, background_tasks: BackgroundTasks):
    session_id = new_session()
    append_event(session_id, {"type":"start_release", "payload": payload})

    # call triage agent
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{AGENT_URLS['triage']}/triage", json={"session_id": session_id, "pr": payload}, timeout=10.0)
        triage_resp = r.json()
    append_event(session_id, {"type":"triage_result", "payload": triage_resp})

    # trigger test runner in background
    background_tasks.add_task(trigger_tests, session_id, triage_resp)
    return {"session_id": session_id, "triage": triage_resp}

async def trigger_tests(session_id, triage_resp):
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{AGENT_URLS['test_runner']}/run_tests", json={"session_id": session_id, "tests": triage_resp["tests_to_run"]}, timeout=120.0)
        result = r.json()
    append_event(session_id, {"type":"tests_completed", "payload": result})

    # if tests pass, invoke canary
    if result["overall"] == "pass":
        async with httpx.AsyncClient() as client:
            await client.post(f"{AGENT_URLS['canary']}/start_canary", json={"session_id": session_id, "deployment": triage_resp["deployment_meta"]})
            # start monitoring as well
            await client.post(f"{AGENT_URLS['monitor']}/start_monitoring", json={"session_id": session_id})
    else:
        append_event(session_id, {"type":"release_failed", "reason":"tests_failed"})

@app.get("/session/{sid}")
def get_session(sid: str):
    return SESSIONS.get(sid, {})
    
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
