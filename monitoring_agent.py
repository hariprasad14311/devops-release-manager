# monitoring_agent.py - loop monitor that signals promote/rollback
from fastapi import FastAPI
import uvicorn, asyncio, random, httpx
from common import append_event

app = FastAPI()

@app.post("/start_monitoring")
async def start_monitoring(payload: dict):
    session_id = payload["session_id"]
    asyncio.create_task(monitor_loop(session_id))
    return {"status":"monitor_started"}

async def monitor_loop(session_id):
    bad = False
    for i in range(4):
        await asyncio.sleep(1.5)
        err_rate = random.random()*0.02  # simulate small error rates
        if err_rate > 0.015:
            bad = True
            break
    signal = "rollback" if bad else "promote"
    async with httpx.AsyncClient() as client:
        await client.post("http://localhost:8003/canary_signal", json={"session_id": session_id, "signal": signal})
    append_event(session_id, {"type":"monitor_decision", "payload":{"signal":signal}})
    return {"signal":signal}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8004)
