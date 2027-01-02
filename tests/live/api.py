"""The two stand-ins of a live run that answer over the network of this computer: for the model's API, which gives a
session its steps one after another, and for the person's model router. No model is called."""

import http.server
import json
import threading

MESSAGE = {"type": "message", "role": "assistant", "model": "stand-in", "stop_sequence": None}
USED = {"input_tokens": 1, "output_tokens": 1}


class Api:
    """The API as one session needs it. A step is a text, which ends the turn, or a tool's call, and any other request,
    as one for a title, is answered «ok». `say` sets out what it answers next, `asked` counts the session's own
    requests, and `held` keeps an answer back until it is set, so a screen can be read while a turn runs."""

    def __init__(self):
        self.steps, self.asked, self.sent = [], 0, []
        self.lock, self.held = threading.Lock(), threading.Event()
        self.held.set()
        api = self

        class Handler(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *args):
                pass

            def do_GET(self):
                self.answer("application/json", "{}")

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
                if "count_tokens" in self.path:
                    return self.answer("application/json", '{"input_tokens": 1}')
                block, why = api.next(body)
                if not body.get("stream"):
                    said = {"id": "m", **MESSAGE, "stop_reason": why, "content": [block], "usage": USED}
                    return self.answer("application/json", json.dumps(said))
                self.answer("text/event-stream", "".join(_events(block, why)))

            def answer(self, kind, text):
                data = text.encode()
                self.send_response(200)
                self.send_header("content-type", kind)
                self.send_header("content-length", str(len(data)))
                self.end_headers()
                try:
                    self.wfile.write(data)
                except (BrokenPipeError, ConnectionResetError):  # the session was stopped by a key
                    pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server.server_port}"

    def say(self, steps) -> None:
        with self.lock:
            self.steps = [*self.steps, *steps]

    def next(self, body) -> tuple:
        """The next step of the session, as (its block, why the message ends)."""
        names = {tool.get("name") for tool in body.get("tools") or []}
        if "Bash" not in names:  # no turn of the session: a title, or a word on what it does
            return {"type": "text", "text": "ok"}, "end_turn"
        self.held.wait(60)
        with self.lock:
            self.asked += 1
            self.sent.append(body)
            step = self.steps.pop(0) if self.steps else "ok"
            step = step(self.sent) if callable(step) else step  # one that needs what the session was told
        if isinstance(step, str):
            return {"type": "text", "text": step}, "end_turn"
        name, given = step
        return {"type": "tool_use", "id": f"toolu_{self.asked:04}", "name": name, "input": given}, "tool_use"

    def close(self) -> None:
        self.held.set()
        self.server.shutdown()
        self.server.server_close()


TOKEN = "ab" * 32  # the form of the router's token, and none
SERVED = (
    "openrouter/openai/gpt-9-astra",
    "deepseek/deepseek-v9-flash-1",
    "anthropic/claude-opus-9",
    "openrouter/made-up/large",
)
FIT = {"ok": True, "clientAuth": True, "capabilities": {"dataPolicies": ["deny"], "modelPrices": "prices-v1"}}
PRICE = {"input": 2_000_000, "output": 10_000_000}  # as the router lists it


class Router:
    """The person's router: it serves `SERVED` at a price each, and answers a review as `answers` says in turn, the last
    one every review after it: a yes or a no of every row, `found`, what a lens says by its name, or a refusal by its
    status. A call that asks what a plan's work added is none of them, and finds nothing. Without `priced` it tells no
    price."""

    def __init__(self):
        self.answers, self.asked, self.priced = ["yes"], [], True
        router = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def reply(self, status, said):
                self.send_response(status)
                self.end_headers()
                self.wfile.write(said if isinstance(said, bytes) else json.dumps(said).encode())

            def do_GET(self):
                prices = [
                    {"id": each, "price": PRICE, "basis": "own-api", "outputLimit": "includes-reasoning"}
                    for each in SERVED
                ]
                listed = {"/health": FIT, "/v1/prices": {"data": prices if router.priced else []}}
                self.reply(
                    200,
                    listed.get(
                        self.path, {"object": "list", "data": [{"id": each, "training": "endpoint"} for each in SERVED]}
                    ),
                )

            def do_POST(self):
                given = json.loads(self.rfile.read(int(self.headers["content-length"])))
                if "approved" in json.loads(given["input"]):
                    still = {"lines": [1], "sentence": "The line shows it.", "verdict": "yes", "item": ""}
                    before = [{"id": each["id"], **still} for each in json.loads(given["input"]).get("earlier", ())]
                    return self.reply(200, _streamed(given, {"lenses": {"added": [], "earlier": before}}))
                said = router.answers[min(len(router.asked), len(router.answers) - 1)]
                router.asked.append(given)
                if isinstance(said, int):
                    return self.reply(said, {"error": {"message": "made up"}})
                self.reply(200, _routed(given, said))

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.port = self.server.server_port

    def say(self, answers) -> None:
        self.answers = [*(["yes"] * len(self.asked)), *answers]

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


def _routed(given, said) -> bytes:
    """An answer to a review."""
    asked, more = json.loads(given["input"]), said if isinstance(said, dict) else {"verdict": said}
    row = {"lines": [1], "sentence": "The line changes the work.", "verdict": more.get("verdict", "yes")}
    clean = {"lines": [], "sentence": ""}
    lenses = {name: {"lines": [1], "sentence": found} for name, found in more.get("found", {}).items()}
    held = {"items": {each["id"]: row for each in asked["items"]}} if "items" in asked else {}
    if "lenses" in asked:
        held["lenses"] = {each["id"]: lenses.get(each["id"], clean) for each in asked["lenses"]}
    return _streamed(given, held)


def _streamed(given, held) -> bytes:
    """What an answer holds, as the router streams it."""
    text = {"type": "message", "content": [{"type": "output_text", "text": json.dumps(held)}]}
    used = {"input_tokens": 100, "output_tokens": 10, "input_tokens_details": {"cached_tokens": 40}, "cost": 0.02}
    whole = {"model": given["model"], "usage": used, "output": [text]}
    return b"data: " + json.dumps({"type": "response.completed", "response": whole}).encode() + b"\n\n"


def _events(block, why):
    """A message with one block, as the API streams it."""
    text = block["type"] == "text"
    empty = {**block, "text": ""} if text else {**block, "input": {}}
    delta = (
        {"type": "text_delta", "text": block["text"]}
        if text
        else {"type": "input_json_delta", "partial_json": json.dumps(block["input"])}
    )
    for each in (
        {"type": "message_start", "message": {"id": "m", **MESSAGE, "stop_reason": None, "content": [], "usage": USED}},
        {"type": "content_block_start", "index": 0, "content_block": empty},
        {"type": "content_block_delta", "index": 0, "delta": delta},
        {"type": "content_block_stop", "index": 0},
        {"type": "message_delta", "delta": {"stop_reason": why, "stop_sequence": None}, "usage": {"output_tokens": 1}},
        {"type": "message_stop"},
    ):
        yield f"event: {each['type']}\ndata: {json.dumps(each)}\n\n"
