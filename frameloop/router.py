"""The person's own model router, on this computer alone: a review asked of a model they named, and frame-loop's one
way to a model beside the `claude` command. A review runs this file by itself, as a child, so its time and the
person's off end it as they end `claude`, and the router then cancels it at the provider. So it imports nothing of
frame-loop's: what to ask comes on its input, and its answer goes out as one JSON object in the form `claude -p`
gives. The router's token is read here and sent to the router alone, never told, logged or kept."""

from __future__ import annotations

import json
import re
import sys
import time
import uuid
from pathlib import Path
from typing import NamedTuple, Optional

HOST, PORT = "127.0.0.1", 18766  # the router's one address: no name to look up, no proxy, and no other computer
KEYS = (".codex", "unified-router", "openrouter.env")  # the router's own file in the home, by its folders
MODEL = re.compile(r"[A-Za-z0-9][\w.@:-]*(?:/[\w.@:-]+)+")  # a model by the router's own name: its road, then the model
MAKER = re.compile(r"(?:openrouter/([^/]+)|(anthropic|deepseek))/[^/]+")  # the names that give a model's own company
# How a company spells its own name, where its models' names do not; any other stands as those have it.
MAKERS = {"anthropic": "Anthropic", "deepseek": "DeepSeek", "meta": "Meta", "openai": "OpenAI"}
EFFORTS = ("none", "minimal", "low", "medium", "high", "xhigh", "max")  # how hard a model may be told to think
OWN = re.compile(r"opus|sonnet|fable|haiku|claude-[a-z0-9][a-z0-9.-]*")  # a Claude model of the person's own sign-in
OWN_EFFORTS = EFFORTS[2:]  # and how hard Claude Code lets one think
OFFERED = ("opus", "sonnet", "fable")  # the ones the settings pane offers
KEPT_OFF = ("endpoint", "provider-terms")  # what the router says of a model the data policy keeps from training
ROLE = "review"  # the check a choice of a reviewer is kept under: the plan's own rows, and a lens under its name
AS_SCOPE = "scope"  # who reviews a lens until the person gives it another: whoever reviews the rows, in one call
TOKEN = re.compile(r"CODEX_ROUTER_TOKEN=([a-f0-9]{64})")  # the one line of it read: the others hold providers' keys
CALL_SECONDS = 120  # one call's own bound, or the turn's time left where that is shorter
PRICES = "prices-v1"  # what the router's prices mean, as it says it itself
PRICES_SECONDS = 20  # it may read the list of them first
READY_SECONDS = 3  # what the router, on this computer, has to say that it is there
OUTPUT_TOKENS = 16_000  # what an answer may take, its thinking with it
REPLY_BYTES = 10 << 20  # what is read of a reply, and of a refusal its first ERROR_BYTES
ERROR_BYTES = 64 << 10
DENY = "deny"  # the router's data policy that keeps a request off every model and endpoint that trains on it
CLAUDE = "anthropic/"  # a Claude model on the person's own API key
ENDS = ("response.completed", "response.incomplete", "response.failed")
UNSENT = ("missing", "away")  # why no request ever left this computer: no token for it, or nobody at its port
AGAIN = ("server_error", "schema_enforcement_failed")  # failures of a stream that asking again may mend
DIAGNOSTIC = re.compile(
    r"\[router\sdiagnostic\]"
)  # how the router's own refusal begins where it stands in an answer's place


class Denied(OSError):
    """The router did not take its own token: its file holds another than the one it runs with."""


class Named(NamedTuple):
    """The model the person named to review and how hard it thinks where they said: one of the router's by its own name
    for it, which holds a slash, or a Claude model of their sign-in by the name `claude --model` takes, which holds
    none."""

    model: str
    effort: Optional[str] = None

    @property
    def routed(self) -> bool:
        return "/" in self.model

    @property
    def efforts(self) -> tuple:
        return EFFORTS if self.routed else OWN_EFFORTS


DEFAULT = Named("opus", "medium")  # who reviews until the person chooses: the Opus Claude Code gives their sign-in


def chosen(model: str, effort: Optional[str] = None) -> Optional[Named]:
    """A choice of reviewer in its form, None for one that is not: a model by its name, and an effort it may be told or
    none said."""
    if not isinstance(model, str) or len(model) > 128:
        return None
    named = Named(model, effort)
    formed = (MODEL if named.routed else OWN).fullmatch(model)
    return named if formed and effort in (None, *named.efforts) else None


def maker(model: str) -> Optional[str]:
    """The company whose model it is, as it spells its name, where the model's name gives one; None where that names
    only a road of the router's."""
    found = MAKER.fullmatch(model)
    named = (found[1] or found[2]) if found else None
    return MAKERS.get(named, named)


def written(named: Optional[Named], lenses: Optional[dict] = None, terms: Optional[dict] = None) -> str:
    """The text the choices are kept as: the model named to review, or null for the session's own, and so for each lens
    of `lenses`, those with a reviewer of their own, beside it what `terms` says of how that one is asked."""
    held = {}
    for check, each in {ROLE: named, **(lenses or {})}.items():
        asked = (terms or {}).get(check)
        said = each._asdict() if each else {"model": None, "effort": None} if asked else None
        held[check] = {**said, **asked} if asked else said
    return json.dumps(held, indent=1) + "\n"


def choices(raw: bytes) -> dict:
    """Who reviews by a kept text, by check, None for the session's own model: the plan's rows always, by the default
    where it names nobody for them, and each lens with a reviewer of its own. One in no form chooses nothing."""
    found = {ROLE: DEFAULT}
    for check, said in object_of(raw).items():
        named = chosen(said.get("model"), said.get("effort")) if isinstance(said, dict) else None
        if named or said is None or isinstance(said, dict) and said.get("model", "") is None:
            found[check] = named
    return found


def read(raw: bytes) -> Optional[Named]:
    """The choice a kept text holds for the plan's rows, None for the session's own model."""
    return choices(raw)[ROLE]


def token(home: Path) -> Optional[str]:
    """The router's own token, from the one line of its file that holds it; None where there is none."""
    try:
        with home.joinpath(*KEYS).open(encoding="utf-8", errors="replace") as lines:
            found = (TOKEN.fullmatch(line.rstrip("\r\n")) for line in lines)
            return next((each[1] for each in found if each), None)
    except OSError:
        return None


def unready(home: Path) -> Optional[str]:
    """Why the router can be asked nothing now, before anything is sent to it: `missing` with no token, `away` where
    it gives no answer, `unfit` where it does not keep a request off models that train on it. None where it can."""
    if token(home) is None:
        return "missing"
    try:
        said = _got("/health")
    except (*_broken(), ValueError):
        return "away"
    able = said.get("capabilities") if isinstance(said, dict) else None
    policies = able.get("dataPolicies") if isinstance(able, dict) else None
    fit = isinstance(policies, list) and DENY in policies and said.get("ok") is True and said.get("clientAuth") is True
    return None if fit else "unfit"


def served(home: Path) -> tuple[list, Optional[str]]:
    """The models the router says it serves that a review may be asked of, in its own order: each by a name a choice
    can hold, and none it may train on or says nothing known of. With none, why, as `unready` says it, or `denied`
    where it does not take the token."""
    why, held = unready(home), token(home)
    if why is not None or held is None:
        return [], why or "missing"
    try:
        listed = _got("/v1/models", {"X-Codex-Router-Token": held}).get("data")
        found = [each["id"] for each in listed if isinstance(each, dict) and each.get("training") in KEPT_OFF]
    except Denied:
        return [], "denied"
    except (*_broken(), ValueError, AttributeError, TypeError, KeyError):
        return [], "away"
    names = list(dict.fromkeys(name for name in found if (named := chosen(name)) and named.routed))  # each once
    return names, None if names else "failed"


def prices(home: Path) -> dict:
    """What a token of each model costs, in whole picodollars by the router's own list, only where that bounds a call:
    on the provider's own API, where a request goes to nobody else, and the answer's limit holds its thinking too.
    Nothing where the router tells no prices."""
    held = token(home)
    try:
        if held is None or _got("/health")["capabilities"].get("modelPrices") != PRICES:
            return {}
        listed = _got("/v1/prices", {"X-Codex-Router-Token": held}, PRICES_SECONDS)["data"]
        return {each["id"]: each["price"] for each in listed if _bounded(each)}
    except (*_broken(), ValueError, AttributeError, TypeError, KeyError):
        return {}


def _bounded(said) -> bool:
    """Whether a model's listed price, in its whole form, is the most a call of it can cost."""
    try:
        price = said["price"]
        longer = price.get("longPrompts", [])
        rates = [{name: n for name, n in price.items() if name != "longPrompts"}, *longer]
        formed = all(type(n) is int and n >= 0 for each in rates for n in each.values())
        whole = all({"input", "output"} <= each.keys() for each in rates)
        tiers = all("fromInputTokens" in each for each in longer)
        return formed and whole and tiers and (said["basis"], said["outputLimit"]) == ("own-api", "includes-reasoning")
    except (AttributeError, TypeError, KeyError):
        return False


def order(
    home: Path, named: Named, asked: dict, seconds: float, once: bool = False, writes: Optional[int] = None
) -> bytes:
    """What the child is told on its input: where the router is, the model named, and the review's own request, whether
    it may go out `once` alone, and what its answer may take where the person set that."""
    said = {**{name: asked[name] for name in ("instructions", "prompt", "schema")}, "once": once, "writes": writes}
    return json.dumps({"home": str(home), "port": PORT, "seconds": seconds, **named._asdict(), **said}).encode("utf-8")


def body(given: dict) -> dict:
    """The request a model named gets: the instruction, the rows with the change, and the answer's form, each as
    Claude gets it; streamed, kept by nobody, and under a cache key of its own."""
    effort = {"reasoning": {"effort": given["effort"]}} if given["effort"] else {}
    form = {"type": "json_schema", "name": "review", "strict": True, "schema": given["schema"]}
    return {
        "model": given["model"],
        "instructions": given["instructions"],
        "input": given["prompt"],
        "text": {"format": form},
        **effort,
        "max_output_tokens": given.get("writes") or OUTPUT_TOKENS,
        "prompt_cache_key": uuid.uuid4().hex,
        "store": False,
        "stream": True,
    }


def headers(given: dict, held: str) -> dict:
    """What tells the router how to send it: never to a model or an endpoint that trains on it, with no cache of its
    own, saying who answered; and a Claude model on the person's own API key goes to no other provider, nor does a
    request that may go out once alone."""
    stays = {"X-Codex-Router-Fallback": "none"} if given.get("once") or given["model"].startswith(CLAUDE) else {}
    return {
        "Content-Type": "application/json",
        "X-Codex-Router-Token": held,
        "X-Codex-Router-Data-Policy": DENY,
        "X-Codex-Router-Prompt-Cache": "none",
        "X-Codex-Router-Report": "provider",
        **stays,
    }


def ask(given: dict) -> dict:
    """One review asked of the router: its answer in the form `claude -p` gives, or why there is none, with `again`
    where asking once more may mend it."""
    held = token(Path(given["home"]))
    if held is None:
        return _none("missing")
    seconds = given["seconds"] + READY_SECONDS  # its caller ends it at its time, and where nothing does, it does
    line, until = _line(given["port"], seconds), time.monotonic() + seconds
    try:
        line.request("POST", "/v1/responses", json.dumps(body(given)).encode("utf-8"), headers(given, held))
        reply = line.getresponse()
        named = reply.getheader("X-Codex-Router-Diagnostic")  # looked at first: such a stream ends as any other does
        if named:
            return _none("refused", named)
        return (
            _answer(*_stream(reply, until)) if reply.status == 200 else _refusal(reply.status, reply.read(ERROR_BYTES))
        )
    except ConnectionRefusedError:
        return _none("away")
    except _broken():
        return _none("cut", again=True)
    finally:
        line.close()


def _line(port: int, seconds: float):
    from http.client import HTTPConnection  # at its first use: most of what loads this module asks the router nothing

    return HTTPConnection(HOST, port, timeout=seconds)


def _broken() -> tuple:
    """What a connection that breaks, or a reply that is no reply, raises."""
    from http.client import HTTPException

    return OSError, HTTPException


def _got(path: str, held: Optional[dict] = None, seconds: float = READY_SECONDS):
    """What one of the router's own addresses answers, as JSON, with its token in `held` where it asks for one."""
    line = _line(PORT, seconds)
    try:
        line.request("GET", path, headers=held or {})
        reply = line.getresponse()
        if reply.status == 401:
            raise Denied
        return json.loads(reply.read(REPLY_BYTES))
    finally:
        line.close()


def _none(why: str, what: str = "", again: bool = False) -> dict:
    """No answer, why by its name in words.ROUTED, with the code or the name the router gave for it in one plain run."""
    return {"is_error": True, "why": why, "what": " ".join(re.findall(r"[\w.-]+", what))[:64], "again": again}


def _refusal(status: int, raw: bytes) -> dict:
    """A reply that is no stream, by its status and the code it names. One the provider failed at may be mended by
    asking again; one refused for good, or sent away for now, is not. A 401 that names nothing is the router's own, to
    its token: a provider's comes with its code."""
    try:
        held = json.loads(raw).get("error")
    except (ValueError, AttributeError):
        held = None
    held = held if isinstance(held, dict) else {}
    named = next((held[key] for key in ("reason", "code", "type") if isinstance(held.get(key), str)), "")
    if status == 401 and not named:
        return _none("denied")
    failed = status >= 500 and status != 503 and not held.get("code")
    return _none("failed" if failed else "refused", f"{status} {named}", again=failed)


def _stream(reply, until: float) -> tuple:
    """The event a stream ended in, its type and its response, and each whole item given on the way; no type where it
    broke off, or went past REPLY_BYTES or its time, before its end."""
    items, held, left = [], [], REPLY_BYTES
    while left > 0 and time.monotonic() < until:
        line = reply.readline(left)
        left -= len(line)
        if line.startswith(b"data:"):
            held.append(line[5:].strip())
        elif held and not line.strip():
            event, held = object_of(b"\n".join(held)), []
            if event.get("type") == "response.output_item.done":
                items.append(event.get("item"))
            if event.get("type") in ENDS:
                said = event.get("response")
                return event["type"], said if isinstance(said, dict) else {}, items
        if not line:
            break
    return None, {}, items


def object_of(raw: bytes) -> dict:
    """The JSON object some bytes hold; an empty one where they hold none."""
    try:
        said = json.loads(raw)
    except ValueError:
        return {}
    return said if isinstance(said, dict) else {}


def _answer(end: Optional[str], said: dict, items: list) -> dict:
    """What a stream that ended came to: the answer as JSON, held to its form by the review as any other's is, with
    the model that gave it and what it took."""
    used = said.get("usage") if isinstance(said.get("usage"), dict) else {}
    took = {"usage": _usage(used), "total_cost_usd": used.get("cost"), "model": said.get("model")}
    if end == "response.failed":
        error = said.get("error")
        code = str(error.get("code") or "") if isinstance(error, dict) else ""
        return {**_none("failed" if code in AGAIN else "refused", code, again=code in AGAIN), **took}
    if end != "response.completed":
        short = said.get("incomplete_details")
        limit = (
            str(short.get("reason") or "") if isinstance(short, dict) else ""
        )  # it would end there again, paid again
        return {**(_none("failed", limit) if limit else _none("cut", again=True)), **took}
    text = _text(said.get("output") or items)
    if DIAGNOSTIC.match(text):
        return {**_none("refused"), **took}
    return {"structured_output": object_of(text.encode("utf-8")), **took}


def _text(output) -> str:
    """The text of an answer's last message."""
    messages = [each for each in output if isinstance(each, dict) and each.get("type") == "message"]
    held = messages[-1].get("content") if messages else None
    parts = [each.get("text") for each in held or [] if isinstance(each, dict) and each.get("type") == "output_text"]
    return "".join(each for each in parts if isinstance(each, str)).strip()


def _usage(held: dict) -> dict:
    """The tokens an answer took, by the names `claude -p` gives them: what was read from a cache apart."""
    details = held.get("input_tokens_details")
    cached = details.get("cached_tokens") if isinstance(details, dict) else 0
    read, wrote = held.get("input_tokens"), held.get("output_tokens")
    cached = cached if type(cached) is int and type(read) is int and 0 <= cached <= read else 0
    return {
        "input_tokens": read - cached if type(read) is int else 0,
        "cache_read_input_tokens": cached,
        "output_tokens": wrote if type(wrote) is int else 0,
    }


if __name__ == "__main__":
    print(json.dumps(ask(json.load(sys.stdin))))
