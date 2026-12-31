"""The machine folder: whose word it is, the switch, the proposals, the kept readings, the log, the band's line and
the watch.

One folder a project, under the account's home, never in a repository. approved.json and the switch are copies of the
person's word, which the band keeps in the host's own store: written by the person's own hand (approve and
set_switch, through hooks/hand.sh), and put back by the band's look where another hand wrote them. Proposals are
written only by `propose`; the hooks write the rest, each write recorded. What the tool decides by is hashed around
every call, so a change made during one is told, whoever made it. No write goes through a folder that is a link.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
from contextlib import contextmanager, suppress
from pathlib import Path
from typing import Iterator, Optional

from frameloop import approval, claims, host

TESTS = Path(__file__).resolve().parent.parent / "tests"
PIN = "FRAME_LOOP_TESTS_HOME"
SUITE_MARK = ".made-by-the-suite"  # tests/pinned_home.py writes it in each home it makes
# The form of the records kept on this machine. A release that changes the shape of the watch or of a session's file
# raises it, and its records then lie under a root of their own, so no two formats share a folder.
FORMAT = 1


def root_of(form: int) -> tuple:
    """The root a format's records lie under: format 1, as released, keeps its own; each later one has one of its
    own. Neither is the older releases' ~/.frame/claude, whose switch and log mean other things."""
    return (".frame", "loop", "claude" if form == 1 else f"claude-{form}")


MACHINE = root_of(FORMAT)
SWITCH, FILTERS, READINGS = "switch", "filters", "readings.jsonl"
REVIEWER = "reviewer"  # the model the person named to review, by check, or none: the session's own
LEFT_OPEN = "left-open"  # the steps the person left open when the picker asked, each as it stood then (settle.mark)
LENSES = "lenses"  # the lenses the person ticked, by plan, and where the next plan starts (lens.Ticks)
READINGS_DIR = "readings"  # a finished plan's readings live under readings/<its digest>.jsonl
RETIRED = "retired"  # each retired plan's ticks, out of approved.json, by its file's name; the check never reads it
LOG, WATCH, LOCK = "log.jsonl", "watch.json", "watch.lock"
JOURNAL = "approval-journal.json"  # an approval's writes, until the watch records its hand at the end
SWITCH_TEXT = {True: "on\n", False: "off\n"}
LAST = "holds.json"  # the last result of each hold and contract check that did not hold, by its key
SNAPSHOTS = "snapshots"  # the newest commit of the chain of the hooks' snapshots, in the tool's own store
INDEX = "index"  # the tool's own git index between snapshots, read only where the watch vouches for its bytes
STARTS = "starts.json"  # the commit of the chain at which each of the person's claims was first found ticked
PROPOSALS, LIVE, SESSIONS = "proposals", "live", "sessions"
REVIEWS = "reviews"  # each finished step's review, by the step's address, a plan's own under its digest
HISTORY = "recoil-v1.json"  # the newest outcomes for Crossings, by ids and labels: another shape takes another name
ADDRESSES = "addresses.json"  # each done's address by the release before and this one, by the inputs that made them
ATTEMPTS = "attempts.json"  # each time a lens's own reviewer was asked once at a step (`once`)
FINISHED = "finished.json"  # each finished plan the frame still holds, as it stood when it finished (`finish`)
REPLACED = "replaced.json"  # each step a plan laid out again left out, with the steps that took its place (`wider`)
SESSION_PROJECTS = 8  # the projects a session's record keeps, latest last
ADDRESSES_KEEP = 4096  # the address pairs addresses.json keeps, newest last
WATCHED = (
    *(approval.FILE, SWITCH, FILTERS, REVIEWER, LENSES, LEFT_OPEN, ATTEMPTS),
    *(READINGS, LOG, LAST, SNAPSHOTS, STARTS, FINISHED, REPLACED),
)
OUTCOMES = ("rests", "gap", "silent", "doubt", "unread")
RISES = ("failed", "late", "unstarted", "spent", "unknown")  # results that keep a check's place open until it holds
LENS_BYTES = 64 << 10  # past what the plans of a full frame could tick
LOG_BYTES, LOG_TAIL = 4 << 20, 1 << 20  # the log is trimmed past the first, to its rows in the second
RECORD_BYTES = 64 << 20  # a record of the machine folder is read up to this, and holds nothing past it
LOCK_SECONDS = 2  # what a hook waits for the watch's lock, well inside the shortest limit hooks/hooks.json gives
PATIENT_SECONDS = 60  # what a check behind the prompt waits for it in all, as no one waits for that check
# run.sh sets this in each hook's environment, so its children have it too. It is no setting: only the person's
# own hand reads it, to refuse to write ticks or the switch from inside a hook.
IN_HOOK = "FRAME_LOOP_IN_HOOK"
WINDOWS_NAMES = {
    "con",
    "prn",
    "aux",
    "nul",
    "clock$",
    *(f"com{n}" for n in range(1, 10)),
    *(f"lpt{n}" for n in range(1, 10)),
}
_RESTRICTED: set[str] = set()  # machine folders this process has already kept to the Windows account
_PROJECTS: dict[Path, Path] = {}  # each machine folder this process has been told the project of
_ADOPTED: dict[Path, dict[str, str]] = {}  # records an older watch left, by their state, until a hook writes them


def home() -> Path:
    """The account's home, from the account database and never from HOME. The pin moves it for this repository's
    own tests alone: only to a home the suite made, a folder named home-* inside tests/.work, reached through no
    link and marked by the suite, so a variable a project's settings set, naming any other folder, is never
    followed."""
    pinned = os.environ.get(PIN)
    if pinned and _made_by_the_suite(Path(pinned)):
        return Path(pinned)
    return host.home()


def _made_by_the_suite(pinned: Path) -> bool:
    if not pinned.is_absolute() or not host.same(pinned.resolve(), pinned) or not pinned.name.startswith("home-"):
        return False
    mark = pinned / SUITE_MARK
    return host.under(pinned, TESTS / ".work") and pinned.is_dir() and mark.is_file() and not host.is_link(mark)


def folder(project: Path) -> Path:
    """The project's folder on this machine: its folder's name cut to [a-z0-9-], and a digest of its path."""
    name = re.sub(r"[^a-z0-9-]+", "-", project.name.lower()).strip("-") or "project"
    digest = hashlib.sha256(host.path_key(project.resolve()).encode("utf-8")).hexdigest()[:16]
    return home().joinpath(*MACHINE, f"{name}-{digest}")


def plan_folder(plan: str) -> str:
    """The folder a plan's records live under, by a digest of the plan; "" for the joined plan, whose records keep
    the flat names."""
    return "" if plan == "" else claims.digest("plan", plan)[:16]


def held_by(project: Path) -> bool:
    """Whether the project holds its own machine folder, as a repository at the home does: the person's ticks
    there could then arrive by a pull, so no such project is taken."""
    held = project.resolve()
    return any(host.same(held, above) for above in folder(project).resolve().parents)


def inside(cwd: str) -> bool:
    """Whether a folder lies in the tool's own machine folders, where a review runs and no hook has anything to do."""
    try:
        here, machines = Path(cwd).resolve(), home().joinpath(*MACHINE).resolve()
    except (OSError, ValueError):
        return False
    return host.under(here, machines)


def keep_json(path: Path, data) -> None:
    """Keeps a JSON file of the hooks' own whole, as every file here is written."""
    write_whole(path, json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def read_json(where: Path, path: Path, limit: int = RECORD_BYTES):
    """A JSON file kept in the machine folder, read as every record here is: a plain file inside the folder, within
    its bound, naming no key twice; None where it is missing, torn, outside the folder or not so."""
    try:
        return claims.strict(mine(where, path.relative_to(where).as_posix(), limit).decode("utf-8"))
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return None


# The person's own hand. The band calls these through hooks/hand.sh, as `python3 -m frameloop` does; a hook never does.


def approve(where: Path, digests: list[str], sets: Optional[dict] = None) -> None:
    """Adds what the person ticked to what they ticked before; each set given, a place's claims and holds as they
    ticked them, stands for that place from now on. The watch records the write as the person's own hand's."""
    from frameloop import watch  # it reads this module's files, so it is reached only when asked

    def write():
        held = approval.read(where)
        ticks = approval.ordered(held, set(), digests)
        write_whole(where / approval.FILE, approval.text_of(ticks, {**held.sets, **(sets or {})}))
        return watch.Wrote(None, [approval.FILE], list(digests), sets)

    watch.hand(where, write)


def set_switch(where: Path, on: bool, strict: bool = False, given: Optional[float] = None) -> None:
    """The check switched by the person's own hand; `given`, when they gave an answer that has waited since."""
    from frameloop import watch

    def write():
        write_whole(where / SWITCH, SWITCH_TEXT[on])
        return watch.Wrote(None, [SWITCH], switch=on)

    watch.hand(where, write, strict=strict, answer=SWITCH, given=given)


def set_filters(where: Path, on: bool, strict: bool = False, given: Optional[float] = None) -> None:
    """The person's trust in the project's Git filters, written only by their own hand; `given` as for the switch."""
    from frameloop import watch

    def write():
        write_whole(where / FILTERS, SWITCH_TEXT[on])
        return watch.Wrote(None, [FILTERS], filters=on)

    watch.hand(where, write, strict=strict, answer=FILTERS, given=given)


def set_reviewer(
    where: Path, named, strict: bool = False, given: Optional[float] = None, name: Optional[str] = None, terms=None
) -> None:
    """The model the person named to review (router.Named), or None for the session's own, written only by their own
    hand; `given` as for the switch. With `name`, a lens's, who reviews that lens alone, or router.AS_SCOPE for whoever
    reviews the rows, and `terms` (lens.Terms), how that lens's own is asked; each other choice stands as it is."""
    from frameloop import router, watch

    def write():
        choices, asked = arranged(where)  # read in the lock's hold: no choice made meanwhile goes
        held = {**choices, name or router.ROLE: named}
        rows = held.pop(router.ROLE)
        lenses = {each: said for each, said in held.items() if said != router.AS_SCOPE}
        kept = {each: said.kept() for each, said in {**asked, **({name: terms} if name else {})}.items() if said}
        write_whole(where / REVIEWER, router.written(rows, lenses, kept))
        return watch.Wrote(None, [REVIEWER])

    watch.hand(where, write, strict=strict, answer=REVIEWER, given=given, of=name)


def arranged(where: Path) -> tuple[dict, dict]:
    """Who the person named to review (router.Named), by check, as `router.choices` gives them, and how each lens's own
    is asked (lens.Terms), in one read as each review is asked, so what they choose counts from the next review in any
    plan: only where the file holds the very bytes their own hand left there. The default alone where they named none,
    or another hand wrote the file."""
    from frameloop import lens, router

    try:
        raw = mine(where, REVIEWER, 4096)
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        raw = b""
    raw = raw if vouched(where, REVIEWER, raw, fresh=True) else b""
    return router.choices(raw), lens.terms(raw)


def reviewers(where: Path) -> dict:
    """Who the person named to review alone, by check."""
    return arranged(where)[0]


def reviewer(where: Path):
    """The model the person named to review the plan's rows (router.Named), None for the session's own."""
    from frameloop import router

    return reviewers(where)[router.ROLE]


def set_lenses(where: Path, plan: str, names: tuple, plans) -> None:
    """The lenses the person ticked for a plan, written only by their own hand as they approve it, and where the next
    plan starts: a tick for the documents is that plan's alone. The ticks of each plan not among `plans`, those open
    now, leave. Nothing is written where they stand so already, so with Scope alone and never another there is no
    file."""
    from frameloop import lens, watch

    held, last = lenses(where), tuple(name for name in names if name != lens.DOCUMENTS)
    kept = {each: ticked for each, ticked in held.plans.items() if each in plans}
    if (held.last, held.plans.get(plan, lens.START)) == (last, names):
        return

    def write():
        write_whole(where / LENSES, lens.written(lens.Ticks(last, {**kept, plan: names}, lenses(where).documents)))
        return watch.Wrote(None, [LENSES])

    watch.hand(where, write, strict=True)


def set_documents(where: Path, on: bool, strict: bool = False, given: Optional[float] = None) -> None:
    """Whether each new plan starts with the documents ticked, written only by the person's own hand; `given` as for
    the switch. No plan's own ticks move."""
    from frameloop import lens, watch

    def write():
        write_whole(where / LENSES, lens.written(lenses(where)._replace(documents=on)))
        return watch.Wrote(None, [LENSES])

    watch.hand(where, write, strict=strict, answer=LENSES, given=given, of=lens.DOCUMENTS)


def lenses(where: Path):
    """The lenses the person ticked (lens.Ticks), only where the file holds the very bytes their own hand left there:
    with none, or one another hand wrote, Scope alone."""
    from frameloop import lens

    try:
        raw = mine(where, LENSES, LENS_BYTES)
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return lens.Ticks()
    return lens.read(raw) if vouched(where, LENSES, raw, fresh=True) else lens.Ticks()


def set_left_open(where: Path, marks: dict, plans) -> None:
    """The steps the person left open when the picker asked about them, `marks` each step's digest as it stood by its
    plan, written only by their own hand. Those of a plan not among `plans`, the ones open now, leave."""
    from frameloop import watch

    held = left_open(where)
    kept = {plan: {**held.get(plan, {}), **marks.get(plan, {})} for plan in sorted(plans) if plan in {**held, **marks}}
    if kept == held:
        return

    def write():
        write_whole(where / LEFT_OPEN, json.dumps(kept, sort_keys=True) + "\n")
        return watch.Wrote(None, [LEFT_OPEN])

    watch.hand(where, write, strict=True)


def left_open(where: Path) -> dict:
    """The steps the person left open, by plan and step id the digest of how each stood then, only where the file holds
    the very bytes their own hand left there."""
    try:
        raw = mine(where, LEFT_OPEN, RECORD_BYTES)
        held = claims.strict(raw.decode("utf-8")) if vouched(where, LEFT_OPEN, raw, fresh=True) else {}
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return {}
    return held if isinstance(held, dict) and all(isinstance(each, dict) for each in held.values()) else {}


def copies(where: Path) -> dict:
    """approved.json and the switch by their text as they stand, the copies of the person's word the hooks read: None
    where a file is absent, and "" where it is no plain file inside the machine folder, past its bound or not text,
    which is never the word."""
    found = {}
    for name in (approval.FILE, SWITCH):
        try:
            found[name] = mine(where, name, approval.TICKS_BYTES).decode("utf-8")
        except FileNotFoundError:
            found[name] = None
        except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
            found[name] = ""
    return found


def reading_on(where: Path) -> bool:
    """The switch: the check is on only where the person said so; absent or unclear, it is off."""
    return switch_read(where)[0]


def switch_read(where: Path) -> tuple[bool, Optional[str]]:
    """The switch, and "unreadable" where it is there and cannot be read; absent, it is off with no fault, and so
    it is where it is no plain file inside the machine folder."""
    try:
        return mine(where, SWITCH, 64).decode("utf-8").strip() == "on", None
    except FileNotFoundError:
        return False, None
    except (claims.NotPlain, claims.TooLarge):
        return False, None
    except (OSError, ValueError):
        return False, "unreadable"


def filters_on(where: Path) -> bool:
    """Whether the person trusts configured Git filters in this project: only where the file says so and the watch
    took it from their own hand both, so a file another hand wrote is no trust. Absent or unclear, they are off."""
    from frameloop import watch

    return filters_written(where) and watch.trust(where).filters


def filters_answered(where: Path) -> bool:
    """Whether the person already said if Git filters may run here, so no plan asks again: their yes or their no."""
    return filters_refused(where) or filters_on(where)


def filters_refused(where: Path) -> bool:
    """Whether the person said that Git filters may not run here: only where the file holds the no their own hand
    wrote, so one another hand wrote silences nothing."""
    from frameloop import watch

    return _filters_text(where) == "off" and watch.own(where, FILTERS, strict=True)


def filters_written(where: Path) -> bool:
    """The filter trust as its file says, whoever wrote it: absent or unclear, off."""
    return _filters_text(where) == "on"


def _filters_text(where: Path) -> str:
    try:
        return mine(where, FILTERS, 64).decode("utf-8").strip()
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return ""


def mine(where: Path, name: str, limit: int) -> bytes:
    """A file of the machine folder, read only where it is a plain file there, reached from the home through no
    link, and no larger than `limit`: a link, or a folder that leads out of the machine folder, counts as none."""
    return claims.plain_bytes(home_of(where), where / name, limit)


def home_of(where: Path) -> Path:
    """The home a machine folder lies in: three folders above it, as MACHINE has it."""
    return where.parents[len(MACHINE)]


def digests(where: Path) -> dict:
    """The digest of approved.json and of the switch as each stands: none where it is absent, "unplain" where it is
    no plain file inside the machine folder or past its bound."""
    found = {}
    for name in (approval.FILE, SWITCH):
        try:
            found[name] = hashlib.sha256(mine(where, name, approval.TICKS_BYTES)).hexdigest()
        except FileNotFoundError:
            found[name] = None
        except (OSError, claims.NotPlain, claims.TooLarge):
            found[name] = "unplain"
    return found


def mine_faults(where: Path) -> list[tuple[str, str]]:
    """Each file of the machine folder that is there and is no plain file inside it, with what it is instead."""
    found = []
    for name in (approval.FILE, SWITCH, FILTERS, REVIEWER, LENSES, LEFT_OPEN, READINGS, LAST, LOG, WATCH):
        try:
            kind = claims.plain_kind(home_of(where), where / name)
        except OSError:
            continue
        if kind is not None:
            found.append((name, kind))
    return found


def vouched(where: Path, name: str, raw: bytes, fresh: bool = False) -> bool:
    """Whether a record's bytes are those a hook's own write left. A watch from before this record's bytes were kept
    takes a record it saw unchanged as the hooks' own, without a write in a read; a broken watch or bytes another
    hand wrote are none of the hooks'."""
    from frameloop import watch

    if fresh:
        held, how = watch._read(where)
        own = how == "ok" and held.get(watch.CONTENT, {}).get(name) == hashlib.sha256(raw).hexdigest()
    else:
        own = watch.own(where, name, raw, strict=True)
    if own:
        return True
    adopted = _ADOPTED[where] if where in _ADOPTED else _adoptable(where)
    return name in adopted and adopted[name] == _digest(where / name)


def _vouched_record(name: str) -> bool:
    """A record read only where the watch keeps its bytes: once the watch keeps one, it is past the upgrade. The other
    records whose bytes it keeps, a review, the index or the addresses, tell nothing of it."""
    return name in (READINGS, LAST, SNAPSHOTS) or name.startswith((f"{READINGS_DIR}/", f"../{SESSIONS}/"))


def _adoptable(where: Path) -> dict[str, str]:
    """The records a watch from before their bytes were kept saw as they stand, once: none from a watch that already
    keeps a session file, nor from one begun since (`watch._empty`), as after the old one was deleted, so a record
    another hand writes after the upgrade is never taken as old. A machine folder
    copied whole keeps every machine file's kind and size but none of their entries, so its records move together."""
    from frameloop import watch

    try:
        held, how = watch._read(where)
        content = held.get(watch.CONTENT, {}) if held is not None else {}
        upgraded = any(_vouched_record(name) for name in content)
        if how != "ok" or upgraded:
            return {}
        recorded = {name: state for name, state in held["files"].items() if watch._bytes_kept(name)}
        if recorded:
            found = {
                name: state
                for name, state in recorded.items()
                if name not in content and _digest(where / name) == state
            }
            if found or not _copied(where, held["files"]):
                return found
            return {name: _digest(where / name) for name in recorded if name not in content and _digest(where / name)}
        names = [name for name in (READINGS, LAST, SNAPSHOTS) if name not in content]
        return {name: _digest(where / name) for name in names if os.path.lexists(where / name)}
    except (OSError, ValueError):
        return {}


def _copied(where: Path, files: dict[str, str]) -> bool:
    """Whether every machine file the watch names is still a file of its recorded kind and size, but at another entry:
    the shape of a machine folder copied whole, never of selected tool records written by another hand."""
    machine_files = {name: state for name, state in files.items() if not name.startswith(".frame/")}
    if not machine_files:
        return False
    for name, state in machine_files.items():
        now = _digest(where / name)
        before, after = state.split(":"), (now or "").split(":")
        if len(before) < 3 or len(after) < 3 or before[:1] + before[2:3] != after[:1] + after[2:3]:
            return False
        if before[1] == after[1]:
            return False
    return True


class _AdoptionChanged(Exception):
    """A record an older watch left changed before the next hook write could record its bytes."""


def _vouched_rows(where: Path, name: str) -> list[dict]:
    """The rows of a record whose bytes a hook's own write left; a foreign or torn record holds none."""
    try:
        raw = mine(where, name, RECORD_BYTES)
        if not vouched(where, name, raw):
            return []
        return [row for row in map(_row, raw.decode("utf-8").split("\n")) if row is not None]
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return []


def readings(where: Path, plans=None) -> list[dict]:
    """The readings an older release kept, in their form; whether one counts is `steps`'s to say. With no plans given,
    the joined plan's flat readings alone; with plans, the flat ones where "" is among them and each named plan's own
    readings/<digest>.jsonl."""
    if plans is None:
        return [row for row in _vouched_rows(where, READINGS) if is_reading(row)]
    found = [row for row in _vouched_rows(where, READINGS) if is_reading(row)] if "" in plans else []
    for plan in sorted({each for each in plans if each}):
        name = f"{READINGS_DIR}/{plan_folder(plan)}.jsonl"
        found += [row for row in _vouched_rows(where, name) if is_reading(row)]
    return found


def _unknown_lasts(where: Path) -> dict:
    """Every ticked check of the project this process was last told this machine folder belongs to, unknown: what a
    foreign holds.json supplies, so no check it left out counts as held."""
    project = _PROJECTS.get(where) or _project_at(where)
    if project is None:
        return {}
    from frameloop import hold, watch

    tree = claims.load(project)
    trust = watch.trust(where, take=False)
    return {
        key: {"place": place, "kind": kind, "name": thing["words"], "result": "unknown"}
        for place, kind, thing, key in hold.applying(tree, trust.sets)
        if approval.hold_is_persons(trust.ticks, place, thing)
    }


def _project_at(where: Path) -> Optional[Path]:
    """The project whose machine folder this is, from the folder the command runs in or a session file's absolute
    paths: each is kept only where its own hash names `where`, so a session file can name no other folder here."""
    seen = [Path.cwd()]
    sessions = home().joinpath(*MACHINE, SESSIONS)
    try:
        paths = sorted(sessions.glob("*.json")) if sessions.is_dir() and not sessions.is_symlink() else []
    except OSError:
        paths = []
    for path in paths:
        try:
            held = claims.strict(claims.plain_bytes(home(), path, 1 << 16).decode("utf-8"))
        except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
            continue
        if not isinstance(held, dict):
            continue
        projects = held.get("projects") if isinstance(held.get("projects"), list) else []
        seen += [
            Path(each)
            for each in [*projects, held.get("started")]
            if isinstance(each, str) and Path(each).is_absolute()
        ]
    for each in seen:
        try:
            if folder(each) == where:
                return each.resolve()
        except (OSError, ValueError):
            continue
    return None


def lasts(where: Path) -> dict:
    """The holds and contract checks whose last result was no pass, by key: their place, kind, name and result."""
    try:
        raw = mine(where, LAST, RECORD_BYTES)
        if not vouched(where, LAST, raw):
            return _unknown_lasts(where)
        held = claims.strict(raw.decode("utf-8"))
    except (OSError, ValueError, KeyError, RecursionError, claims.NotPlain, claims.TooLarge):
        return {}
    if not isinstance(held, dict):
        return {}
    return {
        key: each
        for key, each in held.items()
        if isinstance(each, dict)
        and isinstance(each.get("place"), str)
        and each.get("kind") in ("command", "path", "contract")
        and isinstance(each.get("name"), str)
        and each.get("result") in RISES
    }


def starts(where: Path) -> dict:
    """The commit of the chain at which each of the person's claims was first found ticked, by the claim's id."""
    held = read_json(where, where / STARTS)
    return {cid: commit for cid, commit in held.items() if isinstance(commit, str)} if isinstance(held, dict) else {}


def keep_lasts(where: Path, held: dict) -> None:
    if held and all(isinstance(each, dict) and each.get("result") == "unknown" for each in held.values()):
        held = {**lasts(where), **held}  # a late foreign write: keep each path rule it left out unknown too
    write_whole(where / LAST, json.dumps(held, ensure_ascii=False, sort_keys=True, indent=1) + "\n")


def log(where: Path, row: dict) -> None:
    _append(where / LOG, row)


def logged(where: Path) -> list[dict]:
    return _rows(where, LOG)


UNKEPT = "unkept"  # a turn's end whose snapshot could not be recorded, by its row in the log


def ends_turn(row: dict, session: Optional[str] = None) -> bool:
    """Whether a log row marks where a turn's end began, of `session` where one is named: the row a turn's end logs as
    its work is committed, before it reads, or a turn's row with none before it, as an earlier release or a turn's
    end cut short logs it. What a new turn logs while the last one still reads then stays the new turn's own."""
    if session is not None and row.get("session") != session:
        return False
    return row.get("event") == "ended" or (row.get("event") == "turn" and not row.get("ended"))


def turn_start(rows: list, session: str) -> int:
    """Where the session's last turn's end began among `rows`, by index; -1 where none did. One whose snapshot no
    history holds ended nothing: what its turn declared is still to be read, at the next turn's end."""
    ends = (n for n, row in enumerate(rows) if ends_turn(row, session) and not row.get(UNKEPT))
    return max(ends, default=-1)


def tail(where: Path, limit: int = 0) -> list[dict]:
    """The log's last rows, read from its end up to `limit` bytes, LOG_TAIL where none is given, so what a hook reads
    of it stays bounded however long it has grown."""
    limit = limit or LOG_TAIL
    try:
        raw = claims.plain_bytes(home_of(where), where / LOG, limit + 1, last=True)  # one more, to know of more
    except (OSError, claims.NotPlain):
        return []
    text = raw[-limit:].decode("utf-8", "replace")
    lines = text.split("\n")[1:] if len(raw) > limit else text.split("\n")
    return [row for row in map(_row, lines) if row is not None]


def trim_log(where: Path) -> None:
    """Keeps the log within LOG_BYTES: past them, its last LOG_TAIL bytes of rows are written whole in its place."""
    try:
        if host.WINDOWS:
            size = (where / LOG).stat().st_size
        else:
            with host.open_folder(home_of(where), where) as folder:
                size = host.stat_at(folder, LOG).st_size
        if size <= LOG_BYTES:
            return
    except OSError:
        return
    rows = tail(where)
    write_whole(where / LOG, "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows))


def set_live(
    where: Path,
    session: str,
    line: str,
    tension: dict,
    at: float,
    anchor: Optional[dict] = None,
    flags: Optional[dict] = None,
    alert: Optional[str] = None,
    unapproved: Optional[dict] = None,
    parts: Optional[dict] = None,
    faults: Optional[list] = None,
    tasks: Optional[list] = None,
    checked: bool = False,
    asks: Optional[str] = None,
    keeps: Optional[str] = None,
    added: Optional[dict] = None,
) -> None:
    """The band's line for a session: the last sentence a hook said, the tension, what needs the person's eye counted
    (`flags`), the alert the band shows in their place, `checked` where a turn's end set it, files changed while a
    proposal waited with nothing of it approved (`unapproved`: its sentence, the count of files and the proposals), a
    plan's parts (`parts`: how many passed, of how many, and the pieces open), and when; and the watch's head as this
    session's events last left it, one of the anchors a watch removed or rewritten is found by. Written as the hooks'
    own write, which the watch records, so the band draws it only as `line` finds it recorded. What runs now in another
    process of this session's hooks is kept beside it while that process lives; any other is dropped."""
    from frameloop import watch  # it reads this module's files, so it is reached only when asked

    anchor = anchor if anchor is not None else live(where, session).get("watch")
    held = {
        "line": line,
        "tension": tension,
        "flags": flags or {},
        **({"alert": alert} if alert else {}),
        **({"checked": True} if alert and checked else {}),  # set by a turn's end: it stands until a prompt
        **({"unapproved": unapproved} if unapproved else {}),
        **({"parts": parts} if parts else {}),
        **({"faults": faults} if faults else {}),  # each standing fault's line, for /frame-loop while it stands
        **({"tasks": tasks} if tasks else {}),  # each open task of the person's, [number, words], for /frame-loop
        **({"added": added} if added else {}),  # what stands of the additions, `counted` and `rows`, for /frame-loop
        **({"asks": asks} if asks else {}),  # what the picker asks them by itself, the id of its proposal
        **({"keeps": keeps} if keeps else {}),  # the ask for a line in Crossings, this one event's alone
        "at": at,
        **({"watch": anchor} if isinstance(anchor, dict) else {}),
    }
    path = _live(where, session)

    def write() -> None:
        was = live(where, session)
        running, spent = was.get("now"), spent_of(was)
        write_whole(
            path,
            json.dumps(
                {
                    **held,
                    **({"now": running} if _elsewhere(running) else {}),
                    **({"reports": told} if (told := reports(where, session, was)) else {}),
                    **({"spent": spent} if any(spent.values()) else {}),
                }
            )
            + "\n",
        )

    watch.kept(where, (path.relative_to(where).as_posix(),), write)


def reports(where: Path, session: str, held: Optional[dict] = None) -> list[dict]:
    """What the session's checks ended with and the band has not drawn yet, the oldest first, each as `said`, the
    person's block or nothing where one had none to give, and `at`, when: kept in the live file, so a band that begins
    anew draws one that ended meanwhile. None of a live file another hand wrote."""
    from frameloop import watch

    found = (live(where, session) if held is None else held).get("reports")
    if not found or watch.drawn(where, _live(where, session)) is None:
        return []
    drawn_ = _mark_of(where, DRAWN, session).get("at")
    since = drawn_ if isinstance(drawn_, (int, float)) else 0
    return [
        {"said": each["said"], "at": each["at"]}
        for each in (found if isinstance(found, list) else [])
        if isinstance(each, dict) and isinstance(each.get("said"), str) and isinstance(each.get("at"), (int, float))
        if each["at"] > since
    ]


def add_report(where: Path, session: str, said: str) -> float:
    """A check of the session ended, and what the person is to read of it, put beside those not drawn yet: the hooks'
    own write, which the watch records, so the band draws no other. Gives when, by which it is told as drawn."""
    from frameloop import watch

    path, at = _live(where, session), time.time()

    def write() -> None:
        held = live(where, session)
        told = [*reports(where, session, held), {"said": said, "at": at}]
        write_whole(path, json.dumps({"line": "", "tension": {}, **held, "reports": told}) + "\n")

    watch.kept(where, (path.relative_to(where).as_posix(),), write)
    return at


def drawn(where: Path, session: str, at: float) -> bool:
    """Whether the band has drawn the report told at `at`."""
    found = _mark_of(where, DRAWN, session).get("at")
    return isinstance(found, (int, float)) and found >= at


def spent_of(held: dict) -> dict:
    """What the checks of a session have spent so far, as its live file keeps it: tokens where the records gave any,
    and model calls; naught for anything not in its form."""
    found = held.get("spent") if isinstance(held.get("spent"), dict) else {}
    return {key: found[key] if type(found.get(key)) is int and found[key] > 0 else 0 for key in ("tokens", "calls")}


def set_now(where: Path, session: str, now: Optional[dict], spent: Optional[dict] = None) -> bool:
    """What runs now, for the band, put into the session's live file beside its line, or taken out with None, with
    what a run that ended spent added to the session's own: the hooks' own write, which the watch records. A write
    the watch's lock refuses is let go, so none is ever left unrecorded, and so is one a link refuses; gives whether
    it was written."""
    from frameloop import watch

    path = _live(where, session)

    def write() -> None:
        held = {key: value for key, value in live(where, session).items() if key != "now"}
        theirs = live(where, session).get("now")  # of the check of an earlier turn, which reviews on
        held.setdefault("line", "")
        held.setdefault("tension", {})
        if spent:
            was = spent_of(held)
            held["spent"] = {key: was[key] + max(0, int(spent.get(key) or 0)) for key in was}
        shown = theirs if _elsewhere(theirs) and (now or {}).get("pid") != theirs["pid"] else now
        write_whole(path, json.dumps({**held, **({"now": shown} if shown is not None else {})}) + "\n")

    try:
        return watch.kept(where, (path.relative_to(where).as_posix(),), write, optional=True, seconds=LOCK_SECONDS)
    except OSError:  # a link on the way, as machine.Linked: the band's line is never worth a failed check
        return False


def _elsewhere(now) -> bool:
    """Whether what a live file says runs now runs in another process that still lives, within its hook's limit."""
    if not isinstance(now, dict) or type(now.get("pid")) is not int or now["pid"] == os.getpid() or now["pid"] <= 0:
        return False
    if not isinstance(now.get("until"), (int, float)) or now["until"] < time.time():
        return False
    try:
        if not host.alive(now["pid"]):
            return False
    except OSError:  # gone, or another account's, which no hook of this session is
        return False
    return True


def _session_held(session: str) -> dict:
    """The session's projects and start, only where the whole file's bytes are those a hook's own write left in a
    watch of one of the projects it names; none where another hand wrote it."""
    try:
        raw = claims.plain_bytes(home(), _session_file(session), 1 << 16)
        held = claims.strict(raw.decode("utf-8"))
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return {}
    if not isinstance(held, dict):
        return {}
    projects = held.get("projects") if isinstance(held.get("projects"), list) else []
    found = [*projects, held.get("started")]
    from frameloop import watch

    for each in found:
        try:
            if not isinstance(each, str) or not Path(each).is_absolute():
                continue
            where = folder(Path(each))
            if watch.own(where, _session_key(session), raw, strict=True):
                return held
        except (OSError, ValueError):
            continue
    return {}


def session_started(session: str) -> Optional[Path]:
    """The project a session started in, as its last start noted it; None where no start did."""
    found = _session_held(session).get("started")
    return Path(found) if isinstance(found, str) and Path(found).is_absolute() else None


def session_projects(session: str) -> list[Path]:
    """The projects a session has worked in, latest last: each is watched at every event of the session."""
    found = _session_held(session).get("projects")
    return (
        [Path(each) for each in found if isinstance(each, str) and Path(each).is_absolute()]
        if isinstance(found, list)
        else []
    )


def note_session(session: str, project: Path, started: bool = False, write_file: bool = True) -> None:
    """The project an event of the session worked in, noted latest; at its start, also as the one it started in. The
    file is a hook's own write, its bytes kept in the project's watch, so no later hand's file is read."""
    from frameloop import watch

    where = folder(project)
    _PROJECTS[where] = project
    if where not in _ADOPTED:
        _ADOPTED[where] = _adoptable(where)  # before this event's look takes another hand's write as its state
    if not write_file:
        return
    adopted = _ADOPTED.pop(where, {})
    if not os.path.lexists(where / WATCH):
        watch.look(where, project, "SessionStart", session)
    held, began = session_projects(session), session_started(session)
    began = project if started else began
    kept = [str(each) for each in held if each != project][-(SESSION_PROJECTS - 1) :] + [str(project)]
    text = json.dumps({"projects": kept, **({"started": str(began)} if began else {})}) + "\n"
    path = _session_file(session)

    def standing() -> Optional[bytes]:
        try:
            return claims.plain_bytes(home(), path, 1 << 16)
        except (OSError, claims.NotPlain, claims.TooLarge):
            return None

    def put_file() -> None:
        if standing() != text.encode("utf-8"):
            write_whole(path, text)

    def write() -> None:
        if any(_digest(where / name) != state for name, state in adopted.items()):
            raise _AdoptionChanged()
        put_file()

    adopted = {
        name: now
        for name, state in adopted.items()
        for now in [_digest(where / name)]
        if now == state or watch.own(where, name, strict=True)
    }
    raw = text.encode("utf-8")
    if not adopted and standing() == raw and watch.own(where, _session_key(session), raw, strict=True):
        return  # the file stands as this project's watch kept it: nothing to write, so no lock to wait on
    names = (_session_key(session), *adopted)
    try:
        watch.kept(where, names, write)
    except _AdoptionChanged:  # one old record moved meanwhile: record the session alone, and none as the hooks' own
        watch.kept(where, (_session_key(session),), put_file)


def _session_file(session: str) -> Path:
    plain = plain_name(session)
    return home().joinpath(*MACHINE, SESSIONS, f"{plain or claims.digest('session', session)[:32]}.json")


def _session_key(session: str) -> str:
    """The session file's name from a project's machine folder, which holds its hook-written bytes in the watch."""
    return f"../{SESSIONS}/{_session_file(session).name}"


def live(where: Path, session: str) -> dict:
    try:
        held = claims.strict(mine(where, f"{LIVE}/{_live(where, session).name}", RECORD_BYTES).decode("utf-8"))
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return {}
    return held if isinstance(held, dict) else {}


BEHIND = "behind"  # a session's turn's end whose check runs behind the prompt, while it is due or touches the work
DRAWN = "drawn"  # the newest report of a session's checks the band has drawn, by when it was told
WAITING = "waiting"  # a session's prompt that waits in its hook for that check to end
STOP = "stop"  # the person asked that check to stop, as their off does, before the switch is written
GIVE_WAY = "give-way"  # an OK, an answer or a message of the person's waits: a process's commands stop for it
BEHIND_GRACE = 20  # how long a check stands due before its run has begun, for its process to start


def _marked(where: Path, kind: str, session: str) -> Path:
    plain = plain_name(session)
    return where / kind / f"{plain or claims.digest('session', session)[:32]}.json"


def mark(where: Path, kind: str, session: str, pid: Optional[int] = None, at: Optional[float] = None) -> None:
    """A mark of the tool's own for a session: a check due or running behind the prompt (BEHIND), a prompt that
    waits for it (WAITING), or the newest report drawn (DRAWN), with the time, `at` where it is not now, and, where a
    process owns it, that process's id."""
    held = {"at": time.time() if at is None else at, **({"pid": pid} if pid else {})}
    write_whole(_marked(where, kind, session), json.dumps(held) + "\n")


def _mark_of(where: Path, kind: str, session: str) -> dict:
    """What a mark of the tool's own holds; nothing where there is none, or none in its form."""
    try:
        name = f"{kind}/{_marked(where, kind, session).name}"
        held = claims.strict(mine(where, name, 256).decode("utf-8"))
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return {}
    return held if isinstance(held, dict) else {}


def unmark(where: Path, kind: str, session: str) -> None:
    """The mark taken out, a file the tool named itself: nothing where there is none."""
    with suppress(FileNotFoundError):
        _marked(where, kind, session).unlink()


def marked(where: Path, kind: str, session: str, longest: float) -> bool:
    """Whether a session's mark stands: no older than `longest`, and its process alive, or, with none yet, no older
    than BEHIND_GRACE. A mark another hand wrote, or one left by a process that died, stands no longer than that."""
    held = _mark_of(where, kind, session)
    at = held.get("at")
    if not isinstance(at, (int, float)) or not 0 <= time.time() - at < longest:
        return False
    pid = held.get("pid")
    return host.alive(pid) if type(pid) is int and pid > 0 else time.time() - at < BEHIND_GRACE


def has_mark(where: Path, kind: str, session: str) -> bool:
    """Whether a session has a mark of this kind, one its process left as it died too."""
    return bool(_mark_of(where, kind, session))


def owner(where: Path, kind: str, session: str) -> Optional[int]:
    """The process a session's mark names; None where there is no mark, or none has taken it yet."""
    pid = _mark_of(where, kind, session).get("pid")
    return pid if type(pid) is int and pid > 0 else None


def left_behind(where: Path, kind: str, session: str) -> list[str]:
    """Each other session whose mark of this kind its process left as it died, or that never began: a session whose
    id names a file as written, as a host's ids do."""
    try:
        names = sorted(path.stem for path in (where / kind).iterdir() if path.suffix == ".json")
    except OSError:
        return []
    found = []
    for name in names:
        if name == plain_name(session) or plain_name(name) != name:
            continue
        try:
            held = claims.strict(mine(where, f"{kind}/{name}.json", 256).decode("utf-8"))
        except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
            continue
        at, pid = (held.get("at"), held.get("pid")) if isinstance(held, dict) else (None, None)
        if not isinstance(at, (int, float)):
            continue
        if not host.alive(pid) if type(pid) is int and pid > 0 else time.time() - at >= BEHIND_GRACE:
            found.append(name)
    return found


def _live(where: Path, session: str) -> Path:
    """The live file of a session, by its id where that is a plain name, else by a digest of it: no id can lead
    the file out of the folder."""
    plain = plain_name(session)
    return where / LIVE / f"{plain or claims.digest('session', session)[:32]}.json"


def plain_name(session: str) -> Optional[str]:
    """A session id that names a file as written, and on Windows one that no reserved device or other case collides
    with."""
    if re.fullmatch(r"[A-Za-z0-9_-]{1,128}", session) is None:
        return None
    if host.WINDOWS and (session != session.lower() or session.casefold() in WINDOWS_NAMES):
        return None
    return session


# The files of its folders the watch keeps: each proposal by its id, each review, the joined plan's flat and another
# plan's under its digest, each plan's own readings an older release kept, and each session's line.
WATCHED_NAMES = re.compile(
    rf"{PROPOSALS}/\d+\.json|(?:{REVIEWS}|{LIVE})/[^/]+\.json"
    rf"|{READINGS_DIR}/[0-9a-f]{{16}}\.jsonl|{REVIEWS}/[0-9a-f]{{16}}/[^/]+\.json"
)


def watched(name: str, plans=None) -> bool:
    """Whether the watch keeps a file of the machine folder, by its path from it, as _hashes finds them: the flat
    records, and each plan's own readings/<digest>.jsonl and reviews/<digest>/*.json. With plans given, a plan's own
    record is kept only while that plan is in the frame; the flat records are kept as the joined plan's."""
    joined = plans is None or "" in plans
    if not joined and (name == READINGS or re.fullmatch(rf"{REVIEWS}/[^/]+\.json", name) is not None):
        return False
    if name in WATCHED:
        return True
    if WATCHED_NAMES.fullmatch(name) is None:
        return False
    digest = _plan_digest(name)
    return plans is None or digest is None or digest in {plan_folder(plan) for plan in plans if plan}


def _plan_digest(name: str) -> Optional[str]:
    """The digest of the plan whose own records `name` holds, by its path from the machine folder; None for a flat
    record or any other file."""
    parts = name.split("/")
    if len(parts) == 2 and parts[0] == READINGS_DIR and re.fullmatch(r"[0-9a-f]{16}\.jsonl", parts[1]) is not None:
        return parts[1][:16]
    if len(parts) == 3 and parts[0] == REVIEWS and re.fullmatch(r"[0-9a-f]{16}", parts[1]) is not None:
        return parts[1]
    return None


def _hashes(where: Path, project: Path, plans=None) -> dict[str, str]:
    """The state of each file the watch keeps, by its path: the ticks, the switch, filter trust, the reviewer
    named, the lenses ticked, the attempts, the readings, the log, the last results, the snapshots and the starts
    (WATCHED); every proposal, review and live file; each other plan's own readings and reviews; and every frame file
    of the project. With plans given, only those plans' own records beside the flat ones; with none given, every own
    record on disk."""
    joined = plans is None or "" in plans
    found = {name: _digest(where / name) for name in WATCHED if name != READINGS or joined}
    folders = (PROPOSALS, LIVE, *((REVIEWS,) if joined else ()))
    for folder in folders:
        held = sorted((where / folder).glob("*.json"))
        found.update({f"{folder}/{path.name}": _digest(path) for path in held if watched(f"{folder}/{path.name}")})
    wanted = None if plans is None else {plan_folder(plan) for plan in plans if plan}
    readings_dir = where / READINGS_DIR
    readings = (
        sorted(readings_dir.glob("*.jsonl"))
        if wanted is None and readings_dir.is_dir() and not readings_dir.is_symlink()
        else [readings_dir / f"{each}.jsonl" for each in sorted(wanted or ())]
    )
    for path in readings:
        name = f"{READINGS_DIR}/{path.name}"
        if watched(name, plans):
            found[name] = _digest(path)
    own = where / REVIEWS
    for folder in sorted(wanted) if wanted is not None else sorted(own.glob("*")) if own.is_dir() else ():
        sub = own / folder
        if sub.is_symlink() or not sub.is_dir() or re.fullmatch(r"[0-9a-f]{16}", sub.name) is None:
            continue
        found.update({f"{REVIEWS}/{sub.name}/{path.name}": _digest(path) for path in sorted(sub.glob("*.json"))})
    found.update({path.relative_to(project).as_posix(): _digest(path) for path in claims.frame_files(project)})
    return {name: held for name, held in found.items() if held is not None}


def _digest(path: Path) -> Optional[str]:
    """A file's state as the watch keeps it: its own entry, and on Windows the bytes of a plain file, since Windows may
    keep a creation time where macOS and Linux keep a change time no hand can set back. A link, a pipe or a device is
    looked at as itself."""
    return host.state(path)


class Locked(Exception):
    """The watch's lock could not be had in LOCK_SECONDS: another process holds it."""


class Unopened(Locked):
    """The watch's lock cannot be opened at all, as where it is a link or not the person's: no wait ever has it."""


_HELD = [0]  # how many holds of the watch's lock this process is inside, so what runs now never waits on its own


_PATIENCE = [0.0]  # what is left of the time this event may wait for the watch's lock past LOCK_SECONDS


def holding() -> bool:
    return _HELD[0] > 0


def patient(seconds: float) -> None:
    """How long the waits for the watch's lock from now on may take together, past LOCK_SECONDS each."""
    _PATIENCE[0] = seconds


@contextmanager
def _locked(where: Path, seconds: Optional[float] = None) -> Iterator[None]:
    """One hook at a time reads and writes the watch: calls made side by side start their hooks together. The lock
    is waited for LOCK_SECONDS at most, or what is left of its event's patience (`patient`), or `seconds` where a
    caller names its own time, and a lock file that is a link or a pipe is never waited on. A stop asked of this
    process meanwhile waits for its end, as a file written and not yet recorded would be told as another hand's."""
    try:
        if host.WINDOWS:
            folders(where)
            handle = host.open_lock(where / LOCK)
        else:
            with _folder(where, home()) as folder:
                handle = host.open_lock(LOCK, dir_fd=folder)
    except OSError as error:
        raise Unopened() from error
    try:
        began = time.monotonic()
        until = began + (max(LOCK_SECONDS, _PATIENCE[0]) if seconds is None else seconds)
        try:
            while True:
                try:
                    host.lock(handle)
                    break
                except BlockingIOError:
                    if time.monotonic() > until:
                        raise Locked() from None
                    time.sleep(0.05)
        finally:
            if seconds is None:
                _PATIENCE[0] = max(0.0, _PATIENCE[0] - (time.monotonic() - began))
        host.stop_after(holding)
        _HELD[0] += 1
        try:
            yield
        finally:
            _HELD[0] -= 1
            host.stop_now()
    finally:
        try:
            host.unlock(handle)
        finally:
            os.close(handle)


class Linked(OSError):
    """A folder on the way to a file the tool writes is a link, or no folder: nothing is written through it."""


def folders(path: Path, top: Optional[Path] = None) -> Path:
    """Makes the folders a path lies in, from `top` (the home, for the machine's own files) down, each one a folder
    that is none of a link's: one that is a link, or no folder, raises Linked, so no write follows a link planted in
    the machine folder or the frame's. Gives the path."""
    top = top if top is not None else home()
    if not host.WINDOWS:
        with _folder(path, top):
            pass
        return path
    return _folders_whole(path, top)


@contextmanager
def _folder(path: Path, top: Path, make: bool = True) -> Iterator[int]:
    """A checked folder descriptor from `top`, its refusal in the machine's own words."""
    try:
        with host.open_folder(top, path, make=make, mode=lambda at: _folder_mode(at, home())) as folder:
            yield folder
    except host.NotPlain as refused:
        raise Linked(str(path)) from refused


def _folders_whole(path: Path, top: Path) -> Path:
    """The Windows path: each folder looked at and made by its whole name, as it stood before the POSIX walk."""
    owner = home()
    at = top
    for part in path.relative_to(top).parts:
        at = at / part
        try:
            held = os.lstat(at)
        except FileNotFoundError:
            private = host.under(at, owner)
            os.mkdir(at, 0o700 if private else 0o777)
            _restrict(at, private, owner)
            continue
        if host.kind(held) != "folder":
            raise Linked(str(at))
        _restrict(at, host.under(at, owner), owner)
    return path


def _folder_mode(path: Path, owner: Path) -> int:
    """A new folder under the account's home is private; a project's own folders keep the system's mode."""
    return 0o700 if host.under(path, owner) else 0o777


def _restrict(path: Path, private: bool, owner: Path) -> None:
    """A Windows machine folder, made this account's alone once in this process; the shared names above it are left."""
    if not private or not host.WINDOWS:
        return
    try:
        parts = path.relative_to(owner).parts
    except ValueError:
        return
    if len(parts) <= len(MACHINE):
        return
    key = host.path_key(path)
    if key not in _RESTRICTED:
        host.restrict(path)
        _RESTRICTED.add(key)


READING_LOCK = "reading.lock"  # held while a turn's end reviews its steps, so two never ask one twice
MARK_LOCK = "mark.lock"  # held while a snapshot is committed and the chain's head written, so none is left out
TURN_LOCK = "turn.lock"  # held while a turn's end tells whose each line is and commits its turn, one at a time
COMMANDS_LOCK = "commands.lock"  # held while a turn's end runs commands and commits its turn, so none runs twice


@contextmanager
def waited(where: Path, name: str, until: float, waiting=None) -> Iterator[None]:
    """A lock of the tool's own in the machine folder, waited for until `until` (time.monotonic) at most, for work
    that takes longer than the watch's lock may be held; `waiting` is called each time round while it waits. Raises
    Locked where it cannot be had by then."""
    try:
        if host.WINDOWS:
            folders(where)
            handle = host.open_lock(where / name)
        else:
            with _folder(where, home()) as folder:
                handle = host.open_lock(name, dir_fd=folder)
    except OSError as error:
        raise Locked() from error
    try:
        while True:
            try:
                host.lock(handle)
                break
            except BlockingIOError:
                if time.monotonic() > until:
                    raise Locked() from None
                if waiting is not None:
                    waiting()
                time.sleep(0.1)
        yield
    finally:
        try:
            host.unlock(handle)
        finally:
            os.close(handle)


def write_whole(path: Path, text: str, top: Optional[Path] = None) -> None:
    """Writes a file whole, so no reader meets half of it: written beside it under a name of its own, then moved;
    its folders made from `top` as `folders` makes them, the home where none is given."""
    with write_after(path, text, top):
        pass


@contextmanager
def _by_name(path: Path) -> Iterator[None]:
    """An error of a file's writing, told by that file, never by the one written beside it first."""
    try:
        yield
    except OSError as error:
        if error.filename is not None:
            error.filename, error.filename2 = str(path), None
        raise


@contextmanager
def write_after(path: Path, text: str, top: Optional[Path] = None) -> Iterator[None]:
    """As `write_whole`, with the text on disk before the block runs and moved into place once it ends: what the block
    writes is written only where this one can be, and where the block fails this file stays as it was."""
    beside = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.{time.time_ns()}.new")
    top = top if top is not None else home()
    if host.WINDOWS:
        folders(path.parent, top)
        with _by_name(path):
            host.write_text(beside, text)
        try:
            yield
            with _by_name(path):
                host.replace(beside, path)
        finally:
            with suppress(FileNotFoundError):
                beside.unlink()
        return
    with _folder(path.parent, top) as folder:
        with _by_name(path):
            host.write_new(beside.name, text, dir_fd=folder)
        try:
            yield
            with _by_name(path):
                host.replace(beside.name, path.name, src_dir_fd=folder, dst_dir_fd=folder)
        finally:
            with suppress(FileNotFoundError):
                host.unlink_at(folder, beside.name)


def keep_aside(path: Path, name: str, top: Optional[Path] = None) -> Path:
    """A file kept beside where it stood under `name`, or that name with a counter where it is taken, never over a
    file already there and with nothing deleted; on macOS and Linux through the folder descriptor held, as a second
    name the next whole write of `path` leaves alone. Gives where it is kept."""
    top = top if top is not None else home()
    stem, dot, ending = name.rpartition(".")
    for n in range(1, 1000):
        kept = path.with_name(name if n == 1 else f"{stem}-{n}{dot}{ending}")
        try:
            if host.WINDOWS:
                folders(path.parent, top)
                host.new_file(path, kept)
            else:
                with _folder(path.parent, top) as folder:
                    host.new_file(path.name, kept.name, src_dir_fd=folder, dst_dir_fd=folder)
            return kept
        except FileExistsError:
            continue
    raise FileExistsError(path.with_name(name))


def names(path: Path, top: Optional[Path] = None) -> list[str]:
    """The names in a folder, read from the descriptor held for the folder that was checked, never through another
    folder swapped into its place."""
    top = top if top is not None else home()
    if host.WINDOWS:
        return os.listdir(folders(path, top))
    with _folder(path, top) as folder:
        return os.listdir(folder)


def write_new(path: Path, text: str, top: Optional[Path] = None) -> None:
    """Text kept whole at a name no other writer has, from the folder descriptor held through the write and link."""
    top = top if top is not None else home()
    beside = path.with_name(f".{os.getpid()}.{threading.get_ident()}.{time.time_ns()}.new")
    if host.WINDOWS:
        folders(path.parent, top)
        with _by_name(path):
            host.write_text(beside, text)
        try:
            host.new_file(beside, path)
        finally:
            with suppress(FileNotFoundError):
                beside.unlink()
        return
    with _folder(path.parent, top) as folder:
        with _by_name(path):
            host.write_new(beside.name, text, dir_fd=folder)
        try:
            host.new_file(beside.name, path.name, src_dir_fd=folder, dst_dir_fd=folder)
        finally:
            with suppress(FileNotFoundError):
                host.unlink_at(folder, beside.name)


def remove(path: Path, top: Optional[Path] = None) -> None:
    """A file of the tool's own removed from the folder descriptor held for its parent, or left where it is absent."""
    top = top if top is not None else home()
    try:
        if host.WINDOWS:
            path.unlink(missing_ok=True)
        else:
            with _folder(path.parent, top, make=False) as folder:
                with suppress(FileNotFoundError):
                    host.unlink_at(folder, path.name)
    except FileNotFoundError:
        pass


def _append(path: Path, row: dict) -> None:
    text = json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n"
    if host.WINDOWS:
        folders(path.parent)
        host.append_text(path, text)
        return
    with _folder(path.parent, home()) as folder:
        host.append_text(path.name, text, dir_fd=folder)


def _rows(where: Path, name: str) -> list[dict]:
    """The rows of a record, a JSON object a line; a torn or foreign line is passed over, and a record that is no
    plain file inside the machine folder, or is past its bound, holds none."""
    try:
        text = mine(where, name, RECORD_BYTES).decode("utf-8")
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return []
    return [row for row in map(_row, text.split("\n")) if row is not None]


def _row(line: str) -> Optional[dict]:
    try:
        row = claims.strict(line)
    except (ValueError, RecursionError):
        return None
    return row if isinstance(row, dict) else None


def is_reading(row) -> bool:
    """A reading an older release kept, in its form with its evidence, which `steps` takes a pass from: a row
    with no runs and no digest of their records never counts."""
    return isinstance(row, dict) and (
        isinstance(row.get("claim"), str)
        and isinstance(row.get("step"), str)
        and row.get("predicts") in claims.PREDICTS
        and (row.get("tree") is None or isinstance(row.get("tree"), str))
        and isinstance(row.get("sides"), dict)
        and row.get("outcome") in OUTCOMES
        and isinstance(row.get("runs"), str)
        and row["runs"].strip() != ""
        and isinstance(row.get("records"), str)
        and re.fullmatch(r"[0-9a-f]{64}", row["records"]) is not None
    )
