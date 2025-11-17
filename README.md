# DevOps Release Manager: Multi-Agent CI/CD Orchestrator

This repository contains a minimal, local demo of a **multi-agent CI/CD orchestrator** for the Agents Intensive Capstone.
It simulates PR triage, parallel tests, canary deployment (pause/resume), monitoring, and a simple memory bank.

**Contents**
- coordinator.py - routes messages and manages session state
- triage_agent.py - PR triage agent (mock LLM logic)
- test_runner.py - parallel test runner (simulated)
- canary_agent.py - long-running canary flow with pause/resume
- monitoring_agent.py - loop monitor that signals promote/rollback
- common.py - shared session utilities
- memory_bank.py - simple JSON-based memory store
- demo.py - script to run a demo flow against local agents
- evaluate.py - evaluation harness to replay PRs
- Dockerfile - minimal containerization
- docker-compose.yml - compose file to run all agents locally
- .gitignore - ignore python env and memory/db files

---

## Quick start (local)

Prerequisites:
- Python 3.10+
- pip

Install deps and run agents locally in separate terminals:

```bash
python -m venv .venv
source .venv/bin/activate   # or .venv\\Scripts\\activate on Windows
pip install fastapi uvicorn httpx asyncio rich
```

Run five terminals:
```bash
python coordinator.py
python triage_agent.py
python test_runner.py
python canary_agent.py
python monitoring_agent.py
```

In another terminal, run the demo script to trigger a PR workflow:
```bash
python demo.py
```

You can inspect the session data by visiting the coordinator session endpoint:
`http://localhost:8000/session/<session_id>`

---

## Files & purpose

See inline comments in each Python file for instructions on where to replace mocks with real integrations (LLM, GitHub API, CI, Prometheus, etc.).

This repo is intended as a starter scaffold for your Capstone submission and matches the documentation requirements.
