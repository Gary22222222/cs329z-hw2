"""Locally check verifier sensitivity without modifying task starting assets."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

TASK = Path(__file__).resolve().parents[1]
REFERENCE = (TASK / "solution/executor.py").read_text()
variants = {
    "reference": (REFERENCE, True),
    "alternative": ((TASK / "tests/alternative_executor.py").read_text(), True),
    "starting": ((TASK / "environment/app/executor.py").read_text(), False),
    "no_retry": (REFERENCE.replace("range(3)", "range(1)"), False),
    "wrong_key": (REFERENCE.replace('request["request_id"], request["order_id"], fault)', 'request["request_id"] + "-wrong", request["order_id"], fault)'), False),
    "no_crash": (REFERENCE.replace("os._exit(75)", "pass"), False),
}
summary = {}
for name, (source, expected) in variants.items():
    with tempfile.TemporaryDirectory() as folder:
        app = Path(folder)
        for path in (TASK / "environment/app").glob("*.py"):
            shutil.copy2(path, app / path.name)
        (app / "executor.py").write_text(source)
        env = dict(os.environ, APP_DIR=str(app))
        result = subprocess.run([sys.executable, str(TASK / "tests/test_outputs.py")], env=env, capture_output=True, text=True, timeout=120)
        passed = result.returncode == 0
        summary[name] = {"passed": passed, "expected": expected}
        if passed != expected:
            print(result.stderr)
            raise SystemExit("unexpected verifier outcome for " + name)
print(json.dumps(summary, indent=2))
