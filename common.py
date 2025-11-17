# common.py - shared in-memory session store utilities
import asyncio, uuid, time
from typing import Dict, Any

SESSIONS: Dict[str, Dict[str, Any]] = {}   # in-memory session store (InMemorySessionService)

def new_session():
    sid = str(uuid.uuid4())
    SESSIONS[sid] = {"created": time.time(), "events": []}
    return sid

def append_event(session_id, event):
    if session_id not in SESSIONS:
        SESSIONS[session_id] = {"created": time.time(), "events": []}
    SESSIONS[session_id]["events"].append({"ts": time.time(), **event})
