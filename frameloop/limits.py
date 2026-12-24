"""What a lens's own reviewer may use, where the person set a limit (`lens.Terms`): tokens in, tokens out, and money for
the plan. Each is held before a request leaves, so one past it is never sent and costs nothing, and nothing of the
change is cut to fit. A price comes from the person's router alone, and only where it bounds what a call can cost."""

from __future__ import annotations

import json
from typing import Optional

from frameloop import router, words

BYTES_A_TOKEN = 2  # a request is told as one token for every two bytes, more than any measured took: about, never under
CLAUDE_CODE = 2_000  # and what Claude Code adds of its own where it makes the call, about 1,500 measured
PICO = 10**12  # the parts of a dollar the router counts its prices in
ANSWERS = 4  # Claude Code goes on with an answer that ran to its cap, in three more at most


def size(asked: dict) -> int:
    """The bytes of a request as it is sent: its instructions, its prompt and the form its answer takes."""
    form = json.dumps(asked["schema"], separators=(",", ":"))
    return sum(len(text.encode("utf-8")) for text in (asked["instructions"], asked["prompt"], form))


def about(asked: dict, named: Optional[router.Named]) -> int:
    """The tokens a request to this reviewer is told to need."""
    return -(-size(asked) // BYTES_A_TOKEN) + (0 if named and named.routed else CLAUDE_CODE)


def over(asked: dict, terms, named: Optional[router.Named]) -> Optional[str]:
    """Why a request is past the tokens its reviewer may read, with what it needs and what is allowed; None where it is
    not."""
    needs = about(asked, named)
    return words.over_tokens(needs, terms.reads) if terms.reads is not None and needs > terms.reads else None


def most(asked: dict, terms, named: Optional[router.Named], price: Optional[dict]) -> Optional[int]:
    """The most one call can cost, in the router's own unit: each byte of the request as if it were a token, at the
    dearest price it may be read at, and the whole of the answer's limit. None where nothing bounds it."""
    if named is None or not named.routed or price is None:
        return None
    return _most(size(asked), terms, price)


def ahead(terms, named: Optional[router.Named], price: Optional[dict]) -> Optional[int]:
    """The most any call can cost before one is made, as `most` gives it: only where the tokens it reads are limited
    too."""
    if terms.reads is None or named is None or not named.routed or price is None:
        return None
    return _most(terms.reads * BYTES_A_TOKEN, terms, price)


def _most(sent: int, terms, price: dict) -> int:
    rates = [price, *(each for each in price.get("longPrompts", []) if sent >= each["fromInputTokens"])]
    reads = max(each.get(name, 0) for each in rates for name in ("input", "cacheWrite"))
    writes = max(each["output"] for each in rates)
    return sent * reads + (terms.writes or router.OUTPUT_TOKENS) * writes + price.get("request", 0)


def paid(took: dict, price: dict) -> Optional[int]:
    """What a call cost by its own answer: the price it told, else its tokens at the prices listed; None where it told
    neither, so what was set aside for it stays so."""
    if took["cost_usd"] is not None:
        return round(took["cost_usd"] * PICO)
    used = took["tokens"]
    if not sum(used.values()):
        return None
    cached, wrote = used["cache_read_input_tokens"], used["output_tokens"]
    read = used["input_tokens"] + used["cache_creation_input_tokens"]
    longer = [each for each in price.get("longPrompts", []) if read + cached >= each["fromInputTokens"]]
    rate = max(longer, key=lambda each: each["fromInputTokens"]) if longer else price
    reads = max(rate["input"], rate.get("cacheWrite", 0))
    held = cached * rate.get("cachedInput", rate["input"])
    return read * reads + held + wrote * rate["output"] + price.get("request", 0)


def cap(terms) -> dict:
    """What tells Claude Code how long one answer may be, so that all it may go on to stay within the limit."""
    return {"CLAUDE_CODE_MAX_OUTPUT_TOKENS": str(terms.writes // ANSWERS)} if terms.writes is not None else {}
