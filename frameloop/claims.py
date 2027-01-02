"""Frame files: each read and checked for form, its things digested, and all of them set out as a tree by place.

The one file is .frame/frame.json, the root's: a frame of pieces. It may hold several plans, each row, hold and item
found marked by the plan that wrote it. A file not in the form is left out whole with one sentence saying why, so no
half-read frame decides anything; a frame of a release before 0.3, of version 1, is left out so too, and a part's
frame file below .frame, which such a release wrote, is not read. A finished plan is retired beside the frame under
RETIRED, which no reader of a frame opens.
"""

from __future__ import annotations

import collections
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Optional

from frameloop import host, words

FRAME = ".frame"
RETIRED = "retired"  # where a finished plan is retired beside the frame, never read as a frame
FRAME_BYTES = 128 * 1024  # a frame file larger than this is left out unread
STATES = ("open", "rest")
OWNERS = ("work", "parts")
PREDICTS = ("fulfilled", "open")
WHOSE = ("person",)
CLAIM_KEYS = ("words", "of", "narrows", "owner", "step", "predicts", "state")
PIECES = 2  # the version of a frame of pieces, each read once as its work is done: for now at the root, with no split
EARLIER = 1  # the version of a frame file of a release before 0.3, which this one does not read
KEYS = ("version", "place", "claims", "holds")
FOUND = "found"  # a frame of pieces may keep beside its rows the items its ledgers found, never read; none if absent
# What a frame of pieces of the builds before the release kept, always holding nothing there: read as absent, so the
# next approval writes the file again without it, and a project those builds wrote takes a plan.
SET_ASIDE = {"split": None, "open": []}


class Tree:
    """The frame by place: the root's frame file where it is taken, and why it is left out where it is not. A plain
    class, as `dataclasses` alone would add a third to the time every hook takes to start."""

    __slots__ = ("frames", "faults", "over")

    def __init__(self, frames: Optional[dict] = None, faults: Optional[dict] = None, over: Optional[dict] = None):
        self.frames = {} if frames is None else frames
        self.faults = {} if faults is None else faults
        self.over = {} if over is None else over  # each finished plan of the root, as it stood then (`finish.taken`)

    def __eq__(self, other) -> bool:
        return isinstance(other, Tree) and (self.frames, self.faults) == (other.frames, other.faults)

    __hash__ = None  # a tree changes as frames are taken, so it is never a key


class Unformed(Exception):
    """A field not in the form, by its path in the file, with what the form expects there (a key of words.EXPECTED,
    or "keys" with the names it holds) and the value it got."""

    def __init__(self, where: str, expect: str = "", value=None, names: tuple = ()):
        super().__init__(where)
        self.where, self.expect, self.value, self.names = where, expect, value, names


class NotPlain(Exception):
    """A path that is no plain file inside its folder; its argument is a key of words.PLAIN_KINDS."""


class TooLarge(Exception):
    """A plain file larger than the bound it is read under."""


def plain_kind(top: Path, path: Path) -> Optional[str]:
    """What a path that should be a plain file lying in `top` through folders that are no links is instead, as a key
    of words.PLAIN_KINDS; None for a plain file, and FileNotFoundError for none at all."""
    at = top
    for part in path.relative_to(top).parts[:-1]:
        at = at / part
        if host.kind(os.lstat(at)) != "folder":
            return "linked"
    if host.kind(os.lstat(top)) != "folder":
        return "linked"
    return host.kind(os.lstat(path))


def plain_bytes(top: Path, path: Path, limit: int, last: bool = False) -> bytes:
    """A file's bytes, read only where it is a plain file lying in `top` through folders that are no links, and no
    larger than `limit`: a link, a folder, a pipe, a device or a socket is never opened, and nothing waits on one.
    With `last`, a larger file gives its last `limit` bytes, and nothing before them is read."""
    if host.WINDOWS:
        kind = plain_kind(top, path)
        if kind is not None:
            raise NotPlain(kind)
        try:
            handle = host.open_read(path)
        except host.NotPlain as refused:
            raise NotPlain(refused.kind) from None
    else:
        try:
            with host.open_folder(top, path.parent) as folder:
                handle = host.open_read(path.name, dir_fd=folder)
        except host.NotPlain as refused:
            raise NotPlain(refused.kind) from None
    try:
        kind = host.kind(os.fstat(handle))  # the path may have been swapped since it was looked at
        if kind is not None:
            raise NotPlain(kind)
        if last:
            os.lseek(handle, max(0, os.fstat(handle).st_size - limit), os.SEEK_SET)
        chunks, size = [], 0
        while size <= limit:
            chunk = os.read(handle, min(1 << 16, limit + 1 - size))
            if not chunk:
                break
            chunks.append(chunk)
            size += len(chunk)
    finally:
        os.close(handle)
    if size > limit and not last:
        raise TooLarge()
    return b"".join(chunks)[:limit] if last else b"".join(chunks)


class Twice(ValueError):
    """A JSON object that names a key twice, by that key: a reader keeps the last, so an eye on the first is misled."""


def strict(text: str):
    """JSON as the tool reads every file it decides by: an object that names a key twice raises Twice."""

    def pairs(items: list) -> dict:
        held: dict = {}
        for key, value in items:
            if key in held:
                raise Twice(key)
            held[key] = value
        return held

    return json.loads(text, object_pairs_hook=pairs)


def digest(*parts) -> str:
    """The SHA-256 of the parts as canonical JSON, keys sorted and no spaces: each row's id, each step's digest and
    each tick of a frame is one."""
    text = json.dumps(parts, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def claim_id(place: str, said: str, plan: str = "") -> str:
    """A claim is known by its place, its words and, where it belongs to one, its plan. The joined plan, which a frame
    of this main writes with no plan key, keeps the id it had before plans were told apart."""
    return digest("claim", place, said) if plan == "" else digest("claim", place, said, plan)


def plan_of(thing: dict) -> str:
    """The plan a row, hold or item found belongs to; the joined plan where it keeps no plan key."""
    return thing.get("plan", "")


def row_id(place: str, row: dict) -> str:
    """A row's id, from its place, words and plan."""
    plan = plan_of(row)
    return claim_id(place, row["words"]) if plan == "" else claim_id(place, row["words"], plan)


def plans(frame: dict) -> set:
    """Every plan a frame names, the joined plan included where some thing keeps no plan key."""
    return {plan_of(thing) for key in ("claims", "holds", FOUND) for thing in frame.get(key, [])}


def without(frame: dict, gone) -> dict:
    """A frame less every thing of the plans given, and every other key as it stood."""
    gone = set(gone)
    held = dict(frame)
    for key in ("claims", "holds"):
        held[key] = [thing for thing in frame[key] if plan_of(thing) not in gone]
    if FOUND in frame:
        held[FOUND] = [thing for thing in frame[FOUND] if plan_of(thing) not in gone]
    return held


def only(frame: dict, plan: str) -> dict:
    """A frame of the things of one plan, and every other key as it stood."""
    held = dict(frame)
    for key in ("claims", "holds"):
        held[key] = [thing for thing in frame[key] if plan_of(thing) == plan]
    if FOUND in frame:
        held[FOUND] = [thing for thing in frame[FOUND] if plan_of(thing) == plan]
    return held


def step_digest(claim: dict) -> str:
    """The digest of a claim's step whole: its lines, and its reversal's words and lines where one is kept."""
    return digest("step", claim["step"])


def reversal(claim: dict) -> Optional[dict]:
    """The claim reversed, kept with its step: its words and its lines; None where none is kept."""
    return (claim.get("step") or {}).get("reversal")


def claim_tick(place: str, frame: dict, claim: dict) -> str:
    """What the person ticks of a claim: all of it, so that a state set by another hand does not pass as theirs. The
    empty list stands where a frame once kept openings, so every tick made before is the same tick."""
    # read with its piece, not by itself: a version changed by another hand is no tick
    return digest("ticked-claim", place, claim, [], frame["version"])


def retired_rows(project: Path) -> tuple[set, list]:
    """The words of every row and every hold of the plans retired beside the root's frame, by either tool: a plan
    retired there is retired for good, so its rows gone from the frame are no drift. A file not plain or out of its
    form is passed by."""
    said, holds = set(), []
    for held in _retired(project):
        said |= {each["words"] for each in held["claims"] if isinstance(each, dict) and shows(each.get("words"))}
        holds += [each for each in held["holds"] if isinstance(each, dict)]
    return said, holds


def retired_steps(project: Path) -> set:
    """The id of every step of the plans retired beside the root's frame."""
    rows = (each for held in _retired(project) for each in held["claims"] if isinstance(each, dict))
    return {row_id("", each) for each in rows if _a_step(each)}


def dropped_rows(project: Path, frame: dict) -> dict:
    """The row of every step taken out of a plan that still stands in the frame, as by a split or a plan laid out again,
    by the step's id."""
    stands, here = plans(frame), {row_id("", each) for each in frame["claims"]}
    rows = (each for held in _retired(project) for each in held["claims"] if isinstance(each, dict))
    dropped = {row_id("", each): each for each in rows if _a_step(each) and plan_of(each) in stands}
    return {cid: each for cid, each in dropped.items() if cid not in here}


def dropped_steps(project: Path, frame: dict) -> set:
    """The id of every step taken out of a plan that still stands in the frame."""
    return set(dropped_rows(project, frame))


def _a_step(row: dict) -> bool:
    return row.get("owner") == "work" and shows(row.get("words"))


def _retired(project: Path):
    """Each plan retired beside the root's frame that is in its form, one after another."""
    folder = project / FRAME / RETIRED
    try:
        names = sorted(path for path in folder.iterdir() if path.suffix == ".json")
    except OSError:
        return
    for path in names:
        try:
            held = strict(plain_bytes(project, path, FRAME_BYTES).decode("utf-8"))
        except (OSError, ValueError, UnicodeDecodeError, NotPlain, TooLarge, RecursionError):
            continue
        if isinstance(held, dict) and isinstance(held.get("claims"), list) and isinstance(held.get("holds"), list):
            yield held


def addition_tick(ident: str) -> str:
    """What the person ticks to keep one addition of a plan's work, or to do without the look for them beside some
    work, by its id alone: two that read the same are two, and a yes to one is none to the other."""
    return digest("kept-addition", ident)


def part_tick(place: str, row: dict, said: str) -> str:
    """What the person ticks to close one part of a piece's row as it stands, by its words: kept with their word on
    the machine, never in the frame file, so a frame stays in the form every build reads."""
    return digest("closed-part", place, row_id(place, row), said)


def hold_tick(place: str, hold: dict) -> str:
    return digest("ticked-hold", place, hold)


def ticks(place: str, frame: dict) -> list[str]:
    """The digest of every thing in a frame that the person can tick: each claim and each hold."""
    found = [claim_tick(place, frame, claim) for claim in frame["claims"]]
    return found + [hold_tick(place, hold) for hold in frame["holds"]]


def drift(
    frame: Optional[dict], ticked: Optional[dict], ticks: Optional[set] = None, place: str = ""
) -> list[tuple[str, str]]:
    """How a place stands against the set the person last ticked there, as ("went", "came" or "changed", words): each
    claim and hold gone from it or come into it by another hand, and, with the person's `ticks`, each row of the same
    words whose settings another hand changed, its tick gone. One come into it whose tick still stands is no drift
    where the set holds nothing of its plan, as of one whose file was away while they approved another; where it does,
    they put other words in its place since, and it is told. A hold changed so is named once, as changed. None where
    no set was ticked, or where all is as ticked."""
    if ticked is None:
        return []
    now = (
        {"claims": [claim["words"] for claim in frame["claims"]], "holds": list(frame["holds"])}
        if frame
        else {"claims": [], "holds": []}
    )
    found = [("went", said) for said in ticked["claims"] if said not in now["claims"]]
    rows = frame["claims"] if frame else []
    theirs = {claim["words"] for claim in rows if ticks is not None and claim_tick(place, frame, claim) in ticks}
    held = {plan_of(claim) for claim in rows if claim["words"] in ticked["claims"]}
    held |= {plan_of(hold) for hold in now["holds"] if hold in ticked["holds"]}
    found += [
        ("came", claim["words"])
        for claim in rows
        if claim["words"] not in ticked["claims"] and (claim["words"] not in theirs or plan_of(claim) in held)
    ]
    if ticks is not None and frame:  # the same words, and no longer the row the person ticked
        found += [
            ("changed", claim["words"])
            for claim in rows
            if claim["words"] in ticked["claims"] and claim["words"] not in theirs
        ]
    went = [hold["words"] for hold in ticked["holds"] if hold not in now["holds"]]
    came = [
        hold["words"]
        for hold in now["holds"]
        if hold not in ticked["holds"]
        and (ticks is None or hold_tick(place, hold) not in ticks or plan_of(hold) in held)
    ]
    both = set(went) & set(came)  # a hold of the same words in other settings: changed, named once
    found += [("went", said) for said in went if said not in both]
    return found + [("changed" if said in both else "came", said) for said in came]


def inside(path: str, place: str) -> bool:
    """Whether a path lies in a place: the root holds every path, and a folder itself and all beneath it."""
    return place == "" or path == place or path.startswith(place + "/")


def deepest(tree: Tree, path: str) -> Optional[str]:
    """The place whose frame holds a path: the root, which holds every path, where its frame is taken."""
    return "" if "" in tree.frames else None


def uncovered(tree: Tree, paths: list[str]) -> list[str]:
    """The paths in no claim's place: the deepest frame holding each has no claim its work owns."""

    def covered(path: str) -> bool:
        place = deepest(tree, path)
        return place is not None and any(claim["owner"] == "work" for claim in tree.frames[place]["claims"])

    return [path for path in paths if not covered(path)]


def file_of(place: str) -> str:
    return f"{FRAME}/frame.json" if place == "" else f"{FRAME}/{place}/frame.json"


def frame_files(project: Path) -> list[Path]:
    """The root's frame file, where an entry of that name lies under .frame, whatever it is: a link, a folder or a
    pipe of that name is found too, so that it is said to be left out. Where .frame itself is a link, its frame.json
    is found all the same, to be said so. A part's frame file, deeper under .frame, is not read."""
    top = project / FRAME
    if host.is_link(top):
        return [top / "frame.json"]
    try:
        os.lstat(top / "frame.json")
    except OSError:
        return []
    return [top / "frame.json"]


def place_of(project: Path, path: Path) -> Optional[str]:
    """The place a frame file is for, by where it lies; None for a file that is no frame file."""
    try:
        held = path.relative_to(project / FRAME)
    except ValueError:
        return None
    if held.name != "frame.json":
        return None
    place = held.parent.as_posix()
    return "" if place == "." else place


def load(project: Path, instead: Optional[dict] = None) -> Tree:
    """The tree as the frame files stand; with `instead`, as it would stand were those frames written at their
    places, which is how the writer sees before it writes that every file it makes would be taken. A file taken with
    no row in it, as another client leaves it once its last plan is finished, stands as no file does."""
    tree, instead = Tree(), instead or {}
    found = {place_of(project, path): path for path in frame_files(project)}
    for place in sorted(set(found) | set(instead)):
        frame, fault = _written(instead[place], place) if place in instead else _read(project, found[place], place)
        if fault is not None:
            tree.faults[place] = fault
        elif frame["claims"]:
            tree.frames[place] = frame
    return tree


EARLIER_ASIDE = "frame-before-0.3.json"  # where the first plan's approval keeps a frame of a release before 0.3


def earlier(tree: Tree) -> Optional[str]:
    """The sentence the root's file is left out with, where it is a frame of a release before 0.3; None else."""
    said = words.fault(words.EARLIER_RELEASE, file_of(""))
    return said if tree.faults.get("") == said else None


def empty_pieces(place: str) -> dict:
    """A frame of pieces with nothing in it yet, the one a ledger's first approval writes into."""
    return {"version": PIECES, "place": place, "claims": [], "holds": [], "found": []}


def _read(project: Path, path: Path, place: str) -> tuple[Optional[dict], Optional[str]]:
    """A frame file read as a plain file of a bounded size, then checked; each way it is not taken has its sentence."""
    file = file_of(place)
    try:
        text = plain_bytes(project / FRAME, path, FRAME_BYTES).decode("utf-8")
        frame = strict(text)
    except NotPlain as kind:
        return None, words.fault(words.NOT_PLAIN, file, kind=words.PLAIN_KINDS[str(kind)])
    except TooLarge:
        return None, words.fault(words.TOO_LARGE, file, n=FRAME_BYTES)
    except UnicodeDecodeError as error:
        return None, words.fault(words.AT_LINE, file, reason=words.NOT_TEXT, line=_line(error.object[: error.start]))
    except Twice as twice:
        return None, words.fault(words.TWICE, file, key=str(twice))
    except OSError:
        return None, words.fault(words.UNREADABLE, file)
    except json.JSONDecodeError as error:
        conflict = re.search(r"^<{7} ", text, re.M)  # as git leaves a merge it could not settle
        if conflict is not None:
            return None, words.fault(words.CONFLICT, file, line=_line(text[: conflict.start()].encode()))
        return None, words.fault(words.AT_LINE, file, reason=words.NOT_JSON, line=error.lineno)
    except (ValueError, RecursionError):
        return None, words.fault(words.NOT_JSON, file)
    return _taken(frame, place)


def _line(before: bytes) -> int:
    """The number of the line that begins or goes on after the bytes given."""
    return 1 + before.count(b"\n")


def _written(frame, place: str) -> tuple[Optional[dict], Optional[str]]:
    """A frame as the writer would write it, held to the bound it is read under in the writer's own form, so no frame
    is written that a read leaves out; a frame file read is held to its own bytes instead."""
    if _past_bound(frame):
        return None, words.fault(words.TOO_LARGE, file_of(place), n=FRAME_BYTES)
    return _taken(frame, place)


def canonical(frame) -> str:
    """A frame's one text, as every client writes it and measures its bound on: its keys sorted, one space of indent,
    nothing escaped that UTF-8 holds, and a newline at its end. Archives in `.frame/retired` take it too."""
    return json.dumps(frame, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def _past_bound(frame) -> bool:
    return len(canonical(frame).encode("utf-8", "surrogatepass")) > FRAME_BYTES


def _taken(frame, place: str) -> tuple[Optional[dict], Optional[str]]:
    file = file_of(place)
    if isinstance(frame, dict) and type(frame.get("version")) is int and frame["version"] == EARLIER:  # never read
        return None, words.fault(words.EARLIER_RELEASE, file)
    frame = _set_aside(frame)
    try:
        _form(frame, place)
    except Unformed as unformed:
        return None, words.unformed_file(file, unformed)
    if frame["place"] != place:
        return None, words.fault(words.MISPLACED, file)
    broken = _structure(frame)
    return (frame, None) if broken is None else (None, words.fault(broken[0], file, **broken[1]))


def _set_aside(frame):
    """A frame of pieces as this release reads it: each key of SET_ASIDE that holds what the builds before it always
    kept there, nothing, left out. One that holds anything else stays, and the form names it."""
    if not (isinstance(frame, dict) and frame.get("version") == PIECES):
        return frame
    return {key: value for key, value in frame.items() if not (key in SET_ASIDE and value == SET_ASIDE[key])}


def rewritten(frame) -> str:
    """The canonical text a frame is written back in, as this release reads it."""
    return canonical(_set_aside(frame))


def _structure(frame: dict) -> Optional[tuple[str, dict]]:
    """The first way a frame file in its form does not hang together, as a sentence and its slots: a row above the
    pieces, owned by them, narrows nothing, and nothing is put with it."""
    for claim in frame["claims"]:
        if claim["owner"] == "parts" and claim["narrows"] is not None:
            return words.OWNER, {"words": claim["words"], "owner": claim["owner"]}
    return _unpieced(frame)


def broken(frame: dict) -> Optional[str]:
    """Why a frame of pieces the tool would write is left out, as a reason in the tool's words: past the bound it is
    read under, not in its form, or not hanging together; else None."""
    if _past_bound(frame):
        return words.TOO_LARGE.format(n=FRAME_BYTES)
    try:
        _form(frame, "")  # read as the root's file, the one place a frame of pieces stands
    except Unformed as unformed:
        return words.unformed(unformed).removeprefix(words.proposal_fault(""))
    if frame["place"] != "":
        return words.MISPLACED
    found = _structure(frame)
    return None if found is None else found[0].format(**found[1])


def contract_fault(data: bytes) -> Optional[str]:
    """Why a frame file's bytes are no frame of the shared contract, which every client reads and writes alike, as a
    reason in the tool's words; None where they are one. It is what a read of the root's file leaves out, with the
    bound held to the canonical text as the writer holds it (`broken`), and no text JSON or UTF-8 cannot hold."""
    if len(data) > FRAME_BYTES:
        return words.TOO_LARGE.format(n=FRAME_BYTES)
    try:
        frame = strict(data.decode("utf-8"))
        json.dumps(frame, allow_nan=False)  # NaN and the infinities are no JSON a client must read
        canonical(frame).encode("utf-8")  # nor a lone surrogate, which no UTF-8 text holds
    except UnicodeError:
        return words.NOT_TEXT
    except Twice as twice:
        return words.TWICE.format(key=words.inert(str(twice)))
    except (ValueError, RecursionError):
        return words.NOT_JSON
    if isinstance(frame, dict) and type(frame.get("version")) is int and frame["version"] == EARLIER:
        return words.EARLIER_RELEASE
    return broken(_set_aside(frame))


def piece_of(frame: dict, claim: dict) -> Optional[str]:
    """The words of the piece a row is read with in a frame of pieces: its own where it narrows nothing, else those of
    the row it is put with; None for a row above the pieces, owned by them."""
    if claim["owner"] == "parts":
        return None
    return claim["words"] if claim["narrows"] is None else claim["narrows"]["words"]


def _unpieced(frame: dict) -> Optional[tuple[str, dict]]:
    """The first way a frame of pieces does not hang together: a row put with one that is no piece of its place, or a
    command naming none; an item id that names two things, or a row resting on an id that nothing in the frame is. A
    piece is a row of its work put with no other, and the rows put with it are read with it."""
    own: dict = {}
    for claim in frame["claims"]:
        if claim["narrows"] is None and claim["owner"] == "work":
            own.setdefault(plan_of(claim), set()).add(claim["words"])
    for claim in frame["claims"]:
        if claim["narrows"] is not None and claim["narrows"]["words"] not in own.get(plan_of(claim), set()):
            return words.PUT_WITH_NONE, {"words": claim["words"], "piece": claim["narrows"]["words"]}
    for hold in frame["holds"]:
        joined = [hold["contract"]["provider"], *hold["contract"]["dependents"]] if "contract" in hold else []
        for named in [*([hold["piece"]] if "piece" in hold else []), *joined]:
            if named not in own.get(plan_of(hold), set()):
                return words.CHECK_WITH_NONE, {"words": hold["words"], "piece": named}
    resting = [
        (each["words"], each["ledger"], plan_of(each))
        for each in [*frame["claims"], *frame["holds"]]
        if "ledger" in each
    ]
    resting += [(each["words"], each, plan_of(each)) for each in frame.get(FOUND, [])]
    resting += [
        (part["words"], part, plan_of(each))
        for each in frame["claims"]
        for part in each.get("ledger", {}).get("parts", [])
    ]
    # each id once; an ask the person declared that a step carries is one item in two places, its row above and its
    # part or command, of one plan and the same words, so each (plan, id, words) is counted once
    one = dict.fromkeys((plan, labels["id"], said) for said, labels, plan in resting if "id" in labels)  # in order
    counted = collections.Counter(ident for _, ident, _ in one)
    by_plan = collections.Counter((plan, labels["id"]) for _, labels, plan in resting if "id" in labels)
    twice = [ident for ident, n in counted.items() if n > 1]
    if twice:
        return words.LEDGER_ID_TWICE, {"id": twice[0]}
    for said, labels, plan in resting:
        for ref in labels["rests"]:
            if ref["kind"] == "item" and by_plan[(plan, ref["id"])] == 0:
                return words.LEDGER_REF_NONE, {"words": said, "id": ref["id"]}
    return None


# The checks of form, shared with the proposal's: each raises Unformed with the path of the field at fault.


def need(ok: bool, where: str, expect: str = "", value=None) -> None:
    if not ok:
        raise Unformed(where, expect, value)


def keys_of(value, where: str, required: tuple, optional: tuple = ()) -> None:
    if not (isinstance(value, dict) and set(required) <= set(value) <= set(required) | set(optional)):
        raise Unformed(where, "keys", value, (required, optional))


def is_text(value) -> bool:
    """A string that is UTF-8 text: JSON may hold a lone surrogate, which no file, digest or sentence can carry."""
    if not isinstance(value, str):
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


UNSHOWN = re.compile(f"[{words.UNSHOWN}]|{words.STRAY}")


def rooted(pattern: str) -> bool:
    """Whether a path rule's pattern can meet a path of the project: written from its top, never absolute nor climbing
    out of it, so it can never hold for want of anything to meet."""
    return path_pattern(pattern) is not None


def path_pattern(pattern: str) -> Optional[str]:
    """A path rule's pattern as git names a path from the top of the project: separators in one form, no empty or `.`
    steps, and no step that could climb out. None where it names no path of the project."""
    if not is_text(pattern):
        return None
    pattern = pattern.replace("\\", "/")
    if pattern.startswith("/") or re.match(r"[A-Za-z]:", pattern) is not None:
        return None
    parts = []
    for part in pattern.split("/"):
        if part == "..":
            return None
        if part not in ("", "."):
            parts.append(part)
    return "/".join(parts) or None


def shows(value) -> bool:
    """Text a line of the tool's can hold: no control, line or paragraph separator, or mark that turns or hides text,
    and never the separator of the turn's line, which would forge a piece of it."""
    return is_text(value) and UNSHOWN.search(value) is None and words.SEP not in value


def one_line(value, where: str) -> None:
    """A string of words on one line: every sentence the tool says is one line, and a frame's words go into them."""
    need(shows(value) and value.strip() != "", where, "line", value)


def reason_line(value, where: str) -> None:
    """A reason's words on one line: as `one_line`, but the separator of the tool's own lines may stand in them, since
    every line that sets a reason in draws it as a dash (`words.unseparated`)."""
    need(is_text(value) and UNSHOWN.search(value) is None and value.strip() != "", where, "reason-line", value)


def lines_of(value, where: str) -> None:
    need(isinstance(value, list) and len(value) > 0, where, "lines", value)
    for n, each in enumerate(value):
        one_line(each, f"{where}[{n}]")


def is_place(value) -> bool:
    """A folder of the project by its path from the root, plainly spelled; the root itself is the empty path."""
    if not shows(value) or "\\" in value:
        return False
    return value == "" or all(step not in ("", ".", "..") for step in value.split("/"))


def _form(frame, place: str) -> None:
    pieced = isinstance(frame, dict) and frame.get("version") == PIECES
    keys_of(frame, words.FILE_ITSELF, KEYS, (FOUND,) if pieced else ())
    version = frame["version"]
    # A frame of pieces stands at the root alone, for now.
    need(type(version) is int and version == PIECES and place == "", "version", "version", version)
    need(is_place(frame["place"]), "place", "place", frame["place"])
    empty = not (frame["claims"] or frame["holds"] or frame.get(FOUND))  # a file whose last plan has left it is taken
    held = isinstance(frame["claims"], list) and (empty or len(frame["claims"]) > 0)  # a hold or note alone is not
    need(held, "claims", "claims", frame["claims"])
    seen = set()
    for n, claim in enumerate(frame["claims"]):
        check_claim(claim, f"claims[{n}]", place)
        need(claim["words"] not in seen, f"claims[{n}].words", "unique", claim["words"])
        seen.add(claim["words"])
    need(isinstance(frame["holds"], list), "holds", "list", frame["holds"])
    for n, hold in enumerate(frame["holds"]):
        check_hold(hold, f"holds[{n}]")
    from frameloop import ledger  # the labels' form, reached when a frame of pieces is read

    found = frame.get(FOUND, [])
    need(isinstance(found, list), "found", "list", found)
    for n, each in enumerate(found):
        keys_of(each, f"found[{n}]", ledger.FOUND_KEYS, ledger.FOUND_MAYBE)
        if "plan" in each:
            one_line(each["plan"], f"found[{n}].plan")
        ledger.labels(each, f"found[{n}]")


def check_claim(claim, where: str, place: str) -> None:
    """A row of a frame of pieces, or an item of a proposal as the row it is written as."""
    keys_of(claim, where, CLAIM_KEYS, ("ground", "whose", "ledger", "plan"))
    one_line(claim["words"], f"{where}.words")
    one_line(claim["of"], f"{where}.of")
    if "plan" in claim:
        one_line(claim["plan"], f"{where}.plan")
    _put_with(claim["narrows"], f"{where}.narrows", place)
    if "ledger" in claim:  # a piece's own row keeps its step, and every other row its item's labels
        from frameloop import ledger  # the labels' form, reached when a frame of pieces is read

        own = claim["narrows"] is None and claim["owner"] == "work"
        (ledger.piece_labels if own else ledger.labels)(claim["ledger"], f"{where}.ledger")
    need(claim["owner"] in OWNERS, f"{where}.owner", "owner", claim["owner"])
    if claim["step"] is not None:
        check_step(claim["step"], f"{where}.step", claim["words"])
    need(claim["predicts"] in PREDICTS, f"{where}.predicts", "predicts", claim["predicts"])
    need(claim["state"] in STATES, f"{where}.state", "state", claim["state"])
    closed = claim["state"] != "open"
    need(closed == ("ground" in claim) == ("whose" in claim), f"{where}.state", "closed", claim["state"])
    if closed:
        one_line(claim["ground"], f"{where}.ground")
        need(claim["whose"] in WHOSE, f"{where}.whose", "whose", claim["whose"])


def _put_with(narrows, where: str, place: str) -> None:
    """In a frame of pieces a row narrows nothing, as a piece's own row, or names a row of its own place, the piece it
    is put with."""
    if narrows is None:
        return
    keys_of(narrows, where, ("place", "words"))
    need(narrows["place"] == place, f"{where}.place", "piece-place", narrows["place"])
    one_line(narrows["words"], f"{where}.words")


def check_step(step, where: str, said: str) -> None:
    """A claim's step is the pair: the maker's own lines for the claim, and the claim reversed with its lines. The
    reversed words are made by code from the claim's alone (words.NOT_SO), never by a hand, so none can say
    another thing than the claim denied. A step with no reversal, as every step was before the pair, is read as one
    with no reversal kept."""
    keys_of(step, where, ("maker", "lines"), ("reversal",))
    one_line(step["maker"], f"{where}.maker")
    lines_of(step["lines"], f"{where}.lines")
    if "reversal" in step:
        turned = step["reversal"]
        keys_of(turned, f"{where}.reversal", ("words", "lines"))
        one_line(turned["words"], f"{where}.reversal.words")
        need(turned["words"] == words.NOT_SO.format(words=said), f"{where}.reversal.words", "reversed", turned["words"])
        lines_of(turned["lines"], f"{where}.reversal.lines")


def check_hold(hold, where: str) -> None:
    """A hold of a frame of pieces: a command is run once, as the piece it names is done, a contract as any it joins
    is; a path rule is held against every change."""
    keys_of(hold, where, ("words",), ("command", "untouched", "piece", "contract", "ledger", "plan"))
    need(("command" in hold) != ("untouched" in hold), where, "hold", hold)
    one_line(hold["words"], f"{where}.words")
    if "plan" in hold:
        one_line(hold["plan"], f"{where}.plan")
    joins = ("piece" in hold) + ("contract" in hold)
    need(joins == ("command" in hold), where, "piece-hold", hold)
    if "piece" in hold:
        one_line(hold["piece"], f"{where}.piece")
    if "contract" in hold:  # the piece whose work another's uses, and the pieces that use it
        keys_of(hold["contract"], f"{where}.contract", ("provider", "dependents"))
        one_line(hold["contract"]["provider"], f"{where}.contract.provider")
        lines_of(hold["contract"]["dependents"], f"{where}.contract.dependents")
    if "ledger" in hold:  # the labels of the item a ledger made it from
        from frameloop import ledger  # the labels' form, reached when a frame of pieces is read

        ledger.labels(hold["ledger"], f"{where}.ledger")
    if "command" in hold:
        one_line(hold["command"], f"{where}.command")
    else:
        lines_of(hold["untouched"], f"{where}.untouched")
        for n, pattern in enumerate(hold["untouched"]):
            need(rooted(pattern), f"{where}.untouched[{n}]", "ref-path", pattern)
