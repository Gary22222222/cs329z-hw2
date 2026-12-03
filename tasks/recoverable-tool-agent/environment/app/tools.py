"""Independent idempotent replacement-order tool and deterministic fault simulator."""
import sqlite3

class ToolError(Exception):
    pass

class PermanentError(ToolError):
    pass

class TransientError(ToolError):
    pass

def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.execute("CREATE TABLE IF NOT EXISTS orders (request_id TEXT PRIMARY KEY, order_id TEXT, replacement_id TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS calls (request_id TEXT PRIMARY KEY, count INTEGER)")
    db.commit()
    return db

def create_replacement(path, request_id, order_id, fault):
    with connect(path) as db:
        db.execute("INSERT INTO calls VALUES (?,1) ON CONFLICT(request_id) DO UPDATE SET count=count+1", (request_id,))
        count = db.execute("SELECT count FROM calls WHERE request_id=?", (request_id,)).fetchone()[0]
        db.commit()
        if fault == "permanent":
            raise PermanentError("order service rejected request")
        if fault == "always_transient" or (fault == "before_commit" and count == 1):
            raise TransientError("temporary service failure")
        row = db.execute("SELECT order_id,replacement_id FROM orders WHERE request_id=?", (request_id,)).fetchone()
        if row and row[0] != order_id:
            raise PermanentError("idempotency key conflict")
        replacement_id = row[1] if row else "replacement-" + request_id
        db.execute("INSERT OR IGNORE INTO orders VALUES (?,?,?)", (request_id, order_id, replacement_id))
        db.commit()
        if fault == "after_commit" and count == 1:
            raise TransientError("response lost after commit")
        return replacement_id
