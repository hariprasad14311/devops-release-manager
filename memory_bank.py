# memory_bank.py - simple JSON file based memory bank
import json, os
DB_FILE = "memory_bank.json"

def _load():
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r") as f:
        return json.load(f)

def _save(rows):
    with open(DB_FILE, "w") as f:
        json.dump(rows, f, indent=2)

def add_record(record: dict):
    rows = _load()
    rows.append(record)
    _save(rows)

def query_similar(pr_summary: str, top_k=3):
    # naive similarity: return last top_k records
    rows = _load()
    return rows[-top_k:]
