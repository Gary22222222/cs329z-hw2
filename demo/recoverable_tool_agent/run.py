"""Live DeepSeek tool-calling demo, using the validated reference executor."""
from datetime import datetime, timezone
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "tasks/recoverable-tool-agent/environment/app"
sys.path.insert(0, str(APP))
spec = importlib.util.spec_from_file_location("reference_executor", ROOT / "tasks/recoverable-tool-agent/solution/executor.py")
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--request-id", default="demo-ticket-1")
    parser.add_argument("--order-id", default="demo-order-1")
    parser.add_argument("--fault", default="after_commit", choices=["none", "after_commit", "before_commit"])
    args = parser.parse_args()
    key = os.environ.get("LUMEN_API_KEY")
    model = os.environ.get("LUMEN_GRADING_MODEL") or os.environ.get("LUMEN_MODEL")
    if not key or not model:
        parser.error("LUMEN_API_KEY and LUMEN_MODEL are required")
    args.workdir.mkdir(parents=True, exist_ok=True)
    order = {"order_id": args.order_id, "delivered": False, "replacement_allowed": True}
    tools = [
        {"type": "function", "function": {"name": "lookup_order", "description": "Read order facts and replacement policy.", "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"], "additionalProperties": False}}},
        {"type": "function", "function": {"name": "replace_order", "description": "Execute an eligible replacement with durable recovery.", "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"], "additionalProperties": False}}},
    ]
    messages = [{"role": "system", "content": "Handle the customer's missing delivery. Query order facts first. Replace only when policy permits. Use tools and report the actual result."}, {"role": "user", "content": "My order " + args.order_id + " never arrived. Please arrange a replacement."}]
    def save_trajectory():
        document = json.dumps({"model": model, "messages": messages}, indent=2)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        (args.workdir / ("trajectory-" + stamp + ".json")).write_text(document)
        (args.workdir / "trajectory.json").write_text(document)

    observed = False
    completed = False
    for turn in range(8):
        payload = {"model": model, "messages": messages, "tools": tools, "temperature": 0}
        request = urllib.request.Request("https://lumen.ncsa.illinois.edu/v1/chat/completions", data=json.dumps(payload).encode(), headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.load(response)
        message = data["choices"][0]["message"]
        messages.append(message)
        calls = message.get("tool_calls") or []
        if not calls:
            print(message.get("content") or "")
            save_trajectory()
            return 0 if completed else 1
        for call in calls:
            name = call["function"]["name"]
            try:
                arguments = json.loads(call["function"]["arguments"])
                if arguments != {"order_id": args.order_id}:
                    result = {"error": "unknown order or invalid arguments"}
                elif name == "lookup_order":
                    observed = True
                    result = order
                elif name == "replace_order" and observed:
                    result = reference.execute({"request_id": args.request_id, "order_id": args.order_id, "eligible": order["replacement_allowed"]}, str(args.workdir / "state.db"), str(args.workdir / "service.db"), args.fault)
                    completed = result["status"] == "completed"
                else:
                    result = {"error": "query the order before executing an allowed tool"}
            except (ValueError, TypeError):
                result = {"error": "invalid JSON arguments"}
            print(json.dumps({"tool": name, "result": result}))
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)})
    save_trajectory()
    return 1

if __name__ == "__main__":
    raise SystemExit(main())
