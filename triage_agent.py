# triage_agent.py - mock triage agent
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
from memory_bank import query_similar, add_record

app = FastAPI()

class TriageIn(BaseModel):
    session_id: str
    pr: dict

@app.post("/triage")
def triage(req: TriageIn):
    pr = req.pr
    # MOCK logic: risk if > N files or keywords
    files_changed = pr.get("files_changed", 3)
    text = pr.get("title","") + " " + pr.get("description","")
    risk = "low"
    if files_changed > 10 or "database" in text.lower():
        risk = "high"
    tests_to_run = ["unit", "integration"] + (["e2e"] if files_changed > 2 else [])
    deployment_meta = {"service":"demo-service","version":pr.get("branch","pr-branch")}
    # consult memory
    mem = query_similar(text)
    # save triage decision to memory for illustration
    add_record({"pr":pr, "risk":risk, "tests":tests_to_run})
    return {"risk":risk, "tests_to_run": tests_to_run, "deployment_meta": deployment_meta, "memory_hits": mem}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
