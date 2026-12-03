"""Starting implementation. Repair the workflow using the public contract."""
from tools import create_replacement

def execute(request, state_path, service_path, fault="none", crash_after_tool=False):
    replacement = create_replacement(service_path, request["request_id"] + "-attempt", request["order_id"], fault)
    return {"status": "completed", "replacement_id": replacement}
