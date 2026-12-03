"""JSON CLI for the replacement workflow. See instruction.md for the contract."""
import argparse
import json
import os
from pathlib import Path
from executor import execute

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", required=True)
    parser.add_argument("--state", required=True)
    parser.add_argument("--service", required=True)
    parser.add_argument("--fault", choices=["none", "before_commit", "after_commit", "always_transient", "permanent"], default="none")
    parser.add_argument("--crash-after-tool", action="store_true")
    args = parser.parse_args()
    request = json.loads(Path(args.request).read_text())
    result = execute(request, args.state, args.service, args.fault, args.crash_after_tool)
    print(json.dumps(result, sort_keys=True))
