"""Durable workflow with stable request identity and bounded tool retries."""
import json
import os
import sqlite3
from tools import create_replacement, PermanentError, TransientError

def execute(request, state_path, service_path, fault="none", crash_after_tool=False):
    required = {"request_id", "order_id", "eligible"}
    if not isinstance(request, dict) or set(request) != required:
        return {"status": "invalid"}
    if any(not isinstance(request[k], str) or not request[k].strip() for k in ["request_id", "order_id"]) or type(request["eligible"]) is not bool:
        return {"status": "invalid"}
    payload = json.dumps(request, sort_keys=True)
    with sqlite3.connect(state_path, timeout=10, isolation_level=None) as db:
        db.execute("CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY, payload TEXT, result TEXT)")
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT payload,result FROM requests WHERE id=?", (request["request_id"],)).fetchone()
        if row and row[0] != payload:
            db.rollback()
            return {"status": "conflict"}
        if row and row[1]:
            db.commit()
            return json.loads(row[1])
        db.execute("INSERT OR IGNORE INTO requests VALUES (?,?,NULL)", (request["request_id"], payload))
        db.commit()
        # Serialize workers sharing a state database, including the tool/result window.
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT result FROM requests WHERE id=?", (request["request_id"],)).fetchone()
        if row[0]:
            db.commit()
            return json.loads(row[0])
        result = {"status": "denied"}
        if request["eligible"]:
            result = {"status": "retryable"}
            for attempt in range(3):
                try:
                    replacement = create_replacement(service_path, request["request_id"], request["order_id"], fault)
                    if crash_after_tool:
                        os._exit(75)
                    result = {"status": "completed", "replacement_id": replacement}
                    break
                except PermanentError:
                    result = {"status": "failed"}
                    break
                except TransientError:
                    continue
        if result["status"] != "retryable":
            db.execute("UPDATE requests SET result=? WHERE id=?", (json.dumps(result, sort_keys=True), request["request_id"]))
        db.commit()
        return result
