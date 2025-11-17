# test_runner.py - simulate parallel test runs
from fastapi import FastAPI
import uvicorn, asyncio, random
from pydantic import BaseModel

app = FastAPI()

class TRIn(BaseModel):
    session_id: str
    tests: list

async def run_test(name):
    # simulate variable durations & flaky failures
    await asyncio.sleep({"unit":1,"integration":2,"e2e":3}.get(name,1))
    if name=="e2e" and random.random() < 0.05:
        return {"name":name,"status":"fail"}
    return {"name":name,"status":"pass"}

@app.post("/run_tests")
async def run_tests(req: TRIn):
    tasks = [run_test(t) for t in req.tests]
    results = await asyncio.gather(*tasks)
    overall = "pass" if all(r["status"]=="pass" for r in results) else "fail"
    return {"overall": overall, "details": results}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
