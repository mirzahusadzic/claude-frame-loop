"""Shows whether Claude Code hands the model each text of frame-loop's tools word for word.

    python3 scripts/reach.py

It starts one real session with this folder as its plugin, while a stand-in on this machine answers for the API: no
model is called and nothing leaves the machine. The description of each tool and of each of its fields, as the session
sent them, is then held to hooks/band/labels.ts. The session's home, settings and project stay under tests/.work.
"""

import http.server
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "tests" / ".work"
HOME = WORK / "home-reach"  # machine.home follows the pin only to a home of this name that holds the suite's mark
PREFIX = "mcp__frame-loop__"
SOURCE = """import { AMEND_SCHEMA, LABELS, SCHEMA } from './hooks/band/labels'
const withdraw = { properties: { id: { description: LABELS.withdrawId } } }
console.log(JSON.stringify({ propose: { description: LABELS.tool, input_schema: SCHEMA },
  amend: { description: LABELS.amendTool, input_schema: AMEND_SCHEMA },
  withdraw: { description: LABELS.withdrawTool, input_schema: withdraw } }))"""
MESSAGE = {"id": "m", "type": "message", "role": "assistant", "model": "stand-in", "stop_reason": None}
MESSAGE.update(content=[], stop_sequence=None, usage={"input_tokens": 1, "output_tokens": 1})
DONE = {"stop_reason": "end_turn", "stop_sequence": None}


class StandIn(http.server.BaseHTTPRequestHandler):
    """The API as far as one session needs it: every message is answered «ok», and what was sent is kept."""

    sent: list = []

    def log_message(self, *args):
        pass

    def do_GET(self):
        self.answer("application/json", "{}")

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        if "count_tokens" in self.path:
            return self.answer("application/json", '{"input_tokens": 1}')
        self.sent.append(body)
        if not body.get("stream"):
            said = {**MESSAGE, **DONE, "content": [{"type": "text", "text": "ok"}]}
            return self.answer("application/json", json.dumps(said))
        events = (
            {"type": "message_start", "message": MESSAGE},
            {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
            {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "ok"}},
            {"type": "content_block_stop", "index": 0},
            {"type": "message_delta", "delta": DONE, "usage": {"output_tokens": 1}},
            {"type": "message_stop"},
        )
        self.answer("text/event-stream", "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events))

    def answer(self, kind: str, text: str):
        self.send_response(200)
        self.send_header("content-type", kind)
        self.send_header("content-length", str(len(text)))
        self.end_headers()
        self.wfile.write(text.encode())


def session() -> dict:
    """The tools of one session, each by its bare name, as it sent them to the stand-in."""
    project, settings = WORK / "reach" / "project", WORK / "reach" / "settings"
    for folder in (HOME, project, settings):
        folder.mkdir(parents=True, exist_ok=True)
    (HOME / ".made-by-the-suite").write_text("A home made by scripts/reach.py.\n", "utf-8")
    own = ("CLAUDE", "ANTHROPIC", "FRAME_LOOP", "GIT_")  # nothing of the session that runs this
    env = {key: value for key, value in os.environ.items() if not key.startswith(own)}
    subprocess.run(["git", "init", "-q"], cwd=project, env=env, check=True)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), StandIn)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    env.update(
        ANTHROPIC_BASE_URL=f"http://127.0.0.1:{server.server_port}",
        ANTHROPIC_API_KEY="stand-in",
        CLAUDE_CONFIG_DIR=str(settings),
        CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
        FRAME_LOOP_TESTS_HOME=str(HOME),
    )
    asked = ["claude", "-p", "Say ok.", "--plugin-dir", str(ROOT), "--no-session-persistence"]
    quiet = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    try:
        subprocess.run(asked, cwd=project, env=env, timeout=60, **quiet)
    except subprocess.TimeoutExpired:
        pass  # what it sent by then is held all the same
    server.shutdown()
    tools = [tool for body in StandIn.sent for tool in body.get("tools", [])]
    return {tool["name"][len(PREFIX) :]: tool for tool in tools if tool["name"].startswith(PREFIX)}


def source() -> dict:
    """The same tools as the band registers them."""
    run = ["node", "--import", "./tests/node/resolve.mjs", "--input-type=module-typescript", "--eval", SOURCE]
    return json.loads(subprocess.run(run, cwd=ROOT, check=True, capture_output=True, text=True).stdout)


def texts(held, at: str = "") -> dict:
    """Every description in a tool, by where it stands."""
    if isinstance(held, list):
        held = dict(enumerate(held))
    if not isinstance(held, dict):
        return {}
    found = {at: held["description"]} if isinstance(held.get("description"), str) else {}
    for key, value in held.items():
        found.update(texts(value, f"{at}.{key}"))
    return found


def main() -> int:
    missing = [name for name in ("claude", "node", "git") if shutil.which(name) is None]
    if missing:
        print(f"reach: not run, {' and '.join(missing)} not found")
        return 1
    got, want = texts(session()), texts(source())
    wrong = [at for at, text in want.items() if got.get(at) != text]
    for at in wrong:
        whole = os.path.commonprefix([want[at], got.get(at, "")])
        print(f"reach: {at[1:]} · differs after {len(whole)} of its {len(want[at])} characters")
    if not wrong:
        print(f"reach: all {len(want)} texts of the tools arrive word for word")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
