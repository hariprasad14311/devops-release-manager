# canary_agent.py - simple canary flow with pause/resume
from fastapi import FastAPI, BackgroundTasks
import uvicorn, asyncio
from common import append_event
from memory_bank import add_record

app = FastAPI()
CANARY_STATE = {}  # session_id -> state

@app.post("/start_canary")
async def start_canary(payload: dict, background_tasks: BackgroundTasks):
    session_id = payload["session_id"]
    CANARY_STATE[session_id] = {"stage":"canary_started", "traffic":5}
    append_event(session_id, {"type":"canary_start", "payload": CANARY_STATE[session_id]})
    background_tasks.add_task(canary_flow, session_id)
    return {"status":"canary_started"}

async def canary_flow(session_id):
    # 1) deploy with small traffic and wait for monitor signal
    for _ in range(6):  # check up to 6 times
        await asyncio.sleep(2)  # wait for monitoring to collect signals
        state = CANARY_STATE.get(session_id, {})
        if state.get("signal") in ("promote","rollback"):
            break
    final = CANARY_STATE.get(session_id, {})
    add_record({"session_id":session_id, "canary_final": final})
    append_event(session_id, {"type":"canary_final", "payload": final})
    return final

@app.post("/canary_signal")
def canary_signal(payload: dict):
    sid = payload["session_id"]
    signal = payload["signal"]   # "promote" or "rollback"
    if sid in CANARY_STATE:
        CANARY_STATE[sid]["signal"] = signal
    return {"ok":True}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8003)
