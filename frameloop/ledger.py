"""The ledger: the session's answer to the prompt that lays a request out, and the proposal built from it by code.

The band gives the prompt, words.LAY_OUT with the person's request as its first line, at the first propose call
of a request, and keeps nothing of that call. The session answers in the next call with the ledger: each item with
its id, words, layer, role, provenance and status, what it rests on, how it is checked and whether it needs opening;
and the order of work, each step naming the items it carries. Its form is held here, and so is the build, with no
model:

- Each step of the order of work is a piece, its own row the step's words.
- An item a step carries is, by its check, a command of that piece, or one of its parts: seen in the change, a
  question to the person, keeping the piece open where it needs opening, or an unknown the person takes as a risk,
  which keeps nothing open. The parts' words, less the risks, are the piece's step, with their reversal made by code,
  as every release kept it: nothing is made by a model before approval, and the piece is reviewed once, as it is done.
- A commitment the person declared is a row above the pieces, in their words: it passes once every part and command
  resting on it has. One a step carries stays that piece's part or command, and passes with it.
- An item checked by a path rule is a path rule of the root.
- Every other item is found: kept beside the rows, shown under each one resting on it, and never read.

Each row keeps its item's labels and what it rests on (LABELS); a piece's row keeps its step's number and the
declared commitments its items rest on, at any depth, which is how a row above finds its pieces. A row's `of` is the
first commitment the person declared that it rests on; a proposed item resting on none is asked as extra.
"""

from __future__ import annotations

import hashlib
import re
from collections import deque
from pathlib import Path
from typing import Optional

from frameloop import claims, words

# The lists the prompt names, word for word, and the form holds each label to (tests hold words.LAY_OUT to them).
LAYERS = (
    "user_posture",
    "product_posture",
    "sponsor_posture",
    "architecture",
    "implementation",
    "evidence",
    "uncertainty",
    "consequence",
)
ROLES = ("commitment", "interpretation", "implementation", "evidence", "unknown", "consequence")
PROVENANCE = ("declared", "source_supported", "proposed", "unverified")
STATUSES = ("established", "observed", "proposed", "disputed", "unknown", "missing")
REF_KINDS = ("lines", "item", "external")
CHECKS = ("command", "seen", "person", "untouched", "contract")  # how an item is checked: each road, and the person
CONTRACT_KEYS = ("provider", "dependents")  # a contract's: the step whose work another's uses, and those that use it

KEYS = ("asked", "laid", "items", "order")  # the ledger as a proposal keeps it
DRAFT_KEYS = ("title", "items", "order", "reason", "asked", "laid")  # as the band writes the session's answer
PAIRS = ("observations",)  # the pairs of facts a release before took beside a ledger's items: left out, never read
PAIR_SET = "pointing"  # where a part of a plan it saved keeps its own, which stay in the frame and are read by nothing
PAIRS_MOST = 4
ITEM_KEYS = ("id", "words", "layer", "role", "provenance", "status", "rests", "check", "opening")
# A short answer's item may give its kind alone: a task where it names none. The tool fills in the labels of its kind,
# no rests, no check and no opening where the item gives none (`expanded`), so the form reads the ledger in full.
KIND = "kind"
KINDS = {
    "task": ("user_posture", "commitment", "declared", "established"),
    "work": ("implementation", "implementation", "proposed", "proposed"),
    "found": ("evidence", "evidence", "source_supported", "observed"),
}
REPLACES = "replaces"  # an amend's new check: the id of the one it takes the place of, in the ledger alone
STEP_KEYS = ("words", "carries")
LABELS = ("id", "layer", "role", "provenance", "status", "rests")  # what a row keeps of its item, and a found item
FOUND_KEYS = ("id", "words", "layer", "role", "provenance", "status", "rests")
FOUND_MAYBE = ("plan",)  # a found item's plan; absent for the joined plan
PIECE_KEYS = ("step", "rests")  # what a piece's own row keeps: its step's number, the commitments it rests on
PART_KEYS = ("id", "words", "layer", "role", "provenance", "status", "rests", "check")  # and each of its parts
MAKER = "ledger"  # the maker's name a piece's step keeps: code, from the ledger, never a model
# A row's words are what the person reads in the picker, so the form refuses words a person cannot read: longer than
# ROW_CHARS, more than one sentence, opening with a path, or using this ledger's own words; and a question that does
# not end on its one question mark. The person's own words are spared: words that stand whole in their request, and
# each word of this ledger's that they used themselves.
ROW_CHARS = 80
OWN_WORDS = ("layer", "role", "provenance", "ledger", "item", "piece", "part", "claim", "account")
_OWN = re.compile(rf"(?<![\w-])({'|'.join(OWN_WORDS)})s?(?![\w-])", re.IGNORECASE)
_SENTENCES = re.compile(r"[.!?]\s+[\"'«(]?[A-Z]")
_PATH = re.compile(r"\S*[/\\]\S*|\.?[\w-]+(?:\.[\w-]+)*\.[A-Za-z][A-Za-z0-9]{0,4}")
ID = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,31}")
LINES_BYTES = 1 << 24  # a file a reference names is read up to this to count its lines, and none past it


# The person's request as the band keeps it (hooks/band/frameloop.ts): a line for each message of theirs, each folded
# as the band folds it, with how many earlier lines were left out said first. The prompt hook keeps the digest of each
# message so folded, and a ledger answers only a request whose every line is one of them.
PASTE_LINES = 10  # the band's PASTE_LINES: a message of more lines is a paste, kept as its first line and a count


def folded(text: str) -> str:
    """A message as the band keeps it in the person's request: its lines joined, or a paste as its first and a count."""
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    return " ".join(lines) if len(lines) <= PASTE_LINES else words.pasted(lines[0], len(lines))


def asked_digest(line: str) -> str:
    """The digest the prompt hook keeps of one message, folded, for a ledger's request to be held to."""
    return claims.digest("asked", line)


def sent(asked: str, kept: set) -> bool:
    """Whether a ledger's request is one the person sent: each of its lines, past the band's line of those left out,
    a message whose folded digest the prompt hook kept."""
    lines = [line for line in asked.split("\n") if line.strip()]
    lines = lines[1:] if lines and words.left_out_note(lines[0]) else lines
    return bool(lines) and all(asked_digest(line.strip()) in kept for line in lines)  # folded lines are trimmed


def laid_of(asked: str) -> str:
    """The digest of the prompt as it was given for this request: a ledger answers only the prompt it names."""
    return claims.digest("laid", words.lay_out(asked))


# The form.


def form(ledger, where: str = "ledger") -> None:
    """A ledger in its form, or claims.Unformed naming the first field at fault, as `form_faults` finds them."""
    found = form_faults(ledger, where)
    if found:
        raise found[0]


def form_faults(ledger, where: str = "ledger") -> list:
    """Every fault of a ledger's form, each a claims.Unformed, in the order of its fields, so one mending mends them
    all: each item's labels, its references to a file, an item or something outside, and how it is checked, every
    proposed item saying how; words, an item's or a step's, that name no item by its id; each step's, every item to
    work carried by one step, every declared commitment with no check under work so carried, no step before what it
    rests on;
    and no item resting on itself at any depth. A fault of the whole, its keys, request or list of items, is told
    alone, and so are an item's, as what comes after reads every item whole."""
    try:
        claims.keys_of(ledger, where, KEYS, PAIRS)
        asked = ledger["asked"]
        claims.need(claims.is_text(asked) and asked.strip() != "", f"{where}.asked", "asked", asked)
        claims.need(ledger["laid"] == laid_of(asked), f"{where}.laid", "laid", ledger["laid"])
        items = ledger["items"]
        claims.need(isinstance(items, list) and len(items) > 0, f"{where}.items", "claims", items)
    except claims.Unformed as unformed:
        return [unformed]
    found: list = []
    for n in range(len(items)):
        _told(found, _item, items, n, f"{where}.items[{n}]")
    if found:
        return found
    ids = [item["id"] for item in items]
    for n, item in enumerate(items):
        alone = not _names_an_id(item["words"], ids)
        _told(found, claims.need, alone, f"{where}.items[{n}].words", "words-alone", item["words"])
        _readable(found, item["words"], f"{where}.items[{n}].words", asked)
        if (item["check"] or {}).get("how") == "person":
            _readable(found, item["check"]["words"], f"{where}.items[{n}].check.words", asked, question=True)
        for k, ref in enumerate(item["rests"]):
            if ref["kind"] == "item":
                at = f"{where}.items[{n}].rests[{k}].id"
                _told(found, claims.need, ref["id"] in ids and ref["id"] != item["id"], at, "ref-item", ref["id"])
                under = next((each for each in items if each["id"] == ref["id"]), None)
                upward = item["provenance"] == "declared" and (under or {}).get("provenance") == "proposed"
                _told(found, claims.need, not upward, at, "ref-served", ref["id"])  # the work rests on what it serves
    _order(ledger, where, found)
    if not found:
        _told(found, _acyclic, items, where)
    return found


def _readable(found: list, said: str, where: str, asked: str, question: bool = False) -> None:
    """Each fault of words the person reads as a row, kept in `found`: longer than ROW_CHARS, more than one sentence,
    opening with a path, or using this ledger's own words; a question, which may say what it is about first, asks one
    thing and ends on its question mark. Words that stand whole in the person's request are theirs and pass, and so
    does each word of this ledger's that the request holds."""
    if _plain(said) in _plain(asked):
        return
    if question:
        one = said.rstrip().endswith("?") and said.count("?") == 1
        _told(found, claims.need, one, where, "row-question", said)
    else:
        _told(found, claims.need, _SENTENCES.search(said.strip()) is None, where, "row-sentences", said)
        first = said.split()[0].strip("`'\"«»(),:;") if said.split() else ""
        _told(found, claims.need, _PATH.fullmatch(first) is None, where, "row-path", said)
    _told(found, claims.need, len(said.strip()) <= ROW_CHARS, where, "row-long", said)
    theirs = {each.lower() for each in _OWN.findall(asked)}
    own = [each for each in _OWN.findall(said) if each.lower() not in theirs]
    if own:  # the first such word named, as the row it stands in may be cut where it is shown
        found.append(claims.Unformed(where, "row-own-words", said, (own[0],)))


def _plain(said: str) -> str:
    """Words compared as the person may have typed them: in any case, spaces run together, with no stop at the end."""
    return " ".join(said.lower().split()).rstrip(".")


def _names_an_id(said: str, ids) -> bool:
    """Whether words name an item of the ledger by its id, as a whole word: only an id with a digit in it, as UP1,
    since an id of letters alone may be a plain word of the sentence."""
    return any(
        any(c.isdigit() for c in each) and re.search(rf"(?<![A-Za-z0-9_]){re.escape(each)}(?![A-Za-z0-9_])", said)
        for each in ids
    )


def _told(found: list, check, *args) -> None:
    """One check run, and its fault kept beside the others."""
    try:
        check(*args)
    except claims.Unformed as unformed:
        found.append(unformed)


def _item(items: list, n: int, at: str) -> None:
    """An item in its form: its keys, an id of its own, one line of words no earlier item has, its labels and how
    it is checked."""
    item = items[n]
    claims.keys_of(item, at, ITEM_KEYS, (REPLACES,))
    _id(item["id"], f"{at}.id")
    if REPLACES in item:  # kept with the plan's ledger, never in the frame, so every release reads the frame as before
        _id(item[REPLACES], f"{at}.{REPLACES}")
    earlier = [each for each in items[:n] if isinstance(each, dict)]  # one that is no object is named on its own
    claims.need(item["id"] not in [each.get("id") for each in earlier], f"{at}.id", "ledger-id-unique", item["id"])
    claims.one_line(item["words"], f"{at}.words")
    claims.need(item["words"] not in [each.get("words") for each in earlier], f"{at}.words", "unique", item["words"])
    _labels(item, at)
    _check(item, at)


def _id(value, where: str) -> None:
    claims.need(isinstance(value, str) and ID.fullmatch(value) is not None, where, "ledger-id", value)


def _labels(item: dict, where: str) -> None:
    """An item's labels, each from its list, and what it rests on."""
    for key, allowed in (("layer", LAYERS), ("role", ROLES), ("provenance", PROVENANCE), ("status", STATUSES)):
        claims.need(item[key] in allowed, f"{where}.{key}", key, item[key])
    rests(item["rests"], f"{where}.rests")


def rests(value, where: str) -> None:
    """What an item rests on: a list of references, each to a file's lines inside the project, to another item by
    its id, or to something outside it by words."""
    claims.need(isinstance(value, list), where, "list", value)
    for k, ref in enumerate(value):
        at = f"{where}[{k}]"
        claims.need(isinstance(ref, dict) and ref.get("kind") in REF_KINDS, at, "ref", ref)
        if ref["kind"] == "lines":
            claims.keys_of(ref, at, ("kind", "path", "from", "to"))
            claims.need(claims.is_place(ref["path"]) and ref["path"] != "", f"{at}.path", "ref-path", ref["path"])
            span = (ref["from"], ref["to"])
            fine = all(type(n) is int for n in span) and 1 <= ref["from"] <= ref["to"]
            claims.need(fine, f"{at}.from", "ref-lines", list(span))
        elif ref["kind"] == "item":
            claims.keys_of(ref, at, ("kind", "id"))
            _id(ref["id"], f"{at}.id")
        else:
            claims.keys_of(ref, at, ("kind", "words"))
            claims.one_line(ref["words"], f"{at}.words")


def labels(value, where: str) -> None:
    """A row's labels as a frame file keeps them, and a found item's with its words."""
    claims.keys_of(value, where, LABELS, ("words", "plan"))
    _id(value["id"], f"{where}.id")
    if "words" in value:
        claims.one_line(value["words"], f"{where}.words")
    if "plan" in value:
        claims.one_line(value["plan"], f"{where}.plan")
    _labels(value, where)


def piece_labels(value, where: str) -> None:
    """What a piece's own row keeps: its step's number, the declared commitments its items rest on, and its parts."""
    claims.keys_of(value, where, PIECE_KEYS, ("parts",))
    claims.need(type(value["step"]) is int and value["step"] >= 1, f"{where}.step", "step-number", value["step"])
    rests(value["rests"], f"{where}.rests")
    for k, ref in enumerate(value["rests"]):
        claims.need(ref["kind"] == "item", f"{where}.rests[{k}]", "ref-commitment", ref)
    claims.need(isinstance(value.get("parts", []), list), f"{where}.parts", "list", value.get("parts"))
    for n, part in enumerate(value.get("parts", [])):
        at = f"{where}.parts[{n}]"
        claims.keys_of(part, at, PART_KEYS, ("ask", PAIR_SET))
        if PAIR_SET in part:
            claims.need(_paired(part[PAIR_SET]), f"{at}.{PAIR_SET}", "pair-set", part[PAIR_SET])
        _id(part["id"], f"{at}.id")
        claims.one_line(part["words"], f"{at}.words")
        _labels(part, at)
        check = part["check"]
        if check is not None:
            claims.keys_of(check, f"{at}.check", ("how", "words"), ("command", "paths"))
            claims.need(check["how"] in CHECKS, f"{at}.check.how", "how", check["how"])
            claims.one_line(check["words"], f"{at}.check.words")
        if "ask" in part:
            claims.one_line(part["ask"], f"{at}.ask")


def _paired(held) -> bool:
    """Whether the pairs of facts a saved part keeps are as the release before wrote them, so a frame that release
    left out is left out still: version 1, each fact under the first twelve hex of its SHA-256, and one to four pairs
    of a support and its contrary, with a premise where it has one, each a fact of its own, one pair with none."""
    if not isinstance(held, dict) or set(held) != {"version", "labels", "pairs"} or held["version"] != 1:
        return False
    facts, pairs = held["labels"], held["pairs"]
    if not isinstance(facts, dict) or not isinstance(pairs, list) or not 0 < len(pairs) <= PAIRS_MOST:
        return False
    for label, fact in facts.items():
        if not isinstance(fact, str) or hashlib.sha256(fact.encode("utf-8")).hexdigest()[:12] != label:
            return False
    whole = {"support", "contrary"}
    for pair in pairs:
        if (
            not isinstance(pair, dict)
            or set(pair) - {"premise"} != whole
            or any(not isinstance(each, str) or each not in facts for each in pair.values())
        ):
            return False
        if len(set(pair.values())) != len(pair):
            return False
    return any("premise" not in pair for pair in pairs)


def _check(item: dict, where: str) -> None:
    """How an item is checked: null, or one of CHECKS with its words, a command's command and a path rule's paths;
    a proposed item says how, or needs opening; and what is checked by a run is checked in one go."""
    check = item["check"]
    claims.need(isinstance(item["opening"], bool), f"{where}.opening", "opening", item["opening"])
    if check is not None:
        claims.keys_of(check, f"{where}.check", ("how", "words"), ("command", "paths", *CONTRACT_KEYS))
        claims.need(check["how"] in CHECKS, f"{where}.check.how", "how", check["how"])
        claims.one_line(check["words"], f"{where}.check.words")
        run = check["how"] in ("command", "contract")
        claims.need(("command" in check) == run, f"{where}.check", "check-command", check)
        claims.need(("paths" in check) == (check["how"] == "untouched"), f"{where}.check", "check-paths", check)
        for n, pattern in enumerate(check.get("paths") or []):  # each from the top of the project, or it meets nothing
            claims.need(claims.rooted(str(pattern)), f"{where}.check.paths[{n}]", "ref-path", pattern)
        joins = all(key in check for key in CONTRACT_KEYS)
        claims.need(joins == (check["how"] == "contract"), f"{where}.check", "check-contract", check)
        claims.need(any(key in check for key in CONTRACT_KEYS) <= joins, f"{where}.check", "check-contract", check)
        if joins:
            claims.one_line(check["provider"], f"{where}.check.provider")
            claims.lines_of(check["dependents"], f"{where}.check.dependents")
        if "command" in check:
            claims.one_line(check["command"], f"{where}.check.command")
        if "paths" in check:
            claims.lines_of(check["paths"], f"{where}.check.paths")
        run = check["how"] in ("command", "untouched", "contract")
        claims.need(not (run and item["opening"]), f"{where}.opening", "opening-run", item["opening"])
    proposed = item["provenance"] == "proposed"
    claims.need(not proposed or check is not None or item["opening"], f"{where}.check", "checked", check)


def expanded(draft, frame: Optional[dict]):
    """A short answer set out in full, as the form reads it: each item given its kind's labels and no rests, check or
    opening where it gives none; with no order, one step in the title's words carrying every item to work; and each id
    another plan of the frame holds renamed, with each rest and step that names it. A draft out of shape is left as it
    is, for the form to name what is wrong."""
    if not isinstance(draft, dict) or not isinstance(draft.get("items"), list) or not draft["items"]:
        return draft
    items = [_set_out(item) for item in draft["items"]]
    out = {**draft, "items": items}
    whole = all(isinstance(item, dict) and set(ITEM_KEYS) <= set(item) for item in items)
    if draft.get("order") is None and whole and claims.is_text(draft.get("title")):
        carried = [item["id"] for item in items if isinstance(item["check"], (dict, type(None))) and _works(item)]
        said = draft["title"].strip().rstrip(".") + "."
        out["order"] = [{"words": said, "carries": carried}] if carried else []
    renamed = _renamed(items, _others(frame, draft), set(_named(frame)) if frame is not None else set())
    return _named_anew(out, renamed) if renamed else out


def served(draft):
    """A draft whose declared commitments rest on no proposed work, each such rest dropped, as work rests on what it
    serves and never the other way (`ref-served`); with the words of each commitment so mended and the id it rested
    on. A draft out of shape is left as it is, for the form to name what is wrong."""
    items = draft.get("items") if isinstance(draft, dict) else None
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        return draft, []
    proposed = {item.get("id") for item in items if item.get("provenance") == "proposed"}
    dropped, out = [], []
    for item in items:
        rests = item.get("rests")
        if item.get("provenance") == "declared" and isinstance(rests, list):
            gone = [
                ref
                for ref in rests
                if isinstance(ref, dict) and ref.get("kind") == "item" and ref.get("id") in proposed - {item.get("id")}
            ]
            dropped += [(item.get("words"), ref["id"]) for ref in gone]
            item = {**item, "rests": [ref for ref in rests if ref not in gone]} if gone else item
        out.append(item)
    return ({**draft, "items": out}, dropped) if dropped else (draft, [])


def clashes(draft, frame: Optional[dict]) -> bool:
    """Whether a draft gives an item an id another plan of the frame holds."""
    items = draft.get("items") if isinstance(draft, dict) else None
    if not isinstance(items, list):
        return False
    others = _others(frame, draft)
    return any(isinstance(item, dict) and item.get("id") in others for item in items)


def _set_out(item):
    """An item of a short answer with what its kind leaves out filled in; one of another kind, or out of shape, as it
    is."""
    if not isinstance(item, dict):
        return item
    kind = item.get(KIND, "task")
    if not isinstance(kind, str) or kind not in KINDS:
        return item
    layer, role, provenance, status = KINDS[kind]
    given = {key: value for key, value in item.items() if key != KIND}
    filled = {"layer": layer, "role": role, "provenance": provenance, "status": status, "rests": [], "check": None}
    check = item.get("check")
    if isinstance(check, dict) and check.get("how") == "seen" and "words" not in check:
        given["check"] = {**check, "words": item.get("words")}  # the row's own are what its review is asked
    # what it gives first, in its own order, so a ledger in full stays the same dict, byte for byte
    return {**given, **{key: value for key, value in {**filled, "opening": False}.items() if key not in given}}


def _works(item: dict) -> bool:
    try:
        return worked(item)
    except (KeyError, TypeError):
        return False


def _others(frame: Optional[dict], draft: dict) -> set:
    """Every id the frame gives to another plan than the one a draft lays out again, or every id it holds, for a new
    plan."""
    if frame is None:
        return set()
    reason, target = draft.get("reason"), None
    named = abouts(reason.get("about")) if isinstance(reason, dict) else []
    if named:
        plans = {
            claims.plan_of(claim)
            for claim in frame["claims"]
            if claim["words"] in named
            or any(part["words"] in named for part in claim.get("ledger", {}).get("parts", []))
        }
        target = next(iter(plans)) if len(plans) == 1 else None
    found = set()
    for key in ("claims", "holds", claims.FOUND):
        for thing in frame.get(key) or []:
            if target is not None and claims.plan_of(thing) == target:
                continue
            labels = thing.get("ledger", {}) if key != claims.FOUND else thing
            found |= {labels.get("id")} | {part.get("id") for part in labels.get("parts", [])}
    return {ident for ident in found if isinstance(ident, str)}


def abouts(about) -> list[str]:
    """The rows a reason's `about` names, by their words: one, or a list of several; none where it is neither."""
    if isinstance(about, str):
        return [about]
    return list(about) if isinstance(about, list) and all(isinstance(each, str) for each in about) else []


def _renamed(items: list, others: set, every: frozenset = frozenset()) -> dict:
    """Each id of the items another plan holds, and the id it takes in its place: the first `<id>.<n>` that no plan of
    the frame, `every` by its ids, and no item gives to anything."""
    mine = {item.get("id") for item in items if isinstance(item, dict)}
    renamed: dict = {}
    for item in items:
        ident = item.get("id") if isinstance(item, dict) else None
        if not isinstance(ident, str) or ident not in others or ident in renamed:
            continue
        n = 2
        while f"{ident[:28]}.{n}" in others | set(every) | mine | set(renamed.values()):
            n += 1
        renamed[ident] = f"{ident[:28]}.{n}"
    return renamed


def _named_anew(draft: dict, renamed: dict) -> dict:
    """A draft with each id renamed, in its items, their rests and its steps."""

    def item(each):
        if not isinstance(each, dict):
            return each
        rests = each.get("rests")
        if isinstance(rests, list):
            rests = [
                {**ref, "id": renamed.get(ref["id"], ref["id"])}
                if isinstance(ref, dict) and ref.get("kind") == "item" and isinstance(ref.get("id"), str)
                else ref
                for ref in rests
            ]
        ident = each.get("id")
        return {**each, "id": renamed.get(ident, ident) if isinstance(ident, str) else ident, "rests": rests}

    out = {**draft, "items": [item(each) for each in draft["items"]]}
    if isinstance(draft.get("order"), list):
        out["order"] = [
            {**step, "carries": [renamed.get(c, c) if isinstance(c, str) else c for c in step["carries"]]}
            if isinstance(step, dict) and isinstance(step.get("carries"), list)
            else step
            for step in draft["order"]
        ]
    return out


def worked(item: dict) -> bool:
    """Whether an item is work a step carries: checked by a command, in the work or by the person, needing opening,
    or an unknown. A path rule holds against every change, and a contract joins the steps it names, so no step
    carries either."""
    check = item["check"]
    run = check is not None and check["how"] not in ("untouched", "contract")
    return run or item["opening"] or item["role"] == "unknown"


def _order(ledger: dict, where: str, found: list) -> None:
    """The order of work in its form, each fault kept in `found`: each step's keys and words, words of its own, what
    it carries, each item to work carried once, and no step before the steps of what its item rests on."""
    order, items = ledger["order"], ledger["items"]
    by_id = {item["id"]: item for item in items}
    if not isinstance(order, list) or len(order) == 0:
        found.append(claims.Unformed(f"{where}.order", "order", order))
        return
    shaped = len(found)
    for k, step in enumerate(order):
        _told(found, claims.keys_of, step, f"{where}.order[{k}]", STEP_KEYS)
        if len(found) == shaped:
            _told(found, claims.one_line, step["words"], f"{where}.order[{k}].words")
        shaped = len(found)
    if any(not isinstance(step, dict) or set(step) != set(STEP_KEYS) for step in order):
        return  # what follows reads every step whole
    for k, step in enumerate(order):
        if isinstance(step["words"], str) and _names_an_id(step["words"], by_id):
            found.append(claims.Unformed(f"{where}.order[{k}].words", "words-alone", step["words"]))
        if isinstance(step["words"], str):
            _readable(found, step["words"], f"{where}.order[{k}].words", ledger["asked"])
    said = [item["words"] for item in items]
    # every step whose words an item or an earlier step has, named at once
    taken = [k for k, step in enumerate(order) if step["words"] in said or step["words"] in _words(order[:k])]
    if taken:
        named = [order[k]["words"] for k in taken]
        at = ", ".join(f"{where}.order[{k}].words" for k in taken)
        found.append(claims.Unformed(at, "step-words", named if len(named) > 1 else named[0]))
    carried: dict = {}
    for k, step in enumerate(order):
        at = f"{where}.order[{k}]"
        if not isinstance(step["carries"], list) or len(step["carries"]) == 0:
            found.append(claims.Unformed(f"{at}.carries", "carries", step["carries"]))
            continue
        for j, ident in enumerate(step["carries"]):
            known = isinstance(ident, str) and ident in by_id
            _told(found, claims.need, known and worked(by_id[ident]), f"{at}.carries[{j}]", "carry-worked", ident)
            _told(found, claims.need, not known or ident not in carried, f"{at}.carries[{j}]", "carried-once", ident)
            if known:
                carried.setdefault(ident, k)
    for n, item in enumerate(items):
        _told(
            found,
            claims.need,
            not worked(item) or item["id"] in carried,
            f"{where}.items[{n}]",
            "uncarried",
            item["id"],
        )
    rested = {ident for each in carried for ident in _under(by_id, each)}
    for n, item in enumerate(items):  # a task the person declared that no work rests on would stay open for good
        idle = declared(item) and not worked(item) and item["check"] is None
        _told(found, claims.need, not idle or item["id"] in rested, f"{where}.items[{n}]", "uncarried", item["id"])
    for item in items:
        for ref in item["rests"]:
            late = ref["kind"] == "item" and item["id"] in carried and carried.get(ref["id"], -1) > carried[item["id"]]
            at = f"{where}.order[{carried.get(item['id'], 0)}].carries"
            _told(found, claims.need, not late, at, "before", item["id"])
    steps = _words(order)
    for n, item in enumerate(items):  # a contract names steps of the order: one that provides, and others using it
        check = item["check"] or {}
        if check.get("how") == "contract":
            named = [check["provider"], *check["dependents"]]
            joins = all(each in steps for each in named) and len(set(named)) == len(named) > 1
            _told(found, claims.need, joins, f"{where}.items[{n}].check", "contract-steps", named)


def _words(steps: list) -> list:
    return [step["words"] for step in steps]


def _acyclic(items: list, where: str) -> None:
    """No item rests on itself through other items."""
    by_id = {item["id"]: item for item in items}
    ids = [item["id"] for item in items]
    if len(set(ids)) != len(ids):  # the form refuses this first; a direct call keeps the old walk's answer
        return _acyclic_walk(items, where)
    try:
        dangling = any(ref["kind"] == "item" and ref["id"] not in by_id for item in items for ref in item["rests"])
    except (AttributeError, KeyError, TypeError):
        return _acyclic_walk(items, where)
    if dangling:  # the hand-made form's KeyError is kept exactly, in its old walk's order
        return _acyclic_walk(items, where)
    ahead = {ident: [ref["id"] for ref in item["rests"] if ref["kind"] == "item"] for ident, item in by_id.items()}
    behind: dict = {ident: [] for ident in by_id}
    loops = set()
    for ident, rests in ahead.items():
        for under in rests:
            behind[under].append(ident)
            if under == ident:
                loops.add(ident)
    done, finish = set(), []
    for root in ahead:
        if root in done:
            continue
        done.add(root)
        walk = [(root, iter(ahead[root]))]
        while walk:
            at, refs = walk[-1]
            for under in refs:
                if under not in done:
                    done.add(under)
                    walk.append((under, iter(ahead[under])))
                    break
            else:
                finish.append(at)
                walk.pop()
    seen, cyclic = set(), set(loops)
    for root in reversed(finish):
        if root in seen:
            continue
        seen.add(root)
        group, walk = [], [root]
        while walk:
            at = walk.pop()
            group.append(at)
            for under in behind[at]:
                if under not in seen:
                    seen.add(under)
                    walk.append(under)
        if len(group) > 1:
            cyclic.update(group)
    for n, item in enumerate(items):
        claims.need(item["id"] not in cyclic, f"{where}.items[{n}].rests", "cycle", item["id"])


def _acyclic_walk(items: list, where: str) -> None:
    """The cycle check's original walk, kept where an id names nothing so its exact refusal is unchanged."""
    by_id = {item["id"]: item for item in items}
    for n, item in enumerate(items):
        seen, queue = set(), [ref["id"] for ref in item["rests"] if ref["kind"] == "item"]
        while queue:
            ident = queue.pop()
            claims.need(ident != item["id"], f"{where}.items[{n}].rests", "cycle", item["id"])
            if ident not in seen:
                seen.add(ident)
                queue += [ref["id"] for ref in by_id[ident]["rests"] if ref["kind"] == "item"]


def lines_faults(project: Path, ledger: dict) -> list[str]:
    """Each reference to a file's lines that the project as it stands does not hold: no plain file at its path,
    reached through no link, or fewer lines than it names. Each said once, in the order of the items."""
    found = []
    for item in ledger["items"]:
        for ref in item["rests"]:
            if ref["kind"] != "lines":
                continue
            try:
                held = claims.plain_bytes(project, project / ref["path"], LINES_BYTES)
            except (OSError, claims.NotPlain, claims.TooLarge):
                found.append(words.ledger_no_file(item["id"], ref["path"]))
                continue
            count = held.count(b"\n") + (1 if held and not held.endswith(b"\n") else 0)
            if ref["to"] > count:
                found.append(words.ledger_past_end(item["id"], ref["path"], count))
    return list(dict.fromkeys(found))


# The build.


def above_ask(item: dict, carried: set) -> bool:
    """Whether a ledger's item is a row above its pieces: a commitment the person declared that a step carries, or
    that has no check of its own; a path rule or a contract the person declared is the root's check alone."""
    return declared(item) and (item["id"] in carried or item["check"] is None)


def declared(item: dict) -> bool:
    """A commitment the person declared: what the work is for, and what a proposed item must rest on."""
    return item["role"] == "commitment" and item["provenance"] == "declared"


def _roots(by_id: dict, ident: str, known: Optional[dict] = None) -> list[str]:
    """The declared commitments an item rests on at any depth, itself among them where it is one, each once, in the
    order its references reach them. A shared `known` keeps every step of a one-reference chain once."""
    if known is not None and ident in known:
        return known[ident]
    path, at = [], ident
    if known is not None:
        walked = set()
        while at not in known and at not in walked:
            refs = [ref["id"] for ref in by_id[at]["rests"] if ref["kind"] == "item"]
            if len(refs) != 1:
                break
            walked.add(at)
            path.append(at)
            at = refs[0]
    if known is not None and at in known:
        downstream = known[at]
    else:
        found, seen, queue = [], set(), deque([at])
        while queue:
            each = queue.popleft()
            if each in seen:
                continue
            seen.add(each)
            if declared(by_id[each]):
                found.append(each)
            queue.extend(ref["id"] for ref in by_id[each]["rests"] if ref["kind"] == "item")
        downstream = found
        if known is not None:
            known[at] = downstream
    if known is not None:
        for each in reversed(path):
            downstream = list(dict.fromkeys(([each] if declared(by_id[each]) else []) + downstream))
            known[each] = downstream
        return known[ident]
    return downstream


def kept_labels(item: dict) -> dict:
    return {key: item[key] for key in LABELS}


def build(ledger: dict, title: str, reason: Optional[dict]) -> dict:
    """The proposal a ledger in its form makes: a proposal of pieces at the root, every row in it, approved whole.
    The rows above the pieces come first, then each piece with the rows put with it, in the order of work; the
    commands, then the path rules; the found items under `found`; and the ledger itself whole."""
    items, order = ledger["items"], ledger["order"]
    by_id = {item["id"]: item for item in items}
    carried = {ident for step in order for ident in step["carries"]}
    known: dict = {}
    reach = [
        list(dict.fromkeys(root for ident in step["carries"] for root in _roots(by_id, ident, known))) for step in order
    ]
    above = [
        _row(
            item,
            item["words"],
            None,
            "parts",
            "fulfilled",  # rest by parts: the form holds that some work rests on it
            None,
        )
        for item in items
        if above_ask(item, carried)
    ]
    for row in above:  # a plan as it stands, with the reason about a task: the person may dismiss the mismatch
        if reason is not None and reason.get("kept") and row["words"] in abouts(reason["about"]):
            row["ask"] = words.RECOIL_DISMISS.format(words=words.unseparated(reason["words"]).rstrip("."))
    rows, commands = [], []
    for k, step in enumerate(order):
        parts = []
        for ident in step["carries"]:
            item = by_id[ident]
            check = item["check"]
            if check is not None and check["how"] == "command":
                commands.append(
                    {
                        "words": item["words"],
                        "command": check["command"],
                        "piece": step["words"],
                        "ledger": kept_labels(item),
                    }
                )
                continue
            ask = _ask(item, _roots(by_id, ident, known), bool(reach[k]))
            parts.append({**kept_labels(item), "words": item["words"], "check": check, **({"ask": ask} if ask else {})})
        first = by_id[reach[k][0]]["words"] if reach[k] else step["words"]
        opens = any(by_id[part["id"]]["opening"] for part in parts)  # a risk the person takes keeps nothing open
        risks = [part for part in parts if part["role"] == "unknown" and not by_id[part["id"]]["opening"]]
        rows.append(
            {
                "words": step["words"],
                "of": first,
                "narrows": None,
                "owner": "work",
                "step": _step(step["words"], [part for part in parts if part not in risks]),
                "predicts": "open" if opens else "fulfilled",
                **({} if reach[k] else {"ask": words.LEDGER_EXTRA}),
                "ledger": {"step": k + 1, "rests": [{"kind": "item", "id": root} for root in reach[k]], "parts": parts},
            }
        )
    rules = [
        {"words": item["words"], "untouched": item["check"]["paths"], "ledger": kept_labels(item)}
        for item in items
        if item["check"] is not None and item["check"]["how"] == "untouched"
    ]
    contracts = [  # each joining the pieces of the steps it names, its command run as any of them is done
        {
            "words": item["words"],
            "command": item["check"]["command"],
            "contract": {key: item["check"][key] for key in CONTRACT_KEYS},
            "ledger": kept_labels(item),
        }
        for item in items
        if item["check"] is not None and item["check"]["how"] == "contract"
    ]
    found = [
        {"words": item["words"], **kept_labels(item)}
        for item in items
        if item["id"] not in carried
        and not declared(item)
        and not (item["check"] is not None and item["check"]["how"] in ("untouched", "contract"))
    ]
    return {
        "kind": "piece",
        "place": "",
        "title": title,
        "items": above + rows,
        "holds": commands + contracts + rules,
        "reason": reason,
        "found": found,
        "ledger": ledger,
    }


def _ask(item: dict, roots: list, piece_asked: bool) -> Optional[str]:
    """What a part asks the person, where it asks: its question, where the person is its check; that it stays open,
    where it needs opening or is an unknown; that it is extra, where it is proposed and rests on nothing they asked
    for, in a piece that does (a piece that rests on nothing is asked as extra whole)."""
    if item["check"] is not None and item["check"]["how"] == "person":
        return item["check"]["words"]
    if item["opening"]:
        return words.LEDGER_OPENING
    if item["role"] == "unknown":
        return words.LEDGER_UNKNOWN
    if item["provenance"] == "proposed" and not roots and piece_asked:
        return words.LEDGER_EXTRA
    return None


def _step(said: str, parts: list) -> Optional[dict]:
    """A piece's step, made by code from its ledger before anything is approved, with no model: its parts' words as
    its lines, the risks the person takes left out, and the piece reversed with each part reversed, as every
    release kept it in the frame file. None for a piece its commands alone show, which is never reviewed."""
    return made_step(said, [part["words"] for part in parts]) if parts else None


def made_step(said: str, lines: list) -> dict:
    """A step made by code with no model: `lines` its lines, and `said` reversed with each line reversed, as
    every release kept it in the frame file. A piece's, a part's and a task's are made so, and their digests with
    them."""
    reversal = {"words": words.NOT_SO.format(words=said), "lines": [words.NOT_SO.format(words=line) for line in lines]}
    return {"maker": MAKER, "lines": list(lines), "reversal": reversal}


def _row(item: dict, of: str, narrows: Optional[dict], owner: str, predicts: str, ask: Optional[str]) -> dict:
    return {
        "words": item["words"],
        "of": of,
        "narrows": narrows,
        "owner": owner,
        "step": None,
        "predicts": predicts,
        **({"ask": ask} if ask is not None else {}),
        "ledger": kept_labels(item),
    }


def proposal_of(draft: dict) -> dict:
    """The proposal a draft of the band's makes, its ledger in its form: the session's title and reason, and the
    ledger with the person's request and the prompt's digest beside the session's items and order."""
    return build(_held(draft), draft["title"], draft["reason"])


def shown_words(ledger: dict) -> list[str]:
    """The words a ledger's proposal shows as rows and checks, read from the ledger before it is built: each declared
    commitment with no check that no step carries, each step, and each item checked by a command or a path rule;
    each once, and none where the ledger is too far from its form to tell."""
    try:
        carried = {ident for step in ledger["order"] for ident in step["carries"]}
        items = ledger["items"]
        found = [each["words"] for each in items if above_ask(each, carried)]
        found += [step["words"] for step in ledger["order"]]
        found += [each["words"] for each in items if (each["check"] or {}).get("how") in ("command", "untouched")]
    except (KeyError, TypeError, AttributeError):
        return []
    return list(dict.fromkeys(said for said in found if isinstance(said, str)))


def draft_faults(draft) -> list[str]:
    """What is not in a draft's form, the band's ledger draft: its keys, then every fault of the ledger's own."""
    try:
        claims.keys_of(draft, words.PROPOSAL_ITSELF, DRAFT_KEYS, PAIRS)  # pairs sent all the same refuse nothing
        if draft["reason"] is not None:  # held to its form before the build reads it
            claims.keys_of(draft["reason"], "reason", ("words", "about"), ("kept",))
            claims.reason_line(draft["reason"]["words"], "reason.words")
            for each in abouts(draft["reason"]["about"]) or [draft["reason"]["about"]]:  # one row, or several
                claims.one_line(each, "reason.about")
    except claims.Unformed as unformed:
        return [words.unformed(unformed)]
    return [words.unformed(unformed) for unformed in form_faults(_held(draft), "ledger")]


def _held(draft: dict) -> dict:
    """The ledger a draft holds: its request, prompt, items and order."""
    return {key: draft[key] for key in KEYS if key in draft}


def unpaired(row: dict) -> dict:
    """A saved row without the pairs of facts its parts keep, as a plan is built now."""
    held = row.get("ledger") or {}
    if not any(PAIR_SET in part for part in held.get("parts") or []):
        return row
    parts = [{key: said for key, said in part.items() if key != PAIR_SET} for part in held["parts"]]
    return {**row, "ledger": {**held, "parts": parts}}


def _named(frame: dict) -> dict:
    """What each item id of a frame of pieces names, by id: a row by its words, a check by its words and piece, or an
    item found by its words."""
    found = {each["ledger"]["id"]: ("row", each["words"]) for each in frame["claims"] if "id" in each.get("ledger", {})}
    found.update(
        {
            part["id"]: ("part", part["words"])
            for each in frame["claims"]
            for part in each.get("ledger", {}).get("parts", [])
        }
    )
    found.update(
        {
            each["ledger"]["id"]: ("hold", each["words"], each.get("piece"))
            for each in frame["holds"]
            if "ledger" in each
        }
    )
    found.update({each["id"]: ("found", each["words"]) for each in frame.get(claims.FOUND, [])})
    return found


def stands(frame: Optional[dict], built: dict, about=None) -> bool:
    """Whether a plan proposed again lays out again just what a root of pieces holds by the ids it names: each id the
    same thing in the same words, each piece it touches with the same words and the same parts and checks, so that
    approving it changes nothing but what the person says of the mismatch. Where `about` names a task of the plan,
    only what rests on that task must stand, each as it was and none of it gone: the rest may be reframed beside.
    Where it names several rows, each must stand so."""
    if frame is None:
        return False
    if isinstance(about, list):
        return bool(about) and all(stands(frame, built, each) for each in about)
    mine = {"claims": built["items"], "holds": built["holds"], "found": built["found"]}
    held, named = _content(frame), _content(mine)
    task = next((c for c in built["items"] if c["owner"] == "parts" and not c["narrows"] and c["words"] == about), None)
    if task is not None:
        ident = (task.get("ledger") or {}).get("id")
        under = {at for at, roots in reach({**claims.empty_pieces(""), **mine}).items() if ident in roots}
        before = {at for at, roots in reach(frame).items() if ident in roots}
        return before <= under and all(held.get(at) == named.get(at) for at in under)
    if any(held.get(ident) != said for ident, said in named.items()):
        return False

    def touched(plan: dict) -> dict:  # each piece holding an id the plan names, with its parts' and checks' ids
        return {
            claim["words"]: (
                sorted(part["id"] for part in claim["ledger"]["parts"]),
                sorted(
                    (h.get("ledger") or {}).get("id") or "" for h in plan["holds"] if h.get("piece") == claim["words"]
                ),
            )
            for claim in plan["claims"]
            if any(part["id"] in named for part in (claim.get("ledger") or {}).get("parts") or [])
        }

    return touched(frame) == touched(mine)


def _content(plan: dict) -> dict:
    """Each item of a plan by its id, whole as the person approves it: a row above by its words and labels, a part
    by its words, labels and check, a check by its words, command or paths, piece or contract and labels, and an item
    found by its words and labels."""
    found = {}
    for claim in plan["claims"]:
        labels = claim.get("ledger") or {}
        if "id" in labels:
            found[labels["id"]] = ("row", claim["words"], claims.digest("labels", labels))
        for part in labels.get("parts") or []:
            found[part["id"]] = ("part", claims.digest("part", {k: v for k, v in part.items() if k != "ask"}))
    for hold in plan["holds"]:
        if "id" in (hold.get("ledger") or {}):
            found[hold["ledger"]["id"]] = ("hold", claims.digest("hold", hold))
    for each in plan.get(claims.FOUND) or []:
        found[each["id"]] = ("found", claims.digest("found", each))
    return found


def held_as(plan: dict) -> dict:
    """A plan's things by id, whole as the person approved them (`_content`): what a frame holds of a plan and what
    a proposal of it builds are the same where these are."""
    return _content(plan)


def ids(frame: dict) -> set:
    """Every item id a frame of pieces, or a proposal's rows, checks and items found, names."""
    return set(_named(frame))


def taken(frame: Optional[dict], built: dict) -> list[str]:
    """Each id of a built proposal that the frame it goes into already gives to something else: a ledger names its
    items afresh, so one that reuses an id must mean the same thing by it, or take another. A plan proposed again with
    a reason may give its own plan's ids new words or checks in place, the picker asking each again, as `stranded`
    has named anew each of the work it keeps as approved; an id of another plan is never its to take."""
    if frame is None:
        return []
    plan = built.get("plan")
    free = _own_ids(frame, plan) if built.get("reason") is not None and plan is not None else set()
    held, mine = _named(frame), _named({"claims": built["items"], "holds": built["holds"], "found": built["found"]})
    found = [
        words.ledger_id_taken(ident, held[ident][1])
        for ident, named in mine.items()
        if held.get(ident, named) != named and ident not in free
    ]
    return found


def words_once(frame: Optional[dict], built: dict) -> list[str]:
    """Each row or part of a plan whose words the frame holds under another id, or for a plan laid out again in
    another plan: a reason names its subject by those words, so while another plan stays they stand once. A plan
    laid out again keeps its own words, and a command may repeat."""
    if frame is None:
        return []
    again = built.get("reason") is not None
    if again:  # its own plan's words are its to keep; every other plan's stand as they are
        frame = {
            key: [thing for thing in frame.get(key) or [] if claims.plan_of(thing) != built.get("plan")]
            for key in ("claims", "holds", claims.FOUND)
        }
    held, mine = _named(frame), _named({"claims": built["items"], "holds": built["holds"], "found": built["found"]})
    spoken = {named[1] for named in held.values() if named[0] in ("row", "part")}
    return [
        words.unformed(claims.Unformed(f"items[{ident}].words", "unique", named[1]))
        for ident, named in mine.items()
        if named[0] in ("row", "part") and named[1] in spoken and (again or ident not in held)
    ]


def _own_ids(frame: dict, plan: str) -> set:
    """Every item id the frame gives to things of `plan`: its rows above, its pieces' parts, its checks and its items
    found."""
    return {
        ident
        for key in ("claims", "holds", claims.FOUND)
        for thing in frame.get(key) or []
        if claims.plan_of(thing) == plan
        for ident in _ids_of(thing, key)
    }


def _ids_of(thing: dict, key: str) -> set:
    labels = thing if key == claims.FOUND else thing.get("ledger") or {}
    return {each for each in [labels.get("id"), *(part.get("id") for part in labels.get("parts") or [])] if each}


def stranded(frame: Optional[dict], draft: dict, built: dict, every: Optional[dict] = None) -> dict:
    """A plan proposed again with each id of its own that work it keeps as approved holds (`kept_by`) for other
    words named anew, with each rest and step that names it: that work keeps what it had, and the new row stands
    beside it. The new name is the first `<id>.<n>` no plan of `every`, the whole frame, gives to anything. An id
    laid out in the very words the kept work gives it is that row, moving under the plan's task (`proposal._moved`),
    and keeps its name; so does an id under the tasks it lays out again, an extra's, or an item found's, to be given
    new words in place."""
    if frame is None or built.get("reason") is None:
        return draft
    mine = _named({"claims": built["items"], "holds": built["holds"], "found": built["found"]})
    kept, held = kept_by(frame, built), _named(frame)
    used = set(_named(every if every is not None else frame)) | set(mine)
    renamed: dict = {}
    for ident, named in mine.items():
        if ident not in kept or held.get(ident) == named:
            continue
        n = 2
        while f"{ident[:28]}.{n}" in used:
            n += 1
        renamed[ident] = f"{ident[:28]}.{n}"
        used.add(renamed[ident])
    return _named_anew(draft, renamed) if renamed else draft


def kept_by(frame: dict, built: dict) -> set:
    """In the frame of a plan laid out again, the ids of what it keeps as the person approved it: the work under no task
    it lays out again (`kept_work`); or where it only splits a step, the frame given without that step, every row and
    check there is, of the same tasks too."""
    if built.get("split") is not None:
        return {ident for ident, named in _named(frame).items() if named[0] != "found"}
    return kept_work(frame, laid_tasks(frame, built))


def laid_tasks(frame: dict, built: dict) -> set:
    """The ids of the frame's tasks a plan laid out again lays out: each of its own rows above by its id, and each row
    above of the frame in the words of one, as one laid out again under a new id."""
    laid = [c for c in built["items"] if c["owner"] == "parts" and not c["narrows"]]
    said = {c["words"] for c in laid}
    ids = {(c.get("ledger") or {}).get("id") for c in laid}
    ids |= {(c.get("ledger") or {}).get("id") for c in frame["claims"] if c["owner"] == "parts" and c["words"] in said}
    return {ident for ident in ids if isinstance(ident, str)}


def kept_work(frame: dict, laid: set) -> set:
    """In the frame of a plan laid out again, the ids of the work it keeps as the person approved it, under no task it
    lays out again: each task outside `laid`; every part and command of a step that serves such tasks alone; and each
    other check that rests on them alone. A step that serves a task laid out again is laid out again or left, and an
    extra, serving none, and an item found are laid out in place."""
    reached = reach(frame)

    def apart(ids: list) -> bool:  # it serves tasks, and none the plan lays out again
        served = {task for ident in ids for task in reached.get(ident, ())}
        return bool(served) and not served & laid

    checks: dict = {}  # each step's commands, by its words
    for hold in frame["holds"]:
        checks.setdefault(hold.get("piece"), []).append((hold.get("ledger") or {}).get("id"))
    kept = {ident for ident in checks.pop(None, []) if apart([ident])}
    for claim in frame["claims"]:
        labels = claim.get("ledger") or {}
        if claim["narrows"] is not None:
            continue
        if claim["owner"] == "parts":
            kept |= {labels.get("id")} - laid
            continue
        held = [part.get("id") for part in labels.get("parts") or []] + checks.get(claim["words"], [])
        if apart(held):
            kept |= set(held)
    return {ident for ident in kept if isinstance(ident, str)}


READ = ("seen", "person")  # the parts a piece's done reads, each one claim; the others it reads by none


def _items(frame: dict) -> dict:
    """In a frame of pieces, each item by its id: each row above, each part of a piece, each command and each item
    found, by the labels the frame keeps."""
    by_id: dict = {}
    for claim in frame["claims"]:
        labels = claim.get("ledger") or {}
        if "id" in labels:
            by_id[labels["id"]] = labels
        for part in labels.get("parts") or []:
            by_id[part["id"]] = part
    for each in [*((hold.get("ledger") or {}) for hold in frame["holds"]), *(frame.get(claims.FOUND) or [])]:
        if "id" in each:
            by_id[each["id"]] = each
    return by_id


def _under(by_id: dict, ident: str) -> list:
    """The ids an item rests on at any depth, nearest first, itself left out. A reference to an id the frame does
    not hold leads nowhere."""
    found, seen, queue = (
        [],
        {ident},
        [ref["id"] for ref in by_id[ident].get("rests") or [] if ref.get("kind") == "item"],
    )
    while queue:
        at = queue.pop(0)
        if at in seen or at not in by_id:
            continue
        seen.add(at)
        found.append(at)
        queue += [ref["id"] for ref in by_id[at].get("rests") or [] if ref.get("kind") == "item"]
    return found


def settled(frame: dict) -> dict:
    """In a frame of pieces, by item id, the words of each meaning the person settled that the item rests on at any
    depth, nearest first, its own left out: a part checked by the person, which they answered in the picker as they
    approved. They are part of the step its rows are known by."""
    by_id = _items(frame)
    return {
        ident: [
            by_id[at]["words"] for at in _under(by_id, ident) if (by_id[at].get("check") or {}).get("how") == "person"
        ]
        for ident in by_id
    }


def adopted(frame: dict, draft: dict) -> dict:
    """A draft of a plan laid out again with each item in the words of one the frame holds under another id given
    that id, and every reference and step that named it with it: the ids a frame keeps are no part of what a session
    sees, and words stand once in a frame. An id the draft already gives to other words stays as it is."""
    held = {}
    for claim in frame["claims"]:
        labels = claim.get("ledger") or {}
        if "id" in labels:
            held[claim["words"]] = labels["id"]
        held.update({part["words"]: part["id"] for part in labels.get("parts") or [] if "id" in part})
    for each in frame["holds"]:
        if "id" in (each.get("ledger") or {}):
            held[each["words"]] = each["ledger"]["id"]
    held.update({each["words"]: each["id"] for each in frame.get(claims.FOUND) or [] if "id" in each})
    items = draft.get("items") if isinstance(draft.get("items"), list) else []
    taken = {item.get("id") for item in items if isinstance(item, dict)}
    named = {}
    for item in items:
        if not isinstance(item, dict) or item.get("words") not in held:
            continue
        ident = held[item["words"]]
        if ident != item.get("id") and ident not in taken:
            named[item.get("id")] = ident
    if not named:
        return draft

    def renamed(item: dict) -> dict:
        rests = [
            {**ref, "id": named.get(ref.get("id"), ref.get("id"))} if isinstance(ref, dict) else ref
            for ref in item.get("rests") or []
        ]
        return {
            **item,
            "id": named.get(item.get("id"), item.get("id")),
            **({"rests": rests} if "rests" in item else {}),
        }

    order = [
        {**step, "carries": [named.get(ident, ident) for ident in step.get("carries") or []]}
        if isinstance(step, dict)
        else step
        for step in draft.get("order") or []
    ]
    return {**draft, "items": [renamed(item) if isinstance(item, dict) else item for item in items], "order": order}


def reach(frame: dict) -> dict:
    """In a frame of pieces, by item id, the ids of the declared commitments each item rests on at any depth, itself
    among them where it is one: each row above, each part of a piece, each command and each item found, by the
    labels the frame keeps. A reference to an id the frame does not hold leads nowhere."""
    by_id = _items(frame)
    rests = {
        ident: [ref["id"] for ref in labels.get("rests") or [] if ref.get("kind") == "item" and ref["id"] in by_id]
        for ident, labels in by_id.items()
    }  # each item's rests read once, so the walk grows with the frame, not with its square
    found: dict = {}
    for ident in by_id:
        if ident not in found:
            _reach_from(by_id, rests, ident, found)
    return {ident: set(found[ident]) for ident in by_id}


def _reach_from(by_id: dict, rests: dict, start: str, found: dict) -> None:
    """Each item reached from `start` given its declared commitments in `found`, one walk of the items it rests on
    that takes each group of items resting on one another, a loop a frame made by hand may hold, as one."""
    index, low, stack, walk = {start: 0}, {start: 0}, [start], [(start, iter(rests[start]))]
    while walk:
        at, ahead = walk[-1]
        for each in ahead:
            if each in found:
                continue
            if each not in index:
                index[each] = low[each] = len(index)
                stack.append(each)
                walk.append((each, iter(rests[each])))
                break
            low[at] = min(low[at], index[each])  # reached and in no group yet: on the walk's stack
        else:
            walk.pop()
            if walk:
                low[walk[-1][0]] = min(low[walk[-1][0]], low[at])
            if low[at] == index[at]:
                group = []
                while not group or group[-1] != at:
                    group.append(stack.pop())
                roots = {each for each in group if declared(by_id[each])}
                for each in {under for member in group for under in rests[member]} - set(group):
                    roots |= found[each]
                for each in group:
                    found[each] = roots


def above_parts(frame: dict, claim: dict) -> list[str]:
    """The pieces a row above rests on in a frame of pieces, by their words: each whose own row names the row's
    item among the declared commitments its items rest on."""
    ident = (claim.get("ledger") or {}).get("id")
    return [
        each["words"]
        for each in frame["claims"]
        if each["narrows"] is None
        and each["owner"] == "work"
        and any(ref.get("id") == ident for ref in ((each.get("ledger") or {}).get("rests") or []))
    ]
