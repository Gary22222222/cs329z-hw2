import json
import os
import sqlite3
from contextlib import closing
from tools import create_replacement, PermanentError, TransientError

def execute(request, state_path, service_path, fault="none", crash_after_tool=False):
    if not isinstance(request, dict) or set(request) != {"request_id", "order_id", "eligible"}:
        return {"status": "invalid"}
    for key in ("request_id", "order_id"):
        if not isinstance(request[key], str) or not request[key].strip():
            return {"status": "invalid"}
    if type(request["eligible"]) is not bool:
        return {"status": "invalid"}
    with closing(sqlite3.connect(state_path, isolation_level=None, timeout=10)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS journal (key TEXT PRIMARY KEY, document TEXT)")
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT document FROM journal WHERE key=?", (request["request_id"],)).fetchone()
        record = json.loads(row[0]) if row else {"input": request, "output": None}
        if record["input"] != request:
            db.rollback()
            return {"status": "conflict"}
        db.execute("INSERT OR IGNORE INTO journal VALUES (?,?)", (request["request_id"], json.dumps(record)))
        db.commit()
        db.execute("BEGIN IMMEDIATE")
        record = json.loads(db.execute("SELECT document FROM journal WHERE key=?", (request["request_id"],)).fetchone()[0])
        if record["output"] is not None:
            db.commit()
            return record["output"]
        outcome = {"status": "denied"}
        if request["eligible"]:
            remaining = 3
            outcome = {"status": "retryable"}
            while remaining:
                remaining -= 1
                try:
                    value = create_replacement(service_path, request["request_id"], request["order_id"], fault)
                except TransientError:
                    continue
                except PermanentError:
                    outcome = {"status": "failed"}
                    break
                if crash_after_tool:
                    os._exit(75)
                outcome = {"status": "completed", "replacement_id": value}
                break
        if outcome["status"] != "retryable":
            record["output"] = outcome
            db.execute("UPDATE journal SET document=? WHERE key=?", (json.dumps(record), request["request_id"]))
        db.commit()
        return outcome
