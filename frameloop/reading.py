"""The reading: a part of a piece, or a task above its pieces, held against the account of the work through Gadfly,
in one turn, and fixed rules that read the answers into rests, a gap, not shown yet, a doubt or not read.

A piece is judged once, as it is declared done: each of its parts is read on its own against every line of the piece's
own work, and a task above the pieces once it is due, in its own words, over the work of every piece resting on it.
The body is taken from git, never from a log: the work as it stood before the piece's first turn, a span of context no
trial cuts, and each line of the account of each of its turns, a span a line, with the files of each change named by
code. Every line is the part's own, so every one is an anchor and none is cut in their stead. Gadfly asks the trials:
as it is, again, with its lines cut (where the yes must go), and with the claim reversed by code (where it must
turn), through the reader the person chose, with no maker's step between the account and the claim.

The call to Gadfly has a version floor, a bound in time, and one more try after a pause
where the router refused every call for now. Nothing reaches Gadfly before screen.py has read every string of the
frame, and Gadfly withholds the same patterns itself.

A kept reading carries its evidence: the folder in the machine folder where Gadfly kept its records, and the digest
of that folder whole, its frame with them, the frame named for the claim, step and sides it read. It counts only
where that evidence stands, read again from the records alone with no call (`stands`), so no row appended to the
record fulfils a claim by itself. Every reading asks whole runs, so that its runs can be read
again: Gadfly refuses to read a run that was cut short.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import time
import uuid
from pathlib import Path
from typing import Optional

from frameloop import (
    account,
    approval,
    claims,
    history,
    host,
    ledger,
    machine,
    piece,
    recoil,
    screen,
    watch,
    words,
    work,
)
from frameloop import now as running  # `now` is a snapshot's tree id here

ROOT = Path(__file__).resolve().parent.parent  # Gadfly's working folder
FLOOR = (0, 17, 2)  # the oldest Gadfly that reads these frames, and writes a shared body to the cache once
UNIFIED = "midwife.batteries.unified:Unified"  # the reader alone, with no maker: the account against the claim
READ_TOKENS = 4000  # each call's cap
PARALLEL = 7
GADFLY_SECONDS = 540
AGAIN_AFTER = 5.0
LABELS = ["yes", "no", "unclear"]
# The reader the person chooses by FRAME_LOOP_READER: Luna unless it names Sonnet. Both read with no thinking at all,
# since a reader that reasons talks itself out of a firm answer, and neither trains on what it is sent: Luna goes only
# to OpenAI's own endpoint, which the router asks to collect nothing.
READER_SETTING = "FRAME_LOOP_READER"
SONNET, LUNA = "sonnet", "luna"
READERS = {
    SONNET: {"kind": "unified", "model": "anthropic/claude-sonnet-5-5", "reasoning": "none", "fallback": "none"},
    # Luna takes no fallback: that setting is Claude's alone, and a Luna call goes to OpenAI's endpoint.
    LUNA: {"kind": "unified", "model": "openrouter/openai/gpt-6-luna", "reasoning": "none"},
}
RUNS, WITHHOLD = "runs", "withhold.json"
REFUSED_FOR_NOW = re.compile(r"the\x20router\x20answered\x20(429|5\d\d)(?:\x20\(.*\))?", re.S)  # Gadfly's own words
VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")
_VERSIONS: dict = {}  # each gadfly program's version, once a process
_STOOD: dict = {}  # the outcome each kept reading's records were read again to, once a process
_KEPT: dict = {}  # stood.json as the watch vouches for it, read once a process, by its machine folder
STOOD_KEEP = 4096  # the outcomes stood.json keeps, the newest last


def chosen() -> tuple[Optional[str], Optional[str]]:
    """The reader the person chose, and why there may be none: Luna unless FRAME_LOOP_READER names another. This is
    the only reading of the name."""
    said = os.environ.get(READER_SETTING)
    if said is None or said == "":
        return LUNA, None
    if said in READERS:
        return said, None
    return None, words.reader_unknown(said)


def turn_reader() -> Optional[dict]:
    """The battery of the reader chosen, which reads every part and task in one turn; None where no reader is chosen,
    so no reading counts as its judgment, a kept one among them."""
    name, _ = chosen()
    return None if name is None else dict(READERS[name])


def question(said: str, meaning: list = ()) -> str:
    """The input of every frame about a claim: the claim said as one someone holds, and beside it each meaning the
    person settled that it rests on, which the reading takes as given."""
    beside = words.SETTLED_INPUT.format(meanings=" ".join(meaning)) if meaning else ""
    return words.CLAIM_INPUT.format(words=said) + beside


def reversed_of() -> dict:
    """The question turned around, for the input inversion: «no line of the account tells this requirement» in place
    of «the work fulfils this requirement», made by code and never by a model. It asks of the account, which is all the
    reader sees, so a line that tells the requirement answers it no; the person's words stay whole."""
    return {words.FULFILS: words.FULFILS_NOT}


HINTED = ("gap", "silent", "doubt")  # failed, not seen, not sure: the agent alone is given what it was read against
# The account's lines told for a piece, at most: an account held 11 lines at the median of the 378 on this machine,
# 283 at the 90th percentile and 4,918 at most, a page told whole. So most code changes are told whole and a page is
# cut, in lines of the session's alone, as AGENTS.md's lengths allow, with how many more.
HINT_LINES = 40
_AGAINST: dict = {}  # by (place, words), the account's lines a claim was read against in this hook's process


def handles(tree: claims.Tree) -> dict:
    """A short handle for each claim its work owns, by (place, claim id): the fewest hex digits of its id, at least
    six, that no other claim's id begins with. In a frame of pieces only a piece has one, since its rows are declared
    and read with it."""
    ids = {(place, claims.row_id(place, each)) for place, frame in tree.frames.items() for each in frame["claims"]}
    short = _shortest({cid for _, cid in ids})
    found = {(place, cid): short[cid] for place, cid in ids}
    owned = {
        (place, claims.row_id(place, each))
        for place, frame in tree.frames.items()
        for each in frame["claims"]
        if each["owner"] == "work" and each["narrows"] is None
    }
    return {key: handle for key, handle in found.items() if key in owned}


def check_handles(tree: claims.Tree) -> dict:
    """A short handle for each check of a piece's row read in the work, as `amend` takes it: by its handle, (its
    piece's row, the check), made as a piece's handle is, from the check's own id, its place, words and plan, so it is
    bound to that plan and that check alone. The fewest hex digits, at least six, no other row's or check's id begins
    with."""
    checks = [
        (row, part, claims.claim_id("", part["words"], claims.plan_of(row)))
        for row in (tree.frames.get("") or {"claims": []})["claims"]
        for part in (row.get("ledger") or {}).get("parts") or []
        if (part.get("check") or {}).get("how") == "seen"
    ]
    rows = {claims.row_id(place, each) for place, frame in tree.frames.items() for each in frame["claims"]}
    short = _shortest(rows | {cid for _, _, cid in checks})
    return {short[cid]: (row, part) for row, part, cid in checks}


def _shortest(ids: set) -> dict:
    """Each id by its fewest hex digits, at least six, that no other id begins with: an id's longest prefix any other
    shares is one its neighbours in order share."""
    order, shared = sorted(ids), {}
    for left, right in zip(order, order[1:]):
        common = len(os.path.commonprefix([left, right]))
        shared[left], shared[right] = max(shared.get(left, 0), common), max(shared.get(right, 0), common)
    return {cid: cid[: max(6, shared.get(cid, 0) + 1)] for cid in order}


def frame(
    name: str,
    kind: str,
    said: str,
    spans: list,
    anchors: list,
    interventions: dict,
    allowed: dict,
    battery: dict,
    most: int,
    meaning: list = (),
) -> dict:
    """A frame for Gadfly. `kind` names its relation and its reader's instruction in words.py; `meaning` the
    meanings the person settled, beside the claim's question."""
    relation, instruction = words.FRAMES[kind]
    return {
        "name": name,
        "relation": relation,
        "locus": words.FRAME_LOCUS,
        "role": words.FRAME_ROLE,
        "grain": words.FRAME_GRAIN,
        "purpose": words.FRAME_PURPOSE,
        "trajectory": words.FRAME_TRAJECTORY,
        "crossing": words.FRAME_CROSSING,
        "promise": words.FRAME_PROMISE,
        "baseline": words.FRAME_BASELINE,
        "body": {"spans": spans},
        "anchors": anchors,
        "inputs": [{"id": "claim", "text": question(said, meaning)}],
        "observe": {"labels": LABELS, "instruction": instruction},
        "interventions": interventions,
        "allowed": allowed,
        "standing": {"quorum": 3, "agree": 2, "most": most},
        # No bypass is declared: an account has no route around its own claims for a yes to take, so carriage is
        # listed and the checks left open are named beside the category.
        "carriage": "listed",
        "battery": battery,
    }


def outcome(said: dict) -> str:
    """The fixed rules, by the shape of the answers: a firm, carried yes rests; a firm no is a gap, where the account
    speaks against the claim; a firm unclear is silence, not shown yet, where nothing in it speaks to the claim;
    anything else is a doubt."""
    base = _levels(said).get("baseline")
    if said.get("firm") and said.get("category") == "carried" and base == "yes":
        return "rests"
    if said.get("firm") and base == "no":
        return "gap"
    if said.get("firm") and base == "unclear":
        return "silent"
    return "doubt"


def turned(asked) -> bool:
    """Whether a frame asked the claim reversed: an input inversion of the claim's words."""
    inverted = (asked.get("interventions") or {}).get("inputInversion") if isinstance(asked, dict) else None
    return isinstance(inverted, dict) and len(inverted) == 1


def verdict(said: dict, asked: dict) -> tuple[str, Optional[str]]:
    """The fixed rules read for a frame, and why, as the block words it, none for a pass: a claim read without the
    claim reversed is never more than a doubt."""
    found = outcome(said)
    if found == "rests" and not turned(asked):
        return "doubt", words.BLOCK_DOUBT_UNREVERSED
    if found == "doubt" and (not said.get("firm") or wavered(said)):
        return found, words.BLOCK_DOUBT_UNSETTLED
    return found, words.OUTCOME_WHYS.get(found)


def kept_why(row: Optional[dict]) -> Optional[str]:
    """Why a kept reading was not sure, where its trials tell it as the verdict does: the readers did not agree, where
    its answers were not firm or the reader answered otherwise when asked again; none else."""
    if not isinstance(row, dict) or row.get("outcome") != "doubt" or not isinstance(row.get("trials"), list):
        return None
    levels = dict(each.split(" ", 1) for each in row["trials"] if isinstance(each, str) and " " in each)
    shaky = levels.get("firm") == "False" or ("repeat" in levels and levels["repeat"] != levels.get("baseline"))
    return words.BLOCK_DOUBT_UNSETTLED if shaky else None


def wavered(said: dict) -> bool:
    """Whether the reader, asked the same claim again unchanged, answered otherwise than it first did: the readers
    did not agree, whatever the other trials gave."""
    levels = _levels(said)
    return "repeat" in levels and levels["repeat"] != levels.get("baseline")


def _levels(said: dict) -> dict:
    finding = (said.get("findings") or [{}])[0]
    levels = finding.get("levels") if isinstance(finding, dict) else None
    return levels if isinstance(levels, dict) else {}


def trials(said: dict) -> list:
    """The trials in short: each trial's agreed level, then the category and whether it was firm."""
    return [f"{trial} {level}" for trial, level in sorted(_levels(said).items())] + [
        f"category {said.get('category')}",
        f"firm {bool(said.get('firm'))}",
    ]


# What the chain of the hooks' snapshots holds of the person's claims, never a log row.


def start(where: Path, tree: claims.Tree, ticks: set, commit: str) -> list:
    """Each of the person's claims its work owns that has no start yet starts at this commit of the chain, where the
    hooks first find it ticked; kept as the hooks' own write. Gives the ids of the claims started, so the prompt that
    first finds a piece ticked tells its handle."""
    held = machine.starts(where)
    new = {
        claims.row_id(place, each): commit
        for place, frame in tree.frames.items()
        for each in frame["claims"]
        if each["owner"] == "work"
        and claims.row_id(place, each) not in held
        and approval.claim_is_persons(ticks, place, frame, each)
    }
    if new:
        watch.kept(where, (machine.STARTS,), lambda: machine.keep_json(where / machine.STARTS, {**held, **new}))
    return sorted(new)


def declared(rows: list, session: str, event: str = "carries") -> dict:
    """What this session declared its work in this turn carries, or with "done" the pieces it declared done: the
    claims named since its last turn's end, by (place, claim id), with their words. A declaration is the session's
    and the turn's: no other session's turn takes it."""
    last = machine.turn_start(rows, session)
    return {
        (row.get("place"), row.get("claim")): row.get("words")
        for row in rows[last + 1 :]
        if row.get("event") == event and row.get("session") == session
    }


READ_PARTS = ledger.READ
WORST = ("unread", "gap", "silent", "doubt")
# A reading's calls: its baseline, repeat, ablation and turned question (`_in_one_turn`), a quorum of 3 each (`frame`).
# Gadfly may ask a round again where the first did not settle, so it is about this many, never fewer.
READING_CALLS = 12


def cost(rows: list, pieces: Optional[set] = None, holds: list = ()) -> tuple[int, int, int]:
    """What reading a plan costs, from its rows and `holds` as a frame or a proposal of pieces holds them: how many
    parts its pieces read, of the pieces named by their words in `pieces` or of every piece; how many tasks above rest
    on those pieces and are read once they pass, never one its own part or command settles (`ledger.self_checked`);
    and about how many reader calls those readings take."""
    chosen = [
        row
        for row in rows
        if row["owner"] == "work" and row["narrows"] is None and (pieces is None or row["words"] in pieces)
    ]
    named = {ref.get("id") for row in chosen for ref in (row.get("ledger") or {}).get("rests") or []}
    whole = {"claims": rows, "holds": list(holds)}
    tasks = sum(
        1
        for row in rows
        if row["owner"] == "parts"
        and row["narrows"] is None
        and (row.get("ledger") or {}).get("id") in named
        and not ledger.self_checked(whole, row)
    )
    parts = sum(len(part_claims(row)) for row in chosen)
    return parts, tasks, (parts + tasks) * READING_CALLS


def part_claims(row: dict, meanings: Optional[dict] = None) -> list[dict]:
    """The parts of a piece's row as its done reads them, each a claim of its own, named by the words the person
    reads and read in the words for the reader (`read`): a part checked seen in its check's words, the line an account
    would hold, and a part the person settled in its own. Those are its step's one line, then each meaning the person
    settled that it rests on, by `meanings` (`ledger.settled`), so its step's digest and every reading's name change
    with them; and its reversal the code's, of that one claim."""
    found = []
    for part in (row.get("ledger") or {}).get("parts") or []:
        check = part.get("check") or {}
        if check.get("how") not in READ_PARTS:
            continue
        meant = list((meanings or {}).get(part.get("id"), []))
        said = check["words"] if check["how"] == "seen" else part["words"]
        step = ledger.made_step(said, [said, *meant])
        found.append(
            {
                "words": part["words"],
                "read": said,
                "of": row["of"],
                "narrows": None,
                "owner": "work",
                "step": step,
                "predicts": "fulfilled",
                "state": "open",
                "meaning": meant,
                "plan": claims.plan_of(row),
            }
        )
    return found


def worst(found: list) -> tuple:
    """A piece's outcome from its parts' (outcome, why): the first of WORST that any part has, with that part's why;
    else it rests."""
    for outcome in WORST:
        for each, why in found:
            if each == outcome:
                return outcome, why
    return "rests", None


def _kept_at(
    where: Path, rows: list, place: str, claim: dict, address: str, deadline: float, on: bool = True, side="piece"
):
    """The kept reading of a part at a piece's address, or of a row above at its own, `side` naming which, with its
    step and prediction, that stands by the one rule; None where there is none."""
    own, step = claims.row_id(place, claim), claims.step_digest(claim)
    here = [
        row
        for row in rows
        if row["claim"] == own
        and set(row["sides"]) == {side}
        and (row["sides"][side], row["step"], row["predicts"]) == (address, step, claim["predicts"])
    ]
    return next((row for row in reversed(here) if stands(where, row, place, claim, deadline, on) is None), None)


# A row above the pieces, a task of the person's, is read once it is due: every piece resting on it done and passed.
# It is read in the person's own words, the parts resting on it its lines, and its reversal the code's: so what the
# parts together say is held to what was asked.
ABOVE = "above"


def above_claim(frame: dict, row: dict) -> dict:
    """A row above the pieces as it is read once due: its own words, the words of each part resting on it as its
    lines, across the pieces that rest on it, or every part they read where none names it, and its reversal the
    code's. Where its pieces hold no part to read, as pieces of commands alone, its own words are its one line: what
    its commands show is never taken for its words."""
    ident, held, reach = (row.get("ledger") or {}).get("id"), ledger.above_parts(frame, row), ledger.reach(frame)
    under = [claim for each in frame["claims"] if each["words"] in held for claim in part_claims(each)]
    named = {
        part["words"]
        for each in frame["claims"]
        if each["words"] in held
        for part in (each.get("ledger") or {}).get("parts") or []
        if ident in reach.get(part["id"], set())  # resting on it at any depth
    }
    lines = list(dict.fromkeys(read_words(claim) for claim in under if not named or claim["words"] in named))
    return {**row, "step": ledger.made_step(row["words"], lines or [row["words"]])}


def read_words(claim: dict) -> str:
    """The words a claim is read in: a part's words for the reader, else the claim's own."""
    return claim.get("read") or claim["words"]


def above_address(place: str, row: dict, addresses: list) -> str:
    """A row above's address: its own id with the addresses of the pieces resting on it, as they stand now."""
    return claims.digest(ABOVE, place, claims.row_id(place, row), sorted(addresses))


def closed_alone(tree: claims.Tree, ticks: frozenset) -> dict:
    """Where no snapshot is made, as with the check off and nothing kept: each row of a piece with no command whose
    every part the person closed, as `pieces_now` gives it, which stands closed by them however the work stands."""
    found = {}
    for (place, _), each in piece.of(tree).items():
        if each["holds"]:  # a command still holds it: its standing needs the work
            continue
        for claim in each["rows"]:
            rows_of = [part["words"] for part in (claim.get("ledger") or {}).get("parts") or []]
            shut = tuple(said for said in rows_of if claims.part_tick(place, claim, said) in ticks)
            if rows_of and len(shut) == len(rows_of):
                found[(place, claims.row_id(place, claim))] = recoil.Piece(
                    False, False, True, False, None, False, closed=shut
                )
    return found


def pieces_now(
    project: Path,
    where: Path,
    tree: claims.Tree,
    now: str,
    rows: list,
    failing: set,
    on: bool,
    deadline: float,
    across: set = frozenset(),
    ticks: frozenset = frozenset(),
) -> dict:
    """By (place, row claim id), how each row of each piece stands now, for recoil: its piece's last done in the
    chain, its address now at the snapshot `now` against that done's, its commands held there, `failing` naming the
    pieces a command of which did not hold at its last run, and the row's kept reading at that address that stands
    by the one rule, read again in full only with the reading on."""
    found, pieced = {}, piece.of(tree)
    if not pieced:
        return found
    held = work.chain(project, where)
    passed = piece.kept(held)
    meanings = ledger.settled(tree.frames[""])
    addresses = {}
    for (place, cid), each in sorted(pieced.items()):
        address = piece.address_now(project, where, held, now, place, each, piece.footprint(project, where, held, cid))
        addresses[(place, cid)] = address
        done = piece.last_done(held, cid)
        wanted = [piece.checked_at(place, hold, address) for hold in each["holds"]]
        for claim in each["rows"]:
            own, every = claims.row_id(place, claim), part_claims(claim, meanings)
            rows_of = [part["words"] for part in (claim.get("ledger") or {}).get("parts") or []]
            # each part the person closed, one that needs opening too, as none of those is read
            shut = tuple(said for said in rows_of if claims.part_tick(place, claim, said) in ticks)
            parts = [part for part in every if part["words"] not in shut]  # a part the person closed is never read
            ids = {claims.claim_id(place, part["words"], claims.plan_of(claim)) for part in parts}
            mine = [row for row in rows if row["claim"] in ids and set(row["sides"]) == {"piece"}]
            kept = [_kept_at(where, rows, place, part, address, deadline, on) for part in parts]
            stood = (
                {"outcome": worst([(row["outcome"], None) for row in kept])[0]}
                if parts and all(row is not None for row in kept)
                else ({"outcome": "rests"} if every and not parts else None)
            )  # judged where every part it reads has its reading at the address now; settled where all are closed
            found[(place, own)] = recoil.Piece(
                done is not None,
                done is not None and done[1] != address,
                all(at in passed for at in wanted),
                (place, cid) in failing,
                stood,
                bool(mine),
                tuple((part["words"], (row or {}).get("outcome")) for part, row in zip(parts, kept)),
                tuple((hold["words"], at in passed) for hold, at in zip(each["holds"], wanted)),
                (place, cid) in across,
                shut,
            )
    for place, row, asked, keys in aboves(tree):  # each row above, by its own reading at its address
        address = above_address(place, row, [addresses[key] for key in keys])
        own = claims.row_id(place, row)
        if ledger.self_checked(tree.frames[place], row):  # settled by its own check: no reading of its words counts,
            # one kept from a plan that read it before among them
            found[(place, own)] = recoil.Piece(True, False, True, False, None, False)
            continue
        stood = _kept_at(where, rows, place, asked, address, deadline, on, ABOVE)
        ever = any(each["claim"] == own and set(each["sides"]) == {ABOVE} for each in rows)
        found[(place, own)] = recoil.Piece(True, False, True, False, stood, ever)
    return found


def aboves(tree: claims.Tree) -> list:
    """Each row above the pieces of each frame of pieces, as (place, row, its claim as read once due, the keys of the
    pieces resting on it)."""
    found = []
    for place, frame in sorted(tree.frames.items()):
        by_words = {claim["words"]: claim for claim in frame["claims"]}
        for row in frame["claims"]:
            if row["owner"] == "parts" and row["narrows"] is None:
                keys = [(place, claims.row_id(place, by_words[said])) for said in ledger.above_parts(frame, row)]
                found.append((place, row, above_claim(frame, row), keys))
    return found


def piece_body(project: Path, where: Path, held: work.Chain, cid: str, mine: Optional[frozenset] = None) -> tuple:
    """A piece's work, from the chain, as a reading takes it: the work as it stood as the piece's first turn that
    changed it began, the real tree then, where it held any, as (before, after); each of its turns that changed its own
    work, as (before, after, its index); and the paths that are its own (piece.own_paths), or None where all of it is.
    Where its paths are known, each turn is its own lines' change (piece.own_step), the lines of `mine` where given,
    the pieces of a task above read as one: every other line stands on both sides of it as context."""
    nothing, turns = account.empty(project, where), []
    for n in piece.turns(held, cid):
        at = piece.adopted_base(held, cid, n)  # from the pending work it took, where it took any
        if at is not None and held.snaps[at].tree != held.snaps[n].tree:
            turns.append((at, n))
    own = piece.own_paths(project, where, held, cid, held.snaps[turns[-1][1]].tree) if turns else None
    steps = [
        (
            *(
                piece.own_step(project, where, held, at, n, own, mine or frozenset({cid}))
                if own is not None
                else (held.snaps[at].tree, tree)
            ),
            n,
        )
        for at, n in turns
        for tree in [held.snaps[n].tree]
    ]
    steps = [step for step in steps if step[0] != step[1]]
    # what stood: the real work as the piece's first turn began, never the side its change is read in, which holds
    # what its siblings wrote in that same turn; a row a sibling made true there is not told as standing before
    began = next((held.snaps[at].tree for at, n in turns if steps and n == steps[0][2]), None)
    standing = (nothing, began) if began is not None and began != nothing else None
    return standing, steps, own


def bound(cid: str, step: str, tree: Optional[str], sides: dict) -> str:
    """What a reading frame is of: the claim, its step, the tree id it read and the sides, a piece's address or a
    task's. The frame's name carries it, so the records' digest, which covers the frame, covers it too."""
    return claims.digest("reading-bound", cid, step, tree, sides)


def reading_name(cid: str, step: str, tree: Optional[str], sides: dict) -> str:
    return f"reading-{cid[:16]}-{bound(cid, step, tree, sides)[:32]}"


def read(
    project: Path,
    where: Path,
    place: str,
    claim: dict,
    changes: list,
    tree: Optional[str],
    sides: dict,
    deadline: float,
    standing: Optional[tuple],
    asked: tuple = (),
    own: Optional[frozenset] = None,
) -> tuple[str, list, Optional[str], Optional[dict]]:
    """One claim held in one turn against every line of a body of work, each line its own: the outcome, the trials in
    short, the sentence that tells the outcome (for a claim not read, why), and where it was read, its evidence. The
    body is the account of the work as it stood, where it held any, one span of context no trial cuts, and each line
    of the account of each change, a span a line. With no line in it the claim is not shown yet, and nothing is asked.
    The frame names the claim, its step and the trees and sides it read, and each span the two tree ids it lies
    between. Where any of it holds a secret left after cutting, nothing
    of it is sent, to the writer either. `asked`, the words of the person's requirements at the place, go to the check
    of an account written now, never to its writer. `own`, where given, are the paths that are the reading's own: a
    line telling a page of the docs is taken only where its page is one of them."""
    _, why = chosen()
    if why is not None:
        return "unread", [], why, None
    if not changes and not standing:
        return "unread", [], words.NO_WORK, None
    scope = _context(project, where, standing, changes, own)
    # A piece that owns its files is told its changes from those files alone, so no line of another file's change is
    # in its frame, short change or long.
    mine = None if own is None else account.Scope(tuple(sorted(own)))
    contexts = [(standing, scope)] if standing else []
    plan = claims.plan_of(claim)
    for (before, after), scoped in [*contexts, *(((before, after), mine) for before, after, _ in changes)]:
        kind = account.refused(project, where, before, after, scoped, plan=plan)
        if kind is not None:
            return "unread", [], words.secret(kind), None
    cid, spans, anchors, lost, against = claims.row_id(place, claim), [], [], 0, []
    if standing:
        held, why = _account(project, where, place, *standing, deadline, asked, scope, plan)
        if held is None:
            return "unread", [], why, None
        between = f"{standing[0]}..{standing[1]}"
        lines = [line for line in _lines_of(held, own) if line != words.NOTHING_NEW_ALONE]
        if lines:  # what stood near the change, where any of it did: nothing told of it is no context
            spans.append(_span("s", "standing", "\n".join(lines), between))
            spans.append(_span("sf", "files", words.files(place, held["files"], held.get("cut")), between))
    for k, (before, after, _) in enumerate(changes, 1):
        held, why = _account(project, where, place, before, after, deadline, asked, mine, plan)
        if held is None:
            return "unread", [], why, None
        lost += account.lost(held)
        between = f"{before}..{after}"
        for j, line in enumerate(_lines_of(held, own), 1):
            spans.append(_span(f"a{k}-{j}", "account", line, between))
            anchors.append(f"a{k}-{j}")
            against.append(line)
        spans.append(_span(f"a{k}f", "files", words.files(place, held["files"], held.get("cut")), between))
    if not anchors:
        return "silent", [], words.silent_no_line(lost), None
    _AGAINST[(place, claim["words"])] = against  # what it is read against, for the agent where it does not pass
    interventions = {"repeat": True, "ablation": True, "inputInversion": reversed_of()}
    allowed = {"ablation": ["no", "unclear"], "inputInversion": ["no"]}
    asked = frame(
        reading_name(cid, claims.step_digest(claim), tree, sides),
        "turn",
        read_words(claim),
        spans,
        anchors,
        interventions,
        allowed,
        turn_reader(),
        most=2,
        meaning=claim.get("meaning") or [],
    )
    said, why, folder = firm(where, asked, UNIFIED, READ_TOKENS, deadline)
    if said is None:
        return "unread", [], why, None
    found, told = verdict(said, asked)
    held = {"runs": folder.relative_to(where).as_posix(), "records": evidence(where, folder.parent)}
    _STOOD[claims.digest("stood", held, found, str(where))] = found  # read by this hook itself: not read again here
    return found, trials(said), told, held


def _context(
    project: Path, where: Path, standing: Optional[tuple], changes: list, own: Optional[frozenset]
) -> Optional[account.Scope]:
    """What a reading's context, the work as it stood, is told of: the reading's own paths, or every path its changes
    touched where all its work is its own, each near its latest change. So the context grows with the change, never
    with the project."""
    if not standing:
        return None
    paths = own if own is not None else set().union(*(account.touched(project, where, b, a) for b, a, _ in changes))
    return account.Scope(tuple(sorted(paths)), changes[-1][1] if changes else standing[1])


def _lines_of(held: dict, own: Optional[frozenset]) -> list:
    """An account's lines as a reading takes them: each line telling a file, of the code or of the docs, where the file
    is the reading's own, shown with that file's name, so a row that names a page finds the page in its lines; and each
    line that keeps no file, as it is; every line where `own` is None."""
    pages = held.get("pages") or [None] * len(held["claims"])
    told = [(claims.UNSHOWN.sub("", line), page) for line, page in zip(held["claims"], pages)]  # nothing hidden
    return [
        line if page is None else words.paged(page, line)
        for line, page in told
        if own is None or page is None or page in own
    ]


def _account(
    project: Path,
    where: Path,
    place: str,
    before: str,
    after: str,
    deadline: float,
    asked: tuple = (),
    scope: Optional[account.Scope] = None,
    plan: str = "",
) -> tuple[Optional[dict], Optional[str]]:
    """The account of a change in a place, within a scope where it has one, kept or made now for one plan; while
    its writer is asked, the band is told so."""
    if account.kept(where, before, after, scope, plan=plan) is not None:
        return account.make(project, where, before, after, deadline, asked, scope=scope, plan=plan)
    with running.phase(words.NOW_READING):  # the account is written as part of the reading
        return account.make(project, where, before, after, deadline, asked, place, scope, plan=plan)


def asked_at(tree: claims.Tree, ticks: set, place: str) -> tuple:
    """The words of every requirement the person approved at a place, for the check of an account there: each row,
    each part of a piece they approved and each check they ticked, since those are theirs as well."""
    frame = tree.frames.get(place) or claims.empty_pieces(place)
    mine = [each for each in frame["claims"] if approval.claim_is_persons(ticks, place, frame, each)]
    said = [each["words"] for each in mine]
    said += [part["words"] for each in mine for part in (each.get("ledger") or {}).get("parts", [])]
    said += [hold["words"] for hold in frame["holds"] if approval.hold_is_persons(ticks, place, hold)]
    return tuple(said)


def _span(ident: str, kind: str, text: str, between: str) -> dict:
    """A span of the body, with the digest of its text and the two tree ids the change it tells lies between."""
    return {
        "id": ident,
        "kind": kind,
        "text": text,
        "source": {"sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "from": between},
    }


# At a turn's end, and as the session declares what its work carries.


def turn(
    project: Path,
    where: Path,
    tree: claims.Tree,
    ticks: set,
    now: str,
    held: work.Chain,
    session: str,
    deadline: float,
    rows: list,
    judge: Optional[dict] = None,
    opened: tuple = (frozenset(), frozenset()),
) -> tuple[list, dict, dict]:
    """The reading at a turn's end, under the reading's own lock, so two turn ends at once make each account and each
    reading once: the second finds what the first kept. Gives the lines for the session; by (place, claim id) each
    row not read, with its line and why; and what the person's block is made of: each row read as (words, outcome,
    why) under `rows`, and each piece's parts as (words, outcome, why) by its words under `parts`. A row whose
    reading could not run at the last turn's end is owed, and judged now where its piece is still as it was done; one
    this reading cannot run either, as when another turn's end holds the lock, stays owed with why."""
    owed = owed_of(rows)
    try:
        with machine.waited(where, machine.READING_LOCK, deadline - 60, running.waiting), watch.event():
            running.resumed()  # what the run reads, as it began, where it waited for the lock
            return _turn(project, where, tree, ticks, now, held, session, deadline, rows, owed, judge, opened)
    except machine.Locked:
        asked = set(owed) | {  # what is owed stays owed
            (place, claims.row_id(place, each)) for place, each, *_ in _to_judge(tree, ticks, judge or {})
        }
        unread, block = _none_read(persons(tree, ticks, asked), words.READING_LOCKED)
        return [], unread, {"rows": block}


def _none_read(found: list, why: str) -> tuple[dict, list]:
    """Each claim found, none of them read for one reason: by (place, claim id) its line and why, and its rows for
    the person's block."""
    unread = {
        (place, cid): (words.read_line(claim["words"], "unread", claim["predicts"], why), why)
        for place, cid, claim in found
    }
    return unread, [(claim["words"], "unread", why) for _, _, claim in found]


def owed_of(rows: list) -> set:
    """The claims the last turn's end, of any session, could not read and so owes, as its row keeps them; and those a
    turn's end was about to read as its process died with its session, before its own row was written, until a turn
    's end that took them, or its own session's, ends."""
    found = set()
    for row in reversed(rows):
        if row.get("event") == "turn":
            found = _keys(row.get("owed"))
            break
    for _, owed in cut(rows):
        found |= owed
    return found


def owed_to(rows: list, session: str) -> set:
    """What `owed_of` gives that is this session's own: what the last turn's end owes where it was this session's,
    and what a turn's end of this session was about to read as its process died."""
    last = next((row for row in reversed(rows) if row.get("event") == "turn"), {})
    found = _keys(last.get("owed")) if last.get("session") == session else set()
    for cut_session, owed in cut(rows):
        if cut_session == session:
            found |= owed
    return found


def cut(rows: list) -> list[tuple]:
    """Each turn's end about to read whose process died before its own row was written, as (its session, the rows
    it was about to read): none a later turn's end of that session ended, or a later one named as taken."""
    found = []
    for n, row in enumerate(rows):
        pid = row.get("pid")
        if row.get("event") != "ended" or not row.get("owed") or type(pid) is not int or pid <= 0 or host.alive(pid):
            continue
        session, later = row.get("session"), rows[n + 1 :]
        if any(each.get("event") == "turn" and each.get("session") == session for each in later):
            continue
        if any(each.get("event") == "ended" and session in (each.get("took") or ()) for each in later):
            continue
        found.append((session, _keys(row.get("owed"))))
    return found


def _keys(held) -> set:
    """The (place, claim id) pairs a row keeps, any other value left out."""
    if not isinstance(held, list):
        return set()
    return {
        (each[0], each[1])
        for each in held
        if isinstance(each, list) and len(each) == 2 and all(isinstance(part, str) for part in each)
    }


def persons(tree: claims.Tree, ticks: set, asked: set) -> list:
    """Each claim asked that a turn's end reads: the person's own, open, owned by its work, at a place there now."""
    found = []
    for place, cid in sorted(asked):
        frame = tree.frames.get(place)
        claim = next((each for each in frame["claims"] if claims.row_id(place, each) == cid), None) if frame else None
        if (
            claim is not None
            and claim["owner"] == "work"
            and claim["state"] == "open"
            and approval.claim_is_persons(ticks, place, frame, claim)
        ):
            found.append((place, cid, claim))
    return found


def _turn(
    project: Path,
    where: Path,
    tree: claims.Tree,
    ticks: set,
    now: str,
    held: work.Chain,
    session: str,
    deadline: float,
    rows: list,
    owed: set = frozenset(),
    judge: Optional[dict] = None,
    opened: tuple = (frozenset(), frozenset()),
) -> tuple[list, dict, dict]:
    """Each open row of the person's of each piece to judge now, read part by part and kept through machine's own
    writer: those of each piece declared done in this turn whose commands held, and those owed a reading at the last
    turn's end whose piece is still as it was done; then each task above the pieces due with no reading at its
    address. A line for every outcome, a pass too, and one for each declaration of this session's turn whose place did
    not change. `rows` are the log's rows the watch recorded."""
    began = held.index(held.snaps[-1].began) if held.snaps else None
    in_turn = {place for place in tree.frames if began is not None and work.changes(project, where, held, began, place)}
    # owed a reading at the last turn's end, a piece's rows are judged now, where the piece is still as it was done
    judging = _to_judge(tree, ticks, {**piece.owed(project, where, tree, held, owed), **(judge or {})})
    _, why = chosen()
    if why is not None:  # nothing is sent, and each row the check owed says why it could not run
        found = persons(tree, ticks, {(place, claims.row_id(place, each)) for place, each, *_ in judging})
        unread, block = _none_read(found, why)
        return [line for line, _ in unread.values()], unread, {"rows": block}
    lines, unread, block, parted, hints = [], {}, [], {}, []
    for place, claim, address, cid in judging:
        running.doing(words.NOW_READING)
        found, told, parts = _judged(project, where, tree, ticks, held, place, claim, address, cid, deadline)
        said = words.read_line(claim["words"], found, claim["predicts"], told)
        lines += [said, *(words.read_line(w, got, "fulfilled", why) for w, got, why in parts if got != "rests")]
        block.append((claim["words"], found, told))
        parted[claim["words"]] = parts
        hints += _against(place, [w for w, got, _ in parts if got in HINTED])
        if found == "unread" and parts:  # a part's reading could not run: owed, judged at the next turn's end
            unread[(place, claims.row_id(place, claim))] = (said, told)
    # every task due with no reading at its address, at any turn's end: one whose piece was done in this turn, one
    # laid out again in new words, or one whose reading could not run before
    for place, row, found, told in _aboves_due(project, where, tree, ticks, held, now, deadline, opened):
        lines.append(words.read_line(row["words"], found, row["predicts"], told))
        block.append((row["words"], found, told))
        if found in HINTED:  # a task read now that did not pass: the lines of its pieces' change it was read against
            hints += _against(place, [row["words"]])
        if found == "unread":
            unread[(place, claims.row_id(place, row))] = (lines[-1], told)
    idle = [  # a declaration whose place did not change in this session's turn
        words.carries_idle(said)
        for (place, _), said in sorted(declared(rows, session).items())
        if place in tree.frames and place not in in_turn
    ]
    return [*lines, *idle], unread, {"rows": block, "parts": parted, "hints": hints}


def _against(place: str, missed: list[str]) -> list[str]:
    """For the agent alone, once a piece or a task: the rows of it read now that failed, were not seen or not sure,
    and the account's lines they were read against, each once, cut past HINT_LINES with how many more. Nothing of the
    readings; none where no row was read now, as a reading kept from before is."""
    told: list[str] = []
    for said in missed:
        told += [line for line in _AGAINST.get((place, said), []) if line not in told]
    if not told:
        return []
    more = [words.DRIFT_MORE.format(n=len(told) - HINT_LINES)] if len(told) > HINT_LINES else []
    return [words.read_against(missed), *(f"  {line}" for line in told[:HINT_LINES]), *more]


def _aboves_due(
    project: Path,
    where: Path,
    tree: claims.Tree,
    ticks: set,
    held: work.Chain,
    now: str,
    deadline: float,
    opened: tuple = (frozenset(), frozenset()),
) -> list:
    """Each row above the pieces of the person's that is due now and has no reading at its address, read now: in its
    own words, the parts resting on it its lines, its reversal the code's, over the work of every piece resting on
    it. `opened` is the pieces a command or a contract keeps open and those opened across a contract, as the hooks
    see them, so a task is never read while a contract under it does not hold. Gives (place, row, outcome, why) for
    each read."""
    failing, across = opened
    plans = {plan for frame in tree.frames.values() for plan in claims.plans(frame)}
    rows = machine.readings(where, plans)
    state = pieces_now(project, where, tree, now, rows, set(failing), True, deadline, set(across), frozenset(ticks))
    found = []
    pieced = piece.of(tree)
    for place, row, asked, keys in aboves(tree):
        mine = approval.claim_is_persons(ticks, place, tree.frames[place], row)
        due = bool(keys) and all(key in pieced for key in keys) and recoil.due(place, tree.frames[place], row, state)
        own = claims.row_id(place, row)
        if not mine or row["state"] != "open" or not due or state.get((place, own)) is None:
            continue
        if ledger.self_checked(tree.frames[place], row):  # settled by its own check: never read in its words
            continue
        if state[(place, own)].reading is not None:
            continue
        address = above_address(place, row, [_address_of(project, where, tree, now, key) for key in keys])
        body = _bodies(project, where, held, [cid for _, cid in keys])
        read = _in_one_turn(project, where, tree, ticks, place, asked, body, {ABOVE: address}, deadline)
        found.append((place, row, *read))  # in the person's own words
    return found


def _address_of(project: Path, where: Path, tree: claims.Tree, now: str, key: tuple) -> str:
    each, held = piece.of(tree)[key], work.chain(project, where)
    return piece.address_now(project, where, held, now, key[0], each, piece.footprint(project, where, held, key[1]))


def _bodies(project: Path, where: Path, held: work.Chain, cids: list) -> tuple:
    """The work of several pieces as one body: the place as it stood before the first of their turns, and each of
    their turns once, in the chain's order."""
    found = [piece_body(project, where, held, cid, frozenset(cids)) for cid in cids]
    standing = next(
        (body[0] for body in sorted(found, key=lambda body: body[1][0][2] if body[1] else 1 << 30) if body[0]), None
    )
    steps = sorted({step for body in found for step in body[1]}, key=lambda step: (step[2], step[0], step[1]))
    owns = [body[2] for body in found]
    own = None if not owns or None in owns else frozenset().union(*owns)
    return standing, steps, own


def _to_judge(tree: claims.Tree, ticks: set, judge: dict) -> list:
    """Each open row of the person's of each piece to judge now, its own row first, as (place, row, the piece's
    address, the piece's claim id)."""
    found, held = [], piece.of(tree)
    for (place, cid), address in sorted(judge.items()):
        for claim in held[(place, cid)]["rows"] if (place, cid) in held else []:
            mine = approval.claim_is_persons(ticks, place, tree.frames[place], claim)
            if claim["state"] == "open" and claim["step"] is not None and mine:  # its commands alone show it: unread
                found.append((place, claim, address, cid))
    return found


def _judged(
    project: Path,
    where: Path,
    tree: claims.Tree,
    ticks: set,
    held: work.Chain,
    place: str,
    claim: dict,
    address: str,
    cid: str,
    deadline: float,
) -> tuple[str, Optional[str], list]:
    """One row of a piece judged once, at the piece's address, over the piece's own work, part by part: each part a
    claim of its own, read against every line of the piece's accounts, each line its own; a part's reading kept at
    that address that stands is its judgment again, and nothing is asked. Gives the piece's outcome, the
    sentence that tells it, and each part as (words, outcome, why)."""
    meanings = ledger.settled(tree.frames[""])
    every, sides = part_claims(claim, meanings), {"piece": address}
    parts = [part for part in every if claims.part_tick(place, claim, part["words"]) not in ticks]  # closed: unread
    if every and not parts:  # every part the person closed as it stands: the piece stands by its commands alone
        return "rests", None, []
    plans = {plan for frame in tree.frames.values() for plan in claims.plans(frame)}
    rows = machine.readings(where, plans)
    if not parts:
        return "unread", words.PIECE_NONE_READ, []
    body, found = None, []
    for part in parts:
        kept = _kept_at(where, rows, place, part, address, deadline)
        if kept is not None:  # the same content under the same question: judged once
            found.append((part["words"], kept["outcome"], None))
            continue
        body = body or piece_body(project, where, held, cid)
        read = _in_one_turn(project, where, tree, ticks, place, part, body, sides, deadline)
        found.append((part["words"], *read))
    return (*worst([(outcome, why) for _, outcome, why in found]), found)


def _in_one_turn(
    project: Path,
    where: Path,
    tree: claims.Tree,
    ticks: set,
    place: str,
    claim: dict,
    body: tuple,
    sides: dict,
    deadline: float,
) -> tuple:
    """A claim read in one turn against every line of a body of work, each line its own: the account against the
    claim with no maker's step between them, kept at `sides`. Gives the outcome and the sentence that tells it."""
    standing, steps, own = body
    last = steps[-1][1] if steps else standing[1] if standing else None
    asked = (project, where, place, claim, steps, last, sides, deadline, standing, asked_at(tree, ticks, place), own)
    return _kept_read(where, place, claim, last, sides, asked)


def _kept_read(where: Path, place: str, claim: dict, tree: Optional[str], sides: dict, asked: tuple) -> tuple:
    """A claim read, `asked` being what `read` is given, and kept through machine's own writer, at the tree and the
    sides it was read at: the outcome and the sentence that tells it; unread where a link lay on the way, or its
    records cannot be kept whole."""
    try:
        found, short, told, kept = read(*asked)
    except machine.Linked:
        return "unread", words.MACHINE_LINKED
    if kept is not None and kept["records"] is None:  # read, but its records cannot be kept whole
        return "unread", words.NOT_KEPT
    if kept is not None:
        cid = claims.row_id(place, claim)
        machine.keep_reading(
            where,
            cid,
            claims.step_digest(claim),
            claim["predicts"],
            tree,
            sides,
            found,
            short,
            kept["runs"],
            kept["records"],
            plan=claims.plan_of(claim),
        )
        history.remember(where, history.row(cid, claim["predicts"], found, ABOVE in sides, short, kept))
    return found, told


def _named(tree: claims.Tree, name: str) -> tuple[list, dict]:
    """What a declaration names: the claims its work owns by handle, or by enough of their words, case aside, that
    they are in no other claim's, each taken as the piece it is read with in a frame of pieces; and the words of each
    such claim by (place, claim id)."""
    named = {each: key for key, each in handles(tree).items()}
    owned, pieces, said_of = {}, {}, []
    for place, frame in tree.frames.items():
        for each in frame["claims"]:
            if each["owner"] == "work":
                key = (place, claims.row_id(place, each))
                owned[key] = each["words"]
                piece_words = claims.piece_of(frame, each) or each["words"]
                pieces[key] = (place, claims.claim_id(place, piece_words, claims.plan_of(each)))
                said_of += [(each["words"], key)]
                said_of += [(part["words"], key) for part in (each.get("ledger") or {}).get("parts", [])]
    found = [named[name]] if name in named else [key for said, key in said_of if name.casefold() in said.casefold()]
    return sorted({pieces[key] for key in found}), owned


def declare(project: Path, where: Path, session: str, name: str) -> str:
    """The session's word that its work in this turn carries a claim its work owns, named by its handle, or by enough
    of its words, case aside, that they are in no other claim's: kept for the turn's end. A row of a piece declares
    its piece."""
    found, owned = _named(claims.load(project), name)
    if len(found) > 1:
        return words.carries_ambiguous(name, sorted(owned[key] for key in found))
    if not found:
        return words.carries_unknown(name, project.name)
    ((place, cid),) = found
    said = owned[(place, cid)]
    watch.kept(where, (), rows=({"event": "carries", "session": session, "place": place, "claim": cid, "words": said},))
    return words.carries_noted(place, said)


def done(project: Path, where: Path, session: str, name: str) -> str:
    """The session's word that a piece's work is done, the piece named as a declaration names it: kept for the
    turn's end, which commits it with the turn into the chain. Only a piece is done."""
    tree = claims.load(project)
    found, owned = _named(tree, name)
    if len(found) > 1:
        return words.carries_ambiguous(name, sorted(owned[key] for key in found))
    if not found:
        return words.carries_unknown(name, project.name)
    ((place, cid),) = found
    said = owned[(place, cid)]
    watch.kept(where, (), rows=({"event": "done", "session": session, "place": place, "claim": cid, "words": said},))
    return words.done_noted(said)


# The evidence a kept reading carries, and whether it stands.


def evidence(where: Path, folder: Path) -> Optional[str]:
    """The SHA-256 over every file a run's folder holds, the frame that asked and every record under it, each by its
    path in the folder and its bytes, in sorted order, each read as a plain file of the machine folder within its
    bound; None where the folder holds a link or anything but files and folders, or a file past the bound."""
    found = hashlib.sha256()
    try:
        for path in _under(folder, 3):
            held = machine.mine(where, path.relative_to(where).as_posix(), machine.RECORD_BYTES)
            found.update(f"{path.relative_to(folder).as_posix()}\0{hashlib.sha256(held).hexdigest()}\n".encode("utf-8"))
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return None
    return found.hexdigest()


def _under(folder: Path, depth: int) -> list:
    """Every file under a folder, by sorted path, found without following a link; a link or a folder too deep is no
    record, and raises."""
    found = []
    for entry in sorted(os.scandir(folder), key=lambda each: each.name):
        if (
            entry.is_symlink()
            or host.is_link(Path(entry.path))
            or not (entry.is_file(follow_symlinks=False) or entry.is_dir(follow_symlinks=False))
        ):
            raise claims.NotPlain("link")
        if entry.is_dir(follow_symlinks=False):
            if depth <= 0:
                raise claims.NotPlain("folder")
            found += _under(Path(entry.path), depth - 1)
        else:
            found.append(Path(entry.path))
    return found


STANDS_NOT = ("outside", "changed", "other", "outcome", "empty", "short", "gadfly")  # why a kept reading does not count


def stands(where: Path, row, place: str, claim: dict, deadline: float, again: bool = True) -> Optional[str]:
    """None where a kept reading counts; else which part of the rule it fails, as one word of STANDS_NOT, never told
    to anyone. This is the one rule for a reading, held wherever a
    row is read: its runs lie in a run's folder of the machine folder, reached by no link; that folder is the one its
    digest names, the frame that asked with every record under it; the frame is a reading of this claim, at this
    place, against the step, the tree and the sides the row names, and, where the row was made against the claim's
    step as it is now, against that step; and, with `again`, the fixed rules read again from those records alone
    with no call give the outcome the row says, from an answer to every trial that outcome needs. With the reading
    off nothing is started, so `again` is false, and a row may then tell what a change opened, never fulfil."""
    folder = _runs(where, row["runs"])
    if folder is None:
        return "outside"
    if evidence(where, folder.parent) != row["records"]:
        return "changed"
    if not _of(machine.read_json(where, folder.parent / "frame.json"), place, claim, row):
        return "other"
    if not again:
        return None
    key = claims.digest("stood", {"runs": row["runs"], "records": row["records"]}, row["outcome"], str(where))
    if key not in _STOOD:
        version = _gadfly_version(deadline)
        kept = _stood_key(row, version)
        found = _kept_of(where).get(kept) if kept is not None else None
        if found != row["outcome"]:  # nothing kept, or another outcome: read again, never decided by what was kept
            found, why = reread(where, folder, deadline)
            if found is None:
                return why
            if kept is not None:
                _keep_stood(where, kept, found)
        _STOOD[key] = found
    return None if _STOOD[key] == row["outcome"] else "outcome"


def _stood_key(row: dict, version: Optional[tuple]) -> Optional[str]:
    """What an outcome read again is kept by: the run's folder, the digest of its records whole, and the version of
    the Gadfly that read them; none where there is no version, so nothing is kept or taken."""
    return None if version is None else claims.digest("stood-kept", row["runs"], row["records"], list(version))


def _kept_of(where: Path) -> dict:
    """The outcomes stood.json keeps, once a process, only where the watch vouches for its bytes as a hook's own
    write; none where another hand wrote it, the watch is broken, or no watch records it."""
    if where not in _KEPT:
        held: dict = {}
        try:
            raw = machine.mine(where, machine.STOOD, machine.RECORD_BYTES)
            if watch.own(where, machine.STOOD, raw, strict=True):
                found = claims.strict(raw.decode("utf-8"))
                held = found if isinstance(found, dict) else {}
        except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
            held = {}
        _KEPT[where] = {k: v for k, v in held.items() if isinstance(v, str) and v in machine.OUTCOMES}
    return _KEPT[where]


def _keep_stood(where: Path, key: str, found: str) -> None:
    """The outcome Gadfly gave from a reading's records, kept by them and its version as the hook's own write, the
    newest STOOD_KEEP, beside what another process kept meanwhile; let go where the watch's lock cannot be had, so the
    next process reads it again."""
    merged: dict = {}

    def write() -> None:  # under the watch's lock: what stood.json holds now, read again, with this one added
        _KEPT.pop(where, None)
        held = {k: v for k, v in _kept_of(where).items() if k != key}
        merged.update(list({**held, key: found}.items())[-STOOD_KEEP:])
        machine.keep_json(where / machine.STOOD, merged)

    if watch.kept(where, (machine.STOOD,), write, optional=True):
        _KEPT[where] = merged


def _gadfly_version(deadline: float) -> Optional[tuple]:
    """The installed Gadfly's version, asked once a process, as the floor's check asks it; None where there is none."""
    program = shutil.which("gadfly")
    if program is None or _too_old(program, deadline) is not None:
        return None
    try:
        return _VERSIONS.get((program, Path(program).stat().st_mtime))
    except OSError:
        return _VERSIONS.get((program, None))


def reread(where: Path, folder: Path, deadline: float) -> tuple[Optional[str], Optional[str]]:
    """The outcome the fixed rules give from a reading's kept records alone, with no call, or which part of the rule
    they fail, as `stands` says it: Gadfly's own gate, given the frame as its own successor and no battery, reads
    whether its runs were firm and their category, and its report reads the latest run's levels. The rules are read
    for the frame kept beside them, as they were when it was asked."""
    path = folder.parent / "frame.json"
    runs = sorted((int(each.stem), each) for each in folder.glob("*.jsonl") if each.stem.isdigit())
    if not runs:
        return None, "empty"
    gated, _, _ = _gadfly(["gate", str(path), str(path), "--runs", str(folder), "--json"], deadline)
    if gated is None:
        return None, "gadfly"
    reported, _, _ = _gadfly(["report", str(path), str(runs[-1][1]), "--json"], deadline)
    if reported is None:
        return None, "gadfly"
    said = {"firm": gated.get("firm"), "category": gated.get("category"), "findings": reported.get("findings")}
    asked = machine.read_json(where, path)
    found = verdict(said, asked)[0]
    answered = {trial for trial, level in _levels(said).items() if level in LABELS}
    missing = [trial for trial in (asked_trials(asked) if found == "rests" else ["baseline"]) if trial not in answered]
    return (None, "short") if missing else (found, None)


def asked_trials(asked: dict) -> list:
    """The trials a frame asks, by Gadfly's names for them: each one a reading that rests must have an answer to."""
    said = asked.get("interventions") or {}
    found = ["baseline", *(["repeat"] if said.get("repeat") else []), *(["ablation"] if said.get("ablation") else [])]
    return found + (["input-inversion"] if said.get("inputInversion") else [])


def _runs(where: Path, runs: str) -> Optional[Path]:
    """The runs a row names, where they are a run's own: runs/<folder>/runs or runs-again, in the machine folder."""
    return _inside(where, runs) if re.fullmatch(rf"{RUNS}/[A-Za-z0-9-]{{1,64}}/runs(?:-again)?", runs) else None


def _inside(where: Path, runs: str) -> Optional[Path]:
    """The folder a row names, where it lies in the machine folder: a path from it, step by step, with no link."""
    steps = runs.split("/")
    if runs.startswith("/") or any(step in ("", ".", "..") for step in steps):
        return None
    path = where
    for step in steps:
        path = path / step
        if host.is_link(path):
            return None
    try:
        inside = host.under(path.resolve(), where.resolve()) and not host.same(path.resolve(), where.resolve())
    except OSError:
        return None
    return path if inside and path.is_dir() else None


def _of(asked, place: str, claim: dict, row: dict) -> bool:
    """Whether a kept frame is a reading of this claim at this place against the step, the tree and the sides the row
    names, its last account lying at that tree, read in one turn by the reader chosen now: the account
    against the claim, no maker between. A reading another reader made is no judgment of this one's."""
    if not isinstance(asked, dict):
        return False
    cid = claims.row_id(place, claim)
    spans = [span for span in (asked.get("body") or {}).get("spans") or [] if isinstance(span, dict)]
    accounts = [span for span in spans if span.get("kind") in ("standing", "account")]  # its last at the row's tree
    last = ((accounts[-1].get("source") or {}).get("from") or "").split("..")[-1] if accounts else row["tree"]
    battery = asked.get("battery") if isinstance(asked.get("battery"), dict) else {}
    return (
        asked.get("name") == reading_name(cid, row["step"], row["tree"], row["sides"])
        and last == row["tree"]
        and asked.get("inputs") == [{"id": "claim", "text": question(read_words(claim), claim.get("meaning") or [])}]
        and asked.get("relation") == words.TURN_RELATION
        and "maker" not in battery
        and battery == turn_reader()
    )


# The call to Gadfly.


def firm(
    where: Path, asked: dict, battery: str, tokens: int, deadline: float
) -> tuple[Optional[dict], Optional[str], Optional[Path]]:
    """A frame asked until firm, in a folder of its own: what Gadfly said, or why it was not read, and the folder
    its records were kept in."""
    _, why = chosen()
    if why is not None:
        return None, why, None
    found = screen.secret_in(*_strings(asked))
    if found:
        return None, words.secret(found), None
    folder = _folder(where)
    machine.keep_json(folder / "frame.json", asked)
    return _firm(where, folder, folder / "frame.json", battery, tokens, deadline)


def _firm(
    where: Path, folder: Path, path: Path, battery: str, tokens: int, deadline: float
) -> tuple[Optional[dict], Optional[str], Path]:
    def asked(runs: Path) -> tuple:
        machine.folders(runs)
        return _gadfly(
            [
                "firm",
                str(path),
                "--runs",
                str(runs),
                "--battery",
                battery,
                "--calls",
                "auto",
                "--output-tokens",
                str(tokens),
                "--withhold",
                str(_withhold(where)),
                "--parallel",
                str(PARALLEL),
                "--json",
            ],
            deadline,
        )

    runs = folder / "runs"
    said, why, refused = asked(runs)
    if refused and deadline - time.monotonic() > AGAIN_AFTER + 60:  # into a new folder: a kept run counts as made
        time.sleep(AGAIN_AFTER)
        runs = folder / "runs-again"
        said, why, refused = asked(runs)
        why = words.ROUTER_REFUSED if refused else why
    return said, why, runs


def _gadfly(args: list, deadline: float) -> tuple[Optional[dict], Optional[str], bool]:
    """One Gadfly command and what it said as JSON; or None, why, and whether the router refused every call for
    now. Never a verdict from a run that did not end well: only exit 0 is read."""
    program = shutil.which("gadfly")
    if program is None:
        return None, words.NO_GADFLY, False
    old = _too_old(program, deadline)
    if old is not None:
        return None, old, False
    left = min(GADFLY_SECONDS, deadline - time.monotonic())
    if left <= 1:
        return None, words.NO_TIME, False
    heard: list = []  # its own error output, kept in the tool's log during a run
    with running.records(_records_of(args)):  # its records counted for the band as they grow
        code, out = work.ask([program, *args], ROOT, left, errors=heard)
    log = running.heard(args[0] if args else "", code, heard)
    if code is None:
        return None, running.stopped_why() if running.halted() else words.GADFLY_LATE, False
    try:
        said = json.loads(out.decode("utf-8", "replace"))
    except ValueError:
        said = None
    if code != 0 or not isinstance(said, dict):
        return None, words.gadfly_failed(code, heard, log), code == 1 and _refused_for_now(said)
    return said, None, False


def _records_of(args: list) -> Optional[Path]:
    """Where a Gadfly command that makes calls keeps its records: `firm` in its folder of runs; None for a command
    that makes none."""
    flag = "--runs" if args[:1] == ["firm"] else None
    return Path(args[args.index(flag) + 1]) if flag in args and args.index(flag) + 1 < len(args) else None


def _too_old(program: str, deadline: float) -> Optional[str]:
    """Why this gadfly may not read: older than the floor, or giving no version; None where it may."""
    try:
        key = (program, Path(program).stat().st_mtime)
    except OSError:
        key = (program, None)
    if key not in _VERSIONS:
        code, out = work.ask(
            [program, "--version"], ROOT, max(1.0, min(15.0, deadline - time.monotonic())), stoppable=False
        )  # no call to a model: never stopped, so a switch off never leaves it without a version
        found = VERSION.search(out.decode("utf-8", "replace")) if code == 0 else None
        _VERSIONS[key] = tuple(map(int, found.groups())) if found else None
    version = _VERSIONS[key]
    if version is None:
        return words.GADFLY_NO_VERSION
    return None if version >= FLOOR else words.gadfly_old(version, FLOOR)


def _refused_for_now(said) -> bool:
    openings = said.get("openings") if isinstance(said, dict) else None
    return isinstance(openings, dict) and bool(openings) and all(REFUSED_FOR_NOW.fullmatch(str(k)) for k in openings)


def _withhold(where: Path) -> Path:
    path = where / WITHHOLD
    machine.keep_json(path, screen.withheld())
    return path


def _folder(where: Path) -> Path:
    return machine.folders(where / RUNS / uuid.uuid4().hex)


def _strings(value) -> list:
    """Every string a frame holds, keys and values, each read as it is sent."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for key, each in value.items() for text in [key, *_strings(each)]]
    if isinstance(value, list):
        return [text for each in value for text in _strings(each)]
    return []
