"""A stand-in for the person's own model router, for the tests of a review asked through it: it listens on this
computer at a port of its own, answers as a test tells it, and keeps each request it got. The pinned home holds the
router's own file with a made-up token while it runs, and no test reaches the real one: without that file nothing is
ever sent, and the guard stops a connection to its port."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import threading
import types
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock

from frameloop import router

TOKEN = "ab" * 32  # the form of the router's token, and none
SERVED = "a-routed-model"
MODEL = "openrouter/made-up/large"
CLAUDE = "anthropic/claude-made-up"
FIT = {"ok": True, "clientAuth": True, "capabilities": {"dataPolicies": ["deny"]}}
DENIED = b'{"error": {"message": "Invalid or missing router token; made up"}}'
USED = {"input_tokens": 100, "output_tokens": 10, "input_tokens_details": {"cached_tokens": 40}, "cost": 0.02}


def priced(model, price, **more):
    """A model's price as the router lists it: by default one that is the most a call of it can cost."""
    return {"id": model, "price": price, "basis": "own-api", "outputLimit": "includes-reasoning", **more}


def message(text):
    return {"type": "message", "content": [{"type": "output_text", "text": text}]}


def verdicts(given, verdict="yes", sentence="The line changes the work."):
    """An answer in its form to a request: one verdict for every row it asks about, and no finding of any lens, nor
    any addition where it asks what a plan's work added."""
    data = json.loads(given["input"])
    if "approved" in data:
        return json.dumps({"lenses": {"added": []}})
    row, clean = {"lines": [1], "sentence": sentence, "verdict": verdict}, {"lines": [], "sentence": ""}
    asked = {"items": row, "lenses": clean}
    return json.dumps({name: {each["id"]: said for each in data[name]} for name, said in asked.items() if name in data})


def ended(kind, *events, **more):
    """A stream's bytes: the events before its last, then that one with its response."""
    last = {"type": f"response.{kind}", "response": {"model": SERVED, "usage": USED, **more}}
    return b"".join(b"data: " + json.dumps(each).encode() + b"\n\n" for each in [*events, last])


class Router:
    """The stand-in: `answers` answers each review in turn, the last one every review after it. A yes or a no is said
    of every row; bytes are the stream itself; a (status, body) pair is a reply that is no stream; a dict holds the
    headers of a refusal the router words itself; and a function is given the request, and may yield its stream piece
    by piece."""

    def __init__(self, test, *answers, health=FIT, models=(), held=TOKEN, prices=None):
        self.answers, self.models, self.prices = list(answers) or ["yes"], models, prices
        able = {"capabilities": {**FIT["capabilities"], "modelPrices": router.PRICES}}  # one that tells its prices
        self.health = health if prices is None else {**health, **able}
        self.asked, self.paths, self.listed = [], [], None  # `listed`: the list of models by its very bytes
        self.token = held  # the one it takes, where a test gives its file another
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.server.daemon_threads, self.server.block_on_close = True, False
        self.server.handle_error = lambda *_: None  # a caller that hung up, as one stopped does
        threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True).start()
        test.addCleanup(self.server.server_close)
        test.addCleanup(self.server.shutdown)
        port = mock.patch.object(router, "PORT", self.server.server_address[1])
        port.start()
        test.addCleanup(port.stop)
        self.file = pinned_home.HOME.joinpath(*router.KEYS)
        self.file.parent.mkdir(parents=True, exist_ok=True)
        self.file.write_text(f"OPENROUTER_API_KEY=made-up\n{f'CODEX_ROUTER_TOKEN={held}' if held else ''}\n", "utf-8")
        test.addCleanup(self.file.unlink, missing_ok=True)

    def _handler(self):
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def reply(self, status, data, **headers):
                self.send_response(status)
                for name, value in headers.items():
                    self.send_header(name.replace("_", "-"), value)
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                stand_in.paths.append((self.path, self.headers.get("X-Codex-Router-Token")))
                if self.path != "/health" and self.headers.get("X-Codex-Router-Token") != stand_in.token:
                    return self.reply(401, DENIED)  # as the router words it, with a message and no code
                listed = stand_in.listed or {"object": "list", "data": list(stand_in.models)}
                listed = {"data": stand_in.prices} if self.path == "/v1/prices" else listed
                said = stand_in.health if self.path == "/health" else listed
                return self.reply(200, said if isinstance(said, bytes) else json.dumps(said).encode())

            def do_POST(self):
                given = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                stand_in.asked.append((self.path, dict(self.headers.items()), given))
                if self.headers.get("X-Codex-Router-Token") != stand_in.token:
                    return self.reply(401, DENIED)
                said = stand_in.answers[min(len(stand_in.asked), len(stand_in.answers)) - 1]
                said = said(given) if callable(said) else said
                if said in ("yes", "no"):
                    said = ended("completed", output=[message(verdicts(given, said))])
                if isinstance(said, dict):
                    return self.reply(200, ended("completed", output=[message("[router diagnostic] Made up.")]), **said)
                if isinstance(said, types.GeneratorType):  # a stream piece by piece, as it is made
                    self.reply(200, b"")
                    for piece in said:
                        self.wfile.write(piece)
                    return None
                status, data = said if isinstance(said, tuple) else (200, said)
                return self.reply(status, data if isinstance(data, bytes) else json.dumps(data).encode())

        return Handler
