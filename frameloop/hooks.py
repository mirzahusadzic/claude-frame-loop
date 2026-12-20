"""One function a hook event, each a few lines over the modules beside it, and the band's line written after each.

A hook that fails says one sentence and lets the session go on. No hook writes the person's ticks or the switch. In
the tool's own machine folders, where the writer runs, every hook stands aside.
"""

from __future__ import annotations

import contextlib
import importlib
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import approval, claims, host, machine, watch, words, work


class _Later:
    """A module of the tool's, imported at its first use: a tool call's hooks reach few of them, and importing every
    one as each hook starts would add half again to the time a shell call waits on them."""

    def __init__(self, name: str):
        self._name = name

    def __getattr__(self, attr: str):
        return getattr(importlib.import_module(f"frameloop.{self._name}"), attr)


hold, ledger, piece, reading, recoil = (_Later(name) for name in ("hold", "ledger", "piece", "reading", "recoil"))
running = _Later("now")  # `now` is a snapshot's tree id here

BEHIND = "frame_loop_behind"  # set by the band on the turn's end it passes on, as it runs that check itself
BEHIND_POLL = 0.25  # how often a prompt that waits for a check behind the prompt looks whether it has ended
STOP_SECONDS = 540  # what holds and the reading may take at a turn's end, inside the Stop hook's 600 seconds
SEE_SECONDS = 20  # what reading kept evidence again may take as the frame is seen, inside a session start's 30
MARKER = re.compile(r"[\x20\t]*:[\x20\t]+frame-loop[\x20\t]+(carries|done)[\x20\t]+(\S.*?)[\x20\t\n]*")
KEPT_MISSES = ("gap", "doubt", "silent")  # what a kept reading may stand at, read before and not passed
SHELL = re.compile(r"[;&|<>`]|\$\(")  # what makes the shell run more than the marker, or read or write a file
MARKED = re.compile(r":[\x20\t]+frame-loop[\x20\t]+(?:carries|done)\b")  # what looks like one, anywhere
EDITS = frozenset({"Bash", "Edit", "Write", "MultiEdit", "NotebookEdit"})  # the calls that may change the work
# The one call whose permission prompt the tool answers for the person: its own marker line and nothing else, from
# its first character, single spaces, each word of letters, digits and . , : _ - alone, at most one line end. A `:`
# line runs nothing; anything that could make the shell do more, or that the shell reads its own way, gets no answer.
ALLOWED = re.compile(r":\x20frame-loop\x20(?:carries|done)\x20[\w.,:-]+(?:\x20[\w.,:-]+)*\n?")
START_CHARS = 20_000  # what a session's start tells of the frame at most; the person's status tells it whole
HOST_PROJECT = "CLAUDE_PROJECT_DIR"  # the session's folder as the host gives every hook: no shell's cd moves it
TENSION = ("open", "fulfilled", "rest")  # the band's counts: open holds unread and unticked claims too
# What the band counts beside them: pieces waiting on the switch, rows opened, files outside the plan, commands and
# rules that did not hold, frame files left out, and files not as approved; the last three stand until mended.
AMENDED = re.compile(r"\.amend\d+$")  # the id an amend gives the command that takes a reading's place
FLAGS = ("off", "opened", "outside", "unplanned", "failing", "leftout", "unlike", "unlinked")
AS_WAS = object()  # an event with nothing for the band to show: its line or alert stays as it was


class Seen(NamedTuple):
    """The frame as it stands, and each claim's standing in it."""

    where: Path
    tree: claims.Tree
    ticks: set
    on: bool
    shown: dict
    noted: tuple = ()  # what of the machine folder could not be read, each as its sentence
    sets: dict = {}  # by place, the claims and holds as the person last ticked them there
    lasts: dict = {}  # by key, each of the person's checks that did not hold at its last run
    project: Optional[Path] = None
    failing: frozenset = frozenset()  # the places a path rule that did not hold keeps open
    snap: Optional[str] = None  # the snapshot of the work it was seen at, where one was made
    pieces: dict = {}  # by (place, claim id), how each row of a piece stands now (recoil.Piece)
    apart: tuple = ()  # the root's plans no approval here holds, which wait apart from the frame it reads


def main() -> None:
    host.utf8(sys.stdout)
    sys.stdout.write(respond(sys.stdin.buffer.read().decode("utf-8", "replace")))


def respond(text: str) -> str:
    event = None
    try:
        event = json.loads(text)
        out = answer(event)
    except work.Filters:
        out = {"systemMessage": words.FILTERS_UNTRUSTED}
        _band_anyway(event, out["systemMessage"])
    except Exception as error:  # a hook that fails must not break the person's session
        out = {"systemMessage": words.failed(type(error).__name__)}
        _band_anyway(event, out["systemMessage"])
    return json.dumps(out) if out else ""


def answer(event: dict) -> dict:
    """What the hook answers the harness; after it, the band's line for the session is written. Every project the
    session has worked in is watched at each of its events, whatever folder the event names, so a call made from
    another folder, or from none, is watched all the same."""
    name, session = event.get("hook_event_name"), _session(event)
    if event.get("cwd") and machine.inside(str(event["cwd"])):
        return {}
    handler = {
        "SessionStart": start,
        "UserPromptSubmit": prompt,
        "PreToolUse": before,
        "PostToolUse": after,
        "PostToolUseFailure": after,
        "Stop": stop,
    }.get(name)
    try:
        project = work.root(str(event.get("cwd") or ""))
    except work.GitMissing:
        return _context(name, words.NO_GIT) if name == "SessionStart" else {}
    if project is not None and machine.held_by(project):
        return _context(name, words.MACHINE_INSIDE) if name == "SessionStart" else {}
    # The session's project, wherever its shell has moved: the host's folder for it, as the band's calls take it, and
    # else the one its start noted, where the watch still vouches for that note; the shell's own folder only after both.
    began = (_host_project() or machine.session_started(session)) if name != "SessionStart" else None
    if began is not None and began != project:
        try:
            rooted = work.root(str(began))
        except work.GitMissing:
            rooted = None
        if rooted == began:
            project = began
    if name == "Stop" and event.get(BEHIND) is True:  # the band runs this check behind the prompt: due from now, so a
        if project is not None:  # prompt sent the moment the turn ends already waits for it
            machine.mark(machine.folder(project), machine.BEHIND, session)
        return {}
    others = [
        each
        for each in machine.session_projects(session)
        if each != project and each.is_dir() and not machine.held_by(each)
    ]
    if project is not None:
        machine.note_session(session, project, started=name == "SessionStart", write_file=False)
        _finish_cut(project)
    if name == "SessionEnd":
        if project is not None:
            machine.note_session(session, project)
        for each in [*others, *([project] if project else [])]:
            watch.end(machine.folder(each), session)
        return {}
    elsewhere = [line for each in others for line in _elsewhere(each, event)]
    if handler is None or project is None:
        if project is not None:
            machine.note_session(session, project)
        out = _context(name, words.NOT_GIT) if name == "SessionStart" else {}
        return _told_too(out, name, elsewhere)
    said = _said(project, session)  # read before the event's look takes another hand's change as told
    out, line, seen, anchor, alert, *more = handler(event, project)
    checked = name == "Stop"  # an alert a turn's end set stands through the next turn's end, until a prompt
    if checked and alert is None and machine.live(machine.folder(project), session).get("checked") is True:
        alert = AS_WAS  # what a check told, kept so it outlives the turn after it; a call's alert is let go as before
    machine.note_session(session, project, started=name == "SessionStart")
    try:
        _band(
            project,
            session,
            said if line is AS_WAS else line,
            seen,
            anchor,
            alert,
            more[0] if more else AS_WAS,
            checked,
        )
    except machine.Linked:  # a machine folder that is a link: no line is written through it, and the event answers
        pass
    return _told_too(out, name, elsewhere)


def _elsewhere(project: Path, event: dict) -> list[str]:
    """The watch of another project the session worked in, at this event: what changed there, under its name."""
    try:
        _finish_cut(project)
        looked = watch.look(
            machine.folder(project), project, event.get("hook_event_name"), _session(event), _call(event), _tool(event)
        )
    except machine.Locked:
        return [words.elsewhere(str(project), words.locked(_tool(event)))]
    return [words.elsewhere(str(project), line) for line in _watch_lines(project, looked.changes)]


def _finish_cut(project: Path) -> None:
    """Finish or drop an approval cut short before an event looks at this project, where its folder can be held: the
    watch's lock is asked for only where a journal is there, so an event with none waits on no other process."""
    where = machine.folder(project)
    if not os.path.lexists(where / machine.JOURNAL):  # none: nothing to finish, and the writer is not even imported
        return
    from frameloop import proposal as writer  # as watch.hand reaches it

    if writer.journal(where) == (None, None):
        return
    try:
        watch.hand(where, None, project)
    except (machine.Locked, OSError):
        pass


class Aside(str):
    """A line of the watch's for the session alone: a change the person has nothing to do about, such as a frame file
    another hand wrote, which counts for nothing until they tick it. The person's screen never shows it."""


def _persons(lines: list[str]) -> list[str]:
    """The lines the person is shown: every one but those for the session alone."""
    return [line for line in lines if not isinstance(line, Aside)]


def _told_too(out: dict, name: str, lines: list[str]) -> dict:
    """An answer with lines added for the person, but those for the session alone, and every one for the session
    where the event can tell it anything."""
    if not lines:
        return out
    text = "\n".join(lines)
    shown = "\n".join(_persons(lines))
    said = {**out, **({"systemMessage": "\n".join(filter(None, [out.get("systemMessage"), shown]))} if shown else {})}
    if name in ("SessionStart", "UserPromptSubmit", "PostToolUse", "PostToolUseFailure"):
        context = out.get("hookSpecificOutput", {}).get("additionalContext")
        said.update(_context(name, "\n".join(filter(None, [context, text]))))
    return said


def _look(where: Path, project: Path, event: dict) -> tuple[Optional[watch.Looked], list[str]]:
    """The watch at this event, and the lines it tells; where its lock cannot be had, none, and the line that says
    so."""
    try:
        looked = watch.look(where, project, event.get("hook_event_name"), _session(event), _call(event), _tool(event))
    except machine.Locked:
        return None, [words.locked(_tool(event))]
    return looked, _watch_lines(project, looked.changes)


def _watch_lines(project: Path, changes: list) -> list[str]:
    """One sentence for each file the tool decides by that changed by a hand the tool did not record; the switch's
    with the check as the person set it, which another hand's write leaves as it was."""
    lines, seen = [], set()
    on = (
        watch.trust(machine.folder(project), take=False).switch
        if any(c.name == machine.SWITCH for c in changes)
        else None
    )
    for change in changes:  # one line a file, kind and time: a change during a call never hides behind one before it
        if (change.name, change.kind, change.when) in seen:
            continue
        seen.add((change.name, change.kind, change.when))
        when = words.when(change.when, change.tool)
        if change.kind in ("watch", "watch-lost"):
            lines.append(words.watch_changed(change.kind == "watch-lost", when))
        elif change.kind == "proposal":  # checked again in the picker: the session's alone
            lines.append(Aside(words.watched_proposal(change.name, when)))
        elif change.kind == "frame":  # nothing of it counts until the person ticks it: the session's alone
            place = claims.place_of(project, project / change.name)
            lines.append(Aside(words.watched_frame(change.name if place is None else place, when)))
        elif change.kind == "hand-in-call":
            lines.append(words.hand_in_call(change.name, when))
        elif change.kind == "hand":
            lines.append(words.hand_later(change.name, when))
        else:  # what is the person's own is told them too; a record of the tool's, the session alone
            said = words.foreign(change.name, when, on)
            lines.append(said if change.name in words.OWN_THINGS else Aside(said))
    return lines


def frame_told(project: Optional[Path]) -> str:
    """What the person sees with `status`: the frame as a session is told it as it starts, but whole."""
    if project is None:
        return words.NOT_GIT
    return told(see(project), whole=True)


def _trust(looked: Optional[watch.Looked], where: Path) -> watch.Trust:
    """What counts as the person's at this event: what the watch took; where it could not look, what it took before
    alone, so a lock held cannot make a write count early."""
    return looked.trust if looked is not None else watch.trust(where, take=False)


def told(seen: Seen, whole: bool = False) -> str:
    """The frame as it stands, its tension, and how to propose. A session's start tells START_CHARS of it at most
    and counts the lines past them; the claims nobody ticked are counted at each place, with the file that holds
    them, so a frame that arrived in a repository never fills a session with its own text."""
    planned = bool(seen.tree.frames or seen.tree.faults)
    first = words.head(seen.on) if planned else words.NO_FRAME.format(switch=words.ON if seen.on else words.OFF)
    lines = [first, *seen.noted, *seen.tree.faults.values()]
    _, unread = reading.chosen()
    if seen.on and unread is not None:  # no reader chosen: no reading is made, and none kept counts
        lines.append(unread)
    handles = reading.handles(seen.tree)
    for place in sorted(seen.tree.frames):
        lines += _place_told(seen, place, handles)
    for place in sorted(set(seen.sets) - set(seen.tree.frames)):  # a place the person ticked whose file is gone
        lines += [words.at(place), *_drift_told(seen, place)]
    lines += [words.approved_apart(claims.file_of(""), len(seen.apart))] if seen.apart else []
    if recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets, seen.failing):
        holes = _holes(seen)
        lines.append(words.uncovered_here(holes) if holes else words.READY)
    if not whole:
        kept, size = [], 0
        for line in lines:
            if size + len(line) + 1 > START_CHARS:
                kept.append(words.more_lines(len(lines) - len(kept)))
                break
            kept.append(line)
            size += len(line) + 1
        lines = kept
    return "\n".join([*lines, *([] if whole else words.briefing())])


def start(event: dict, project: Path) -> tuple:
    looked, lines = _look(machine.folder(project), project, event)
    seen = see(project, trust=_trust(looked, machine.folder(project)))
    out = _told_too(_context("SessionStart", told(seen)), "SessionStart", lines)
    return out, AS_WAS, seen, _anchor(looked), _alert(_persons(lines))


def prompt(event: dict, project: Path) -> tuple:
    """Snapshots the work, and tells the session what turn ends told since its last prompt, with what its own turn's
    end kept for it alone, and what changed."""
    where, session = machine.folder(project), _session(event)
    _wait_behind(where, session)  # nothing new starts while this session's check runs behind the prompt
    looked, lines = _look(where, project, event)
    rows = _recorded(where)
    mine = [n for n, row in enumerate(rows) if row.get("event") == "prompt" and row.get("session") == session]
    asked = event.get("prompt")
    told_since = (
        [
            said
            for row in rows[mine[-1] + 1 :]
            if row.get("event") == "turn"
            for own in [row.get("session") == session]
            for said in [
                row.get("said"),
                *(row.get("aside") or [] if own else []),
                *([row["way"]] if own and isinstance(row.get("way"), str) and row["way"] != asked else []),
            ]
        ]
        if mine
        else []
    )
    told_since = [said for said in told_since if isinstance(said, str) and said]
    now = work.snapshot(project, where)
    commit = _mark(project, where, now, "prompt", session)  # where this session's turn begins, in the chain
    closed, late = _close(
        where,
        project,
        event,
        lambda late: {"event": "prompt", "session": session, "tree": now, "commit": commit, **_asked(event)},
    )
    out = _context("UserPromptSubmit", words.landed(told_since)) if told_since else {}
    out = _told_too(out, "UserPromptSubmit", [*lines, *late])
    seen = see(project, now, _trust(closed or looked, where))
    started = reading.start(where, seen.tree, seen.ticks, commit)
    named = {cid: handle for (_, cid), handle in reading.handles(seen.tree).items()}
    owned = {
        claims.row_id(place, each): each["words"]
        for place, frame in seen.tree.frames.items()
        for each in frame["claims"]
    }
    pairs = [(owned[cid], named[cid]) for cid in started if cid in named]
    again = _amended(seen)  # a piece an approved amend opened again: its done stands no more
    if pairs or again:  # each piece's handle, for the session alone: the person declares nothing
        context = out.get("hookSpecificOutput", {}).get("additionalContext")
        text = "\n".join(filter(None, [context, words.handles_now(pairs) if pairs else "", *again]))
        out = {**out, **_context("UserPromptSubmit", text)}
    return out, AS_WAS, seen, _anchor(closed or looked), _alert(_persons([*lines, *late]))


def before(event: dict, project: Path) -> tuple:
    """Takes the watch, so the call is out: what changed before it is told after it. A call that is the tool's own
    marker line alone (`ALLOWED`) is allowed without the host asking; any other gets no answer of the prompt."""
    looked, lines = _look(machine.folder(project), project, event)
    shown = _persons(lines)
    out = {"systemMessage": "\n".join(shown)} if shown else {}
    if _tool(event) == "Bash" and ALLOWED.fullmatch(_command(event)):  # its own marker line, and only that
        out["hookSpecificOutput"] = {"hookEventName": "PreToolUse", "permissionDecision": "allow"}
    return out, AS_WAS, None, _anchor(looked), _alert(shown) if shown else AS_WAS


def after(event: dict, project: Path) -> tuple:
    """Does what a shell call that is a marker of the tool's own alone asks, once the call ended well, so a call the
    person denied asks nothing; it runs while the call is still out, so the person's own hand refuses until it has
    ended, and what it writes is recorded as the hook's own. A failed call runs no marker, and a call that holds one
    otherwise is told it was not read. Then tells a change, made before or during the call, to a file the tool
    decides by, whoever made it."""
    where, session = machine.folder(project), _session(event)
    command, marked = _command(event), []
    found = MARKER.fullmatch(command) if command else None
    found = None if found and SHELL.search(found.group(2)) else found  # joined to more: no marker of its own
    if found and event["hook_event_name"] == "PostToolUseFailure":
        marked = [words.MARKER_UNRUN]  # only a call that ended well runs its marker
    elif found and not watch.is_out(where, _call(event)):
        marked = [words.MARKER_UNRUN]  # the call could not be watched, so no marker runs in it
    elif found:
        marked = [_marker(project, where, session, found.group(1), found.group(2))]
        window = _window(project, where, session, found.group(1), marked[0])
        watch.kept(where, (), rows=({"event": "marker", "call": _call(event), "said": marked, **window},))
        marked += _done_reads(project, where, session) if found.group(1) == "done" and window else []
    elif MARKED.search(command):
        marked = [words.MARKER_NOT_ALONE]
    strayed = [] if found else _strayed(event, project, where, session)
    strayed += _shell_elsewhere(event, project)
    looked, lines = _look(where, project, event)
    # a marker's answer is the session's alone, and so is a change no piece carried; what changed under the watch the
    # person reads too
    told, shown = "\n".join([*marked, *strayed, *lines]), _persons(lines)
    out = {
        **({"systemMessage": "\n".join(shown)} if shown else {}),
        **(_context(event["hook_event_name"], told) if told else {}),
    }
    return out, AS_WAS, None, _anchor(looked), _alert(shown) if shown else AS_WAS


def _shell_elsewhere(event: dict, project: Path) -> list[str]:
    """A shell call made from a folder outside the project, told in its own result: what the session runs next there,
    a commit among it, lands in another repository or in none, out of the plan's sight. Nothing for a call made in
    the project or below it, or one whose folder cannot be read."""
    if event.get("tool_name") != "Bash" or not isinstance(event.get("cwd"), str) or not event["cwd"]:
        return []
    try:
        shell, top = Path(event["cwd"]).resolve(), project.resolve()
    except (OSError, RuntimeError):
        return []
    return [] if shell == top or top in shell.parents else [words.shell_elsewhere(str(shell), str(top))]


def _strayed(event: dict, project: Path, where: Path, session: str) -> list[str]:
    """A call that changed files of a plan's work while its session carries no piece in this turn, told in that call's
    own result, while the agent can still carry the piece and do the work again: a carry lasts until its `done`
    or the next carry. Kept by its snapshot, so the next call tells only what it changed itself. Nothing for a call
    that changes nothing, with no plan, or where no snapshot can be had."""
    if event["hook_event_name"] != "PostToolUse" or event.get("tool_name") not in EDITS:
        return []
    root, filed = claims.load(project).frames.get(""), approval.read(where)
    # a plan stands here unless every plan of the root waits apart, as approved elsewhere
    planned = root is not None and (
        filed.fault is not None or bool(claims.plans(root) - approval.unnamed(root, filed.ticks, filed.sets))
    )
    rows = _recorded(where)
    mine = [
        row
        for row in rows[machine.turn_start(rows, session) + 1 :]
        if row.get("session") == session and isinstance(row.get("tree"), str)
    ]
    if not planned or not mine:
        return []
    marks = [row for row in mine if row.get("event") == "marker"]
    if marks[-1].get("verb") == "carries" if marks else piece.carried_on(rows, session) is not None:
        return []  # a carry this turn, or one an earlier turn left standing
    try:
        now = work.snapshot(project, where)
        paths = work.changed(project, where, mine[-1]["tree"], now)
    except (work.Filters, work.GitFailed, OSError):
        return []
    if not paths:
        return []
    watch.kept(where, (), rows=({"event": "stray", "session": session, "tree": now},))
    return [words.strayed(paths)]


def stop(event: dict, project: Path) -> tuple:
    """A turn's end. Run behind the prompt by the band, it owns its session's mark while it touches the work, and
    takes it out as the work is committed, before any reading, so a prompt that waits goes on then and never waits
    for a reader; run by the host where no band runs, there is no mark."""
    where, session = machine.folder(project), _session(event)
    behind = machine.marked(where, machine.BEHIND, session, STOP_SECONDS + 60)
    if behind:
        machine.mark(where, machine.BEHIND, session, os.getpid())
        for cut in machine.left_behind(where, machine.BEHIND, session):  # behind the prompt, no host's limit
            _replay(project, where, cut)

    def release() -> None:
        """The work is committed: a prompt that waits goes on, as no reading touches the work."""
        if behind:
            machine.unmark(where, machine.BEHIND, session)

    try:
        return _stop(event, project, release)
    finally:
        if behind:
            machine.unmark(where, machine.BEHIND, session)
            machine.unmark(where, machine.STOP, session)  # asked of this check alone


def _replay(project: Path, where: Path, session: str) -> None:
    """The turn's end of another session, cut before it committed its work as its band's child died with the
    session: its commands and commit run now as they would have run, under its own mark, so its prompt, were it to
    come, waits. It reads nothing, as this session's prompt waits meanwhile: what it would read is owed to this
    session's own turn's end, which reads it once that prompt may go on. Whatever it meets, that turn's end goes on."""
    machine.mark(where, machine.BEHIND, session, os.getpid())
    try:
        _stop(
            {"hook_event_name": "Stop", "session_id": session, "cwd": str(project), "stop_hook_active": False},
            project,
            owe=True,
        )
    except Exception:  # its own row says what it could not do, and this session's turn's end still runs
        pass
    finally:
        machine.unmark(where, machine.BEHIND, session)
        machine.unmark(where, machine.STOP, session)


def _reader_pid() -> int:
    """The process that reads at this turn's end, kept with the rows it is about to read."""
    return os.getpid()


def _rows_of(tree: claims.Tree, judge: dict) -> set:
    """The rows of each piece judged, by (place, row id)."""
    pieces_of = piece.of(tree)
    return {(place, claims.row_id(place, row)) for place, cid in judge for row in pieces_of[(place, cid)]["rows"]}


def _wait_behind(where: Path, session: str) -> None:
    """A prompt sent while its session's check runs behind the prompt waits here, in its own hook, until it ends, so
    nothing new starts beside it; marked as waiting meanwhile, so the band sends no way on of its own."""
    if not machine.marked(where, machine.BEHIND, session, STOP_SECONDS + 60):
        for kind in (machine.BEHIND, machine.WAITING, machine.STOP):  # any its session's process left as it died
            machine.unmark(where, kind, session)
        return
    machine.mark(where, machine.WAITING, session, os.getpid())
    try:
        until = time.monotonic() + STOP_SECONDS + 60
        while machine.marked(where, machine.BEHIND, session, STOP_SECONDS + 60) and time.monotonic() < until:
            time.sleep(BEHIND_POLL)
    finally:
        machine.unmark(where, machine.WAITING, session)


def _stop(event: dict, project: Path, release=lambda: None, owe: bool = False) -> tuple:
    """For the work changed since the last turn's end: what holds; the commands of each piece declared done, and
    with the reading on each of its parts read once, and each task above the pieces due; what no claim's place holds;
    and the tension of the claims the change bears on, in one line, with a line after it for every reading, a pass
    too. All of it within STOP_SECONDS from the hook's start. With `owe`, it reads nothing and owes what it would
    read to the turn's end after it."""
    where, session = machine.folder(project), _session(event)
    deadline = time.monotonic() + STOP_SECONDS  # from the hook's start, so the snapshot's time counts too
    started = time.time()  # the band tells each run of this turn's end from here, one clock for the person
    looked, lines = _look(where, project, event)
    now = work.snapshot(project, where)
    said, seen, aside, owed, failure, failed = words.failed("unfinished"), None, [], None, None, []
    told_before = _standing(where, session)  # standing faults the person was told at this session's last turn's end
    standing = told_before  # what stands at this turn's end, as its row keeps it for the next
    stopped = False  # the person switched the check off while it ran: no failure either
    forged = False  # another hand's off stopped it: what it stopped is owed
    block, person = {"rows": []}, None  # what the person reads of the check, where it ran
    done_checks: list = []  # the commands a done piece ran in this turn's end, none where it ended before them
    took = running.Spent(0, 0, 0, None)  # what the reading spent: nothing where it did not run
    unapproved = AS_WAS  # work done while the band's picker holds a proposal, none of it approved
    acted = False  # the turn changed the work, declared a piece or missed a row owed to it: only such a turn holds open
    aways: list = []  # the lines for work no piece was declared for, where any
    unplanned = None  # the files outside the plan as this turn's end leaves them, which its row keeps for the next
    unlinked: list = []  # of those, each changed while a task of the plan stood open: its line kept with the event
    task_open = False  # whether a task of the plan stood open as this turn's files changed
    first_told: set = set()  # those this turn's end tells for the first time
    heading = None  # in a plan, the block's head alone, which an alert told for the first time stands under
    ended = False  # the row that says where this turn's end began is logged: a new turn's rows after it are its own
    try:
        held = work.chain(project, where)
        base, gone = _base(held, session), None
        if base is None and held.lost:  # the chain is there and cannot be followed: the work before is not found
            base, gone = work.fallback(project, where)
            gone = f"lost-{gone}"
        try:
            changed = work.changed(project, where, base, now) if base else []
        except work.GitFailed:  # the last turn's tree is gone from git: read the change against one that is there
            base, gone = work.fallback(project, where)
            changed = work.changed(project, where, base, now)
        hidden = work.hidden_changed(where, base or "", now, changed)
        trust = _trust(looked, where)
        seen = see(project, now, trust, deadline)
        rows = _recorded(where)
        unplanned = _outside_kept(seen, rows)  # until this turn's own change says more
        unlinked = _unlinked_kept(rows, unplanned)  # each kept with the line it was first told by
        task_open = bool(_open_tasks(seen))  # as the work stood before this turn's end read it
        mine = reading.declared(rows, session) or _carried_before(rows, session)  # this turn's, or one left standing
        finished = reading.declared(rows, session, "done")
        began = getattr(_began(held, session), "commit", None)
        if held.snaps and held.snaps[0].lost and held.snaps[0].commit == began and gone is None:
            gone = "lost-prompt"  # the chain was begun again as this turn began: the work before it is not found

        # in a root of pieces, which piece's window changed each line, so a piece is known by its own lines; and the
        # paths changed while no piece was carried, outside the plan
        def commands_at(held: work.Chain) -> tuple:
            """What this turn's commands run by, read from `held`: its owners, each done piece's address and each moved
            piece's unchanged address, and the results those addresses already hold. A done piece whose work stood at
            the last done's tree has that done's address, even where the other turn's own ownership no longer shows it:
            the same work has not moved, so its commands need not run again."""
            owners, strayed = (
                piece.turn_owners(project, where, held, rows, session, now) if _pieced(seen) else (None, ())
            )
            addresses = piece.done_addresses(project, where, seen.tree, held, finished, began, now, owners)
            for (place, cid), said in finished.items():  # a concurrent done's own turn hid this turn's ownership
                done = piece.last_done(held, cid)
                if done is None or done[1] is None or held.snaps[done[0]].tree != now:
                    continue
                before = piece.owners_of(project, where, held, done[0])
                there = piece.done_addresses(project, where, seen.tree, held, {(place, cid): said}, began, now, before)
                if there.get(cid) == done[1]:
                    addresses[cid] = done[1]
            again = (
                piece.unmoved(project, where, seen.tree, held, changed, now, owners, finished, seen.sets)
                if owners
                else {}
            )
            # a piece moved by its tests alone stands where its done left it: its commands run there again
            tested = (
                piece.tested_only(
                    project, where, seen.tree, held, now, owners, finished, {cid for _, cid in mine}, changed, seen.sets
                )
                if owners
                else {}
            )
            again = {**again, **{cid: done for cid, (done, _) in tested.items()}}
            rerun = {
                piece.checked_at(place, hold, again[cid])
                for (place, cid), each in piece.of(seen.tree, seen.sets).items()
                if cid in again
                for hold in each["holds"]
            }
            # a command mended since its piece's done runs where that piece's work still stands, with no done again
            mended = piece.mended(project, where, seen.tree, held, now, set(addresses) | set(again), seen.sets)
            return owners, strayed, addresses, again, rerun, mended, tested

        owners, strayed, addresses, again, rerun, mended, tested = commands_at(held)

        def ticked(digest: str) -> bool:  # each command's tick as approved.json holds it at that moment
            return digest in trust.ticks and digest in approval.approved(where)

        # a done piece's commands run once, before its turn is committed, so what they gave is kept with the turn;
        # so do those of a piece whose files this turn changed outside its own lines, since that may still break it
        with contextlib.ExitStack() as one:  # one turn's end at a time runs commands and commits its turn
            until = _commanding(one, where, deadline)
            if until:  # decide again from what the turn before us kept, not what stood before we waited
                held = work.chain(project, where)
                owners, strayed, addresses, again, rerun, mended, tested = commands_at(held)
            kept = piece.kept(held)  # what one that held the lock kept
            due = hold.due(seen.tree, {**mended, **again, **addresses}, kept - rerun, seen.sets)
            runs = hold.to_run(due) if until else 0  # where any will run, the band says how many while they do
            told = running.running(where, session, words.now_commands(runs), deadline, started)
            with told if runs else contextlib.nullcontext():
                done_checks, results = hold.done(due, seen.ticks, project, until, ticked)
            aside = [*aside, *words.failed_tails(hold.TAILS)]  # what a failed check printed, the agent's alone
            # what the commands wrote is theirs: the turn is kept as they left the work, each line they changed no
            # piece's, and told once here, never as work no piece carried at the next turn's end
            wrote, kept_at, kept_owners = _commands_wrote(project, where, now, owners) if runs else ([], now, owners)
            # what they wrote never opens a piece: each one at its done as they began keeps the address they left
            left = (
                piece.left_by_commands(
                    project,
                    where,
                    seen.tree,
                    held,
                    began,
                    {cid for _, cid in (*mine, *finished)},
                    now,
                    kept_at,
                    owners,
                    kept_owners,
                    addresses,
                    seen.sets,
                )
                if wrote and kept_owners is not None  # in a root of pieces, whose owners are kept
                else {}
            )
            left = {**{cid: at for cid, (_, at) in tested.items()}, **left}  # kept with the turn, read as its done's
            judge, unjudged = piece.judged(
                seen.tree, {**mended, **addresses}, done_checks, seen.sets
            )  # judged once, where its checks held; a piece whose mended command now held, as at its done
            commit = _mark(
                project,
                where,
                kept_at,
                "turn",
                session,
                began,
                tuple(cid for _, cid in mine),
                tuple(cid for _, cid in finished),
                addresses,
                results,
                None if kept_owners is None else piece.stored(kept_owners),
                left,
            )
        held = work.chain(project, where)
        # the work is committed: logged as where this turn's end began, then the person's prompt waits for no reading,
        # and what the next turn logs while this one reads is that turn's own (`machine.turn_start`)
        taken = [cut for cut, _ in reading.cut(rows)]  # a cut turn's end's rows, read now with this one's
        about_to = (
            sorted(_rows_of(seen.tree, judge) | reading.owed_of(rows)) if seen.tree.frames and seen.on else []
        )  # what it is about to read, and whose process reads it: owed to a later turn's end where that process dies
        # with its session before its own row is written
        watch.kept(
            where,
            (),
            rows=(
                {
                    "event": "ended",
                    "session": session,
                    "tree": now,
                    **({"owed": [list(key) for key in about_to], "pid": _reader_pid()} if about_to else {}),
                    **({"took": taken} if taken else {}),
                },
            ),
        )
        ended = True
        release()
        reading.start(where, seen.tree, seen.ticks, commit)
        if seen.tree.frames and seen.on and not owe:  # the band is told what runs while it runs, the spend once
            said_, about = _reads(seen, where, judge)
            with running.running(where, session, said_, deadline, started, about) as run:
                if about:  # shown from its start, never only once its first program runs: no gap after the commands
                    run.write(force=True)
                read, unread, block = reading.turn(
                    project,
                    where,
                    seen.tree,
                    seen.ticks,
                    now,
                    held,
                    session,
                    deadline,
                    rows,
                    judge=judge,
                    opened=_opened(seen.tree, _lasts_after(seen, done_checks, _done_words(seen, finished)), seen.sets),
                )
            read = [*read, *unjudged]
            aside = [*aside, *(block.get("hints") or [])]  # what a row not passed was read against, the agent's alone
            took = run.spent()
            spend = [words.took_reading(took)] if took.called else []
            # a check that could not run is a failure: told with its reason, and owed to the next turn's end
            failed = sorted((key, why) for key, (_, why) in unread.items() if words.failed_check(why))
            owed, failure = [list(key) for key, _ in failed], failed[0][1] if failed else None
            stopped = any(why == words.STOPPED for _, why in unread.values())
            forged = any(why == words.STOPPED_OTHER for _, why in unread.values())
        else:
            read, spend, unread = (
                [
                    words.carries_idle(said)
                    for (place, _), said in sorted(mine.items())
                    if isinstance(said, str) and not any(claims.inside(path, place) for path in changed)
                ],
                [],
                {},
            )
            if owe and about_to:  # a check replayed while another's prompt waits: that turn's end reads it after
                owed = [list(key) for key in about_to]
            elif seen.tree.frames and judge:  # a piece done with the check off is owed: read once the check is on
                owed = [list(key) for key in sorted(reading.owed_of(_recorded(where)) | _rows_of(seen.tree, judge))]
        unapproved = _unapproved(seen, session, changed, now)
        ours, prior = _turned(project, where, held, began, now, changed)  # the turn's own change, and one before it
        # only what this turn did sends back what stays open: its own change, a piece it declared done, or a row owed
        # to it that it read now and that did not pass; a carry is no act, said now or left standing, or every turn
        # after it would hold the next one open again
        acted = bool(ours or finished or _owed_miss(rows, session, block, seen))
        undeclared = _undeclared(seen, ours, mine, finished, strayed)
        prior = prior if _pieced(seen) and not _all_apart(seen) else []
        if changed and (seen.tree.frames or seen.sets or seen.tree.faults):
            checks = [*hold.checks(seen.tree, seen.ticks, changed, seen.sets), *done_checks]
            holds = _held_rows(seen, checks)
            _keep_lasts(seen, checks, _done_words(seen, finished))
            # the tension again, with what held and what was read, and each write of the person's own hand made while
            # it ran, as an approval in the picker: taken for what is told now, as the next prompt takes it for runs
            seen = see(project, now, watch.trust(where), deadline)
            reopened, overlaps = piece.moved(project, where, seen.tree, held, changed)  # open again, and overlaps
            shared = [words.pieces_overlap(owners, paths) for owners, paths in overlaps]
            moved = [*(words.piece_reopened(said, paths) for said, paths in reopened), *shared]
            whole = _replaced(seen, held, changed)  # files held whole that passed pieces held, now another's
            ways = recoil.borne(seen.tree, changed)
            # a claim the change bears on that was not read is counted on the turn's line with why, once for all of
            # them; its own line goes to the session alone
            borne = {unread[key][0] for key in unread if key in ways}
            aside = [*aside, *(line for line in read if line in borne), *([words.UNDECLARED_HOW] if undeclared else [])]
            read = [line for line in read if line not in borne]
            own = _turn_told(seen, changed, checks, spend, ways, unread)
            # what the turn declared that does not fit, a line each after the turn's: work changed while no piece was
            # carried, as the band's alert says it, and a change before the turn began, no piece's
            first_told = {*undeclared, *prior}  # work outside the plan, now or before
            # told while its file holds a line no piece took, until a plan is approved after it
            kept = (path for path in unplanned if piece.outside(owners, path))
            unplanned = sorted({*first_told, *kept})
            unlinked = sorted(path for path in unplanned if path in unlinked or (task_open and path in first_told))
            aways = _aways(unplanned, unlinked)
            undeclared_ = aways
            failing = [
                *filter(None, [_failed_work(unapproved)]),  # work done while a proposal waited, first of the faults
                *undeclared_,
                *(
                    words.check_failed(n, why)
                    for why, n in _whys(seen, ways, unread).items()
                    if words.failed_check(why)
                ),
            ]
            faults, standing = _turn_faults(seen, checks, gone, hidden), _open_faults(seen)
            written = [words.commands_wrote(len(wrote))] if wrote else []  # the commands' own, once
            said = "\n".join([own, *read, *moved, *whole, *written, *failing, *faults])
            person = "\n".join([own, *read, *moved, *whole, *written, *failing, *_fresh(faults, told_before)])
            held_open = _holds_open(seen, block, done_checks, acted, where, session, event)
            if block["rows"] or _pieced(seen):  # in a plan, a turn's end that changed the work: one line a task
                ran = {check[1] for check in checks}
                touched = _touched(seen, {*addresses, *again, *judge}, block["rows"], reopened, block.get("parts"), ran)
                rowed = _fresh(_turn_faults(seen, checks, gone, hidden, rowed=True), told_before)  # a standing one once
                heading = _pieces_block(seen, took, [], [], [], None, False, set())[0]
                if touched or holds or failure or held_open:  # it checked something: the tasks it touched
                    parts_ = block.get("parts")
                    person, ways = _pieces_block(seen, took, block["rows"], holds, reopened, parts_, held_open, touched)
                    aside = [*aside, *ways]  # the session's way to close each task the person is told to ask about
                    waited = [*filter(None, [_failed_work(unapproved)]), *undeclared_]  # work while one waited, first
                    person = words.alerted(person, [*waited, *whole, *written, *rowed])  # faults last
                else:  # nothing checked: a row only for what this turn's end tells for the first time
                    new = isinstance(unapproved, dict) and unapproved.get("new")
                    told = [
                        *filter(None, [_failed_work(unapproved) if new else None]),
                        *(undeclared_ if first_told else []),
                        *whole,
                        *written,
                    ]
                    person = words.alerted(heading, [*told, *rowed]) if told or rowed else ""
        elif (
            changed and isinstance(unapproved, dict) and unapproved.get("new")
        ):  # no frame yet, and work done all the same
            said = words.turn(
                places=[""],
                checks=[],
                uncovered=[],
                counts={},
                against=0,
                ready=False,
            )
            hid = [words.hidden_changed(len(hidden))] if hidden else []
            said = "\n".join([said, *filter(None, [_failed_work(unapproved)]), *hid])  # the failure, first
        else:  # no work changed: what stays open is told all the same, until it is mended
            if done_checks:  # a piece declared done with no change: its commands ran all the same
                _keep_lasts(seen, done_checks, _done_words(seen, finished))
            ran = frozenset(check[4] for check in done_checks)
            seen = see(project, now, watch.trust(where), deadline) if read or done_checks else seen
            routine, faults = words.held(done_checks), [*words.check_faults(done_checks), *_open_faults(seen, ran)]
            standing, fresh = _open_faults(seen), _fresh(faults, told_before)
            written = [words.commands_wrote(len(wrote))] if wrote else []  # the commands' own, once
            said = "\n".join(
                [*([words.still([*routine, *spend])] if routine or spend or faults else []), *read, *written, *faults]
            )
            # the person: a fault that stands unchanged is on the band, so nothing new shows them nothing
            person = "\n".join(
                [*([words.still([*routine, *spend])] if routine or spend or fresh else []), *read, *written, *fresh]
            )
            held_open = _holds_open(seen, block, done_checks, acted, where, session, event)
            if block["rows"] or _pieced(seen):  # in a plan: the tasks a piece done again touched, no work changed
                words_ran = {check[1] for check in done_checks}
                touched = _touched(seen, {*addresses, *again, *judge}, block["rows"], [], block.get("parts"), words_ran)
                rowed = _fresh([*words.check_faults(done_checks, rowed=True), *_open_faults(seen, ran)], told_before)
                heading = _pieces_block(seen, took, [], [], [], None, False, set())[0]
                if touched or done_checks or failure or held_open:  # it checked something
                    held_ = _held_rows(seen, done_checks)
                    parts_ = block.get("parts")
                    person, ways = _pieces_block(seen, took, block["rows"], held_, [], parts_, held_open, touched)
                    aside = [*aside, *ways]
                    aways = _aways(unplanned or [], unlinked)  # still outside the plan, each in its first words
                    person = words.alerted(person, [*aways, *written, *rowed])  # faults, last
                else:  # nothing checked: a row only for what this turn's end found, a fault told for the first time
                    person = words.alerted(heading, [*read, *written, *rowed]) if read or written or rowed else ""
    finally:  # the row is logged whatever came before it, so the next turn's end has a base that exists

        def person_stopped() -> bool:  # the person's off stopped this check: it holds no turn open, and has no way on
            return stopped or any(len(check) > 2 and check[2] == hold.STOPPED for check in done_checks)

        def text_of(late: list[str]) -> str:  # the person's block, and the way on where the turn is held open
            extra = _persons([*lines, *late])
            if heading is not None:  # in a plan, what else it tells stands under the block, or under its head alone
                return words.alerted(person or (heading if extra else ""), extra)
            return "\n".join(filter(None, [said if person is None else person, *extra]))

        def row(late: list[str]) -> dict:  # `aside`: told to this session at its next prompt, never to the person
            held = not person_stopped() and _holds_open(seen, block, done_checks, acted, where, session, event)
            kept = owed if owed is not None else [list(key) for key in sorted(reading.owed_of(_recorded(where)))]
            waited = (
                {"proposals": unapproved["proposals"], "paths": unapproved["paths"]}
                if isinstance(unapproved, dict)
                else None
            )
            return {
                "event": "turn",
                "session": session,
                "tree": now,
                "said": "\n".join(filter(None, [said, *lines, *late])),
                **({"aside": aside} if aside else {}),
                **({"standing": standing} if standing else {}),
                **({"owed": kept} if kept else {}),
                **({"unapproved": waited} if waited else {}),
                **({"outside": _outside_row(unplanned, unlinked, _pieces_now(seen))} if unplanned else {}),
                **({"way": text_of(late)} if held else {}),  # the way on, told with the next prompt where it waited
                **({"ended": True} if ended else {}),  # where it began is logged before it: no turn starts here
            }

        closed, late = _close(where, project, event, row)
    # The person reads the check as a small block, a line a row; the session is told the full sentences at its next
    # prompt, from the turn's row, a channel the person never sees.
    text = text_of(late)
    # The band's line is one line: the turn's own, not the readings'; and never the word ready, which it shows by the
    # counts alone.
    line = words.SEP.join(piece for piece in said.split("\n", 1)[0].split(words.SEP) if piece != words.READY)
    unchecked = words.check_failed(sum(1 for _, why in failed if why == failure), failure) if failure else None
    alert = (
        _alert(_persons([*lines, *late])) or unchecked or (aways[0] if aways and first_told else None)
    )  # what stays is on the band's counts
    alert = words.STOPPED_ALERT if person_stopped() else alert  # the person's own switch stopped it: said first
    # an off of another hand's: named so, with the check as the person set it
    other = (
        words.foreign(machine.SWITCH, words.when("since", ""), watch.trust(where, take=False).switch)
        if forged
        else None
    )
    alert = other if forged else alert
    shown = (
        {key: unapproved[key] for key in ("said", "files", "proposals")} if isinstance(unapproved, dict) else unapproved
    )
    alert = shown["said"] if isinstance(shown, dict) and unapproved.get("new") else alert  # the failure comes first
    out = {"systemMessage": text} if text else {}
    if not person_stopped() and _holds_open(seen, block, done_checks, acted, where, session, event):
        # the host shows a block's reason to the person, and every field beside it too: the reason is their block,
        # which the session reads as well, and how to settle each state it was told as it started
        out = {"decision": "block", "reason": text}
    held = out, line or words.STILL, seen, _anchor(closed or looked), alert
    return (*held, shown)


def _unapproved(seen: Seen, session: str, changed: list[str], now: str):
    """Files changed while the band's picker holds a proposal and nothing of it is approved, as its look before this
    turn's end named them: those of this turn that changed after the earliest of those proposals was kept, or all of
    this turn's where the work was not noted then, but any with nothing in it; and those an earlier turn's end of
    this session counted while one of the same proposals waited. With its sentence, the count, the proposals, and
    `new` where this turn changed any. None where the picker holds none; AS_WAS where no band names what it holds."""
    waits = watch.waiting(seen.where, session)
    if waits is None:
        return AS_WAS
    if not waits:
        return None
    rows = _recorded(seen.where)
    starts = [
        (row.get("id"), row.get("tree"))
        for row in rows
        if row.get("event") == "proposal" and isinstance(row.get("tree"), str)
    ]
    blank = set()
    try:
        blank = work.blank(seen.project, seen.where, seen.snap or now, changed) if changed else set()
    except work.GitFailed:  # git could not say what the files hold: each counts, as work
        pass
    if all(any(ident == wait for ident, _ in starts) for wait in waits):
        start = next(tree for ident, tree in starts if ident in waits)
        try:
            since = set(work.changed(seen.project, seen.where, start, now))
        except work.GitFailed:  # the tree the proposal named is gone: count the change as before
            since = set(changed)
    else:  # a proposal kept before its tree was noted: count the change as before
        since = set(changed)
    mine = [path for path in changed if path not in blank and path in since]
    before = next(
        (
            row.get("unapproved")
            for row in reversed(rows)
            if row.get("event") == "turn" and row.get("session") == session
        ),
        None,
    )
    if isinstance(before, dict) and set(before.get("proposals") or []) & set(waits):
        paths = sorted({*mine, *(path for path in before.get("paths") or [] if isinstance(path, str))})
    else:
        paths = sorted(mine)
    if not paths:
        return None
    return {
        "said": words.unapproved_work(len(paths), waits),
        "files": len(paths),
        "proposals": waits,
        "paths": paths,
        "new": bool(mine),
    }


def _failed_work(unapproved) -> str:
    """The fault line for work done while a proposal waited, where this turn did some: the first of the turn's."""
    return (
        words.unapproved_work(unapproved["files"], unapproved["proposals"])
        if isinstance(unapproved, dict) and unapproved.get("new")
        else ""
    )


def _close(where: Path, project: Path, event: dict, row) -> tuple[Optional[watch.Looked], list[str]]:
    """The end of an event that writes the log: what another hand changed while it ran, then its row, which the
    watch records by its digest. Where the watch's lock cannot be had the row is logged all the same, unrecorded. A
    record of the checks' last results that another hand changed makes those results unknown."""
    try:
        late: list = []

        def made(changes: list) -> dict:
            late.extend(_watch_lines(project, changes))
            if any(change.name == machine.LAST and change.kind == "foreign" for change in changes):
                late.append(machine.LAST)  # marked, and taken out again below
            return row([line for line in late if line != machine.LAST])

        closed = watch.close(where, project, event.get("hook_event_name"), _session(event), made)
        if machine.LAST in late:
            late.remove(machine.LAST)
            _unknown_lasts(project, where, closed.trust if closed else watch.trust(where, take=False))
    except machine.Locked:
        machine.log(where, row([words.locked(_tool(event))]))
        return None, [words.locked(_tool(event))]
    return closed, late


def _commanding(stack: contextlib.ExitStack, where: Path, deadline: float) -> float:
    """The commands' own lock, held on `stack` through a turn's end's commands and the commit of its turn, so two
    turn ends at once never both run a command the other ran: the deadline the commands run under, or none where
    another turn's end held the lock past the time, each command due then spent, to run at the next done."""
    try:
        stack.enter_context(machine.waited(where, machine.COMMANDS_LOCK, deadline - 60, running.waiting))
    except machine.Locked:
        return 0.0
    return deadline


def _anchor(looked: Optional[watch.Looked]) -> Optional[dict]:
    return None if looked is None else looked.anchor


def see(
    project: Path, now: Optional[str] = None, trust: Optional[watch.Trust] = None, deadline: Optional[float] = None
) -> Seen:
    """The frame, the ticks and the switch, and each claim's standing; the work is snapshot only when the reading
    is on, or when a reading is kept, since with the reading off a kept one tells what a change opened since. What
    counts as the person's is what approved.json and the switch hold and the watch took from their own hand both, so
    a tick or a switch another hand wrote is none. Only a kept reading whose evidence stands counts."""
    where, tree = machine.folder(project), claims.load(project)
    (filed, kept, unticked), (on, unswitched) = approval.read(where), machine.switch_read(where)
    trust = trust if trust is not None else watch.trust(where)
    ticks, sets, on = filed & trust.ticks, trust.sets, on and trust.switch
    apart: tuple = ()
    sets = approval.less_retired(project, tree, sets)  # a plan either tool retired is retired for good: no drift
    if machine.held_by(project):  # ticks a pull could bring are never the person's
        ticks, sets, on = set(), {}, False
    elif unticked is None:  # by the record as it stands: a plan it names stays, and is told as not approved
        tree, apart = _apart(tree, filed, kept)
    noted = tuple(
        said
        for said, fault in (
            (words.TICKS_UNREADABLE, unticked in ("unreadable", "unformed")),
            (words.SWITCH_UNREADABLE, unswitched is not None),
        )
        if fault
    )
    noted += tuple(words.mine_not_plain(name, kind) for name, kind in machine.mine_faults(where))
    plans = {plan for frame in tree.frames.values() for plan in claims.plans(frame)}
    if on or machine.readings(where, plans):  # off, a kept reading is still held to the work, to tell what a change
        # opened
        now = now or work.snapshot(project, where)
    ticked = {
        key for place, _, thing, key in hold.applying(tree, sets) if approval.hold_is_persons(ticks, place, thing)
    }
    lasts = {key: each for key, each in machine.lasts(where).items() if key in ticked}
    # a piece's command that did not hold keeps its own piece open, not its place
    commands = {
        claims.hold_tick(at, hold): key
        for key, each in piece.of(tree, sets).items()
        for at in [key[0]]
        for hold in each["holds"]
    }
    pacts = {
        claims.hold_tick(place, thing): (place, claims.plan_of(thing)) for place, thing, _ in hold.pacts(tree, sets)
    }  # opens pieces, no place
    failing = frozenset(each["place"] for key, each in lasts.items() if key not in commands and key not in pacts)
    pieced = {}
    if now is not None:
        until = deadline if deadline is not None else time.monotonic() + SEE_SECONDS
        down, crossed = _opened(tree, lasts, sets)
        kept = machine.readings(where, plans)
        pieced = reading.pieces_now(project, where, tree, now, kept, down, on, until, crossed, frozenset(ticks))
    else:  # nothing read and nothing kept: only what the person closed stands without the work
        pieced = reading.closed_alone(tree, frozenset(ticks))
    shown = recoil.standings(tree, ticks, on, sets, failing, pieced)
    return Seen(where, tree, ticks, on, shown, noted, sets, lasts, project, failing, now, pieced, apart)


def _all_apart(seen: Seen) -> bool:
    """Whether every plan of the root waits apart, as approved elsewhere: no plan stands here, so no work is outside."""
    return bool(seen.apart) and not (seen.tree.frames.get("") or {}).get("claims")


def _apart(tree: claims.Tree, ticks: set, sets: dict) -> tuple[claims.Tree, tuple]:
    """The tree less each plan of the root that the approval record here names nowhere, and those plans in order.
    Such a plan is one another harness's writer left in the frame, or another hand wrote there: it waits apart,
    neither counted, read nor in the way of ready, until it is approved here. The record is read as it stands, so a
    plan it names stays in the tree, and what of it the person's own hand did not tick is told as not approved."""
    apart = tuple(sorted(approval.unnamed(tree.frames.get(""), ticks, sets)))
    if not apart:
        return tree, ()
    return claims.Tree(frames={**tree.frames, "": claims.without(tree.frames[""], apart)}, faults=tree.faults), apart


def _done_reads(project: Path, where: Path, session: str) -> list[str]:
    """What the check of a piece just declared done will read, told with the marker before the check runs: about how
    many reader calls, by `reading.cost`; nothing with the check off, or where it reads nothing."""
    rows = [row for row in _recorded(where) if row.get("event") == "done" and row.get("session") == session]
    root = claims.load(project).frames.get("")
    if not rows or root is None or not machine.reading_on(where):
        return []
    _, _, calls = reading.cost(root["claims"], {str(rows[-1].get("words"))}, root.get("holds", []))
    return [words.done_reads(calls)] if calls else []


def _marker(project: Path, where: Path, session: str, verb: str, name: str) -> str:
    """What a marker of the tool's own does: a declaration of what the work carries, or of a piece done."""
    if verb == "done":
        return reading.done(project, where, session, name)
    return reading.declare(project, where, session, name)


def _window(project: Path, where: Path, session: str, verb: str, said: str) -> dict:
    """For a marker that declared a piece's work or its end, and was noted, the bound of that piece's window: the
    work as it stands as the marker ends, with the verb, the session and the claim it named, for the turn's end to
    tell which lines each piece changed (`piece.turn_owners`). Nothing for a marker refused, or where no snapshot
    could be had; its edits are then no piece's."""
    rows = [row for row in _recorded(where) if row.get("event") == verb and row.get("session") == session]
    if not rows:
        return {}
    named = rows[-1]
    noted = (
        words.carries_noted(str(named.get("place")), str(named.get("words")))
        if verb == "carries"
        else words.done_noted(str(named.get("words")))
    )
    if said != noted:  # refused, or naming a row other than the last one noted
        return {}
    try:
        tree = work.snapshot(project, where)
    except (work.Filters, work.GitFailed, OSError):
        return {}
    return {"session": session, "verb": verb, "place": named.get("place"), "claim": named.get("claim"), "tree": tree}


def _reads(seen: Seen, where: Path, judge) -> tuple[str, int]:
    """What a turn's end tells the band it runs, and about how many reader calls it takes: that it reads the pieces
    done in the turn and those owed, with their calls; else that it checks the turn's work. Every frame read is the
    root's plan (`claims` refuses any other place), so a turn's end with a frame is always in a plan."""
    pieces = {
        said for (place, cid), each in piece.of(seen.tree).items() for said in [each["words"]] if (place, cid) in judge
    }
    pieces |= set(owed_pieces(seen.tree, where))
    parts, _, calls = reading.cost(seen.tree.frames[""]["claims"], pieces, seen.tree.frames[""]["holds"])
    return (words.NOW_READING, calls) if parts else (words.NOW_TURN, 0)


def owed_pieces(tree: claims.Tree, where: Path) -> list[str]:
    """The pieces the last turn's end owes a reading, done with the check off or not read for a failure, by their
    words, in the plan's order."""
    owed = reading.owed_of(_recorded(where))
    return [
        each["words"]
        for (place, _), each in piece.of(tree).items()
        if any((place, claims.row_id(place, row)) in owed for row in each["rows"])
    ]


def _pieced(seen: Optional[Seen]) -> bool:
    """Whether the frame's root is taken, a frame of pieces, the one form read."""
    return seen is not None and "" in seen.tree.frames


def _tasks(seen: Seen) -> tuple[list, dict]:
    """In a root of pieces, the person's own rows as the picker numbered them, and what each other piece keeps open
    (`piece.numbered`)."""
    return piece.numbered(seen.tree)


def _amend_ways(seen: Seen, parts: Optional[dict]) -> list[str]:
    """For the session alone: each check of a piece read in the work now that did not pass, with the handle `amend`
    takes to check it by a command instead."""
    handles = {
        (row["words"], part["words"]): handle for handle, (row, part) in reading.check_handles(seen.tree).items()
    }
    return [
        words.amend_way(said, handles[(piece_, said)])
        for piece_, read in (parts or {}).items()
        for said, outcome, _ in read
        if outcome in reading.HINTED and (piece_, said) in handles
    ]


def _amended(seen: Seen) -> list[str]:
    """For the session alone, at each prompt: each piece declared done before an approved amend changed its check,
    as its new command's id shows (`ledger.REPLACES` in the plan's ledger, `.amend` in the frame), whose done stands no
    more, with its handle, till it is declared done again."""
    root = seen.tree.frames.get("")
    if root is None:
        return []
    named = {cid: handle for (_, cid), handle in reading.handles(seen.tree).items()}
    amended = {hold.get("piece") for hold in root["holds"] if AMENDED.search((hold.get("ledger") or {}).get("id", ""))}
    found = []
    for row in root["claims"]:
        cid = claims.row_id("", row)
        now = seen.pieces.get(("", cid))
        if row["words"] in amended and row["narrows"] is None and now is not None and now.done and now.moved:
            found.append(words.amend_done_again(row["words"], named.get(cid, cid[:6])))
    return found


def _row_key(seen: Seen, said: str) -> tuple:
    """The key a root row's words are read by: the root's place with the row's plan-scoped id."""
    claim = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == said)
    return ("", claims.row_id("", claim))


def finished(seen: Seen) -> set:
    """Each plan the person finished: the root frame names at least one numbered row of it (`piece.numbered`),
    and every numbered row of it stands fulfilled or rest in `seen.shown`. A plan with no numbered row never counts.
    With the check off nothing stands fulfilled, so a plan counts as finished, for retiring alone, where every piece of
    it stands closed by the person or done with its commands held at its address now (`_done_off`): nothing of it is
    said to pass, and, retired, it is never read."""
    frame = seen.tree.frames.get("")
    if frame is None:
        return set()
    numbered, _ = piece.numbered(seen.tree)
    if not numbered:
        return set()
    by_words = {claim["words"]: claim for claim in frame["claims"]}
    rows: dict = {}
    for _, _, said in numbered:
        claim = by_words[said]
        rows.setdefault(claims.plan_of(claim), []).append(claim)
    reach, closed = ledger.reach(frame), recoil.tasks(frame)
    shut = {  # each piece the person closed, or whose every task they closed: what its commands gave counts no more
        (claims.plan_of(claim), claim["words"])
        for claim in frame["claims"]
        if claim["owner"] == "work"
        and claim["narrows"] is None
        and (claim["state"] == "rest" or recoil.spent(frame, claim, reach, closed))
    }
    failed = {
        claims.plan_of(thing)
        for place, _, thing, key in hold.applying(seen.tree, seen.sets)
        if key in seen.lasts and (claims.plan_of(thing), thing.get("piece")) not in shut
    }
    standing = {
        plan
        for plan, owned in rows.items()
        if owned
        and plan not in failed
        and all(seen.shown[("", claims.row_id("", claim))].tension in ("fulfilled", "rest") for claim in owned)
    }
    left = set(rows) - standing - failed
    if seen.on or not left:
        return standing
    return standing | (_done_off(seen) & left)


def _done_off(seen: Seen) -> set:
    """With the check off, each plan every piece of which stands closed by the person, or declared done, not moved
    since, its commands held at its address now and none failing nor opened across a contract, as the chain gives it
    with no reading. None where the work cannot be snapshot, as with Git filters untrusted."""
    if not piece.of(seen.tree):
        return set()
    try:
        now = seen.snap or work.snapshot(seen.project, seen.where)
    except (work.Filters, work.GitFailed, work.GitMissing):
        return set()
    down, crossed = _opened(seen.tree, seen.lasts, seen.sets)
    pieces = reading.pieces_now(
        seen.project, seen.where, seen.tree, now, [], down, False, time.monotonic() + SEE_SECONDS, crossed
    )
    plans: dict = {}
    for (place, _), each in piece.of(seen.tree).items():
        key = (place, claims.row_id(place, each["rows"][0]))
        got = pieces.get(key)
        done = got is not None and got.done and not got.moved and got.checked and not got.failing and not got.across
        closed = getattr(seen.shown.get(key), "tension", None) == "rest"
        plans.setdefault(claims.plan_of(each["rows"][0]), []).append(done or closed)
    return {plan for plan, all_done in plans.items() if all_done and all(all_done)}


def _piece_state(seen: Seen, said: str, judged: dict, reopened: dict) -> Optional[tuple]:
    """How a piece stands for the person's block, as (outcome, why or none), or none where it passed: open again
    where its files changed since its done, failed where a check of it did not hold, as this turn's reading of it
    found, not done, or as its last reading found."""
    key = _row_key(seen, said)
    if seen.shown[key].tension in ("fulfilled", "rest"):  # passed, or closed by the person as a risk they took
        return None
    now = seen.pieces.get(key)
    if now is not None and now.across:  # opened by a contract that did not hold, from the other side
        return "failed", words.BLOCK_ACROSS
    if said in reopened:
        return "reopened", words.BLOCK_REOPENED.format(files=words.listed(reopened[said]))
    if now is not None and now.failing:
        return "failed", words.BLOCK_PIECE_FAILED
    if now is not None and now.moved:
        return "reopened", words.BLOCK_MOVED
    if said in judged:
        outcome, told = judged[said]
        return outcome, words.block_why(outcome, told) or None
    if now is None or not now.done:
        return "undone", None
    outcome = (now.reading or {}).get("outcome")
    return (
        (outcome, words.block_why(outcome, None) or None) if outcome in ("gap", "doubt", "silent") else ("unread", None)
    )


def _pieces_block(
    seen: Seen,
    took,
    rows: list,
    holds: list,
    reopened: list,
    parts: Optional[dict] = None,
    held_open: bool = False,
    touched: Optional[set] = None,
) -> tuple[str, list[str]]:
    """The person's block at a turn's end in a root of pieces, one line a task of theirs: its state, and under it each
    row that did not hold, a part read now that did not pass, or a piece open again, failed, not done or not passing
    by its last reading; then the checks, those of the pieces read where no check ran in the turn. With `touched`,
    the tasks listed are those it names, and where the turn is held open each it sends back; the head counts all.
    Beside it, for the session alone, the way to close each task the block tells the person to ask Claude to fix or
    close."""
    if not holds and parts:  # read with no check run in the turn: the checks of the pieces read, as they held there
        holds = [
            (said_, "held" if ok else "failed", None, (), False)
            for said in parts
            for said_, ok in getattr(seen.pieces.get(_row_key(seen, said)), "held", ())
        ]
    found = _task_rows(seen, rows, reopened, parts)
    sent = (  # where the turn is held open, each task the worker is sent back to settle
        {n for n, _, _, state, _, under in found if state in ("failed", "doubt") or (state == "open" and under)}
        if held_open
        else set()
    )
    listed = None if touched is None else touched | sent  # what the worker is sent back is what it reads
    settled = [  # where the person reads the way on, the session's: a close by reason alone, of a task or an extra
        words.close_way(said, words.TASK_STATES[state])
        for n, _, said, state, detail, _ in found
        if ((state in ("failed", "doubt") and not held_open) or detail == words.BLOCK_NO_PIECE)
        and (listed is None or n in listed)
    ]
    settled += _amend_ways(seen, parts)
    read = bool(parts or rows)
    unbought = bool(took.called and rows) and not any(outcome == "rests" for _, outcome, _ in rows)  # spent for none
    block = words.pieces_block(
        took, found, holds, read=read, held_open=held_open, listed=listed, off=not seen.on, unbought=unbought
    )
    return block, settled


def _touched(seen: Seen, keys, rows: list, reopened: list, parts: Optional[dict], ran: set) -> set:
    """The numbers of the person's tasks a turn's end touched, as the picker numbers them: a task whose own words it
    read, or one a piece it touched rests on. A piece is touched where it was declared done or its commands were due
    (`keys`), a part of it was read, this turn's change opened it again, or a command of it or a contract across it
    ran (`ran`, by their words)."""
    of = piece.of(seen.tree)
    pieces = {of[key]["words"] for key in keys if key in of} | set(parts or {}) | {said for said, _ in reopened}
    for frame in seen.tree.frames.values():
        for thing in frame["holds"]:
            if thing["words"] in ran and isinstance(thing.get("piece"), str):
                pieces.add(thing["piece"])
            if thing["words"] in ran and isinstance(thing.get("contract"), dict):
                pieces |= {thing["contract"]["provider"], *thing["contract"]["dependents"]}
    tasks, keeps = _tasks(seen)
    read = {said for said, _, _ in rows}
    numbers = {n for n, extra, said in tasks if said in read or (extra and said in pieces)}
    return numbers | {n for said, held in keeps.items() if said in pieces for n in held}


def _part_row(part: str, why: Optional[str]) -> str:
    """A part's row under its task: its words, and where the reader answered it otherwise when asked again, that the
    readers did not agree, since the person would not otherwise tell a wavering reader from work that is missing."""
    return f"{part}{words.SEP}{why}" if why == words.BLOCK_DOUBT_UNSETTLED else part


def _task_rows(seen: Seen, rows: list = (), reopened: list = (), parts: Optional[dict] = None) -> list:
    """Each task of the person's in a root of pieces as the block tells it, as (number, whether an extra, its words,
    its state, a detail or none, the rows under it that did not hold): by this turn's `rows` read and pieces
    `reopened`, else by what is kept, so the status and /frame-loop say what the block says."""
    tasks, keeps = _tasks(seen)
    if not tasks:
        return []
    carried = {n for numbers in keeps.values() for n in numbers}
    judged = {said: (outcome, told) for said, outcome, told in rows}
    moved, parts = dict(reopened), parts or {}
    frame = seen.tree.frames[""]
    reach, claims_ = ledger.reach(frame), {claim["words"]: claim for claim in frame["claims"]}
    number = {(claims_[said].get("ledger") or {}).get("id"): n for n, _, said in tasks if said in claims_}
    under: dict = {}
    for said, numbers in keeps.items():
        labels = {part["words"]: part for part in (claims_[said].get("ledger") or {}).get("parts") or []}
        state = _piece_state(seen, said, judged, moved)
        taken = _taken(seen, said) if state and state[0] == "unread" else None  # its row, with why: no part is read
        got = None if taken else parts.get(said)
        kept = _kept_parts(seen, said) if state and not got and state[0] in KEPT_OUTCOMES else []
        for part, outcome, why in got or kept:  # a part that did not pass: under the tasks it rests on alone
            on = {number[i] for i in reach.get(labels.get(part, {}).get("id"), set()) if i in number} or numbers
            for n in on if outcome != "rests" else ():
                under.setdefault(n, []).append((outcome, _part_row(part, why)))
        for n in numbers if state and not got and not kept else ():  # undone, open again or failing: every task
            under.setdefault(n, []).append((state[0], f"{said}{words.SEP}{taken}" if taken else said))
    found = []
    for n, extra_, said in tasks:
        tension = seen.shown[_row_key(seen, said)].tension
        mine = shown_ = under.get(n, [])
        taken = None
        if extra_:  # a piece the person kept as extra: its parts under it, its own state on its line alone
            state = _piece_state(seen, said, judged, moved)
            taken = _taken(seen, said) if state and state[0] == "unread" else None  # why, on its line: no part read
            got = [] if taken else parts.get(said) or []
            shown_ = [(outcome, _part_row(part, why)) for part, outcome, why in got if outcome != "rests"]
            mine = shown_ or ([(state[0], said)] if state and not got else [])
            shown_ = shown_ or [row for row in mine if row[0] == "undone"]  # carried, not done: said under it
        now = seen.pieces.get(_row_key(seen, said))
        kept = None if said in judged else ((now.reading if now else None) or {}).get("outcome")
        judged_ = {**judged, **({said: (kept, reading.kept_why(now.reading if now else None))} if kept else {})}
        state, detail = _task_state(seen, tension, said, judged_, mine, n in carried or extra_, extra_)
        if extra_ and state == "open" and any(got == "reopened" for got, _ in mine):  # on its own line, as it has none
            detail = words.STATE_OPEN_AGAIN
        if taken and state == "open":  # an extra whose lines later work took over: why, on its own line
            detail = taken
        found.append((n, extra_, said, state, detail, shown_))
    return found


KEPT_OUTCOMES = ("gap", "doubt", "silent")  # a piece's state that is its kept reading's, as its parts found


def _kept_parts(seen: Seen, said: str) -> list:
    """The parts of a piece not read now that its kept reading at its address found did not pass, as (part, outcome,
    why), so the block holds open only the tasks each reaches, as the band does (`recoil.holding`)."""
    now = seen.pieces.get(_row_key(seen, said))
    return [(part, outcome, None) for part, outcome in (now.parts if now is not None else ()) if outcome != "rests"]


def _task_state(
    seen: Seen, tension: str, said: str, judged: dict, under: list, carried: bool, extra: bool = False
) -> tuple:
    """How a task of the person's stands at a turn's end, as (state, detail or none): closed by them; failed where the
    work under it was found missing or a command failed, or its own words were missing; doubt, told open, where a row
    under it or its own words were not seen or not sure, the rows or the cause saying why, never a verdict on its
    words; passed; skipped with the check off; open, read at the next turn's end, where it is due and not read yet;
    else open, and where nothing of the work rests on it, open with the person's way on."""
    own, told = judged.get(said, ("rests", None))
    why = words.block_why(own, told) or words.OUTCOME_WHYS.get(own)  # where its own words did not pass, why
    if tension == "rest":
        return "rest", None
    if any(got in ("gap", "failed") for got, _ in under):  # the work found missing, or a command failed
        return "failed", None
    if own == "gap":  # every row under it held, and its own words were missing: why, after them
        return "failed", why
    if any(got in ("silent", "doubt") for got, _ in under):  # not seen or not sure: open, its rows say why
        return "doubt", None
    if own in ("silent", "doubt"):  # its own words not seen or not sure: open, and the cause after them
        return "doubt", why or words.BLOCK_STATES[own]
    if tension == "fulfilled":
        return "rests", None
    if not seen.on:
        return "off", words.BLOCK_SKIPPED
    if own == "unread" and told:  # its own words could not be read now: why, and the way on
        return "open", why
    if tension == "unread" and not extra:  # due, every piece under it passed: read at the next turn's end
        return "open", words.BLOCK_DUE
    return "open", None if carried else words.BLOCK_NO_PIECE  # from an older frame or one made by hand


def _holds_open(
    seen: Optional[Seen], block: dict, done_checks: list, acted: bool, where: Path, session: str, event: dict
) -> bool:
    """Whether this turn's end holds the turn open: once a turn, only a turn that changed the work, declared a piece
    or missed a row owed to it, never while the person's picker holds a proposal, which may settle it, and where the
    recoil finds what to settle."""
    if not acted or event.get("stop_hook_active") or watch.waiting(where, session):
        return False
    if _goes_on(_recorded(where), session):  # a turn the way on started is held once, as the host holds a turn once
        return False
    return _recoil(seen, block, frozenset(check[4] for check in done_checks if check[2] != "held"))


def _owed_miss(rows: list, session: str, block: dict, seen: Optional[Seen]) -> bool:
    """Whether this turn's end read now a row of the root owed to this session, and that row failed, was not seen or
    not sure: the turn's own act, though it changed nothing, as the check that could not run before has run now. A
    row owed to another session, or a miss kept from an earlier reading, is none, so one miss holds one turn."""
    if seen is None or not seen.on or not block["rows"]:
        return False
    owed = reading.owed_to(rows, session)
    missed = {said for said, found, _ in block["rows"] if found in reading.HINTED}
    return any(
        each["words"] in missed and ("", claims.row_id("", each)) in owed
        for each in seen.tree.frames.get("", {}).get("claims", [])
    )


def _goes_on(rows: list, session: str) -> bool:
    """Whether the session's newest prompt is the way on of the turn held before it, sent by the band as its own
    message: that turn's end holds nothing more, whatever the band could mark on it, so no turn of the session is
    held twice in a row by the same block."""
    prompts = [n for n, row in enumerate(rows) if row.get("event") == "prompt" and row.get("session") == session]
    if not prompts:
        return False
    ways = [
        row["way"]
        for row in rows[: prompts[-1]]
        if row.get("event") == "turn" and row.get("session") == session and isinstance(row.get("way"), str)
    ]
    asked = rows[prompts[-1]].get("asked")
    return bool(ways) and asked == ledger.asked_digest(ledger.folded(ways[-1]))


def _recoil(seen: Optional[Seen], block: dict, failed: frozenset = frozenset()) -> bool:
    """Whether a turn's end in a root of pieces holds the turn open, for the worker to settle what its block lists: a
    part of a piece judged now that did not pass, a task read now whose own words did not, a piece opened again,
    failed or unchecked where it holds a task open, an extra the person kept whose own command failed in this turn, a
    task whose kept reading did not pass, or a contract that did not hold. A piece carried and not yet declared done
    holds nothing: a piece spans turns, and a turn may end to wait. With the check off, nothing a reader said holds it
    open: only a piece, an extra or a contract whose command did not hold in this turn, by the keys in `failed`. A
    mismatch under tasks the person closed alone holds nothing."""
    if seen is None or not _pieced(seen):
        return False
    frame = seen.tree.frames[""]
    reach, rows = ledger.reach(frame), {claim["words"]: claim for claim in frame["claims"]}
    tasks = {
        (c.get("ledger") or {}).get("id"): c for c in frame["claims"] if c["owner"] == "parts" and not c["narrows"]
    }
    for said, outcome, _ in block["rows"]:
        row = rows.get(said)
        if row is None or outcome in ("rests", "unread") or row["state"] != "open":
            continue
        if row["owner"] == "parts":  # a task read in its own words, everything resting on it passed
            return True
        labels = {part["words"]: part for part in (row.get("ledger") or {}).get("parts") or []}
        for part, got, _ in (block.get("parts") or {}).get(said, []):
            above = [
                tasks[ident] for ident in sorted(reach.get(labels.get(part, {}).get("id"), set())) if ident in tasks
            ]
            if got not in ("rests", "unread") and not (above and all(each["state"] != "open" for each in above)):
                return True
    told = {said for said, *_ in block["rows"]}
    failing = {hold.get("piece") for hold in frame["holds"] if claims.hold_tick("", hold) in failed}
    # an extra the person kept is a numbered row of its own, no task above it: its command failed now sends it back
    extras = {said for _, extra, said in _tasks(seen)[0] if extra and said in failing} if failing else set()
    for row in frame["claims"]:  # a piece moved, failed or unchecked where it holds a task open: never one not done
        if row["owner"] != "work" or row["narrows"] is not None or row["state"] != "open" or row["words"] in told:
            continue
        if not seen.on and row["words"] not in failing:  # the check off: a command that failed now, alone
            continue
        state = _piece_state(seen, row["words"], {}, {})
        now = seen.pieces.get(("", claims.row_id("", row)))
        unchecked = state and state[0] == "unread" and now is not None and now.done and not now.checked
        held = recoil.holding("", frame, row, seen.pieces, reach)
        above = [ident for ident in sorted(held) if ident in tasks and tasks[ident]["state"] == "open"]
        left = state and (state[0] in ("failed", "reopened", *KEPT_MISSES) or unchecked)
        extra_failed = state and state[0] == "failed" and row["words"] in extras
        if (extra_failed or (left and above)) and row["predicts"] != "open":
            return True
    for row in tasks.values():  # a task whose own reading, kept at its address and not read now, did not pass
        now = seen.pieces.get(("", claims.row_id("", row)))
        outcome = ((now.reading if now else None) or {}).get("outcome")
        if seen.on and row["words"] not in told and row["state"] == "open" and outcome in KEPT_MISSES:
            return True
    for place, thing, _ in hold.pacts(seen.tree, seen.sets):  # a contract that did not hold: the pieces across it open
        sides = _crossed(seen.lasts.get(claims.hold_tick(place, thing), {}))
        if sides and (seen.on or claims.hold_tick(place, thing) in failed):
            return True
    return False


def _commands_wrote(project: Path, where: Path, now: str, owners: Optional[dict]) -> tuple:
    """What a turn's end's commands wrote: the paths that differ after them from the work as the turn left it, the tree
    the turn is kept at, and the owners followed to it, each line they changed no piece's (`piece.follow`). Where the
    work cannot be taken again, the turn is kept as it stood before them."""
    try:
        after = work.snapshot(project, where)
    except (work.Filters, work.GitFailed, OSError):
        return [], now, owners
    if after == now:
        return [], now, owners
    wrote = work.changed(project, where, now, after)
    return wrote, after, None if owners is None else piece.follow(project, where, owners, now, after)


def _replaced(seen: Seen, held: work.Chain, changed: list[str]) -> list[str]:
    """The line for the files held whole that this turn's change passed from a passed piece to another piece's
    window, counted with the passed pieces that held them (`piece.replaced`); none where there are none. A piece
    passed where every row of it stands passed."""
    passed = {
        cid
        for (place, cid), each in piece.of(seen.tree).items()
        if all(
            getattr(seen.shown.get((place, claims.row_id(place, row))), "tension", None) == "fulfilled"
            for row in each["rows"]
        )
    }
    files, pieces = piece.replaced(held, changed, passed)
    return [words.whole_replaced(len(files), len(pieces))] if files else []


def _pieces_now(seen: Seen) -> list[str]:
    """The claim id of each piece of the plan as it stands: a plan approved later shows by one this does not hold."""
    return sorted(cid for _, cid in piece.of(seen.tree))


def _outside_kept(seen: Seen, rows: list) -> list[str]:
    """The files the newest turn's end told outside the plan, where they still are: none once a plan is approved
    after it, which a piece it did not know shows; none a piece carried since took whole, as the owners the newest
    turn's end kept show; and none gone or blank in the work as it stands. What is read never turns on them; they
    are told in the block and counted on the band."""
    turns = [row for row in rows if row.get("event") == "turn"]
    kept = turns[-1].get("outside") if turns else None
    if not _pieced(seen) or not isinstance(kept, dict) or not isinstance(kept.get("pieces"), list):
        return []
    if not set(_pieces_now(seen)) <= set(kept["pieces"]):
        return []
    paths = [path for path in kept.get("paths") or [] if isinstance(path, str)]
    turn = None
    if paths and seen.project is not None:  # the chain is read once an event, and kept
        snaps = work.chain(seen.project, seen.where).snaps
        turn = next((snap for snap in reversed(snaps) if snap.kind == "turn" and snap.owners is not None), None)
    owners = dict(turn.owners) if turn is not None else {}
    paths = [path for path in paths if not piece.owned(owners.get(path))]
    if paths and seen.project is not None and seen.snap is not None:  # a file gone, or blank, is no work left
        there = work.entries(seen.project, seen.where, seen.snap, paths)
        blank = work.blank(seen.project, seen.where, seen.snap, [path for path in paths if path in there])
        paths = [path for path in paths if path in there and path not in blank]
    return paths


def _unlinked_kept(rows: list, paths: list) -> list[str]:
    """Of the files kept outside the plan, those the newest turn's end told as changed while a task stood open: each
    keeps the line it was first told by, so a task settled since never words it again."""
    turns = [row for row in rows if row.get("event") == "turn"]
    kept = turns[-1].get("outside") if turns else None
    held = kept.get("unlinked") if isinstance(kept, dict) else None
    return [path for path in paths if isinstance(held, list) and path in held]


def _aways(paths: list, unlinked: list) -> list[str]:
    """The person's lines for files changed while no piece was carried: those changed while a task stood open as not
    linked to a task, the rest as outside one."""
    rest = len(paths) - len(unlinked)
    return [*([words.not_linked(len(unlinked))] if unlinked else []), *([words.outside_plan(rest)] if rest else [])]


def _outside_row(paths: list, unlinked: list, pieces: list) -> dict:
    """What a turn's row keeps of the files outside the plan: the files, the plan's pieces then, and which of them were
    changed while a task stood open."""
    return {"paths": paths, "pieces": pieces, **({"unlinked": unlinked} if unlinked else {})}


def _carried_before(rows: list, session: str) -> dict:
    """The piece an earlier turn of the session left carried, with no done since, as `reading.declared` gives a
    turn's own: a carry lasts until its done or the next carry. Nothing where none stands."""
    last = machine.turn_start(rows, session)
    claim = piece.carried_on(rows[: last + 1], session)
    found = [
        row
        for row in rows[: last + 1]
        if row.get("event") == "carries" and row.get("session") == session and row.get("claim") == claim
    ]
    return {(found[-1].get("place"), claim): found[-1].get("words")} if claim is not None and found else {}


def _undeclared(seen: Seen, ours: list[str], mine: dict, finished: dict, strayed) -> list[str]:
    """The paths of this turn's own change in a root of pieces that it changed while no piece was carried, so that
    their work is no piece's: all of it where the turn declared no piece, else each a stretch outside every window
    changed (`piece.turn_owners`). Told at the turn's end, to the person and the session alike."""
    if not _pieced(seen) or _all_apart(seen):
        return []
    return list(ours) if not mine and not finished else [path for path in ours if path in strayed]


def _turned(
    project: Path, where: Path, held: work.Chain, began: Optional[str], now: str, changed: list[str]
) -> tuple[list[str], list[str]]:
    """The paths of `changed`, the change since the last turn's end, that this session's turn itself changed, from
    the snapshot of its prompt, and those that changed before that prompt alone, outside the turn. A turn gone on
    after its end, as one its Stop hook sent back, so owns only what changed since that end. Where the chain holds no
    prompt of it, all of `changed` is the turn's."""
    at = held.index(began)
    if at is None:
        return list(changed), []
    ours = set(work.changed(project, where, held.snaps[at].tree, now))
    return [path for path in changed if path in ours], [path for path in changed if path not in ours]


def _holes(seen: Seen) -> list:
    """Each file of the work as it stands that lies in no claim's place: a hole, so the frame is not at rest. None
    while every plan waits apart, as no plan stands here for work to lie outside of: the band, the status and ready
    alike."""
    if _all_apart(seen):
        return []
    try:
        snap = seen.snap or work.snapshot(seen.project, seen.where)
        return _outside(seen, work.paths(seen.project, seen.where, snap), snap)
    except work.GitFailed:
        return []


def _outside(seen: Seen, paths: list[str], snap: str) -> list:
    """The paths in no claim's place, but each that the snapshot holds as a file with nothing in it but whitespace,
    which is no work: neither named nor counted."""
    found = claims.uncovered(seen.tree, paths)
    try:
        blank = work.blank(seen.project, seen.where, snap, found) if found else set()
    except work.GitFailed:  # git could not say what the files hold: each is named, as work
        blank = set()
    return [path for path in found if path not in blank]


def _done_words(seen: Seen, finished: dict) -> frozenset:
    """The words of each piece declared done in this turn."""
    return frozenset(
        claim["words"]
        for place, frame in seen.tree.frames.items()
        for claim in frame["claims"]
        if (place, claims.row_id(place, claim)) in finished
    )


def _opened(tree: claims.Tree, lasts: dict, sets: Optional[dict] = None) -> tuple[frozenset, frozenset]:
    """The pieces held open by what did not hold, as the last results keep them: each whose own command failed, and
    each a plan's contract opened across it, with those across it apart. The turn's end's reading of tasks takes the
    same, so a task is never due while a contract under it does not hold."""
    commands = {
        claims.hold_tick(key[0], each_hold): key
        for key, each in piece.of(tree, sets).items()
        for each_hold in each["holds"]
    }
    pacts = {
        claims.hold_tick(place, thing): (place, claims.plan_of(thing)) for place, thing, _ in hold.pacts(tree, sets)
    }
    down = {commands[key] for key in lasts if key in commands}
    crossed = frozenset(
        (place, claims.claim_id(place, said, plan))
        for key in lasts
        if key in pacts
        for (place, plan) in [pacts[key]]
        for said in _crossed(lasts[key])
    )
    return frozenset(down | crossed), crossed


def _crossed(last: dict) -> list:
    """The pieces a plan's contract that did not hold opened across it, as its last result keeps them."""
    held = last.get("across")
    return [said for said in held if claims.is_text(said)] if isinstance(held, list) else []


def _keep_lasts(seen: Seen, checks: list[tuple], done: frozenset = frozenset()) -> None:
    """Keeps the last result of each check that ran and did not hold, and lets go of each that held, as the hooks'
    own write, which the watch records: a plan's contract's with the pieces it opens across it, by the pieces of it
    declared done."""
    held = _lasts_after(seen, checks, done)
    if held != machine.lasts(seen.where):
        watch.kept(seen.where, (machine.LAST,), lambda: machine.keep_lasts(seen.where, held))


def _lasts_after(seen: Seen, checks: list[tuple], done: frozenset = frozenset()) -> dict:
    """The checks' last results as they stand once `checks` ran: each that did not hold kept, a plan's contract's
    with the pieces it opens across it, and each that held let go."""
    held = dict(seen.lasts)
    pacts = {claims.hold_tick(place, thing): named for place, thing, named in hold.pacts(seen.tree, seen.sets)}
    for kind, name, result, _, key, place, *_ in checks:
        if result == hold.STOPPED:  # the person stopped it: its last result that ran stands as it was
            continue
        if result in machine.RISES:
            sides = hold.across(pacts[key], done) if key in pacts else []  # a plan's contract: the pieces across it
            sides = sorted(set(sides) | set(_crossed(seen.lasts.get(key, {}))))  # open across it until it holds
            held[key] = {
                "place": place,
                "kind": kind,
                "name": name,
                "result": result,
                **({"across": sides} if sides else {}),
            }
        else:
            held.pop(key, None)
    return held


def _unknown_lasts(project: Path, where: Path, trust: watch.Trust) -> None:
    """Where another hand changed the checks' last results, none of them is known: each of the person's checks is
    kept as of unknown result, which opens its place until it runs and holds."""
    seen = see(project, trust=trust)
    held = {
        key: {"place": place, "kind": kind, "name": thing["words"], "result": "unknown"}
        for place, kind, thing, key in hold.applying(seen.tree, seen.sets)
        if kind != "path" and approval.hold_is_persons(seen.ticks, place, thing)
    }
    watch.kept(where, (machine.LAST,), lambda: machine.keep_lasts(where, held))


def _place_told(seen: Seen, place: str, handles: dict) -> list[str]:
    frame = seen.tree.frames[place]
    lines, unticked = [words.at(place)], 0
    # in a root of pieces, a task the block says more of than open is told as the block tells it: its state, why, and
    # the way on; one due and not yet read keeps its own line, which says so
    found = _task_rows(seen) if place == "" else []
    tasks = {said: (state, detail) for _, _, said, state, detail, _ in found if state != "open" or detail}
    owed = reading.owed_of(_recorded(seen.where)) if seen.on else set()
    for claim in frame["claims"]:
        key = (place, claims.row_id(place, claim))
        standing = seen.shown[key]
        if standing.tension == "project":
            unticked += 1
            continue
        if tasks.get(claim["words"], ("rests",))[0] not in ("rests", "rest"):
            against = claim["predicts"] if standing.mismatch else None
            lines.append(words.task_told(claim["words"], *tasks[claim["words"]], against))
        else:
            said = words.claim(standing.tension, claim["words"], claim["predicts"], standing.mismatch, claim)
            why = _status_why(seen, key, owed) if standing.tension == "unread" else None
            lines.append(words.SEP.join([said, why]) if why else said)
        lines += [words.handle(handles[key])] if key in handles else []
    if unticked:
        lines.append(words.projects_here(unticked, claims.file_of(place)))
    lines += [words.hold(each, approval.hold_is_persons(seen.ticks, place, each)) for each in frame["holds"]]
    lines += _drift_told(seen, place)
    lines += [words.last_failed(each["result"], each["name"]) for each in seen.lasts.values() if each["place"] == place]
    return lines


def _status_why(seen: Seen, key: tuple, owed: set) -> Optional[str]:
    """Why a row the status tells as not read is not, so no row stands without a state or a reason: its piece not
    done, its reading owed to the next turn's end, or later work that took its lines over. The check off is said in
    the status's head."""
    why = _why_unread(seen, key, {})
    if why == "undone":
        return words.NOT_READ_STATES["undone"]
    if key in owed:
        return words.BLOCK_DUE
    return why if why not in (None, "off", words.NO_WORK) else None


def _drift_told(seen: Seen, place: str) -> list[str]:
    """What of a place is not as the person ticked it, and each of their holds gone from its file, held still. A
    place whose file is left out is told as left out, not as each of its things gone."""
    file = claims.file_of(place)
    frame, sets = seen.tree.frames.get(place), seen.sets.get(place)
    drift = [] if place in seen.tree.faults else claims.drift(frame, sets, seen.ticks, place)
    if not drift:
        return [words.hold_gone(file, each) for each in seen.sets[place]["holds"]] if place in seen.tree.faults else []
    frame = seen.tree.frames.get(place) or claims.empty_pieces(place)
    gone = [hold for hold in seen.sets[place]["holds"] if hold not in frame["holds"]]
    return [words.unlike(file, drift), *(words.hold_gone(file, each) for each in gone)]


def _open_faults(seen: Seen, ran: frozenset = frozenset()) -> list[str]:
    """What stays open whether or not the work changed, a fault line each, told after a turn's line: each check that
    did not hold at its last run and was not run again, each frame file left out in its own line, so nothing it holds
    is read, and each place not as the person ticked it."""
    found = [
        words.still_failed(each["result"], each["name"]) for key, each in sorted(seen.lasts.items()) if key not in ran
    ]
    found += [seen.tree.faults[place] for place in sorted(seen.tree.faults)]
    found += [words.approved_apart(claims.file_of(""), len(seen.apart))] if seen.apart else []
    for place in sorted(set(seen.sets) - set(seen.tree.faults)):
        drift = claims.drift(seen.tree.frames.get(place), seen.sets[place], seen.ticks, place)
        if drift:
            found.append(words.unlike(claims.file_of(place), drift))
    return found


def _turn_faults(seen: Seen, checks: list, gone: Optional[str] = None, hidden=(), rowed: bool = False) -> list[str]:
    """Each fault a turn's end tells, a line of its own after its line, last: what its change was read against where
    the last base is gone, files hidden that changed, each check that did not hold, and what stays open. With
    `rowed` the person's block holds each check that ran as a row, so its result is not told again."""
    return [
        *([words.base(gone)] if gone else []),
        *([words.hidden_changed(len(hidden))] if hidden else []),
        *words.check_faults(checks, rowed),
        *_open_faults(seen, frozenset(check[4] for check in checks)),
    ]


def _why_unread(seen: Seen, key: tuple, unread: dict) -> Optional[str]:
    """Why a claim of the person's was not read, where it was not: the reading off, opened by a change since its last
    done, not ticked, its piece not done, or the reason this turn's reading of it gave; None where it was read, or
    nothing more is known than that no reading of it stands."""
    tension = seen.shown[key].tension
    if tension == "opened":
        return "opened"
    if tension == "project":
        return "unticked"
    if tension != "unread":
        return None
    if not seen.on:
        return "off"
    if key in seen.pieces and not seen.pieces[key].done:
        return "undone"  # a row of a piece waits for its piece to be done
    place, cid = key
    claim = next(each for each in seen.tree.frames[place]["claims"] if claims.row_id(place, each) == cid)
    why = unread[key][1] if key in unread else None
    if claim["owner"] == "parts":
        return why or "undone"  # a task above its pieces: read once due, at a piece's done
    if why in (None, words.NO_WORK) and claim["step"] is not None:  # its lines rewritten in other pieces' windows
        return _taken_over(seen, place, claim) or why
    return why  # a piece its commands alone show has no step by design, and never wants one


def _taken_over(seen: Seen, place: str, claim: dict) -> Optional[str]:
    """Why a row of a piece done is never read, where later work rewrote every line the piece changed: the pieces
    whose windows own them now, by their words (`piece.taken_by`); none where it still holds work of its own. Asked only
    with the check on, where `see` always took the work."""
    frame = seen.tree.frames[place]
    cid = claims.claim_id(place, claims.piece_of(frame, claim) or claim["words"], claims.plan_of(claim))
    held = work.chain(seen.project, seen.where)
    named = {key[1]: each["words"] for key, each in piece.of(seen.tree).items() if key[0] == place}
    taken = piece.taken_by(seen.project, seen.where, held, cid, seen.snap)
    return words.taken_over([named[each] for each in taken if each in named]) if taken else None


def _taken(seen: Seen, said: str) -> Optional[str]:
    """The reason `_why_unread` gives a piece of the root not read, where later work took over its lines."""
    why = _why_unread(seen, _row_key(seen, said), {})
    return why if words.taken(why) else None


def _turn_told(
    seen: Seen,
    changed: list[str],
    checks: list[tuple],
    spend: list = (),
    ways: Optional[list] = None,
    unread: Optional[dict] = None,
    rowed: bool = False,
) -> str:
    ways = ways if ways is not None else recoil.borne(seen.tree, changed)
    counts, whys = {key: 0 for key in TENSION}, _whys(seen, ways, unread)
    for key in ways:
        tension = seen.shown[key].tension
        counts[tension if tension in counts else "open"] += 1
    uncovered = _outside(seen, changed, seen.snap or work.snapshot(seen.project, seen.where))
    ready = (
        not uncovered and recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets, seen.failing) and not _holes(seen)
    )
    return words.turn(
        places=sorted({claims.deepest(seen.tree, path) or "" for path in changed}),
        checks=checks,
        uncovered=uncovered,
        counts=counts,
        against=sum(1 for key in ways if seen.shown[key].mismatch),
        ready=ready,
        spend=tuple(spend),
        unread=tuple(whys.items()),
        rowed=rowed,
    )


def _standing(where: Path, session: str) -> list[str]:
    """The standing faults this session's last turn's end kept: each told to the person once, where it first showed,
    and on the band while it stands."""
    for row in reversed(_recorded(where)):
        if row.get("event") == "turn" and row.get("session") == session:
            held = row.get("standing")
            return [each for each in held if isinstance(each, str)] if isinstance(held, list) else []
    return []


def _fresh(faults: list[str], told: list[str]) -> list[str]:
    """The faults for the person's message: each new one, or one whose words changed; one that stands as it was told
    lives on the band and /frame-loop, never told again. The session is told them all."""
    return [each for each in faults if each not in told]


def _whys(seen: Seen, ways: list, unread: Optional[dict]) -> dict:
    """Why each claim the change bears on was not read, counted by reason: none where it was read."""
    whys = {}
    for key in ways:
        why = _why_unread(seen, key, unread or {})
        if why is not None:
            whys[why] = whys.get(why, 0) + 1
    return whys


def _held_rows(seen: Seen, checks: list[tuple]) -> list[tuple]:
    """Each hold and contract check that ran at this turn's end, as a row of the person's block: its words, its result,
    how a command that failed ended or the paths it keeps untouched, the paths a path's hold found touched, whether it
    left something running, and the seconds it had. A check not run for want of the person's tick is no row; the
    turn's line counts it."""
    things = {key: thing for _, _, thing, key in hold.applying(seen.tree, seen.sets)}
    found = []
    for check in checks:
        kind, name, result, paths, key, *more = check
        if result == "unticked":
            continue
        thing = things.get(key, {})
        code = more[1] if len(more) > 1 and result == "failed" else None  # how a command that failed ended
        detail = ", ".join(thing.get("untouched") or []) or None if kind == "path" else words.exited(code)
        found.append(
            (
                thing.get("words", name),
                result,
                detail,
                tuple(paths) if kind == "path" else (),
                "lingers" in paths and kind != "path",
                words.given(check),
            )
        )
    return found


def _recorded(where: Path) -> list[dict]:
    """The log's last rows that a hook wrote, as the watch recorded each by its digest: a row any other hand appended
    is never told to a session, nor taken as the base of a turn."""
    known = watch.recorded(where)
    return [row for row in machine.tail(where) if claims.digest("row", row) in known]


def _base(held: work.Chain, session: str) -> Optional[str]:
    """The tree the last turn's end saw, of any session, so work that landed between turns counts too; before any,
    where this session's turn began: from the chain of the hooks' own snapshots, never from a log row."""
    for snap in reversed(held.snaps):
        if snap.kind == "turn":
            return snap.tree
    return getattr(_began(held, session), "tree", None)


def _began(held: work.Chain, session: str):
    """Where this session's turn began: its first prompt since its last turn's end. A prompt event in mid-work, as a
    background task's ending the host hands the session, or a line the person sends while it works, moves nothing,
    so a piece done before it is read at the turn's end."""
    first = None
    for snap in reversed(held.snaps):
        if snap.session != session:
            continue
        if snap.kind == "turn":
            break
        first = snap  # a prompt: the one other kind the chain holds (work.chain)
    return first


MARK_SECONDS = 5  # how long a commit waits for another's: a commit takes a moment, a prompt's hook 30 s in all


def _mark(
    project: Path,
    where: Path,
    tree: str,
    kind: str,
    session: str,
    began: Optional[str] = None,
    carries: tuple = (),
    done: tuple = (),
    addresses: Optional[dict] = None,
    checked: Optional[dict] = None,
    owners: Optional[dict] = None,
    left: Optional[dict] = None,
) -> str:
    """A snapshot committed to the chain, and the chain's head written to name it, as the hooks' own write: one commit
    at a time, the head read and written under a lock of their own, so a prompt's and a turn's end's at once never
    leave one out of the chain. Held past MARK_SECONDS by another, it commits all the same, as it did before."""
    with contextlib.ExitStack() as one:
        with contextlib.suppress(machine.Locked):
            one.enter_context(machine.waited(where, machine.MARK_LOCK, time.monotonic() + MARK_SECONDS))
        commit = work.mark(project, where, tree, kind, session, began, carries, done, addresses, checked, owners, left)
        watch.kept(where, (machine.SNAPSHOTS,), lambda: machine.write_whole(where / machine.SNAPSHOTS, commit + "\n"))
    return commit


def _band(
    project: Path,
    session: str,
    line: str,
    seen: Optional[Seen],
    anchor: Optional[dict] = None,
    alert=None,
    unapproved=AS_WAS,
    checked: bool = False,
) -> None:
    """The band's line: what the event said, the tension with what needs the person's eye, counted anew where the
    event saw the frame and otherwise as the last line had them, and the alert the band shows in their place, a
    failure or another hand's change: None for none, AS_WAS for the one the last line had. Work done while a proposal
    waited stays, AS_WAS, while the band's newest look names one of its proposals as still in the picker."""
    where = machine.folder(project)
    held = machine.live(where, session)
    if unapproved is AS_WAS:
        was, waits = held.get("unapproved"), watch.waiting(where, session) or []
        unapproved = was if isinstance(was, dict) and set(was.get("proposals") or []) & set(waits) else None
    if seen is None:
        if not isinstance(held.get("tension"), dict):
            with contextlib.suppress(work.Filters):  # stopped before any snapshot: the line still says why
                seen = see(project)
        was = held.get("tension") if isinstance(held.get("tension"), dict) else dict.fromkeys(TENSION, 0)
        tension = was if seen is None else _tension(seen)
        flags = (held.get("flags") if isinstance(held.get("flags"), dict) else {}) if seen is None else _flags(seen)
    else:
        tension, flags = _tension(seen), _flags(seen)
    if seen is None:
        parts = held.get("parts") if isinstance(held.get("parts"), dict) else None
        was = held.get("faults")
        faults = [each for each in was if isinstance(each, str)] if isinstance(was, list) else []
        tasks = held.get("tasks") if isinstance(held.get("tasks"), list) else []
    else:
        parts, faults = _parts(seen), _open_faults(seen)  # each standing fault, for /frame-loop while it stands
        tasks = _open_tasks(seen)
    if alert is AS_WAS:
        alert = held.get("alert") if isinstance(held.get("alert"), str) else None
    machine.set_live(
        where, session, line, tension, time.time(), anchor, flags, alert, unapproved, parts, faults, tasks, checked
    )


def _asked(event: dict) -> dict:
    """The digest of the person's message as the band keeps it in their request, so a ledger answers only a request
    they sent (`ledger.sent`); nothing where the prompt is not text."""
    said = event.get("prompt")
    return {"asked": ledger.asked_digest(ledger.folded(said))} if isinstance(said, str) and said.strip() else {}


def prompts(where: Path, current: bool = True) -> set:
    """The digests of the messages the person sent, as the prompt hook kept them in rows the watch recorded. With
    `current`, only those after the newest approval where any later message stands: a new plan then answers the request
    that stands, not one finished. Before their next message, the approved request may still be laid out. A plan brought
    back with a reason asks for every message, since it answers the request it was approved under."""
    boundary = watch.request_boundary(where) if current else None
    rows = [row for row in _recorded(where) if row.get("event") == "prompt" and isinstance(row.get("asked"), str)]
    held, how = watch._read(where)
    lost = (
        current
        and boundary is None
        and how == "ok"
        and held["kept"]["sets"]
        and not any(entry["by"] == "hand" and entry.get("sets") for entry in held["chain"].values())
    )
    if lost:  # an older watch trimmed its approval away: only a message after all it still keeps can stand
        oldest = watch._numbers(held)[0] if held["chain"] else 0
        return {row["asked"] for row in rows if watch.after(row, oldest)}
    if boundary is not None:
        rows = [row for row in rows if watch.after(row, boundary)] or rows
    return {row["asked"] for row in rows}


def as_it_stands(project: Path) -> Optional[dict]:
    """The line as the hooks would write it now, with no event's sentence: for a session whose own line is not yet
    written, so the band has what is open to say; None where the work cannot be seen, as with Git filters untrusted.
    It writes nothing."""
    try:
        seen = see(project)
    except work.Filters:
        return None
    return {
        "line": "",
        "tension": _tension(seen),
        "flags": _flags(seen),
        "faults": _open_faults(seen),
        "tasks": _open_tasks(seen),
        "parts": _parts(seen),
    }


def _open_tasks(seen: Seen) -> list:
    """The person's tasks that neither passed nor were closed by them, as the picker numbers them, each as the block
    tells it, for /frame-loop to list: [number, words, state, why or null, whether an extra]."""
    return [
        [n, said, state, detail, extra_]
        for n, extra_, said, state, detail, _ in _task_rows(seen)
        if state not in ("rests", "rest")
    ]


def _said(project: Path, session: str) -> str:
    """The line a turn's end last wrote for the session, which the other events leave as it was: only where the
    watch recorded the live file as it stands, so no other hand's line is carried on as the hooks' own. A file it
    cannot read, behind a link among them, gives none, as `watch.drawn` takes every OSError for none itself."""
    where = machine.folder(project)
    held = watch.drawn(where, machine._live(where, session))
    return held["line"] if held is not None and isinstance(held.get("line"), str) else ""


def _parts(seen: Seen) -> Optional[dict]:
    """The plan's parts for the band, where its root is a frame of pieces: how many of all the parts its pieces read
    passed at the address now, of how many, and how many pieces have not passed, those waiting on the switch apart."""
    if not _pieced(seen):
        return None
    passed = total = open_ = 0
    for key in piece.of(seen.tree):
        parts = getattr(seen.pieces.get(key), "parts", ())
        passed, total = passed + sum(1 for _, outcome in parts if outcome == "rests"), total + len(parts)
        if seen.shown[key].tension not in ("fulfilled", "rest") and not _waiting(seen, key):
            open_ += 1
    return {"passed": passed, "total": total, "pieces": open_}


def _waiting(seen: Seen, key: tuple) -> bool:
    """Whether a piece is done and waits on the switch to be read."""
    return _why_unread(seen, key, {}) == "off" and getattr(seen.pieces.get(key), "done", False)


def _alert(lines: list) -> Optional[str]:
    """What of an event the band shows in place of its counts: the first thing it told that the tool did not do or
    another hand did, the watch's lock refused or a file changed; None where it told nothing so."""
    return lines[0] if lines else None


def _flags(seen: Seen) -> dict:
    """What needs the person's eye, counted for the band: the pieces done that wait on the switch to be read, the
    person's rows a change opened since their piece was done, the files outside the plan, and the checks that did not
    hold."""
    found = dict.fromkeys(FLAGS, 0)
    found["off"] = sum(1 for key in piece.of(seen.tree) if _waiting(seen, key))
    for key in _counted(seen):  # the rows the tension counts, so the counts add up
        if _why_unread(seen, key, {}) == "opened":
            found["opened"] += 1
    found["outside"] = len(_holes(seen)) if seen.tree.frames else 0
    rows = _recorded(seen.where)
    outside = _outside_kept(seen, rows)
    found["unlinked"] = len(_unlinked_kept(rows, outside))
    found["unplanned"] = len(outside) - found["unlinked"]
    found["failing"] = len(seen.lasts)
    found["leftout"] = len(seen.tree.faults)
    found["unlike"] = sum(
        1
        for place in seen.sets
        if place not in seen.tree.faults
        and claims.drift(seen.tree.frames.get(place), seen.sets[place], seen.ticks, place)
    )
    return found


def _band_anyway(event, said: str) -> None:
    """The band's line says a failure too, where the event names a project; a failure in that is let be, since
    the hook has already failed once and must still answer."""
    try:
        project = work.root(str(event.get("cwd") or ""))
        if project is not None:
            _band(project, _session(event), said, None, alert=said)
    except Exception:
        pass


def _tension(seen: Seen) -> dict:
    """The tree's tension over the person's own rows: in a root of pieces, the rows above and each extra piece, as
    the picker numbered them, since the other pieces are the session's and their rows above tell them."""
    counts = dict.fromkeys(TENSION, 0)
    for key in _counted(seen):
        standing = seen.shown[key]
        counts[standing.tension if standing.tension in counts else "open"] += 1
    return counts


def _counted(seen: Seen) -> list:
    """The rows the band counts: the person's own, every row but those of a piece a row above keeps."""
    _, keeps = _tasks(seen)
    pieces = piece.of(seen.tree)
    by_words = {each["words"]: key for key, each in pieces.items()}
    left = set()
    for said in keeps:
        place, _ = by_words[said]
        left |= {(place, claims.row_id(place, row)) for row in pieces[by_words[said]]["rows"]}
    return [key for key in seen.shown if key not in left]


def _call(event: dict) -> str:
    return str(event.get("tool_use_id") or "")


def _session(event: dict) -> str:
    return str(event.get("session_id") or "")


def _host_project() -> Optional[Path]:
    """The top of the repository the host names as the session's folder, as the band's calls run in it: so an event
    goes to the project the session works in, never in silence to wherever its shell has moved, even where the watch
    began again and vouches for no start. None where the host names no folder, or one in no repository, or one that
    holds its own machine folder."""
    named = os.environ.get(HOST_PROJECT)
    if not named or not Path(named).is_absolute():
        return None
    try:
        top = work.root(named)
    except work.GitMissing:
        return None
    return top if top is not None and not machine.held_by(top) else None


def _tool(event: dict) -> str:
    return str(event.get("tool_name") or "")


def _command(event: dict) -> str:
    """A shell call's command, where the call is one; empty otherwise."""
    given = event.get("tool_input") if event.get("tool_name") == "Bash" else None
    command = given.get("command") if isinstance(given, dict) else None
    return command if isinstance(command, str) else ""


def _context(name: str, text: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": text}}
