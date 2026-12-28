"""The door of the plugin Crossings as far as frame-loop meets it: `status` of the home a person's projects share is
answered for a project where Crossings is on, and is a failure for any other. It is on here until a hand makes the file
`crossings-off` beside the project. Each call is noted in `door.jsonl` there, and nothing else is kept."""

import json
import os
import sys
from pathlib import Path

BESIDE = Path(os.environ["CLAUDE_PROJECT_DIR"]).parent
TOOLS = [{"name": name, "inputSchema": {"type": "object"}, "description": name} for name in ("status", "mark", "find")]


def called(name: str, given: dict) -> dict:
    with open(BESIDE / "door.jsonl", "a", encoding="utf-8") as log:
        log.write(json.dumps({"tool": name, "home": given.get("home")}) + "\n")
    off = (BESIDE / "crossings-off").exists()
    said = "Crossings is not switched on for this project." if off else "The store holds a made-up count."
    return {"content": [{"type": "text", "text": said}], "isError": off}


def answered(method: str, params: dict) -> dict:
    if method == "initialize":
        served = {"serverInfo": {"name": "door", "version": "0"}, "capabilities": {"tools": {}}}
        return {"protocolVersion": params["protocolVersion"], **served}
    if method == "tools/list":
        return {"tools": TOOLS}
    return called(params["name"], params.get("arguments") or {}) if method == "tools/call" else {}


for line in sys.stdin:
    asked = json.loads(line)
    if "id" in asked:
        result = answered(asked["method"], asked.get("params") or {})
        print(json.dumps({"jsonrpc": "2.0", "id": asked["id"], "result": result}), flush=True)
