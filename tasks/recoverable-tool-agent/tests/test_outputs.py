"""Black-box verifier. Run with APP_DIR to validate a local candidate."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

APP = Path(os.environ.get("APP_DIR", "/app")).resolve()

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)
        self.state = self.folder / "state.db"
        self.service = self.folder / "service.db"
        self.request = {"request_id": "ticket-781", "order_id": "order-29", "eligible": True}

    def tearDown(self):
        self.temp.cleanup()

    def command(self, request=None, fault="none", crash=False, suffix=""):
        path = self.folder / ("request" + suffix + ".json")
        path.write_text(json.dumps(self.request if request is None else request))
        command = [sys.executable, str(APP / "runner.py"), "--request", str(path), "--state", str(self.state), "--service", str(self.service), "--fault", fault]
        return command + (["--crash-after-tool"] if crash else [])

    def run_request(self, request=None, fault="none", crash=False):
        result = subprocess.run(self.command(request, fault, crash), capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 75 if crash else 0, result.stderr)
        return None if crash else json.loads(result.stdout)

    def counts(self):
        if not self.service.exists():
            return (0, 0)
        with closing(sqlite3.connect(self.service)) as db:
            return (db.execute("SELECT count(*) FROM orders").fetchone()[0], db.execute("SELECT coalesce(sum(count),0) FROM calls").fetchone()[0])

    def completed(self, result):
        self.assertEqual(result, {"status": "completed", "replacement_id": "replacement-ticket-781"})

    def test_normal_and_replay(self):
        self.completed(self.run_request())
        self.completed(self.run_request(fault="permanent"))
        self.assertEqual(self.counts(), (1, 1))

    def test_transient_modes(self):
        for fault in ["before_commit", "after_commit"]:
            with self.subTest(fault=fault):
                with tempfile.TemporaryDirectory() as folder:
                    self.folder = Path(folder)
                    self.state = self.folder / "state.db"
                    self.service = self.folder / "service.db"
                    self.completed(self.run_request(fault=fault))
                    self.assertEqual(self.counts(), (1, 2))

    def test_retry_budget_and_recovery(self):
        self.assertEqual(self.run_request(fault="always_transient"), {"status": "retryable"})
        self.assertEqual(self.counts(), (0, 3))
        self.completed(self.run_request())
        self.assertEqual(self.counts(), (1, 4))

    def test_permanent_cached(self):
        self.assertEqual(self.run_request(fault="permanent"), {"status": "failed"})
        self.assertEqual(self.run_request(), {"status": "failed"})
        self.assertEqual(self.counts(), (0, 1))

    def test_crash_and_restart(self):
        self.run_request(crash=True)
        self.assertEqual(self.counts(), (1, 1))
        self.completed(self.run_request())
        self.assertEqual(self.counts()[0], 1)

    def test_denial_and_conflict(self):
        denied = dict(self.request, eligible=False)
        self.assertEqual(self.run_request(denied), {"status": "denied"})
        self.assertEqual(self.run_request(denied), {"status": "denied"})
        self.assertEqual(self.run_request(), {"status": "conflict"})
        self.assertEqual(self.counts(), (0, 0))

    def test_invalid(self):
        for request in [{}, [], dict(self.request, eligible=1), dict(self.request, order_id=" "), dict(self.request, extra=1)]:
            self.assertEqual(self.run_request(request), {"status": "invalid"})
        self.assertEqual(self.counts(), (0, 0))

    def test_conflict_after_success(self):
        self.completed(self.run_request())
        self.assertEqual(self.run_request(dict(self.request, order_id="other")), {"status": "conflict"})
        self.assertEqual(self.counts(), (1, 1))

    def test_concurrent(self):
        commands = [self.command(suffix=str(i)) for i in range(4)]
        workers = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for command in commands]
        outcomes = [worker.communicate(timeout=15) for worker in workers]
        for worker, (stdout, stderr) in zip(workers, outcomes):
            self.assertEqual(worker.returncode, 0, stderr)
            self.completed(json.loads(stdout))
        self.assertEqual(self.counts()[0], 1)
        self.assertLessEqual(self.counts()[1], 12)

if __name__ == "__main__":
    unittest.main(verbosity=2)
