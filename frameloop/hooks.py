"""One function a hook event, each a few lines over the modules beside it, and the band's line written after each.

A hook that fails says one sentence and lets the session go on. No hook writes the person's ticks or the switch. In
the tool's own machine folders, where a review runs, every hook stands aside.
"""

from __future__ import annotations

import contextlib
import errno
import importlib
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import NamedTuple, Optional, Sequence

from frameloop import approval, claims, host, machine, watch, words, work


class _Later:
    """A module of the tool's, imported at its first use: a tool call's hooks reach few of them, and importing every
    one as each hook starts would add half again to the time a shell call waits on them."""

    def __init__(self, name: str):
        self._name = name

    def __getattr__(self, attr: str):
        return getattr(importlib.import_module(f"frameloop.{self._name}"), attr)


hold, ledger, piece, recoil = (_Later(name) for name in ("hold", "ledger", "piece", "recoil"))
proposal, review, steps, once = _Later("proposal"), _Later("review"), _Later("steps"), _Later("once")
settle, running, beside = _Later("settle"), _Later("now"), _Later("beside")  # `now` is a snapshot's tree id here
finish, amends, unfinished, wider = (_Later(name) for name in ("finish", "amends", "unfinished", "wider"))
whole, added, earlier = _Later("whole"), _Later("added"), _Later("earlier")

BEHIND = "frame_loop_behind"  # set by the band on the turn's end it passes on, as its check then runs behind the prompt
# Set by the band on a prompt, a turn's end and watch.STOPPED: when the last turn ended, in seconds, and the ids of the
# agents that run on.
ENDED = "frame_loop_ended"
RUNNING = "frame_loop_running"
AUTOMATIC = "frame_loop_automatic"  # set by the band on a prompt nobody sent by hand, as a background task's ending
ROOT = "frame_loop_root"  # set by the band on each event but one before a call: the folder the session works in now
CHECKS = "behind"  # what the host's background hook of a turn's end is started with (`behind`)
DUE_SECONDS, DUE_POLL = 5.0, 0.05  # how long it waits for the hook beside it to mark the check due, looking so often
DRAWN_SECONDS = 5.0  # how long it waits for the band to draw its report before its agent goes on
BEHIND_POLL = 0.25  # how often a prompt that waits for a check behind the prompt looks whether it has ended
REPAIRS = 2  # how often a turn's end may send the agent back for one message of the person's, additions too
STOP_SECONDS = 540  # what holds and the reviews may take at a turn's end, inside the Stop hook's 600 seconds
# One marker of a shell call and what ends it: its verb and its name, in the shell's quotes or bare, where nothing in it
# makes the shell run more, or read or write a file; a comment before or after it runs nothing.
MARKER = re.compile(
    r"\s*(?:\#[^\n]*\n\s*)*:[\x20\t]+frame-loop[\x20\t]+(carries|done|needs)[\x20\t]+"
    r"""(?:'([^'\n]+)'|"([^"$`\\\n]+)"|((?:(?!\s\#)[^;&|<>(`'"\n])+))"""
    r"[\x20\t]*(?:\s\#[^\n]*)?(?:\n|;|&&|$)\s*"
)
# What the shell reads as text and never runs as it stands: a heredoc's body, what is quoted or escaped, and a comment.
CLIMBS = re.compile(r"(?<![\w.])\.\.(?![\w.])")  # a step up out of a folder, never the dots of a range of commits
QUOTED = re.compile(
    r"""<<-?[\x20\t]*(['"]?)(\w+)\1.*?^\t*\2$|'[^']*'|"(?:\\.|[^"\\])*"|\\.|(?<!\S)\#[^\n]*""", re.S | re.M
)
JOINED = re.compile(  # a marker where the shell looks for a command
    r"(?:^|[;&|({]|\b(?:then|do|else)\b)[\x20\t]*:[\x20\t]+frame-loop[\x20\t]+(?:carries|done|needs)\b", re.M
)
EDITS = frozenset({"Bash", "Edit", "Write", "MultiEdit", "NotebookEdit"})  # the calls that may change the work
# The one call whose permission prompt the tool answers for the person: its own marker lines and nothing else, from
# its first character, single spaces, each word of letters, digits and . , : _ - alone, a line end after each. A `:`
# line runs nothing; anything that could make the shell do more, or that the shell reads its own way, gets no answer.
_LINE = (  # one marker; only what needs an addition is shown by lines of files, whose folders a slash parts
    r":\x20frame-loop\x20(?:(?:carries|done)\x20[\w.,:-]+(?:\x20[\w.,:-]+)*"
    r"|needs\x20[0-9a-f]+\x20[0-9a-f]+(?:\x20[\w.,:/-]+)+)"
)
ALLOWED = re.compile(rf"{_LINE}(?:\n{_LINE})*\n?")
BRIEFED = "briefed"  # the row that says a session was told what to do with a plan
# What the host passes on of one text an event answers. Of a longer one the model gets the first 2,000 characters and a
# file's path, so a long plan's start would end after its first steps, and what to do with them would never come.
TOLD_CHARS = 10_000
HAND = Path(__file__).resolve().parent.parent / "hooks" / "hand.sh"  # the plugin's launcher, wherever it lies
HOST_PROJECT = "CLAUDE_PROJECT_DIR"  # the session's folder as the host gives every hook: no shell's cd moves it
# The band's counts: open holds unread and unticked ones too.
TENSION = ("open", "fulfilled", "rest", "unreviewed", "skipped")
OVER = ("fulfilled", "rest", "documents")  # how a row stands that nothing is left to do for
# What the band counts beside them: pieces waiting on the switch, rows opened, files outside the plan, commands and
# rules that did not hold, frame files left out, and files not as approved; the last three stand until mended.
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
    shut: tuple = ()  # the files nobody can read, which stand as they were last read
    to_run: object = frozenset()  # the rows of each piece done whose check is still to run (`steps.ToRun`)
    forged: bool = False  # whether another hand's off stopped this turn's end: the person's own switch is still on
    unmade: dict = {}  # by key, each task held open by code of a split step no review read, with that code by path
    whole: dict = {}  # by key, each task whose rows passed, with what was said of its own words, as (outcome, why)


def main() -> None:
    given = sys.stdin.buffer.read().decode("utf-8", "replace")
    if sys.argv[2:] == [CHECKS]:
        way = behind(given)
        if way is None:
            return
        host.utf8(sys.stderr)
        sys.stderr.write(way)
        sys.exit(2)  # by which the host wakes its agent, told what stands on stderr
    host.utf8(sys.stdout)
    sys.stdout.write(respond(given))


def behind(text: str) -> Optional[str]:
    """The check of a turn's end as the host's own background hook runs it, so the person can type meanwhile and no
    reload of the plugins ends it: what goes to the agent, for whom the host then begins a turn, or None where there
    is nothing to mend. Its report goes to the band first, and is waited for a moment, so it stands above what the
    agent does next. Only where the band passed the turn's end on marked (BEHIND): with none to draw a report, the
    hook the host waits for checks as ever. The checks of a session save their turns and tell of them in the turns' own
    order (`stop`, `_after_earlier`)."""
    event = json.loads(text)
    if event.pop(BEHIND, None) is not True:
        return None
    project, session = _project(event), _session(event)
    if project is None or machine.held_by(project):
        return None
    where, began = machine.folder(project), time.monotonic()
    while not machine.marked(where, machine.BEHIND, session, STOP_SECONDS) and time.monotonic() < began + DUE_SECONDS:
        time.sleep(DUE_POLL)  # the hook beside this one marks it due, and would else mark it once this has ended
    at = None
    out = json.loads(respond(json.dumps({**event, CHECKS: True})) or "{}")
    way = out.get("reason") if out.get("decision") == "block" else None
    before, until = steps.checks_before(_recorded(where), session), time.monotonic() + machine.PATIENT_SECONDS
    while any(steps.lives(row) for row in before) and time.monotonic() < until:
        time.sleep(DUE_POLL)  # the person reads the reports in the turns' own order, though one is slow to give its own
    with contextlib.suppress(OSError, machine.Locked):  # a report not kept keeps no agent from its work
        at = machine.add_report(where, session, way or out.get("systemMessage") or "")
    if way is None or watch.closed(
        where, session
    ):  # cleared meanwhile, what it was asked is gone: the next one is told
        return None
    until = time.monotonic() + DRAWN_SECONDS
    while at is not None and not machine.drawn(where, session, at) and time.monotonic() < until:
        time.sleep(DUE_POLL)
    return None if _carried(where, session, way) else way


def _plain(session: str) -> str:
    return machine.plain_name(session) or claims.digest("session", session)[:32]


def _carried(where: Path, session: str, way: str) -> bool:
    """Whether a prompt of the session has told its agent already what its newest check sent back for: one since that
    check's own turn, as a check before it may have said the very same."""
    rows, told_ = [row for row in _recorded(where) if row.get("session") == session], claims.digest("way", way)
    ended = max((n for n, row in enumerate(rows) if row.get("event") == "turn"), default=0)
    return any(told_ in (row.get("carried") or []) for row in rows[ended:])


def respond(text: str) -> str:
    event = None
    try:
        event = json.loads(text)
        out = answer(event)
    except work.Filters:
        out = _filtered(event)
    except work.GitFailed as error:
        out = _git_failed(event, words.git_failed(str(error)))
    except Exception as error:  # a hook that fails must not break the person's session
        out = {"systemMessage": words.broke(error)}
        _band_anyway(event, out["systemMessage"])
        _note_broke(event, error)
    return json.dumps(_passed_on(out)) if out else ""


def _passed_on(out: dict) -> dict:
    """An answer whose every text the host passes on whole, its last lines counted where it is longer, the session's
    in its own words."""
    inner = out.get("hookSpecificOutput")
    if isinstance(inner, dict) and isinstance(inner.get("additionalContext"), str):
        lines = _fitted(words.to_session(inner["additionalContext"]).split("\n"), TOLD_CHARS)
        out = {**out, "hookSpecificOutput": {**inner, "additionalContext": "\n".join(lines)}}
    if isinstance(out.get("systemMessage"), str):
        out = {**out, "systemMessage": "\n".join(_fitted(out["systemMessage"].split("\n"), TOLD_CHARS))}
    return out


def _filtered(event: dict) -> dict:
    """What an event that Git filters stopped before any snapshot answers. The person is told once a session, with its
    first message (`prompt`), and at the end of a turn in which a step was declared done, as silence there would read
    as a pass. The band keeps it where they said themselves that none may run, and `/frame-loop` tells it either way."""
    said, tells = words.FILTERS_ASKED, True
    try:
        where = machine.folder(work.root(str(event.get("cwd") or "")))
        said = words.FILTERS_UNTRUSTED if machine.filters_refused(where) else said
        tells = _done_told(event, where)
    except Exception:  # the hook has already failed once and must still answer
        pass
    loud = tells or said == words.FILTERS_UNTRUSTED or event.get("hook_event_name") != "Stop"
    _band_anyway(event, said, said if loud else AS_WAS)
    return {"systemMessage": said} if tells else {}


def _done_told(event: dict, where: Path) -> bool:
    """Whether an event is the end of a turn in which a step was declared done: silence there would read as a pass."""
    own = [row.get("event") for row in _recorded(where) if row.get("session") == _session(event)]
    turn = own[len(own) - own[::-1].index("prompt") :] if "prompt" in own else own  # what its last prompt began
    return event.get("hook_event_name") == "Stop" and "done" in turn


def _git_failed(event: dict, said: str) -> dict:
    """What an event answers where git could not read the project: to the person once while it stands, and again at a
    turn's end in which a step was done; to the session as it starts, and where a marker was lost to it. Nothing at a
    prompt or after it in a project frame-loop never kept anything for."""
    name, top = event.get("hook_event_name"), work.nearest(Path(_named_folder(event) or str(event.get("cwd") or "")))
    where = machine.folder(top) if top is not None else None
    if where is None or not where.is_dir():
        return _context(name, said) if name == "SessionStart" else {}
    told = machine.live(where, _session(event)).get("alert") == said
    _band_anyway(event, said)
    if name == "SessionStart" or _markers(_command(event)) and name in ("PostToolUse", "PostToolUseFailure"):
        return _context(name, said)
    return {} if told and not _done_told(event, where) else {"systemMessage": said}


def answer(event: dict) -> dict:
    """What the hook answers the harness; after it, the band's line for the session is written. Every project the
    session has worked in is watched at each of its events, whatever folder the event names, so a call made from
    another folder, or from none, is watched all the same."""
    name, session = event.get("hook_event_name"), _session(event)
    machine.patient(0)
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
        project = _project(event)
    except work.GitMissing:
        return _context(name, words.NO_GIT) if name == "SessionStart" else {}
    if project is not None and machine.held_by(project):
        return _context(name, words.MACHINE_INSIDE) if name == "SessionStart" else {}
    if name == "Stop" and event.get(BEHIND) is True:  # this check runs behind the prompt (`behind`): due from now, so
        if project is not None:  # a prompt sent the moment the turn ends already waits for it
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
        if project is not None:
            unfinished.leave(project, machine.folder(project), session)
        return {}
    if name == watch.STOPPED:  # the band's own word of a turn that raised no turn's end
        for each in [*others, *([project] if project else [])]:
            with contextlib.suppress(machine.Locked):  # the next message lets go what this could not
                where, away = machine.folder(each), each != project
                if watch.stopped(where, session, _ended(event), _running(event), away) and not away:
                    unfinished.leave(each, where, session)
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
            more[1] if more[1:] else AS_WAS,
            more[2] if more[2:] else AS_WAS,
            more[3] if more[3:] else None,
        )
    except machine.Linked:  # a machine folder that is a link: no line is written through it, and the event answers
        pass
    return _told_too(out, name, elsewhere)


def _project(event: dict) -> Optional[Path]:
    """The session's project, wherever its shell has moved: the folder the band or the host names for it, as the band's
    calls take it, and else the one its start noted, where the watch still vouches for that note; the shell's own
    folder only after them. A start takes the one named too, as one after a cut comes with the shell wherever the turn
    before left it. Raises work.GitMissing where git cannot be run."""
    project, name = work.root(str(event.get("cwd") or "")), event.get("hook_event_name")
    if project is not None and machine.held_by(project):
        return project
    began = _works_in(event) or (machine.session_started(_session(event)) if name != "SessionStart" else None)
    if began is not None and began != project:
        try:
            rooted = work.root(str(began))
        except work.GitMissing:
            rooted = None
        if rooted == began:
            project = began
    return project


def _elsewhere(project: Path, event: dict) -> list[str]:
    """The watch of another project the session worked in, at this event: what changed there, under its name. A call
    that begins is out there only where it touches that project, so no other keeps the person's OK, on or off waiting
    in it; its end is told either way, as the shell may have moved meanwhile."""
    out = event.get("hook_event_name") != "PreToolUse" or _touches(event, project)
    try:
        _finish_cut(project)
        looked = watch.look(
            machine.folder(project),
            project,
            event.get("hook_event_name"),
            _session(event),
            _call(event) if out else "",
            _tool(event),
            _agent(event),
            _ended(event),
            _running(event),
            away=True,
        )
    except machine.Locked as error:
        return [words.elsewhere(str(project), _unwatched(event, error))]
    return [words.elsewhere(str(project), line) for line in _watch_lines(project, looked.changes)]


def _touches(event: dict, project: Path) -> bool:
    """Whether a call of a session at work in another project may reach this one: its shell stands in it, or what the
    call was given names this project's folder or its machine folder as a whole step of a path. A shell in a worktree
    inside this one stands in a place of its own, so there only a name of this project's own or a step up reaches it."""
    names = "|".join(re.escape(each) for each in (project.name, machine.folder(project).name))
    step = re.compile(rf"(?<![\w.-])(?:{names})(?![\w-]|\.\w)", re.IGNORECASE)
    texts, inside = _texts(event.get("tool_input")), _worktree_inside(event.get("cwd"), project)
    if inside is None:
        return _stands_in(event.get("cwd"), project) or any(step.search(text) for text in texts)
    for top in (inside, os.path.realpath(inside)):  # its own folder lies below this project's, so it holds that name
        texts = [re.sub(rf"{re.escape(top)}(?![\w-]|\.\w)", "", text) for text in texts]
    return any(step.search(text) or CLIMBS.search(text) for text in texts)


def _worktree_inside(shell, project: Path) -> Optional[str]:
    """The folder, as the shell names it, of another worktree of the project's own repository that lies below the
    project and that a shell stands in, as Claude Code makes one for a session; None where it stands in none."""
    top = os.path.realpath(project)
    for folder in (Path(shell), *Path(shell).parents) if isinstance(shell, str) and shell else ():
        if os.path.realpath(folder) == top or not _stands_in(str(folder), project):
            break
        if work._own_worktree(project, folder):
            return str(folder)
    return None


def _texts(given) -> list[str]:
    """Every text in what a call was given, however deep it lies."""
    if isinstance(given, str):
        return [given]
    inner = given.values() if isinstance(given, dict) else given if isinstance(given, list) else ()
    return [text for each in inner for text in _texts(each)]


def _stands_in(shell, project: Path) -> bool:
    """Whether a shell's folder is the project's or lies below it."""
    if not isinstance(shell, str) or not shell:
        return False
    stands, top = Path(os.path.realpath(shell)), Path(os.path.realpath(project))
    return stands == top or top in stands.parents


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
    lines = list(dict.fromkeys(lines))  # a lock not had is met as an event begins and as it ends, and told once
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
        looked = watch.look(
            where,
            project,
            event.get("hook_event_name"),
            _session(event),
            _call(event),
            _tool(event),
            _agent(event),
            _ended(event),
            _running(event),
        )
    except machine.Locked as error:
        return None, [_unwatched(event, error)]
    return looked, _watch_lines(project, looked.changes)


def _unwatched(event: dict, error: machine.Locked) -> str:
    return words.locked(_tool(event), not isinstance(error, machine.Unopened))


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
            if not _as_approved(project, place):
                lines.append(Aside(words.watched_frame(change.name if place is None else place, when)))
        elif change.kind == "hand-in-call":
            lines.append(words.hand_in_call(change.name, when))
        elif change.kind == "hand":
            lines.append(Aside(words.hand_later(change.name, when)))  # the person knows what they set
        else:  # what is the person's own is told them too; a record of the tool's, the session alone
            said = words.foreign(change.name, when, on)
            lines.append(said if change.name in words.OWN_THINGS else Aside(said))
    return lines


def _as_approved(project: Path, place: Optional[str]) -> bool:
    """Whether a frame file another hand changed is the one the person approved all the same, as once another branch's
    is put back: every row and check of it ticked by them, none of theirs gone, and none as they had it before."""
    where, frame = machine.folder(project), claims.load(project).frames.get(place)
    if frame is None:
        return False
    trust = watch.trust(where, take=False)
    record = approval.read(where)
    ticks = record.ticks & trust.ticks
    if not ticks.issuperset(claims.ticks(place, frame)) or claims.drift(frame, trust.sets.get(place), ticks, place):
        return False
    return not proposal.outdated(where, place, frame, record.order)


def frame_told(project: Optional[Path]) -> str:
    """What the person sees with `status`: the frame as a session is told it as it starts, but whole."""
    if project is None:
        return words.NOT_GIT
    return told(see(project), whole=True)


def again_told(project: Path) -> str:
    """What the person sees with `again`: each step a lens's own reviewer was asked about once, by the name that gives
    it one more, and what one more would take."""
    seen = see(project)
    try:
        once.kept(seen.where)
    except once.Unsure:
        return words.again_unsure()
    held = work.chain(project, seen.where)
    return words.again_told(steps.again(project, seen.where, seen.tree, seen.ticks, held) if held.snaps else [])


def _trust(looked: Optional[watch.Looked], where: Path) -> watch.Trust:
    """What counts as the person's at this event: what the watch took; where it could not look, what it took before
    alone, so a lock held cannot make a write count early."""
    return looked.trust if looked is not None else watch.trust(where, take=False)


class Spare(str):
    """A line a session's start leaves out first where the plan is too long to tell: a row nothing is left to do for,
    or a check, which the session is told of once it does not hold."""


def _fitted(lines: list[str], room: int) -> list[str]:
    """The lines in as many characters as the host counts them: all of them, else those that are not spare, up to the
    room, and last how many more there are, with the command that tells them all."""
    size = [len(line.encode("utf-16-le", "surrogatepass")) // 2 + 1 for line in lines]
    if sum(size) <= room + 1:
        return lines
    more = words.more_lines(len(lines), str(HAND))
    kept, left = [], room - len(more)
    for line, n in zip(lines, size):
        if isinstance(line, Spare):
            continue
        if n > left:
            break
        kept.append(line)
        left -= n
    return [*kept, words.more_lines(len(lines) - len(kept), str(HAND))]


def told(seen: Seen, whole: bool = False, band: bool = False, beside: int = 0, back: list = ()) -> str:
    """The frame as it stands and its tension, after when to propose, and before what to do with a plan where there is
    one: what each state told asks, where the `band` runs, else all of it. A session's start tells of it what the host
    passes on, less the characters of what is told `beside` it, and counts the lines past them, and by `back`, what its
    last turn's end sent it back for, which additions it still has in hand; the claims nobody ticked
    are counted at each place, with the file that holds them, so a frame that arrived in a repository never fills a
    session with its own text."""
    first = words.head(seen.on) if _planned(seen) else words.NO_FRAME.format(switch=words.ON if seen.on else words.OFF)
    stand = added.standing(seen)
    ways = None if whole else added.ways(seen, _additions(back))
    beyond = words.added_told(stand, quiet=True, ways=ways)
    lines = [first, *seen.noted, *seen.tree.faults.values(), *beyond]
    handles = steps.handles(seen.tree)
    kept = _attempts(seen) if whole else {}
    for place in sorted(seen.tree.frames):
        lines += _place_told(seen, place, handles, kept)
    for place in sorted(set(seen.sets) - set(seen.tree.frames)):  # a place the person ticked whose file is gone
        drift = _drift_told(seen, place)  # none where a plan finished elsewhere held every row they ticked
        lines += [words.at(place), *drift] if drift else []
    lines += [words.approved_apart(claims.file_of(""), len(seen.apart))] if seen.apart else []
    lines += [words.cannot_read(seen.shut)] if seen.shut else []
    if _at_rest(seen):
        holes = _holes(seen) or _outside_kept(seen, _recorded(seen.where))
        lines.append(words.files_outside(holes) if holes else words.READY)
    if whole:
        return "\n".join(lines)
    after = words.acts("\n".join(lines)) if band else []
    after += words.briefing(not band) if _planned(seen) else []
    return "\n".join(
        [words.PROPOSE, *_fitted(lines, TOLD_CHARS - len("\n".join([words.PROPOSE, *after])) - 1 - beside), *after]
    )


def _at_rest(seen: Seen) -> bool:
    """Whether the frame waits for nobody: no row of it is open, and no plan is kept open by what its work added."""
    if not recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets, seen.failing):
        return False
    return "" not in seen.tree.frames or not added.holding(seen, set(claims.plans(seen.tree.frames[""])))


def _banded(event: dict) -> bool:
    """Whether the band runs in the session, as it names the session's folder with each event it passes on: every end of
    a turn then comes back by a prompt, which tells what its states ask."""
    return isinstance(event.get(ROOT), str)


def _planned(seen: Seen) -> bool:
    """Whether the project holds a plan, one left out as it is read among them, so what to do with one is of use."""
    return bool(seen.tree.frames or seen.tree.faults)


def _to_brief(where: Path, seen: Seen, session: str, rows: list) -> bool:
    """Whether the session is still to be told what to do with a plan: one stands, and none of its rows since its last
    start says it was told. That is noted as it is told, so a session is told once, where it first has use of it."""
    begun = watch.started(where, session)
    if not _planned(seen) or any(
        row.get("event") == BRIEFED and row.get("session") == session and watch.after(row, begun) for row in rows
    ):
        return False
    with contextlib.suppress(machine.Linked):  # a machine folder that is a link: told all the same, and noted nowhere
        watch.kept(where, (), rows=({"event": BRIEFED, "session": session},))
    return True


def start(event: dict, project: Path) -> tuple:
    where = machine.folder(project)
    looked, lines = _look(where, project, event)
    seen = see(project, trust=_trust(looked, where))
    _to_brief(where, seen, _session(event), [])  # what it tells now is noted, so no prompt tells it again
    beside = len("\n".join(lines)) + 1 if lines else 0
    back = finish._last(_recorded(where), _session(event)).get("sent") or ()
    out = _context("SessionStart", told(seen, band=_banded(event), beside=beside, back=back))
    out = _told_too(out, "SessionStart", lines)
    return out, AS_WAS, seen, _anchor(looked), _alert(_persons(lines))


def prompt(event: dict, project: Path) -> tuple:
    """Snapshots the work, and tells the session what turn ends told since its last prompt, or since it started where
    this is its first, with what its own turn's end kept for it alone, and what changed. A session the person cleared
    while its check ran hands that on: its turn's end counts as the next one's own."""
    where, session = machine.folder(project), _session(event)
    _wait_behind(where, session)  # nothing new starts while this session's check runs behind the prompt
    settled = unfinished.settle(project, where)  # its own too, as one taken up again after it was closed
    switched = watch.switched_untold(where, session)
    looked, lines = _look(where, project, event)
    lines = [*settled, *lines]
    rows = _recorded(where)
    mine = [n for n, row in enumerate(rows) if row.get("event") == "prompt" and row.get("session") == session]
    since, its = _ended_since(where, rows, mine[-1] if mine else None, session)
    woken = event.get("prompt") if isinstance(event.get("prompt"), str) else ""  # the host's notice holds the way on
    ways = [row["way"] for row in since if row.get("session") in its and isinstance(row.get("way"), str)]
    ways = [way for way in ways if way not in woken]
    own = [row.get("way") for row in rows if row.get("session") == session]
    by_check = any(isinstance(way, str) and way in woken for way in own)
    told_since = [
        said
        for row in since
        for own in [row.get("session") in its]
        for said in [
            row.get("said"),
            *(row.get("aside") or [] if own else []),
            *([row["way"]] if own and row.get("way") in ways else []),
        ]
        if isinstance(said, str) and said
    ]
    try:
        now = work.snapshot(project, where)
        commit = _mark(project, where, now, "prompt", session)  # where this session's turn begins, in the chain
        begins = {"tree": now, **({"commit": commit} if commit else {})}
    except work.Filters:  # the message is kept all the same, for the plan that asks whether they may run
        refused = machine.filters_refused(where)  # by the person, who knows: the session alone is told, and the band
        filtered = words.FILTERS_UNTRUSTED if refused else words.FILTERS_ASKED
        begins, lines = None, [(Aside if refused or mine else str)(filtered), *lines]  # else once a session
    closed, late = _close(
        where,
        project,
        event,
        lambda late: {
            "event": "prompt",
            "session": session,
            **(begins or {}),
            **unfinished.runs_in(),
            **_asked(event),
            **_by_itself(event, by_check),
            **({"carried": [claims.digest("way", way) for way in ways]} if ways else {}),  # told with this one
        },
    )
    out = _context("UserPromptSubmit", words.landed(told_since)) if told_since else {}
    out = _told_too(out, "UserPromptSubmit", [*lines, *late])
    if begins is None:
        return out, AS_WAS, None, _anchor(closed or looked), filtered if refused or not mine else Aside(filtered)
    seen = see(project, now, _trust(closed or looked, where))
    # one the person's own hand finished since, or a turn's end could not keep
    noted = finish.note(seen, session) if _pieced(seen) else {}
    ended = finish.brought_up(seen, session, rows, noted)  # each once, whether or not a line of it is then asked for
    # for the band, which passes it on to the session only where Crossings answers that it keeps what is said here
    keeps = "\n".join(words.plan_ended(*each) for each in ended) if ended and _began_here(project) else None
    started = steps.start(project, where, seen.tree, seen.ticks, commit or work.head(where) or "")
    untold = {*started, *steps.untold(project, where, rows, session, commit)}  # whichever session's prompt found it
    if steps.approved_since(where, rows, session):  # a plan brought back keeps the words of steps told long before
        untold |= _to_do(seen)
    named = {cid: handle for (_, cid), handle in steps.handles(seen.tree).items()}
    owned = {
        claims.row_id(place, each): each["words"]
        for place, frame in seen.tree.frames.items()
        for each in frame["claims"]
        if each["state"] != "rest"  # nothing to do under one the person closed, as a risk they took
    }
    again = _amended(seen)  # a piece an approved amend opened again: its done stands no more
    # in the plan's own order, so what a long one leaves out is its last steps
    pairs = [(said, named[cid]) for cid, said in owned.items() if cid in untold - again.keys() and cid in named]
    brief = words.briefing(not _banded(event)) if _to_brief(where, seen, session, rows) else []
    asked = words.acts("\n".join([*told_since, woken if by_check else ""])) if _banded(event) else []
    # the switch as the person set it since the session was last told, or its start still says how it stood before
    now_on = words.switched(seen.on) if switched else ""
    if now_on or pairs or again or brief or asked:  # for the session alone, as each piece's handle: the person has none
        context = out.get("hookSpecificOutput", {}).get("additionalContext")
        before, after = [now_on, context, *asked], [*again.values(), *brief]
        room = TOLD_CHARS - len("\n".join(filter(None, [*before, *after]))) - 1  # a long plan has more steps than fit
        named_now = _fitted(words.handles_now(pairs).split("\n"), room) if pairs else []
        text = "\n".join(filter(None, [*before, *named_now, *after]))
        out = {**out, **_context("UserPromptSubmit", text)}
    alert = _alert(_persons([*lines, *late]))
    return out, AS_WAS, seen, _anchor(closed or looked), alert, AS_WAS, AS_WAS, AS_WAS, keeps


def _ended_since(where: Path, rows: list, last: Optional[int], session: str) -> tuple[list, set]:
    """The turns' ends since the session's last prompt, the row at `last`, or since it started where it sent none; and
    the sessions whose turns' ends are its own to hear whole: itself, and at its first prompt each that was closed."""
    if last is not None:
        return [row for row in rows[last + 1 :] if row.get("event") == "turn"], {session}
    began = watch.started(where, session)
    ended = [row for row in rows if row.get("event") == "turn" and began is not None and watch.after(row, began)]
    return ended, {session, *(row["session"] for row in ended if watch.closed(where, row["session"]))}


def before(event: dict, project: Path) -> tuple:
    """Takes the watch, so the call is out: what changed before it is told after it. A call of the tool's own
    marker lines alone (`ALLOWED`) is allowed without the host asking; any other gets no answer of the prompt."""
    looked, lines = _look(machine.folder(project), project, event)
    shown = _persons(lines)
    out = {"systemMessage": "\n".join(shown)} if shown else {}
    if _tool(event) == "Bash" and ALLOWED.fullmatch(_command(event)):  # its own marker lines, and only those
        out["hookSpecificOutput"] = {"hookEventName": "PreToolUse", "permissionDecision": "allow"}
    return out, AS_WAS, None, _anchor(looked), _alert(shown) if shown else AS_WAS


def after(event: dict, project: Path) -> tuple:
    """Does what a shell call of markers of the tool's own alone asks, each in its order, once the call ended well, so a
    call the person denied asks nothing; it runs while the call is still out, so the person's own hand refuses until it
    has ended, and what it writes is recorded as the hook's own. A failed call runs no marker, and a call that runs one
    beside another command is told it was not read; one that only holds its text is left alone. Then
    tells a change, made before or during the call, to a file the tool decides by, whoever made it."""
    where, session = machine.folder(project), _session(event)
    found = _markers(_command(event))
    marked = _marked(event, project, where, session, found)
    tasks = _tasks_marked(project, where, session, _call(event)) if found else AS_WAS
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
    return out, AS_WAS, None, _anchor(looked), _alert(shown) if shown else AS_WAS, AS_WAS, AS_WAS, tasks


def _tasks_marked(project: Path, where: Path, session: str, call: str):
    """The open tasks as the band lists them, with what stands of the additions, once a call's markers declared a step
    done, or took up again one whose check was to come, by the work its last marker found; AS_WAS for any other
    marker, or where git cannot say."""
    named = [row for row in _recorded(where) if row.get("event") == "marker" and row.get("call") == call]
    named = [row for row in named if isinstance(row.get("tree"), str)]
    held = json.dumps(machine.live(where, session).get("tasks"), ensure_ascii=False)
    if named and (words.BLOCK_TO_RUN in held or any(row["verb"] == "done" for row in named)):
        with contextlib.suppress(work.Filters, work.GitFailed):
            seen = see(project, named[-1]["tree"])
            return _open_tasks(seen), _beyond(seen)
    return AS_WAS


def _marked(event: dict, project: Path, where: Path, session: str, found: list) -> list[str]:
    """What the markers `found` in a shell call answer, a line each; where none are, one line for a marker that ran
    beside another command, and nothing for text that only holds one."""
    if not found:
        return [words.MARKER_NOT_ALONE] if JOINED.search(QUOTED.sub("", _command(event))) else []
    if event["hook_event_name"] == "PostToolUseFailure":
        return [words.MARKER_FAILED]  # only a call that ended well runs its markers
    if not watch.is_out(where, _call(event)):
        return [words.MARKER_UNWATCHED]
    marked = []
    for verb, name in found:
        said = _marker(project, where, session, verb, name)
        window = _window(project, where, session, verb, said)
        took = _took_in(project, where, session, window) if window else []
        said = words.took_in(said, took) if took else said
        if window and verb == "done":  # so nothing it tells the person says the check has been
            said = words.check_comes(said, watch.trust(where, take=False).switch)
        watch.kept(where, (), rows=({"event": "marker", "call": _call(event), "said": [said], **window},))
        marked.append(said)
    return marked


def _markers(command: str) -> list[tuple]:
    """Each marker of a shell call that runs markers alone, in order, by its verb and the name it gives; none where the
    call runs anything else."""
    found, at = [], 0
    while at < len(command):
        each = MARKER.match(command, at)
        if each is None:
            return []
        found.append((each[1], (each[2] or each[3] or each[4]).strip()))
        at = each.end()
    return found


def _shell_elsewhere(event: dict, project: Path) -> list[str]:
    """A shell call made from a folder outside the project, told in its own result: what the session runs next there,
    a commit among it, lands in another repository or in none, out of the plan's sight. Nothing for a call made in
    the project or below it."""
    shell = event.get("cwd")
    if event.get("tool_name") != "Bash" or not isinstance(shell, str) or not shell or _stands_in(shell, project):
        return []
    return [words.shell_elsewhere(os.path.realpath(shell), os.path.realpath(project))]


def _took_in(project: Path, where: Path, session: str, window: dict) -> list[str]:
    """The files a marker's piece takes in: what the session's own calls changed before it, with no piece carried
    (`piece.waiting`), so edits meant for another piece are seen as they are named; none that a call only made readable
    and a step had written, as it stays that step's."""
    boundary = watch.request_boundary(where)
    late = piece.waiting(_recorded(where), session, boundary, window["claim"], window["tree"])
    with contextlib.suppress(work.GitFailed):  # a tree gone from git's store names no file
        found = set()
        for was, now in ((row["from"], row["tree"]) for row in late):
            paths = work.changed(project, where, was, now)
            opened = _only_opened(project, where, [was, now], paths)
            owners = piece.owners_at(project, where, was) if opened else None
            found.update(path for path in paths if path not in opened or piece.outside(owners, path))
        return sorted(found)
    return []


def _strayed(event: dict, project: Path, where: Path, session: str) -> list[str]:
    """A call that changed files of a plan's work while its session carries no piece in this turn, told in that call's
    own result, so the agent names their piece next: a carry lasts until its `done` or the next carry. Kept by two
    snapshots, the work as it was but for what the session's calls out changed themselves, and as it is
    (`work.by_calls`), a call that failed too; what another hand changed meanwhile is so no piece's, and is told at
    the turn's end. Under a carry that began with a split step's lines still in the work, each call's work is kept too,
    with nothing told, so what is set aside there is known as made again; and so it is while another session is at work
    here (`beside.others`), with the work as it was before what the call changed, so neither takes the other's, and the
    first that changed anything in a turn with no prompt kept, so its end knows where it began (`piece.began`). Nothing
    for a call that changes nothing or puts a file back as it stood (`_put_back`), with no plan, or where no snapshot
    can be had."""
    if event["hook_event_name"] not in ("PostToolUse", "PostToolUseFailure") or event.get("tool_name") not in EDITS:
        return []
    tree, filed = claims.load(project), approval.read(where)
    root = tree.frames.get("")
    # a plan stands here unless every plan of the root waits apart, as approved elsewhere
    planned = root is not None and (
        filed.fault is not None or bool(claims.plans(root) - approval.unnamed(root, filed.ticks, filed.sets))
    )
    rows = _recorded(where)
    trees = [row for row in rows if isinstance(row.get("tree"), str)]
    mine = [
        row
        for row in rows[machine.turn_start(rows, session) + 1 :]
        if row.get("session") == session and isinstance(row.get("tree"), str)
    ]
    first = all(row.get("event") not in piece.DOES for row in mine)  # in a turn with no prompt kept
    mine = mine or trees[-1:]
    if not planned or not mine:
        return []
    carry = piece.last_carry(rows, session)  # this turn's, or one an earlier turn left standing
    others = beside.others(where, rows, session)
    if carry is not None and not carry.get("split") and not others and not first:
        return []
    since = watch.since(where, session, _call(event), EDITS)
    was, own, kept = mine[-1]["tree"], [], {}
    try:
        now = work.snapshot(project, where)
        if since is not None and others:
            own, kept = beside.own_change(project, where, rows, since, now, _file_named(event, project))
        elif since is not None and (carry is None or first):
            own, kept = beside.own_change(project, where, mine[-1:], since, now, None)
        back = _put_back(project, where, tree, rows, mine, own, now) if own and carry is None else set()
    except (work.Filters, work.GitFailed, OSError):
        return []
    if own or now != was:
        if own and carry is None:  # the piece named next takes it in
            kept = {"from": kept["before"], "begun": kept["begun"]}
        watch.kept(where, (), rows=({"event": "stray", "session": session, "tree": now, **kept},))
    left = [path for path in own if path not in back] if carry is None else []
    opened = _only_opened(project, where, [was, now], left)
    left = [path for path in left if path not in opened]
    return [words.strayed(left)] if left else []


def _put_back(project: Path, where: Path, tree: claims.Tree, rows: list, mine: list, paths: list, now: str) -> set:
    """Those of `paths` a call left as they stood at this turn's last marker, or its prompt where it has none, or as
    its first row has them, or before their first change for no piece in an earlier turn, or nearer to that and no
    line changed anew: the step named next has nothing of them to take."""
    since = next((row["tree"] for row in reversed(mine) if row.get("event") != "stray"), mine[0]["tree"])
    there, was = (_stands(project, where, at, paths) for at in (now, since))
    before = _outside_before(_outside_held(tree, rows))
    return {
        path
        for path in paths
        if there[path] in (was[path], before.get(path, was[path]))
        or (path in before and piece.nothing_new(project, where, before[path], was[path], there[path]))
    }


def _file_named(event: dict, project: Path) -> Optional[str]:
    """The file a call names as the one it writes, from the top of the project; None for a call that names none, as a
    shell call does, or one outside the project."""
    given = event.get("tool_input") if isinstance(event.get("tool_input"), dict) else {}
    named = given.get("file_path") or given.get("notebook_path")
    if not isinstance(named, str):
        return None
    try:
        return Path(os.path.realpath(named)).relative_to(os.path.realpath(project)).as_posix()
    except ValueError:
        return None


def stop(event: dict, project: Path) -> tuple:
    """A turn's end. Run behind the prompt (`behind`), it owns its session's mark while it touches the work, and takes
    it out as the work is committed, before any review, so a prompt that waits goes on then and never waits for a
    review; run where no band is, by the hook the host waits for, there is no mark. The session's own lock goes with the
    mark, so the check of its next turn takes the work as that turn left it, though this one still reviews."""
    where, session = machine.folder(project), _session(event)
    own, checks = contextlib.ExitStack(), event.get(CHECKS) is True
    if checks:
        with contextlib.suppress(OSError, machine.Locked):  # one that has it so long is stuck, and holds no other's
            until = time.monotonic() + STOP_SECONDS
            own.enter_context(machine.waited(where / machine.BEHIND, f"{_plain(session)}.lock", until))
    behind = checks or machine.marked(where, machine.BEHIND, session, STOP_SECONDS + 60)
    for left in (str(os.getpid()), *machine.left_behind(where, machine.GIVE_WAY, "")):  # of a process that ended
        machine.unmark(where, machine.GIVE_WAY, left)
    if behind:
        machine.mark(where, machine.BEHIND, session, os.getpid())
        machine.patient(machine.PATIENT_SECONDS)  # no one waits for it, so it waits for the lock, as an approval's
        for cut in machine.left_behind(where, machine.BEHIND, session):  # behind the prompt, no host's limit
            _replay(project, where, cut)

    def release() -> None:
        """The work is committed: a prompt that waits goes on, as no review touches the work."""
        if machine.owner(where, machine.BEHIND, session) == os.getpid():  # never the mark of the session's next turn
            machine.unmark(where, machine.BEHIND, session)
        own.close()

    try:
        return _stop(event, project, release, queued=checks)
    finally:
        machine.unmark(where, machine.GIVE_WAY, str(os.getpid()))
        release()
        if behind and not machine.has_mark(where, machine.BEHIND, session):
            if not steps.reviewing(_recorded(where), session):  # the last of the session's checks takes it out
                machine.unmark(where, machine.STOP, session)


def _replay(project: Path, where: Path, session: str) -> None:
    """The turn's end of another session, cut before it committed its work as its process died with the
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


def _own_process() -> dict:
    """That process by its number, with when it began, which tells it from another its number is given to later."""
    pid = _own_pid()
    began = host.began(pid)
    return {"pid": pid, **({"began": began} if began else {})}


def _own_pid() -> int:
    """The process that reviews at this turn's end, kept with the rows it is about to ask about."""
    return os.getpid()


def _rows_of(tree: claims.Tree, judge: dict) -> set:
    """The rows of each piece judged, by (place, row id)."""
    pieces_of = piece.of(tree)
    return {(place, claims.row_id(place, row)) for place, cid in judge for row in pieces_of[(place, cid)]["rows"]}


def _wait_behind(where: Path, session: str) -> None:
    """A prompt sent while its session's check runs behind the prompt waits here, in its own hook, until the turn's work
    is committed, so nothing new starts beside it. The commands that run, and those still to come, give way to it, so
    that is a moment; marked as waiting meanwhile, so the band's line says that it waits."""
    if not machine.marked(where, machine.BEHIND, session, STOP_SECONDS + 60):
        for kind in (machine.BEHIND, machine.WAITING, machine.STOP):  # any its session's process left as it died
            machine.unmark(where, kind, session)
        return
    machine.mark(where, machine.WAITING, session, os.getpid())
    try:
        until, asked = time.monotonic() + STOP_SECONDS + 60, None
        while machine.marked(where, machine.BEHIND, session, STOP_SECONDS + 60) and time.monotonic() < until:
            runs = machine.owner(where, machine.BEHIND, session)
            if runs is not None and runs != asked:  # its commands stop for this message, and run at the next turn's end
                machine.mark(where, machine.GIVE_WAY, str(runs), runs)
                asked = runs
            time.sleep(BEHIND_POLL)
    finally:
        machine.unmark(where, machine.WAITING, session)


def _stop(
    event: dict,
    project: Path,
    release=lambda: None,
    owe: bool = False,
    left_at: Optional[str] = None,
    watched: Optional[list] = None,
    queued: bool = False,
) -> tuple:
    """For the work changed since the last turn's end: what holds; the commands of each piece declared done, and
    with the check on one review of each; what no claim's place holds; and the tension of the claims the change bears
    on, in one line, with a line after it for each row reviewed, a pass too. All of it within STOP_SECONDS from the
    hook's start. With `owe`, it reviews nothing and owes what it would to the turn's end after it. `left_at` is the
    work as a session that ended left it in the middle of this turn (`unfinished`), and `watched` takes what the watch
    told, for the event that settles it. With `queued` its own session's check before it may still review, and is
    waited for once this turn is saved (`_after_earlier`)."""
    where, session = machine.folder(project), _session(event)
    deadline = time.monotonic() + STOP_SECONDS  # from the hook's start, so the snapshot's time counts too
    started = time.time()  # the band tells each run of this turn's end from here, one clock for the person
    settled = [] if owe else unfinished.settle(project, where, session)
    looked, lines = _look(where, project, event)
    lines = [*settled, *lines]
    now, out = left_at or work.snapshot(project, where), watch.elsewhere(where, session, EDITS)
    said, seen, aside, owed, failure, failed = words.failed("unfinished"), None, [], None, None, []
    told_before = _standing(where, session)  # standing faults the person was told at this session's last turn's end
    standing = told_before  # what stands at this turn's end, as its row keeps it for the next
    stopped = False  # the person switched the check off while it ran: no failure either
    forged = False  # another hand's off stopped it: what it stopped is owed
    block, person = {"rows": []}, None  # what the person reads of the check, where it ran
    held_now: dict = {}  # the commands that held in this turn's end, for its row where the turn is not committed
    done_checks: list = []  # the commands a done piece ran in this turn's end, none where it ended before them
    took = running.Spent(0, 0, 0)  # what the reviews spent: nothing where none ran
    unapproved = AS_WAS  # work done while the band's picker holds a proposal, none of it approved
    acted = False  # the turn changed the work, declared a piece or missed a row owed to it: only such a turn holds open
    worked, sent = False, _sent(where, session)  # whether it changed the work, and how often it was sent back before
    aways: list = []  # the lines for work no piece was declared for, where any
    heard: Optional[list] = None  # the log's rows this turn's end goes by: what another tells after them is kept too
    unplanned = None  # the files outside the plan as this turn's end leaves them, which its row keeps for the next
    unlinked: list = []  # of those, each changed while a task of the plan stood open: its line kept with the event
    stood: dict = {}  # each file changed outside the plan as it stood before that, so one put back is told no more
    task_open = False  # whether a task of the plan stood open as this turn's files changed
    first_told: set = set()  # those this turn's end tells for the first time
    heading = None  # in a plan, the block's head alone, which an alert told for the first time stands under
    ended = None  # the commit in the row that says where this turn's end began: a new turn's rows after it are its own
    recorded = False  # its snapshot is in the history: until then the turn has not ended, so what it did is still due
    asks = None  # the ask of the person this turn's end leaves, for the picker to open by itself (settle.ask)

    def sends_back(seen: Optional[Seen]) -> list:  # what holds the turn open, as things stand now
        return _sends_back(seen, block, done_checks, acted, where, session, event, sent, worked)

    def recoiled(seen: Seen) -> dict:  # every cause there is, whether or not the turn is sent back for it
        return _recoil(seen, block, frozenset(check[4] for check in done_checks if check[2] != "held"))

    def weighed(seen: Seen) -> None:  # what this turn did that sends back what stays open
        nonlocal acted, worked
        block["ruled"] = rules_broke  # a path rule this turn broke sends it back, once
        block["others"], block["away"] = _in_others_hands(seen, session), _plans_away(seen, session)
        # only what this turn did sends back what stays open: its own change, a piece it declared done, or a row owed
        # to it that it read now and that did not pass, or a path rule it broke; a carry is no act, said now or left
        # standing, or every turn after it would hold the next one open again
        worked = bool(set(ours) - theirs)
        acted = bool(worked or finished or rules_broke or _owed_miss(known, session, block, seen))
        acted = acted or any(got == "gap" for got, _ in block.get("whole", {}).values())  # a task asked about now
        block["unheard"] = block.get("unheard") or _unheard(seen, block["away"])  # an addition nobody was sent back for
        acted = acted or block["unheard"]

    def held_back(seen: Seen) -> set:  # the steps of those with no review for what their worker can mend
        return {said for (kind, _), mine in recoiled(seen).items() if kind in (*review.MENDABLE, SHUT) for said in mine}

    def person_stopped() -> bool:  # the person's off stopped this check: it holds no turn open, and has no way on
        return stopped or any(len(check) > 2 and check[2] == hold.STOPPED for check in done_checks)

    try:
        held = work.chain(project, where)
        rows, asked = _recorded(where), getattr(_began(held, session), "commit", None)
        heard = rows
        began = piece.began(held, rows, session, asked)  # its prompt, or where the work stood where none was kept
        found = None if asked else piece.found(rows, session, now)  # by its own calls, where it began with no prompt
        asks = settle.last(rows, session)  # until this one's end finds what is to be asked now
        kept_since = _base(held, began)
        base, gone = getattr(kept_since, "tree", None), None
        if base is None and held.lost:  # the chain is there and cannot be followed: the work before is not found
            base, gone = work.fallback(project, where)
        try:
            changed = work.changed(project, where, base, now) if base else []
        except work.GitFailed:  # the last turn's tree is gone from git: read the change against one that is there
            base, gone = work.fallback(project, where)
            changed = work.changed(project, where, base, now)
        hidden = work.hidden_changed(where, base or "", now, changed)
        trust = _trust(looked, where)
        seen = see(project, now, trust)
        waited = watch.waiting(where, session) or []  # what the picker held as this turn ended: a later plan is none's
        unplanned = _outside_kept(seen, rows)  # until this turn's own change says more
        unlinked = _unlinked_kept(seen.tree, rows, unplanned)  # each kept with the line it was first told by
        stood = _outside_before(_outside_held(seen.tree, rows))
        task_open = bool(_open_tasks(seen))  # as the work stood before this turn's end read it
        mine = steps.declared(rows, session) or _carried_before(rows, session)  # this turn's, or one left standing
        finished = steps.declared(rows, session, "done")
        if held.snaps and held.snaps[0].lost and held.snaps[0].commit == asked and gone is None:
            gone = "prompt"  # the chain was begun again as this turn began: the work before it is not found

        # in a root of pieces, which piece's window changed each line, so a piece is known by its own lines; and the
        # paths changed while no piece was carried, outside the plan
        def commands_at(held: work.Chain) -> tuple:
            """What this turn's commands run by, read from `held`: its owners, each done piece's address and each moved
            piece's unchanged address, and the results those addresses already hold. A done piece whose work stood at
            the last done's tree has that done's address, even where the other turn's own ownership no longer shows it:
            the same work has not moved, so its commands need not run again. And the change this turn's end tells of."""
            owners, strayed = (
                piece.turn_owners(project, where, held, rows, session, now, seen.tree, out)
                if _pieced(seen)
                else (None, ())
            )
            told = _with_meanwhile(project, where, held, began, now, changed, owners)
            addresses = piece.done_addresses(project, where, seen.tree, held, finished, began, now, owners)
            taken_in = {} if owners is None else owners.adopted
            for (place, cid), said in finished.items():  # a concurrent done's own turn hid this turn's ownership
                done = piece.last_done(held, cid)
                if done is None or done[1] is None or held.snaps[done[0]].tree != now or cid in taken_in:
                    continue  # nor one that took in what its session edited after that done
                before = piece.owners_of(project, where, held, done[0])
                if owners is not None and piece.gained(owners, before, cid):
                    continue  # nor one that made again, line for line, what another step had made: it was never asked
                there = piece.done_addresses(project, where, seen.tree, held, {(place, cid): said}, began, now, before)
                if there.get(cid) == done[1]:
                    addresses[cid] = done[1]
            again = (
                piece.unmoved(project, where, seen.tree, held, told, now, owners, finished, seen.sets) if owners else {}
            )
            # a piece moved by its tests alone, whose every row the person closed, or that passed and holds no line now
            # that finished steps wrote over them all, stands where its done left it: its commands run there again
            tested = (
                piece.tested_only(
                    project,
                    where,
                    seen.tree,
                    held,
                    now,
                    owners,
                    finished,
                    {cid for _, cid in mine},
                    told,
                    seen.sets,
                    frozenset(seen.ticks),
                    steps.passed_at(project, where, seen.tree, held, frozenset(seen.ticks)),
                )
                if owners
                else {}
            )
            # one that only steps done now or before have changed since is taken as done again, as the work stands
            taken = (
                piece.renewed(
                    project,
                    where,
                    seen.tree,
                    held,
                    now,
                    owners,
                    finished,
                    tested,
                    {cid for _, cid in mine} - {cid for _, cid in finished},
                    told,
                    seen.sets,
                )
                if owners
                else {}
            )
            # as a plan's last step is done, the commands of its earlier ones run once more; not for a step declared
            # done again over the very same work
            fresh = told or any((piece.last_done(held, cid) or (0, None))[1] != at for cid, at in addresses.items())
            others = {*(cid for _, cid in finished), *taken, *tested, *again}
            ending = (
                piece.ending(project, where, seen.tree, held, now, owners, finished, others, seen.sets)
                if owners and fresh
                else {}
            )
            now_at = {*addresses.values(), *ending.values(), *(taken[cid] for cid in ending if cid in taken)}
            was = {at: piece.last_done(held, cid)[1] for cid, at in taken.items()}
            addresses = {**addresses, **taken}
            again = {
                **{cid: at for cid, at in ending.items() if cid not in taken},
                **again,
                **{cid: done for cid, (done, _) in tested.items()},
            }
            rerun = {
                piece.checked_at(place, hold, again[cid])
                for (place, cid), each in piece.of(seen.tree, seen.sets).items()
                if cid in again
                for hold in each["holds"]
            }
            # a command mended since its piece's done, or that gave way there and never ran, runs where that work still
            # stands, with no done again, and the piece is judged then, whatever else brings its commands up again
            mended = piece.mended(project, where, seen.tree, held, now, set(addresses), seen.sets)
            resumed = piece.resumed(project, where, seen.tree, held, now, owners, finished, seen.sets)
            rerun |= {claims.digest("checked", key, *at) for key, at in piece.gave_way(held)}
            again = {**{cid: at for cid, at in resumed.items() if cid not in mended}, **again}
            there, same = _held_unkept(rows, now)
            kept = piece.kept(held) | there
            due = hold.due(seen.tree, {**mended, **again, **addresses}, kept - rerun | same, seen.sets)
            # and those of a step finished before, whose files this turn changed, wait for that, but one that did not
            # hold when it last ran or gave way to the person
            urgent = {*machine.lasts(where), *(key for key, _ in piece.gave_way(held))}
            due, put_off = hold.put_off(due, now_at | {*mended.values()}, urgent, was, kept)
            ran_at = {at for each in due for at in each[4]}
            again = {cid: at for cid, at in again.items() if at in ran_at}
            return owners, strayed, addresses, again, due, put_off, mended, tested, told

        owners, strayed, addresses, again, due, put_off, mended, tested, changed = commands_at(held)

        def ticked(digest: str) -> bool:  # each command's tick as approved.json holds it at that moment
            return digest in trust.ticks and digest in approval.approved(where)

        # a done piece's commands run once, before its turn is committed, so what they gave is kept with the turn
        with contextlib.ExitStack() as one:  # one turn's end at a time runs commands, and one commits its turn
            until, later = _commanding(one, where, deadline) if left_at is None else (deadline, True)
            if until:  # decide again from what the turn before us kept, not what stood before we waited
                held = work.chain(project, where)
                owners, strayed, addresses, again, due, put_off, mended, tested, changed = commands_at(held)
            runs = hold.to_run(due) if until else 0  # where any will run, the band says how far it is while they do
            stands = _stands_now(project, where, now) if runs and not later else None
            told = running.running(where, session, words.now_command(1, runs), deadline, started, later)
            with told if runs else contextlib.nullcontext():
                done_checks, results, gave_way = hold.done(due, seen.ticks, project, until, ticked)
            did_hold = {each[3] for each in due if each[5]} | {key for key, what in results.items() if what == "held"}
            ran, alone = runs and not later, left_at is not None or _committing(one, where)
            newer, known = work.chain(project, where), {snap.commit for snap in held.snaps}
            ends = [snap for snap in newer.snaps if snap.kind == "turn" and snap.commit not in known]
            once_more = []  # what ran here and is to run once more at the next turn's end, as its plan ended meanwhile
            if ends:  # a turn was committed while the commands ran: go on from there, or its lines were changed here,
                # and a file changed before the newest message was written by the commands
                had, held, now = [(each[2], each[4]) for each in due], newer, newer.snaps[-1].tree if ran else now
                owners, strayed, addresses, again, due, put_off, mended, tested, changed = commands_at(held)
                # a command due by that turn alone never ran here: it is the next turn's end's
                gave_way = [*gave_way, *((each[2], each[4]) for each in due if (each[2], each[4]) not in had)]
                theirs = {cid for snap in ends for cid in snap.done} - {cid for _, cid in finished}
                theirs = {key for key in piece.of(seen.tree, seen.sets) if key[1] in theirs}
                last = piece.ending(project, where, seen.tree, held, now, owners, theirs, (), seen.sets, addresses)
                once_more = [(key, there) for key, there in had if {*there} & {*last.values()}]
            aside = [*aside, *words.failed_tails(hold.TAILS)]  # what a failed check printed, the agent's alone
            # what changed while the commands ran is told once, here, as nobody can tell their writing from a hand's:
            # the turn is kept with it, each such line no piece's, and never told as work no piece carried
            elsewhere = _told_elsewhere(held, began)
            wrote, kept_at, kept_owners = _commands_wrote(
                project, where, session, rows, now, stands if ran else None, elsewhere, owners
            )
            held_now = {"held": sorted(did_hold), "held_at": kept_at} if did_hold else {}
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
            ruled, rules_moved, rules_broke = _ruled(project, where, held, rows, event, seen, now, found)
            waits = frozenset(key for key, _ in gave_way)
            # one put off counts as it held at its piece's done, until its plan ends
            # and so does one that held in a turn's end that could not be committed, which the history knows from now on
            known = {*put_off, *(each[3] for each in due if each[5])} - piece.kept(held)
            results = {**dict.fromkeys(known, "held"), **results}
            judge, unjudged = piece.judged(
                seen.tree, {**mended, **addresses}, done_checks, seen.sets, waits, frozenset(put_off.values())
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
                windows=() if kept_owners is None else kept_owners.windows,
                adopted=None if owners is None else owners.adopted,
                taken=None
                if kept_owners is None
                else piece.stored_cuts(
                    project,
                    kept_owners,
                    seen.tree,
                    seen.sets,
                    piece.split_steps(project, where, kept_owners, seen.tree),
                ),
                rules=hold.last_rules(held) if ruled is None else ruled,
                later=[*gave_way, *once_more],
                wrote=wrote,
                alone=alone,
            )
        held = work.chain(project, where)
        # a step no history says is done is read by no review, nor is one owed before: the next turn's end finds each
        # as it was declared, and reads it
        recorded = held.index(commit) is not None and all(piece.last_done(held, cid) for _, cid in judge)
        late = set() if recorded else _rows_of(seen.tree, judge) | steps.owed_of(rows)
        judge = judge if recorded else {}
        # a piece of documents alone is never read, nor owed
        read_, judge = judge, piece.to_read(project, where, seen.tree, held, judge)
        documents = {key: at for key, at in read_.items() if key not in judge}
        # the work is committed: logged as where this turn's end began, then the person's prompt waits for no review,
        # and what the next turn logs while this one reads is that turn's own (`machine.turn_start`)
        about_to = (
            sorted(_rows_of(seen.tree, judge) | steps.owed_of(rows)) if seen.tree.frames and seen.on else []
        )  # what it is about to read, and whose process reads it: owed to a later turn's end where that process dies
        # with its session before its own row is written
        # the turn's own change, and one before it
        ours, prior = _turned(project, where, held, began, now, changed, found)
        # what only other sessions at work changed is theirs to tell, and what changed while a check's commands ran
        # was told by that check, while it stands as it did then
        theirs = getattr(owners, "beside", frozenset()) | _still_as_told(project, where, elsewhere, kept_at)
        undeclared = _undeclared(seen, ours, mine, finished, strayed, theirs)
        prior = [path for path in prior if path not in theirs] if _pieced(seen) and not _all_apart(seen) else []
        since = next((n for n in range(len(rows), 0, -1) if rows[n - 1].get("tree") == base), len(rows))
        trees = [row["tree"] for row in rows[since:] if isinstance(row.get("tree"), str)]
        for_none = [*undeclared, *prior]  # changed for no step, now or before
        opened = _only_opened(project, where, [base, *trees, now], for_none)
        # what a pull or a change of branch brought is nobody's work here
        brought = work.brought_since(project, where, kept_since.commit, now, for_none) if kept_since else set()
        loose = {path for path in for_none if path not in opened and path not in brought}

        def outside_by(rows: list, kept: dict) -> tuple:
            """The files outside the plan as this turn leaves them, by what the rows say was kept of them: those told
            now for the first time, all of them, of those each changed while a task stood open, and how each stood."""
            stood = _stood(project, where, owners, loose, kept)
            back = _back(project, where, owners, now, stood)  # no change for none is left in it
            first = loose - back
            # kept until a step takes the file; one told now stays, as where a step's own line was only taken out
            away = {path for path in stood.keys() - back if path in first or piece.outside(owners, path)}
            # told while its file holds a line no piece took, until a plan is approved after it: a turn that changed no
            # file lets go of those a step took too, as one that only carried and finished it
            still = [path for path in unplanned if path not in back and piece.outside(owners, path)]
            first |= _never_told(seen.tree, rows) & {*still}  # and those of a turn's end that died before it told them
            links = {path for path in still if path in unlinked} | (loose - back if task_open else set())
            return (
                first,
                sorted({*first, *still}),
                sorted(links),
                {path: at for path, at in stood.items() if path in away},
            )

        outside = outside_by(rows, stood)
        # a cut turn's end's rows are taken only where they are read now with this one's: with the check off they wait
        taken = [cut for cut, _ in steps.cut(rows)] if about_to else []
        if recorded:
            watch.kept(
                where,
                (),
                rows=(
                    {
                        "event": "ended",
                        "session": session,
                        "tree": now,
                        "commit": commit,
                        **_own_process(),
                        **({"owed": [list(key) for key in about_to]} if about_to else {}),
                        **({"took": taken} if taken else {}),
                        # told by the next turn's end where this one's process dies before its own row is written
                        **(
                            {"outside": _outside_row(*outside[1:3], _pieces_now(seen), outside[3])}
                            if outside[1]
                            else {}
                        ),
                    },
                ),
            )
            ended = commit
        release()
        known, waited_for = rows, _after_earlier(where, session, commit, deadline) if queued else 0.0
        if (
            waited_for
        ):  # what that one found stands now, and what its row keeps for the next is this one's to go on with
            deadline += waited_for
            known = [*rows, *(row for row in _recorded(where) if row.get("event") == "turn" and row not in rows)]
            heard = known
            on = seen.on  # an off typed while it waited stops it as it does a check that reviews, and owes nothing
            seen = see(project, _newest_work(project, where, commit, now), trust)._replace(on=on)
            told_before = standing = _standing(where, session)
            sent, asks = _sent(where, session), settle.last(known, session)
            unplanned = _outside_kept(seen, known)
            unlinked = _unlinked_kept(seen.tree, known, unplanned)
            outside = outside_by(known, _outside_before(_outside_held(seen.tree, known)))
            late = late and _rows_of(seen.tree, judge) | steps.owed_of(known)
        steps.start(project, where, seen.tree, seen.ticks, commit or work.head(where) or "")
        if seen.tree.frames and seen.on and not owe:  # the band is told what runs while it runs, the spend once
            with running.running(where, session, words.NOW_TURN, deadline, started) as run:
                run.on = True  # one switched off since this turn's end began stops it, as it does one that reviews
                if (
                    judge or documents or owed_pieces(seen.tree, where)
                ):  # shown from its start, with no gap after the commands
                    run.write(force=True)
                read, unread, block = (
                    steps.turn(
                        project, where, seen.tree, seen.ticks, held, event, session, deadline, known, judge, documents
                    )
                    if recorded
                    else steps.none_read(seen.tree, seen.ticks, late, words.BLOCK_DUE)  # the turn goes on
                )
                if recorded:
                    ran = [*hold.checks(seen.tree, seen.ticks, changed, seen.sets, ruled), *done_checks]
                    ended_ = _ask_whole(seen, commit, kept_at, ran, finished, event, deadline)
                    if ended_ is not None:
                        ending, asked = ended_
                        block["whole"] = asked.given
                        weighed(ending)
                        going = _going(ending, recoiled(ending), sends_back(ending), block["others"], session)
                        more, block["beyond"] = _ask_added(ending, *going, event, deadline)
                        weighed(ending)  # with what was found now
                        asked = asked._replace(spent=(*asked.spent, *more))
                        block["shares"] = [*block.get("shares", ()), *((said, *t) for said, (t, _) in asked.spent)]
                        block["by"] = [
                            *dict.fromkeys([*block.get("by", ()), *(by for _, (_, by) in asked.spent if by)])
                        ]
                        block["back"] = sorted({*block.get("back", ()), *asked.back})
            failing_ = {key: {**mended, **addresses}[key[1]] for key in unjudged}  # a command of each did not hold
            block.setdefault("lenses", []).extend(steps.unlooked(where, seen.tree, documents))
            block["lenses"].extend(steps.waiting(where, seen.tree, failing_))
            read = [*read, *unjudged.values()]
            took = run.spent()
            spend = [words.took_reading(took)] if took.calls else []
            # a check that could not run is a failure: told with its reason, and owed to the next turn's end
            failed = sorted((key, why) for key, (_, why) in unread.items() if words.failed_check(why))
            owed = [list(key) for key in sorted({*(key for key, _ in failed), *late})]
            failure = failed[0][1] if failed else None
            stopped = any(why == words.STOPPED for _, why in unread.values())
            forged = any(why == words.STOPPED_OTHER for _, why in unread.values())
        else:
            read, spend, unread = (
                [
                    said
                    for place, said in (steps.idles(held, mine) if recorded else ())
                    if not any(claims.inside(path, place) for path in changed)
                ],
                [],
                {},
            )
            if late or (owe and about_to):  # a check replayed while another's prompt waits: that one reviews it after
                owed = [list(key) for key in sorted({*late, *map(tuple, about_to)})]
            elif seen.tree.frames and judge:  # a piece done with the check off is owed: read once the check is on
                owed = [list(key) for key in sorted(steps.owed_of(_recorded(where)) | _rows_of(seen.tree, judge))]
        beyond = block.get("beyond", set())
        unapproved = _unapproved(seen, session, changed, now, waited)
        weighed(seen)
        answered = [(said, *told) for said, told in block.get("whole", {}).items()]  # each task asked about now
        read = [*read, *(words.read_line(said, got, recoil.PLANNED, why) for said, got, why in answered)]
        first_told, unplanned, unlinked, stood = outside
        undeclared = [path for path in undeclared if path in first_told]
        # work changed while no piece was carried, as the band's alert says it, and a change before the turn began
        aways = _aways(unplanned, unlinked) if _pieced(seen) else []
        if changed and (seen.tree.frames or seen.sets or seen.tree.faults):
            checks = [*hold.checks(seen.tree, seen.ticks, changed, seen.sets, ruled), *done_checks]
            holds = _held_rows(seen, checks)
            _keep_lasts(seen, checks, _done_words(seen, finished))
            # the tension again, with what held and what was read, and each write of the person's own hand made while
            # it ran, as an approval in the picker: taken for what is told now, as the next prompt takes it for runs
            at = _newest_work(project, where, commit, kept_at)
            seen = see(project, at, watch.trust(where))._replace(forged=forged)
            # open again, and overlaps, by the turn as the history holds it
            reopened, overlaps = piece.moved(project, where, seen.tree, held, changed) if recorded else ([], [])
            block["others"] -= {said for said, paths in reopened if set(paths) - theirs}  # this turn's own to mend
            shared = [words.pieces_overlap(owners, paths) for owners, paths in overlaps]
            moved = [*(words.piece_reopened(said, paths) for said, paths in reopened), *shared]
            over_ = _replaced(seen, held, changed) if recorded else []  # files passed pieces held whole, now another's
            ways = recoil.borne(seen.tree, changed)
            # a claim the change bears on that was not read is counted on the turn's line with why, once for all of
            # them; its own line goes to the session alone
            borne = {unread[key][0] for key in unread if key in ways}
            aside = [*aside, *(line for line in read if line in borne), *([words.UNDECLARED_HOW] if undeclared else [])]
            read = [line for line in read if line not in borne]
            # never ready over a file another window's turn told outside the plan meanwhile
            since = _told_since(_recorded(where), heard)
            also = _outside_kept(seen, [since]) if since else []
            own = _turn_told(seen, changed, checks, spend, ways, unread, outside=[*unplanned, *also])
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
            said = "\n".join([own, *read, *moved, *over_, *written, *failing, *faults])
            # with no plan to show, that the work changed is no news to the person: its line only where it says more
            lead = [own] if checks or spend else []
            person = "\n".join([*lead, *read, *moved, *over_, *written, *failing, *_fresh(faults, told_before)])
            back_ = sends_back(seen)
            held_open = bool(back_)
            if block["rows"] or _pieced(seen):  # in a plan, a turn's end that changed the work: one line a task
                ran = {check[1] for check in checks}
                theirs_ = _theirs_to_mend(block) if held_open else set()
                touched = _touched(
                    seen,
                    {*addresses, *again, *judge},
                    [*block["rows"], *answered],
                    reopened,
                    block.get("parts"),
                    ran,
                    theirs_,
                )
                rowed = _fresh(_turn_faults(seen, checks, gone, hidden, rowed=True), told_before)  # a standing one once
                heading = _pieces_block(seen, took, [], [], [], None, False, set())[0]
                if touched or holds or failure or held_open or beyond:  # it checked something: the tasks it touched
                    parts_ = block.get("parts")
                    person, ways = _pieces_block(
                        seen,
                        took,
                        [*block["rows"], *answered],
                        holds,
                        reopened,
                        parts_,
                        held_open,
                        touched,
                        block.get("shares", ()),
                        block.get("by", ()),
                        _looked(block),
                        block.get("back", ()),
                        block["others"] | settle.left(seen),
                        held_back(seen),
                        theirs_,
                        beyond,
                        back_,
                    )
                    aside = [*aside, *ways]  # the session's way to close each task the person is told to ask about
                    waited = [*filter(None, [_failed_work(unapproved)]), *undeclared_]  # work while one waited, first
                    person = words.alerted(person, [*waited, *over_, *written, *rowed])  # faults last
                else:  # nothing checked: a row only for what this turn's end tells for the first time
                    new = isinstance(unapproved, dict) and unapproved.get("new")
                    told = [
                        *filter(None, [_failed_work(unapproved) if new else None]),
                        *(undeclared_ if first_told else []),
                        *over_,
                        *written,
                    ]
                    person = words.alerted(heading, [*told, *rowed]) if told or rowed else ""
        elif (
            changed and isinstance(unapproved, dict) and unapproved.get("new")
        ):  # no frame yet, and work done all the same
            said = words.turn(
                checks=[],
                uncovered=[],
                counts={},
                against=0,
                ready=False,
            )
            hid = [words.hidden_changed(len(hidden))] if hidden else []
            person = "\n".join([*filter(None, [_failed_work(unapproved)]), *hid])  # the failure, first
            said = f"{said}\n{person}"
        else:  # no work changed: what stays open is told all the same, until it is mended
            # a piece declared done with no change ran its commands all the same, and a path rule may stand otherwise
            # than the last turn's end left it, as where that one's commands put a file back
            rules = hold.checks(seen.tree, seen.ticks, [], seen.sets, ruled)
            checks = [*(each for each in rules if each[4] in rules_moved), *done_checks]
            if checks:
                _keep_lasts(seen, checks, _done_words(seen, finished))
            ran = frozenset(check[4] for check in checks)
            if read or checks:
                at = _newest_work(project, where, commit, kept_at)
                seen = see(project, at, watch.trust(where))._replace(forged=forged)
            routine, faults = words.held(checks), [*words.check_faults(checks), *_open_faults(seen, ran)]
            standing, fresh = _open_faults(seen), _fresh(faults, told_before)
            written = [words.commands_wrote(len(wrote))] if wrote else []  # the commands' own, once
            said = "\n".join(
                [
                    *([words.still([*routine, *spend])] if routine or spend or faults else []),
                    *read,
                    *written,
                    *(aways if first_told else []),
                    *faults,
                ]
            )
            # the person: a fault that stands unchanged is on the band, so nothing new shows them nothing
            person = "\n".join(
                [*([words.still([*routine, *spend])] if routine or spend else []), *read, *written, *fresh]
            )
            back_ = sends_back(seen)
            held_open = bool(back_)
            if block["rows"] or _pieced(seen):  # in a plan: the tasks a piece done again touched, no work changed
                words_ran = {check[1] for check in checks}
                theirs_ = _theirs_to_mend(block) if held_open else set()
                touched = _touched(
                    seen,
                    {*addresses, *again, *judge},
                    [*block["rows"], *answered],
                    [],
                    block.get("parts"),
                    words_ran,
                    theirs_,
                )
                rowed = _fresh([*words.check_faults(checks, rowed=True), *_open_faults(seen, ran)], told_before)
                heading = _pieces_block(seen, took, [], [], [], None, False, set())[0]
                if touched or checks or failure or held_open or beyond:  # it checked something
                    held_ = _held_rows(seen, checks)
                    parts_ = block.get("parts")
                    person, ways = _pieces_block(
                        seen,
                        took,
                        [*block["rows"], *answered],
                        held_,
                        [],
                        parts_,
                        held_open,
                        touched,
                        block.get("shares", ()),
                        block.get("by", ()),
                        _looked(block),
                        block.get("back", ()),
                        block["others"] | settle.left(seen),
                        held_back(seen),
                        theirs_,
                        beyond,
                        back_,
                    )
                    aside = [*aside, *ways]
                    person = words.alerted(person, [*aways, *written, *rowed])  # faults, last
                else:  # nothing checked: a row only for what this turn's end found, a fault told for the first time
                    told = [*read, *written, *(aways if first_told else [])]
                    person = words.alerted(heading, [*told, *rowed]) if told or rowed else ""
        # what is left with nothing more for the agent to do is asked of the person, once: what this turn would be sent
        # back for once more too, where it did anything of its own or was sent back before
        if recorded and seen.on and _pieced(seen) and not owe and not person_stopped() and not sends_back(seen):
            wrong = {said for mine in recoiled(seen).values() for said in mine} if acted or sent else set()
            asks = settle.ask(seen, session, known, wrong, block["others"])
    finally:  # the row is logged whatever came before it, so the next turn's end has a base that exists

        def text_of(late: list[str]) -> str:  # the person's block, and the way on where the turn is held open
            extra = _persons(list(dict.fromkeys([*lines, *late])))  # a lock not had, met twice, is told once
            if heading is not None:  # in a plan, what else it tells stands under the block, or under its head alone
                return words.alerted(person or (heading if extra else ""), extra)
            return "\n".join(filter(None, [said if person is None else person, *extra]))

        def row(late: list[str]) -> dict:  # `aside`: told to this session at its next prompt, never to the person
            back = [] if person_stopped() else sends_back(seen)
            kept = owed if owed is not None else [list(key) for key in sorted(steps.owed_of(_recorded(where)))]
            waited = (
                {"proposals": unapproved["proposals"], "paths": unapproved["paths"]}
                if isinstance(unapproved, dict)
                else None
            )
            mine = _outside_row(unplanned or [], unlinked, _pieces_now(seen), stood) if seen is not None else None
            outside = _outside_since(where, heard, mine, ended)
            return {
                "event": "turn",
                "session": session,
                "tree": now,
                "said": "\n".join(filter(None, dict.fromkeys([said, *lines, *late]))),
                **({"aside": aside} if aside else {}),
                **({"standing": standing} if standing else {}),
                **({"owed": kept} if kept else {}),
                **({"unapproved": waited} if waited else {}),
                **({"outside": outside} if outside and (outside["paths"] or outside.get("before")) else {}),
                # the way on, told with the next prompt where it waited, and what it is sent back for
                **({"way": text_of(late), "sent": back} if back else {}),
                **({"asks": asks} if asks else {}),
                **({"lensed": lensed} if (lensed := _lensed(seen, block)) else {}),
                **({"ended": ended} if ended else {}),  # where it began is logged before it: no turn starts here
                # its turn goes on, by the history and the log alike, and no command that held in it runs again there
                **({} if recorded else {machine.UNKEPT: True, **held_now}),
            }

        closed, late = _close(where, project, event, row)
        if watched is not None:
            watched += [*lines, *late]
        told_ = {said["attempt"] for _, _, said in block.get("lenses", ()) if "attempt" in said}
        if told_:  # kept as told once the turn's row holds it, so one cut before then is told by the next
            once.told(where, told_)
    if recorded and not owe and _pieced(seen):  # a plan whose last step passed now is finished for good
        finish.note(seen, session)
    # The person reads the check as a small block, a line a row; the session is told the full sentences at its next
    # prompt, from the turn's row, a channel the person never sees.
    text = text_of(late)
    # The band's line is one line: the turn's own, not a row's; and never the word ready, which it shows by the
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
    if not person_stopped() and sends_back(seen):
        # the host shows a block's reason to the person, and every field beside it too: the reason is their block,
        # which the session reads as well, and how to settle each state it was told as it started
        out = {"decision": "block", "reason": text}
    held = out, line or words.STILL, seen, _anchor(closed or looked), alert
    return (*held, shown, asks)


def _unapproved(seen: Seen, session: str, changed: list[str], now: str, waited: list):
    """Files changed while the band's picker holds a proposal and nothing of it is approved, as its look before this
    turn's end named them: those of this turn that changed after the earliest of those proposals was kept, or all of
    this turn's where the work was not noted then, but any with nothing in it; and those an earlier turn's end of
    this session counted while one of the same proposals waited. With its sentence, the count, the proposals, and
    `new` where this turn changed any. None where the picker holds none that waited as the turn ended (`waited`),
    since one proposed while its check ran is no concern of it; AS_WAS where no band names what it holds."""
    waits = watch.waiting(seen.where, session)
    if waits is None:
        return AS_WAS
    waits = [ident for ident in waits if ident in waited]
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

        name, said = event.get("hook_event_name"), (_ended(event), _running(event))
        closed = watch.close(where, project, name, _session(event), made, *said)
        if machine.LAST in late:
            late.remove(machine.LAST)
            _unknown_lasts(project, where, closed.trust if closed else watch.trust(where, take=False))
    except machine.Locked as error:
        said = [_unwatched(event, error)]
        machine.log(where, row(said))
        return None, said
    return closed, late


def _newest_work(project: Path, where: Path, commit: Optional[str], at: str) -> str:
    """The work a turn's end tells the plan by, its own turn saved at `commit`: as it left it, `at`, or, where another
    turn was saved while it reviewed, as the newest snapshot has it. Held to the older work, a step that turn finished
    would read as open again."""
    snaps = work.chain(project, where).snaps
    mine = next((n for n, snap in enumerate(snaps) if snap.commit == commit), len(snaps))
    return snaps[-1].tree if any(snap.kind == "turn" for snap in snaps[mine + 1 :]) else at


def _after_earlier(where: Path, session: str, commit: Optional[str], deadline: float) -> float:
    """A turn's end waits here, its turn saved, until each check of its session's earlier turns has told what it found,
    so each step is told in the turns' own order and what one leaves is the next one's to go on with. Gives how long
    that took, which is none of its own time; past STOP_SECONDS more than its own it goes on all the same."""
    began = time.monotonic()
    while steps.reviewing(_recorded(where), session, commit) and time.monotonic() < deadline + STOP_SECONDS:
        time.sleep(BEHIND_POLL)
    waited = time.monotonic() - began
    return waited if waited >= BEHIND_POLL else 0.0


class _Deferred(Exception):
    """A message waits for a check that waits for another's commands."""


def _commanding(stack: contextlib.ExitStack, where: Path, deadline: float) -> tuple[float, bool]:
    """The commands' own lock, held on `stack` through a turn's end's commands and the commit of its turn, so two
    turn ends at once never both run a command the other ran. Gives the deadline the commands run under, none where
    another turn's end held the lock past the time, each command due then spent, to run at the next done; and whether
    they are left to the next turn's end, as a message waits for this check while another's commands run. Those run
    on, as one stopped would begin again, and do twice whatever it had done."""

    def waiting() -> None:
        running.waiting()
        if running.waited_for(where):
            raise _Deferred()

    try:
        stack.enter_context(machine.waited(where, machine.COMMANDS_LOCK, deadline - 60, waiting))
    except machine.Locked:
        return 0.0, False
    except _Deferred:
        return deadline, True
    return deadline, False


def _committing(stack: contextlib.ExitStack, where: Path) -> bool:
    """The turns' own lock, held on `stack` while a turn's end reads the history, tells whose each line is and commits
    its turn, so no turn is committed in between that it knows nothing of. False where another held it past the time:
    this turn is not committed then, and the next turn's end finds it as it was declared."""
    try:
        stack.enter_context(machine.waited(where, machine.TURN_LOCK, time.monotonic() + TURN_SECONDS))
    except machine.Locked:
        return False
    return True


def _anchor(looked: Optional[watch.Looked]) -> Optional[dict]:
    return None if looked is None else looked.anchor


def see_anyway(project: Path) -> Seen:
    """`see`, or, where Git filters wait for the person's trust, the same with the work not looked at: no filter runs,
    nothing of the work counts as passed, and no plan is refused for it."""
    try:
        return see(project)
    except work.Filters:
        return see(project, snapped=False)


def see(
    project: Path,
    now: Optional[str] = None,
    trust: Optional[watch.Trust] = None,
    snapped: bool = True,
    lasts: Optional[dict] = None,
) -> Seen:
    """The frame, the ticks and the switch, and each claim's standing; the work is snapshot when the check is on, when
    an answer of it is kept, since a kept one tells what a change opened since, and in a plan with the check off too, to
    tell the steps done from those not, but where no snapshot can be had. What counts
    as the person's is what approved.json and the switch hold and the watch took from their own hand both, so a tick
    or a switch another hand wrote is none. `lasts`, the last results of the checks where they are not kept yet."""
    where, tree = machine.folder(project), claims.load(project)
    (filed, kept, unticked, _), (on, unswitched) = approval.read(where), machine.switch_read(where)
    trust = trust if trust is not None else watch.trust(where)
    ticks, sets, on = filed & trust.ticks, trust.sets, on and trust.switch
    apart: tuple = ()
    sets = approval.less_retired(project, tree, sets)  # a plan either tool retired is retired for good: no drift
    if machine.held_by(project):  # ticks a pull could bring are never the person's
        ticks, sets, on = set(), {}, False
    elif unticked is None:  # by the record as it stands: a plan it names stays, and is told as not approved
        tree, apart = _apart(tree, filed, kept)
        tree = finish.taken(where, tree, on)  # a finished plan stands as it did then, whatever later work changed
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
    if snapped and (on or review.any_kept(where, plans) or machine.readings(where, plans)):  # off, a step answered
        # before is still held to the work, to tell what a change opened
        now = now or work.snapshot(project, where)
    elif snapped and now is None and piece.of(tree):
        with contextlib.suppress(work.Filters, work.GitFailed, work.GitMissing, machine.Linked):
            now = work.snapshot(project, where)
    ticked = {
        key for place, _, thing, key in hold.applying(tree, sets) if approval.hold_is_persons(ticks, place, thing)
    }
    lasts = {key: each for key, each in (machine.lasts(where) if lasts is None else lasts).items() if key in ticked}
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
        down, crossed = _opened(tree, lasts, sets)
        kept = machine.readings(where, plans)
        pieced = steps.pieces_now(project, where, tree, now, kept, down, on, crossed, frozenset(ticks))
    else:  # nothing read and nothing kept: only what the person closed stands without the work
        pieced = steps.closed_alone(tree, frozenset(ticks))
    shown = recoil.standings(tree, ticks, on, sets, failing, pieced, proposal.adrift(where, tree, sets, ticks))
    unmade = _unmade(project, where, tree, now, shown) if now is not None and on else {}
    shown.update({key: recoil.Standing("open", False) for key in unmade})
    shut = {*(work.unread(where) if now is not None else ()), *(path for each in pieced.values() for path in each.shut)}
    shut = tuple(sorted(shut))
    to_run = (
        steps.ToRun(where, tree, lambda: _recorded(where), lambda: piece.to_come(tree, work.chain(project, where)))
        if on
        else frozenset()
    )
    seen = Seen(
        where,
        tree,
        ticks,
        on,
        shown,
        noted,
        sets,
        lasts,
        project,
        failing,
        now,
        pieced,
        apart,
        shut,
        to_run,
        unmade=unmade,
    )
    return whole.laid(seen) if on and now is not None and pieced else seen


def _ask_whole(
    seen: Seen, commit: Optional[str], tree: str, checks: list, finished: dict, event: dict, ends
) -> Optional[tuple]:
    """Each plan whose last step ended now asked about, task by task in its own words (`whole.ask`), as (what is seen
    since, what came of it). The frame is as the reviews of this turn's end left it, with what its commands gave; None
    where no plan is near its end. The person's word is taken anew, as for what is told next, or a step they settled in
    this turn would hold its plan a turn."""
    if not whole.near(seen) and not added.near(seen):
        return None
    lasts = _lasts_after(seen, checks, _done_words(seen, finished))
    at = _newest_work(seen.project, seen.where, commit, tree)
    seen = see(seen.project, at, watch.trust(seen.where), lasts=lasts)
    asked = whole.ask(seen, event, ends)
    return whole.laid(seen), asked


def _going(seen: Seen, causes: dict, back: list, others: set, session: str) -> tuple[set, frozenset]:
    """The plans something of which goes back to the agent now, or may be settled by what the person's picker holds,
    and the words of each step that did not pass and that, in a plan which is none of those, the agent is sent back for
    no more: one that is a cause, one whose command failed before where its work stands as it was done, as an extra's,
    and one that a path rule left broken alone holds open. None in another session's hands."""
    going = _plans_named(seen, causes if watch.waiting(seen.where, session) else back)
    stay = {said for mine in causes.values() for said in mine}
    for row in seen.tree.frames[""]["claims"]:
        if row["owner"] != "work" or row["narrows"] is not None or row["words"] in others:
            continue
        state, now = _piece_state(seen, row["words"], {}, {}), seen.pieces.get(("", claims.row_id("", row)))
        if state is None or (state[0] == "failed" and now is not None and not now.moved):
            stay.add(row["words"])
    return going, frozenset(stay)


def _plans_named(seen: Seen, causes) -> set:
    """The plans that causes of a turn sent back are about (`_recoil`), by the words each names: those of a step, a
    task, a row of a step or a contract; that of an addition; every plan for one that names none, as a path rule by its
    key."""
    frame, plans = seen.tree.frames.get("") or {"claims": [], "holds": []}, {}
    for row in [*frame["claims"], *frame["holds"]]:
        parts = (row.get("ledger") or {}).get("parts") or []
        for each in [row, *parts]:
            plans.setdefault(each["words"], set()).add(claims.plan_of(row))
    every = {plan for held in plans.values() for plan in held}
    return {
        plan
        for kind, said in causes
        for plan in ((said.rpartition("/")[0],) if kind == ADDITION else plans.get(said, every))
    }


def _ask_added(seen: Seen, going: set, stay: frozenset, event: dict, ends) -> tuple[list, set]:
    """Each plan the agent is done with asked about for what its work added beyond what the person approved
    (`added.ask`), as what each call took and who answered, with the plans still to be asked about that a report has a
    row for, whatever came of it. With none to ask about it waits for no other window's reviews."""
    due = added.due(seen, going, stay)
    more = [(words.ADDED["step"], took) for took in (added.ask(seen, going, stay, event, ends) if due else ())]
    return more, {each.plan for each in added.standing(seen) if each.plan in due and words.added_rows([each])}


def _unmade(project: Path, where: Path, tree: claims.Tree, now: str, shown: dict) -> dict:
    """By its key, each task that would read passed while code of a step split under it was read by no review, with that
    code by path (`wider.unmade`): it stays open until a smaller step makes that code again, or the person closes it."""
    left, held = wider.unmade(project, where, tree, now), {}
    for row in tree.frames[""]["claims"] if left else ():
        key, ident = ("", claims.row_id("", row)), (claims.plan_of(row), (row.get("ledger") or {}).get("id"))
        if ident in left and shown[key].tension == "fulfilled":
            held[key] = left[ident]
    return held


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


def _marker(project: Path, where: Path, session: str, verb: str, name: str) -> str:
    """What a marker of the tool's own does: a declaration of what the work carries, or of a piece done, or what
    needs an addition of the plan's work."""
    if verb == earlier.NEEDS:
        return earlier.say(project, where, session, name)
    if verb == "done":
        return steps.done(project, where, session, name)
    return steps.declare(project, where, session, name)


def _window(project: Path, where: Path, session: str, verb: str, said: str) -> dict:
    """For a marker that declared a piece's work or its end, and was noted, the bound of that piece's window: the
    work as it stands as the marker ends, with the verb, the session and the claim it named, for the turn's end to
    tell which lines each piece changed (`piece.turn_owners`). Nothing for a marker refused, or where no snapshot
    could be had; its edits are then no piece's. One that says what needs an addition bounds no piece's work."""
    if verb == earlier.NEEDS:
        return {}
    rows = [row for row in _recorded(where) if row.get("event") == verb and row.get("session") == session]
    if not rows:
        return {}
    named = rows[-1]
    noted = (
        words.carries_noted(str(named.get("words"))) if verb == "carries" else words.done_noted(str(named.get("words")))
    )
    if said != noted:  # refused, or naming a row other than the last one noted
        return {}
    try:
        tree = work.snapshot(project, where)
    except (work.Filters, work.GitFailed, OSError):
        return {}
    window = {"session": session, "verb": verb, "place": named.get("place"), "claim": named.get("claim"), "tree": tree}
    return {**window, "split": True} if verb == "carries" and _split_left(project, where, tree) else window


def _split_left(project: Path, where: Path, now: str) -> bool:
    """Whether the work at the snapshot `now` still holds a line of a step replaced in its plan or split, or lacks one
    that a step split had taken out."""
    tree = claims.load(project)
    if "" not in tree.frames or not claims.dropped_steps(project, tree.frames[""]):
        return False
    owners = piece.owners_at(project, where, now)
    if owners is None:
        return False
    return bool(piece.dropped(project, owners, tree) or piece.split_steps(project, where, owners, tree))


def owed_pieces(tree: claims.Tree, where: Path) -> list[str]:
    """The steps the last turn's end owes a review, done with the check off or not asked in time, by their words, in
    the plan's order."""
    owed = steps.owed_of(_recorded(where)) | steps.given_again(where, tree)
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


def _amend_ways(seen: Seen, parts: Optional[dict], holds: list = ()) -> list[str]:
    """For the session alone: each check that did not pass now, a row the review said no to or a command of `holds`
    that did not hold, with the handle `amend` takes to change it."""
    missed = {(step, said) for step, read in (parts or {}).items() for said, outcome, _ in read if outcome == "gap"}
    down = {said for said, result, *_ in holds if result != "held"}
    return [
        words.amend_way(check.words, handle)
        for handle, check in steps.check_handles(seen.tree).items()
        if (check.words in down if check.hold is not None else (check.row["words"], check.words) in missed)
    ]


def _to_do(seen: Seen) -> set:
    """The ids of the steps an approval leaves to do: each the person ticked that asks work still, and that was not
    declared done, or whose own work or checks changed since."""
    held, found = work.chain(seen.project, seen.where), set()
    for key in steps.handles(seen.tree):
        now = seen.pieces.get(key)  # none with the check off and no review kept
        undone = piece.last_done(held, key[1]) is None or (now is not None and now.moved)
        if undone and seen.shown[key].tension not in ("project", *recoil.SETTLED):
            found.add(key[1])
    return found


def _amended(seen: Seen) -> dict:
    """For the session alone, at each prompt: each piece declared done before an approved amend changed its check,
    as its new command's id shows (`ledger.REPLACES` in the plan's ledger, `.amend` in the frame), whose done stands no
    more, by its id the line with its handle, till it is declared done again."""
    root = seen.tree.frames.get("")
    if root is None:
        return {}
    named = {cid: handle for (_, cid), handle in steps.handles(seen.tree).items()}
    amended = {
        hold.get("piece") for hold in root["holds"] if ledger.AMENDED.search((hold.get("ledger") or {}).get("id", ""))
    }
    found = {}
    for row in root["claims"]:
        cid = claims.row_id("", row)
        now = seen.pieces.get(("", cid))
        if row["words"] in amended and row["narrows"] is None and now is not None and now.done and now.moved:
            found[cid] = words.amend_done_again(row["words"], named.get(cid, cid[:6]))
    return found


def _row_key(seen: Seen, said: str) -> tuple:
    """The key a root row's words are read by: the root's place with the row's plan-scoped id."""
    claim = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == said)
    return ("", claims.row_id("", claim))


def finished(seen: Seen) -> set:
    """Each plan the person finished: nothing more is asked of its work (`worked_out`), and nothing that work added
    beyond what they approved is left, nor still to be looked for (`added.holding`)."""
    done = worked_out(seen)
    new = done - set(seen.tree.over)
    return done - added.holding(seen, new) if new else done


def worked_out(seen: Seen) -> set:
    """Each plan nothing more is asked of the work in (`over`), none of whose steps waits for the person's word, as one
    no review could answer for does until they accept it or its work is reviewed again, and one with a row nothing can
    check until they answered for that."""
    done = over(seen)
    new = done - set(seen.tree.over)
    return done - _unsettled(seen, new) if new else done


def finished_tasks(seen: Seen, plan: str) -> frozenset:
    """The tasks of a plan that nothing more is asked of, by their words: passed, closed or not reviewed. With the
    check off too, by the answers kept before it went off."""
    rows = claims.only(seen.tree.frames[""], plan)["claims"] if "" in seen.tree.frames else []
    tasks = [each for each in rows if each["owner"] == "parts" and each["narrows"] is None]
    stood = seen if seen.on or seen.snap is None else _as_answered(seen)
    waits = {key for key, (outcome, _) in stood.whole.items() if outcome == "unread"}  # its work is done, to be read
    settled = {key for key, each in stood.shown.items() if each.tension in recoil.SETTLED} | waits
    return frozenset(each["words"] for each in tasks if ("", claims.row_id("", each)) in settled)


def _as_answered(seen: Seen) -> Seen:
    """With the check off, the frame by the answers kept of the work as it stands, for telling which tasks
    a plan brought back leaves alone. Nothing is reviewed or written, and nobody is shown it: a step no review
    answered for passes no more than it did."""
    tree, where, ticks = seen.tree, seen.where, frozenset(seen.ticks)
    kept = machine.readings(where, {plan for frame in tree.frames.values() for plan in claims.plans(frame)})
    down, crossed = _opened(tree, seen.lasts, seen.sets)
    pieces = steps.pieces_now(seen.project, where, tree, seen.snap, kept, down, True, crossed, ticks)
    adrift = proposal.adrift(where, tree, seen.sets, seen.ticks)
    shown = recoil.standings(tree, seen.ticks, True, seen.sets, seen.failing, pieces, adrift)
    return whole.laid(seen._replace(on=True, shown=shown, pieces=pieces))


def open_beside(seen: Seen, plan: Optional[str] = None) -> list[str]:
    """The plans open now, each by the words of its first task that is neither passed nor closed, where `plan` would
    be one more than a root holds open: a new plan, `None`, or one that finished, left or was approved elsewhere. None
    where there is room, or where `plan` is open already. A plan that waits for the person's word is open like any
    other; one approved elsewhere is not until it is taken on, nor is one with no task and no extra left in it."""
    held = _open_plans(seen, plan)
    return [next((claim for claim in of if _is_open(seen, claim)), of[0])["words"] for of in held.values()]


def open_rows(seen: Seen, plan: Optional[str] = None) -> list[str]:
    """Each row still open in the plans `open_beside` names, by the words a close names it by: a task, a step, or a row
    under a step that is open. A row that passed is none of them, nor one the person closed."""
    held, found = _open_plans(seen, plan), []
    for claim in seen.tree.frames[""]["claims"] if held else ():
        if claim["narrows"] is not None or claims.plan_of(claim) not in held or not _is_open(seen, claim):
            continue
        parts = [part["words"] for part in (claim.get("ledger") or {}).get("parts") or []]
        found += [claim["words"], *(said for said in parts if claims.part_tick("", claim, said) not in seen.ticks)]
    return found


def _open_plans(seen: Seen, plan: Optional[str]) -> dict:
    """The rows the person numbers of each plan open now, by its plan, where `plan` would be one more than may be."""
    frame, rows = seen.tree.frames.get("") or {"claims": []}, {}
    by_words = {claim["words"]: claim for claim in frame["claims"]}
    for _, _, said in piece.numbered(seen.tree)[0]:
        rows.setdefault(claims.plan_of(by_words[said]), []).append(by_words[said])
    done = finished(seen)
    held = {each: of for each, of in rows.items() if each not in done}
    return {} if plan in held or len(held) < proposal.OPEN_PLANS else held


def _is_open(seen: Seen, claim: dict) -> bool:
    return claim["state"] != "rest" and seen.shown[("", claims.row_id("", claim))].tension not in OVER


def _unsettled(seen: Seen, plans: set) -> set:
    """Each of the plans with an open step whose review could not answer for it as its work stands now, the reason one
    the person settles (`review.TAKEN` is none), whatever the switch says, but where no row of it waits for them, as
    another step's change shows each (`wider.settled`). A record an older release kept has no such reason, so a plan
    that was over before stays over. So is each with a row nothing here can check that they have not answered for, or
    whose code was replaced by what no review can read (`wider.shut`), while the check is on, whether a task needs its
    step or none does; and so is each with a task no review of its own words could answer for."""
    frame = seen.tree.frames[""]
    reach, closed, found = ledger.reach(frame), recoil.tasks(frame), set()
    with watch.event():  # the watch read once for every record
        for row in frame["claims"]:
            if row["owner"] != "work" or row["narrows"] is not None or row["state"] != "open":
                continue
            now = seen.pieces.get(("", claims.row_id("", row))) if claims.plan_of(row) in plans else None
            if now is None:
                continue
            kept = review.kept(seen.where, claims.plan_of(row), now.address) if now.done and not now.moved else None
            shut = wider.shut(kept) & {said for said, got, _ in now.parts if got == "unreviewed"}
            waits = seen.on and (set(ledger.marked(row)) - set(now.closed) or shut)
            untaken = (kept or {}).get("cause", review.TAKEN) != review.TAKEN and not wider.settled(kept, now.closed)
            if (waits or untaken) and not recoil.spent(frame, row, reach, closed):
                found.add(claims.plan_of(row))
    asked = {("", claims.row_id("", row)): claims.plan_of(row) for row in frame["claims"]}
    return found | {asked[key] for key, (outcome, _) in seen.whole.items() if outcome == "unreviewed"} & plans


def over(seen: Seen) -> set:
    """Each plan nothing more is asked of the work in: the root frame names at least one numbered row of it
    (`piece.numbered`), and every numbered row of it stands fulfilled, rest, documents or not reviewed in `seen.shown`.
    A plan with no numbered row never counts. With the check off nothing stands fulfilled, so a plan counts, for
    retiring alone, where every piece of it stands closed by the person or done with its commands held at its address
    now (`_done_off`): nothing of it is said to pass, and, retired, it is never read. One a hook found so before stays
    so whatever its work became since (`finish`), but while a path rule of it is broken."""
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

    def counts(thing: dict, last: dict) -> bool:  # a contract counts while a step it opened still stands open
        mine = _crossed(last) if "contract" in thing else [thing.get("piece")]
        return not mine or any((claims.plan_of(thing), said) not in shut for said in mine)

    def settled(claim: dict) -> bool:
        return seen.shown[("", claims.row_id("", claim))].tension in recoil.SETTLED or claim["state"] == "rest"

    failed = {
        claims.plan_of(thing)
        for place, _, thing, key in hold.applying(seen.tree, seen.sets)
        if key in seen.lasts and counts(thing, seen.lasts[key])
    }
    standing = {
        plan
        for plan, owned in rows.items()
        if plan not in failed and (plan in seen.tree.over or all(map(settled, owned)))
    }
    left = set(rows) - standing - failed
    if seen.on or not left:
        return standing
    return standing | (_done_off(seen) & left)


def too_large(seen: Seen) -> set:
    """The words of each step held open as its change is past what a review reads, as its files stand now: what the
    person may have split into smaller steps, or accept without a review."""
    found = set()
    for claim in (seen.tree.frames.get("") or {"claims": []})["claims"]:
        now = seen.pieces.get(("", claims.row_id("", claim)))
        held = now is not None and now.done and not now.moved and now.answer is not None
        if held and now.answer["outcome"] == "large" and claim["state"] == "open" and claim["narrows"] is None:
            found.add(claim["words"])
    return found


def _done_off(seen: Seen) -> set:
    """With the check off, each plan every piece of which stands closed by the person, or declared done, not moved
    since, its commands held at its address now and none failing nor opened across a contract, as the chain gives it
    with no review. None where the work cannot be snapshot, as with Git filters untrusted."""
    if not piece.of(seen.tree):
        return set()
    try:
        now = seen.snap or work.snapshot(seen.project, seen.where)
    except (work.Filters, work.GitFailed, work.GitMissing):
        return set()
    down, crossed = _opened(seen.tree, seen.lasts, seen.sets)
    pieces = steps.pieces_now(seen.project, seen.where, seen.tree, now, [], down, False, crossed)
    plans: dict = {}
    for (place, _), each in piece.of(seen.tree).items():
        key = (place, claims.row_id(place, each["rows"][0]))
        got = pieces.get(key)
        done = got is not None and got.done and not got.moved and got.checked and not got.failing and not got.across
        closed = getattr(seen.shown.get(key), "tension", None) in ("rest", "unreviewed")  # by the person, or accepted
        plans.setdefault(claims.plan_of(each["rows"][0]), []).append(done or closed)
    return {plan for plan, all_done in plans.items() if all_done and all(all_done)}


def _done_unread(seen: Seen) -> set:
    """With the check off, the words of each open step declared done whose work stands as it was left, its commands
    held: a review of it waits for the switch, and nothing is asked of the work. None where another hand's off stopped
    this turn's end, as the person switched nothing off: each step then says whose off it was."""
    if seen.on or seen.forged:
        return set()
    found = set()
    for (place, _), each in piece.of(seen.tree).items():
        row = each["rows"][0]
        now = seen.pieces.get((place, claims.row_id(place, row)))
        if now is not None and row["state"] == "open" and now.done and now.checked:
            found |= set() if now.moved or now.failing or now.across else {row["words"]}
    return found


def _piece_state(seen: Seen, said: str, judged: dict, reopened: dict) -> Optional[tuple]:
    """How a step stands for the person's block, as (outcome, why or none), or none where it passed: open again
    where its files changed since its done, failed where a check of it did not hold, not done, or as this turn's end
    left it in `judged`, else as its kept review answered."""
    key = _row_key(seen, said)
    if seen.shown[key].tension in recoil.CLOSED:  # passed, closed by the person, or documents alone: nothing to say
        return None
    claim = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == said)
    if recoil.accepted(claim):  # taken by the person as it stood, whatever its files became since
        return "unreviewed", words.ACCEPTED_WHY
    now = seen.pieces.get(key)
    if now is not None and now.across:  # opened by a contract that did not hold, from the other side
        return "failed", None
    if said in reopened:
        return "reopened", None
    if now is not None and now.failing:
        return "failed", None
    if said not in judged and _to_run(seen, key):
        return "unread", words.BLOCK_TO_RUN
    if now is not None and now.moved:
        return "reopened", None
    if said not in judged and (now is None or not now.done):
        return "undone", None
    if ledger.marked(claim) and not steps.part_claims(claim):  # no review reads it: its rows are the person's to settle
        return None
    outcome, why = judged.get(said, ("unread", None))
    if said not in judged and now.checked and now.answer is not None:
        outcome, why = now.answer["outcome"], now.answer["why"]
    if outcome in ("rests", "skipped"):  # it passed, and what keeps it open is said on its own line, as a path rule
        return None  # that failed; or it was skipped, as its task's own line says
    return outcome, why or (_taken(seen, said) if outcome == "unread" else None)


def _step_rows(seen: Seen, said: str, state: tuple, read: dict) -> list[tuple]:
    """What a step that did not pass shows under its tasks, as (outcome, the row's words or none for the step itself,
    the text): where its review said no, each row of it not passed with the reviewer's sentence on a line under it;
    else the step alone, with why where it was not reviewed."""
    if state[0] != "gap":
        return [(state[0], None, words.SEP.join(filter(None, [said, state[1]])))]
    now = seen.pieces.get(_row_key(seen, said))
    parts = read.get(said) or (now.parts if now is not None else ())
    return [
        (got, row, ("\n" if got == "gap" else words.SEP).join(filter(None, [row, why])))
        for row, got, why in parts
        if got != "rests"
    ]


def _at_end(seen: Seen, said: str) -> list[tuple]:
    """The rows of a step declared done that need opening, as `_step_rows` gives a row: each is asked of the person once
    all else of its plan is settled, or was left open by them."""
    key = _row_key(seen, said)
    row, now = next(each for each in seen.tree.frames[""]["claims"] if each["words"] == said), seen.pieces.get(key)
    if now is None or not now.done or now.moved or seen.shown[key].tension in ("project", "rest", "unreviewed"):
        return []
    left = settle.left_rows(seen, row)
    return [
        ("open", each, words.SEP.join([each, words.ANSWERS["open"] if each in left else words.AT_END]))
        for each in ledger.marked(row)
        if each not in now.closed
    ]


def _pieces_block(
    seen: Seen,
    took,
    rows: list,
    holds: list,
    reopened: list,
    parts: Optional[dict] = None,
    held_open: bool = False,
    touched: Optional[set] = None,
    shares: list = (),
    by: list = (),
    looked: list = (),
    back: list = (),
    others: set = frozenset(),
    held_back: set = frozenset(),
    theirs: set = frozenset(),
    beyond: set = frozenset(),
    sent_back: list = (),
) -> tuple[str, list[str]]:
    """The person's block at a turn's end in a root of pieces, one line a task of theirs: its state, and under it each
    row the review said no to with its sentence, or a step open again, failed, not done or not reviewed; then what each
    lens said by `looked`, the files held `back` from what was reviewed, the checks, those of the steps reviewed where
    no check ran in the turn, what each review took by `shares`, and who reviewed by `by`. With `touched`, the tasks
    listed are those it names, and where the turn is held open each it sends back, none for a step in another session's
    hands alone or one the person left open (`others`), and each a step in `held_back` serves, which has no review for
    what its worker can mend; the head counts all. No row of a step in `theirs` stands under a task. The head counts
    each addition that stands too, and those of the plans in `beyond`, asked about now, have their rows, as have those
    among the causes the worker is `sent_back` for. Beside it, for the session alone, the way to close each task the
    block tells the person to ask Claude to fix or close, each addition it goes on with by its handle and its step's,
    and what each lens came to, the files held back and the additions where the turn is not held open, whose block it
    then does not read."""
    if not holds and parts:  # read with no check run in the turn: the checks of the pieces read, as they held there
        holds = [
            (said_, "held" if ok else "failed", None, (), False)
            for said in parts
            for said_, ok in getattr(seen.pieces.get(_row_key(seen, said)), "held", ())
        ]
    found = _task_rows(seen, rows, reopened, parts, theirs)
    sent = (  # where the turn is held open, each task the worker is sent back to settle
        {
            n
            for n, _, said, state, _, under in _task_rows(seen, rows, reopened, parts, others)
            if state == "failed" or (state == "open" and (under or _row_key(seen, said) in seen.unmade))
        }
        | _numbers_of(seen, held_back)
        if held_open
        else set()
    )
    listed = None if touched is None else touched | sent  # what the worker is sent back is what it reads
    settled = [  # where the person reads the way on, the session's: a close by reason alone, of a task or an extra
        words.close_way(said, words.TASK_STATES[state])
        for n, _, said, state, detail, _ in found
        if (
            (state == "failed" and not held_open)
            or detail == words.BLOCK_NO_PIECE
            or (_row_key(seen, said) in seen.unmade and not held_open)
        )
        and (listed is None or n in listed)
    ]
    settled += _amend_ways(seen, parts, holds)
    stand = added.standing(seen)
    ways = added.ways(seen, _additions(sent_back))
    now_told = [each for each in stand if each.plan in beyond or ways.keys() & set(each.ids)]
    untold = [*words.lens_told(looked), *words.told_back(back), *words.added_told(now_told, ways={})]
    settled += words.added_told(now_told, ways=ways, alone=True) if held_open else untold
    read = bool(parts or rows or now_told or any(words.lens_read(said) or "why" in said for _, said in looked))
    # spent for none: no step reviewed passed, and no row of one either, as a step takes its worst row's
    passed = any(outcome == "rests" for _, outcome, _ in rows)
    passed = passed or any(got == "rests" for each in (parts or {}).values() for _, got, _ in each)
    passed = passed or any(words.lens_read(said) for _, said in looked)  # a lens that answered was worth its call
    unbought = bool(took.calls and rows) and not passed
    block = words.pieces_block(
        took,
        found,
        holds,
        read=read,
        held_open=held_open,
        listed=listed,
        off=not seen.on and not seen.forged,
        unbought=unbought,
        shares=shares,
        by=by,
        looked=looked,
        back=back,
        stand=stand,
        told=now_told,
        ways=ways,
    )
    return block, settled


def _numbers_of(seen: Seen, said: set) -> set:
    """The numbers of the person's tasks some steps serve, as the picker numbers them, an extra's its own."""
    tasks, keeps = _tasks(seen)
    return {n for each in said for n in keeps.get(each, ())} | {n for n, extra, each in tasks if extra and each in said}


def _looked(block: dict) -> list[tuple]:
    """What the block tells of each lens a review asked now, and of each asked once a step that waits or saw another
    version, as `words.lens_lines` takes it: none that has no answer for the reason its step's own row gives, as the
    review of both failed. One with a reviewer of its own had a call of its own, so it is told whatever became of the
    rows."""
    whys = {said: why for said, _, why in block["rows"]}
    return [
        (name, said)
        for step, name, said in _lenses(block)
        if "by" in said or said.get("why") in (None, words.REVIEW_NO_CODE) or said["why"] != whys.get(step)
    ]


def _lenses(block: dict) -> list[tuple]:
    """What each lens said of each step reviewed now, by the step's words and the lens. One with no line of its own to
    read is marked `stands` where nothing of it is owed: its rows passed by another step's change, its commands alone
    show it, or that lens read other work in this turn, as where Scope is off and nobody can tell whose work it was."""
    stood = {said: outcome for said, outcome, _ in block["rows"]}
    looked = list(block.get("lenses", ()))
    read = {name for _, name, said in looked if not words.no_lines(said.get("why"))}
    return [
        (step, name, {**said, "stands": True})
        if words.no_lines(said.get("why")) and (stood.get(step, "rests") == "rests" or name in read)
        else (step, name, said)
        for step, name, said in looked
    ]


def _found(block: dict) -> set:
    """The words of each step a lens found something in now."""
    return {step for step, _, said in block.get("lenses", ()) if "sentence" in said}


def _lensed(seen: Optional[Seen], block: dict) -> list:
    """The ids of the steps a lens found something in now, or gave no answer about where it could have: the session's
    next turn may still mend each and declare it done again, so its plan is not finished for good before (`finish`)."""
    said = {step for step, _, each in _lenses(block) if "why" in each and not words.nothing_to_read(each)}
    named = said | _found(block)
    return sorted(cid for (_, cid), each in piece.of(seen.tree).items() if each["words"] in named) if named else []


def _theirs_to_mend(block: dict) -> set:
    """The words of each step in another session's hands that this turn's end looked at and that did not pass, as one
    looked for in the changes of a step this turn finished. A turn held open for its own work is told of none, or this
    session would mend what that one is at work on."""
    return {said for said, outcome, _ in block["rows"] if said in block["others"] and outcome != "rests"}


def _touched(
    seen: Seen, keys, rows: list, reopened: list, parts: Optional[dict], ran: set, but: set = frozenset()
) -> set:
    """The numbers of the person's tasks a turn's end touched, as the picker numbers them: a task whose own words it
    read, or one a piece it touched rests on. A piece is touched where it was declared done or its commands were due
    (`keys`), a part of it was read, this turn's change opened it again, or a command of it or a contract across it
    ran (`ran`, by their words); none in `but` is."""
    of = piece.of(seen.tree)
    pieces = {of[key]["words"] for key in keys if key in of} | set(parts or {}) | {said for said, _ in reopened}
    for frame in seen.tree.frames.values():
        for thing in frame["holds"]:
            if thing["words"] in ran and isinstance(thing.get("piece"), str):
                pieces.add(thing["piece"])
            if thing["words"] in ran and isinstance(thing.get("contract"), dict):
                pieces |= {thing["contract"]["provider"], *thing["contract"]["dependents"]}
    pieces -= but
    tasks, keeps = _tasks(seen)
    read = {said for said, _, _ in rows} - but
    numbers = {n for n, extra, said in tasks if said in read or (extra and said in pieces)}
    return numbers | {n for said, held in keeps.items() if said in pieces for n in held}


def _task_rows(
    seen: Seen, rows: list = (), reopened: list = (), parts: Optional[dict] = None, but: set = frozenset()
) -> list:
    """Each task of the person's in a root of pieces as the block tells it, as (number, whether an extra, its words,
    its state, a detail or none, the rows under it that did not hold): by this turn's `rows` reviewed and pieces
    `reopened`, else by what is kept, so the status and /frame-loop say what the block says. The steps in `but` are
    told under none, nor is one done with the check off, which nothing but the switch keeps from its review."""
    tasks, keeps = _tasks(seen)
    if not tasks:
        return []
    carried = {n for numbers in keeps.values() for n in numbers}
    judged = {said: (outcome, told) for said, outcome, told in rows}
    moved, parts = dict(reopened), parts or {}
    frame, but = seen.tree.frames[""], but | _done_unread(seen)
    reach, claims_ = ledger.reach(frame), {claim["words"]: claim for claim in frame["claims"]}
    number = {(claims_[said].get("ledger") or {}).get("id"): n for n, _, said in tasks if said in claims_}

    def told_of(
        said: str, state: Optional[tuple]
    ) -> list:  # what did not pass of a step, else what waits for the person
        if state is not None:
            return _step_rows(seen, said, state, parts)
        return _at_end(seen, said) if said not in but and seen.on else []

    under: dict = {}
    for said, numbers in keeps.items():
        labels = {part["words"]: part for part in (claims_[said].get("ledger") or {}).get("parts") or []}
        state = _piece_state(seen, said, judged, moved) if said not in but else None
        gone = recoil.let_go(frame, claims_[said], seen.pieces.get(_row_key(seen, said)), reach) if state else ()
        # a row the review said no to stands under the tasks it rests on alone, a step under every task it serves, but
        # those it serves by rows the person closed alone
        serves = [n for n in numbers if n not in {number.get(ident) for ident in gone}]
        for outcome, row, text in told_of(said, state):
            on = {number[i] for i in reach.get(labels.get(row, {}).get("id"), set()) if i in number} or serves
            for n in on:
                under.setdefault(n, []).append((outcome, text))
    found = []
    for n, extra_, said in tasks:
        tension, detail = seen.shown[_row_key(seen, said)].tension, None
        mine = shown_ = under.get(n, [])
        if extra_:  # a piece the person kept as extra: its rows under it, its own state on its line alone
            state = _piece_state(seen, said, judged, moved) if said not in but else None
            told = told_of(said, state)
            mine = [(got, text) for got, _, text in told]
            shown_ = [(got, text) for got, row, text in told if row is not None or got == "undone"]
            detail = words.STATE_OPEN_AGAIN if state and state[0] == "reopened" else state[1] if state else None
        state, way = _task_state(seen, tension, mine, n in carried or extra_)
        detail = detail if state in ("open", "unreviewed") else None
        left = seen.unmade.get(_row_key(seen, said))
        way = words.split_left(left) if left and state == "open" and way is None else way
        asked = seen.whole.get(_row_key(seen, said))  # what was said of its own words, once the rows under it passed
        if asked is not None and asked[0] != "rests" and state in ("open", "unreviewed"):
            state, way = ("failed" if asked[0] == "gap" else state), asked[1]
        found.append((n, extra_, said, state, way or detail, shown_ if state != "off" else []))
    return found


def _task_state(seen: Seen, tension: str, under: list, carried: bool) -> tuple:
    """How a task of the person's stands at a turn's end, as (state, detail or none): closed by them; documents, where
    its every step is documents alone, never reviewed nor passed; failed where the review said no to a row under it or a
    command failed; passed; skipped with the check off, where the work under it is done, or with Scope off; not reviewed
    where nothing but steps no review could answer for hold it; else open, the rows under it saying why, and where
    nothing of the work rests on it, open with the person's way on."""
    if tension in ("rest", "documents"):
        return tension, None
    if any(got in ("gap", "failed") for got, _ in under):
        return "failed", None
    if tension == "fulfilled":
        return "rests", None
    if not seen.on and carried and (not under or seen.snap is None):  # with no snapshot nobody can say what is done
        return "off", None  # as the head says of all of them, once
    if tension == "unreviewed":
        return "unreviewed", None
    if tension == "skipped":
        return "skipped", words.SCOPE_OFF
    return "open", None if carried else words.BLOCK_NO_PIECE  # from an older frame or one made by hand


def _sends_back(
    seen: Optional[Seen],
    block: dict,
    done_checks: list,
    acted: bool,
    where: Path,
    session: str,
    event: dict,
    sent: list,
    worked: bool,
) -> list:
    """What this turn's end sends the agent back for, none where it holds nothing open: only a turn that changed the
    work, declared a piece or missed a row owed to it sends any, never while the person's picker holds a proposal,
    which may settle it. It is sent back REPAIRS times for a message of theirs (`sent`, `_sent`): again only where the
    turn before changed the work, or something else is wrong now, and once alone for what a lens finds. An addition
    shares those turns with work that failed, so one found once they are used up is asked of the person with no try of
    the agent's (`settle.ask`)."""
    if not acted or len(sent) >= REPAIRS or settle.busy(seen, where, session):
        return []
    if event.get("stop_hook_active") and not sent:  # another's hook sent it on, or a row was lost: never without end
        return []
    failed = frozenset(check[4] for check in done_checks if check[2] != "held")
    causes = [list(cause) for cause in sorted(_recoil(seen, block, failed))]  # as the turn's row keeps them
    before = [cause for row in sent for cause in row.get("sent") or []]
    if any(cause[0] == LENS for cause in before):
        causes = [cause for cause in causes if cause[0] != LENS]
    return causes if worked or not sent or causes != sent[-1].get("sent") else []


def _sent(where: Path, session: str) -> list[dict]:
    """The turn's ends that sent the session's agent back since the person's newest own message, the oldest first.
    A message nobody sent by hand, as the host's notice of a check that failed, begins no new count. A turn's end counts
    though the watch could not record its row, so a lock not had never has one sent back without end."""
    known, found = watch.recorded(where), []
    for row in machine.tail(where):
        if row.get("session") != session:
            continue
        ours = claims.digest("row", row) in known
        if row.get("event") == "turn" and isinstance(row.get("way"), str):
            found.append(row if ours else {})  # counted, and what it was sent back for not taken from another hand
        elif row.get("event") == "prompt" and not row.get("automatic") and ours:
            found = []
    return found


def _additions(causes) -> set:
    """The additions among what a turn is sent back for, each by its key."""
    return {said for kind, said in causes if kind == ADDITION}


def _unheard(seen: Seen, away: set) -> bool:
    """Whether an addition left was in nothing an agent was sent back for yet: found now, or while other work of its
    plan stayed failed, or that the person said no to since. It goes back once whatever the turn did; after that only a
    turn of its own sends it again."""
    some = [each.key() for each in added.left(seen) if each.plan not in away]
    rows = _recorded(seen.where) if some else []
    heard = {said for row in rows for said in _additions(row.get("sent") or ())}
    return not heard.issuperset(some)


def _plans_away(seen: Seen, session: str) -> set:
    """Each plan whose newest marker is that of another session still open, which settles what is left of it."""
    rows = {("", claims.row_id("", each)): each for each in (seen.tree.frames.get("") or {"claims": []})["claims"]}
    last: dict = {}
    for row in _recorded(seen.where):
        claim = rows.get((row.get("place"), row.get("claim"))) if row.get("event") in ("carries", "done") else None
        last.update({claims.plan_of(claim): row.get("session")} if claim is not None else {})
    beside = watch.still_open(seen.where) - {session, None}
    return {plan for plan, one in last.items() if one in beside}


def _in_others_hands(seen: Seen, session: str) -> set:
    """The words of each step another session still open works on: the newest marker that names it is that session's.
    What did not pass of it is that session's to mend, so it holds no other turn open, or two would mend it at once.
    Once that session ended, it is whoever's turn comes next."""
    marks = [row for row in _recorded(seen.where) if row.get("event") in ("carries", "done")]
    newest = {(row.get("place"), row.get("claim")): row.get("session") for row in marks}
    beside, rows = watch.still_open(seen.where) - {session, None}, {}
    for each in seen.tree.frames.get("", {}).get("claims", []):
        rows["", claims.row_id("", each)] = each
    away = _plans_away(seen, session)  # a task turned down there is that session's to mend
    theirs = {rows[key]["words"] for key in seen.whole if claims.plan_of(rows[key]) in away}
    return {each["words"] for key, each in piece.of(seen.tree).items() if newest.get(key) in beside} | theirs


def _owed_miss(rows: list, session: str, block: dict, seen: Optional[Seen]) -> bool:
    """Whether this turn's end reviewed now a step of the root owed to this session, and the answer, or what a lens
    found, or a secret in its code, sends it back: the turn's own act, though it changed nothing, as the review that
    could not be asked before has been now. A step owed to another session, or a no kept from an earlier review, is
    none, so one no holds one turn."""
    if seen is None or not seen.on or not (block["rows"] or _found(block)):
        return False
    owed = steps.owed_to(rows, session)
    missed = {said for said, found, _ in block["rows"] if found in steps.MISSED} | _found(block)
    without = {said: (found, why) for said, found, why in block["rows"] if found in ("unreviewed", "unread")}
    return any(
        ("", claims.row_id("", each)) in owed
        and (
            each["words"] in missed
            or _held_back(seen, each, without.get(each["words"]), seen.pieces.get(("", claims.row_id("", each))))
        )
        for each in seen.tree.frames.get("", {}).get("claims", [])
    )


LENS = "lens"  # the kind of cause a lens's finding is, among those a turn's end sends the agent back for
ADDITION = "addition"  # that of what a plan's work added, named by its plan and its id (`added.Left.key`)
SHUT = "shut"  # and that of a step with a file nobody can read


def _recoil(seen: Optional[Seen], block: dict, failed: frozenset = frozenset()) -> dict:
    """What a turn's end in a root of pieces holds the turn open for, for the worker to settle, each as its kind and the
    words it is about, with the steps it is a cause of: what a lens found now, which fails nothing, an addition left in
    a plan nothing else keeps from passing, and a path rule broken in this turn, all three of no step; a row of a step
    reviewed now that did not pass, a step opened again, failed, unchecked or not passed at its last review where it
    holds a task open, one with no review for a secret in its code, with nothing changed for it or with a file nobody
    can read, which its worker can mend, an extra the person kept whose own command failed in this turn or that has no
    review for such a cause, or a contract that did not hold.
    Any other step not reviewed holds nothing, nor does one carried and not yet declared done: a step spans turns, and
    a turn may end to wait. With the check off, nothing a review said holds it open: only a path rule broken in this
    turn, and a step, an extra or a contract whose command did not hold in it, by the keys in `failed`. A no under
    tasks the person closed alone holds nothing, nor does a step in another session's hands (`_in_others_hands`), nor
    one the person left open as it still stands (`settle.left`)."""
    if seen is None or not _pieced(seen):
        return {}
    found: dict = {(LENS, step): set() for step in _found(block)}
    away = block.get("away", ())  # the plans another session works on
    found.update({(ADDITION, each.key()): set() for each in added.left(seen) if each.plan not in away})
    found.update({("rule", str(key)): set() for key in block.get("ruled") or ()})
    found.update(
        {
            ("unmade", claim["words"]): set()
            for claim in seen.tree.frames[""]["claims"]
            if _row_key(seen, claim["words"]) in seen.unmade
        }
    )
    frame, others = seen.tree.frames[""], block.get("others", ())
    reach, rows = ledger.reach(frame), {claim["words"]: claim for claim in frame["claims"]}
    tasks = {
        (c.get("ledger") or {}).get("id"): c for c in frame["claims"] if c["owner"] == "parts" and not c["narrows"]
    }
    for said, outcome, _ in block["rows"]:
        row = rows.get(said)
        if row is None or outcome not in steps.MISSED or row["state"] != "open" or said in others:
            continue
        labels = {part["words"]: part for part in (row.get("ledger") or {}).get("parts") or []}
        for part, got, _ in (block.get("parts") or {}).get(said, []):
            above = [
                tasks[ident] for ident in sorted(reach.get(labels.get(part, {}).get("id"), set())) if ident in tasks
            ]
            if got in steps.MISSED and not (above and all(each["state"] != "open" for each in above)):
                found.setdefault((got, part), set()).add(said)
    mended = {said for said, got, why in block["rows"] if got == "unreviewed" or why == words.SHUT_WHY}  # maybe
    past = {said for said, *_ in block["rows"] if said not in mended} | set(others)
    failing = {hold.get("piece") for hold in frame["holds"] if claims.hold_tick("", hold) in failed}
    # an extra the person kept is a numbered row of its own, no task above it: its command failed now sends it back
    kept_extras = {said for _, extra, said in _tasks(seen)[0] if extra}
    extras = kept_extras & failing
    for row in frame["claims"]:  # a piece moved, failed or unchecked where it holds a task open: never one not done
        if row["owner"] != "work" or row["narrows"] is not None or row["state"] != "open" or row["words"] in past:
            continue
        if not seen.on and row["words"] not in failing:  # the check off: a command that failed now, alone
            continue
        state = _piece_state(seen, row["words"], {}, {})
        now = seen.pieces.get(("", claims.row_id("", row)))
        unchecked = state and state[0] == "unread" and now is not None and now.done and not now.checked
        unchecked = unchecked and state[1] != words.BLOCK_TO_RUN  # a command that gave way to them runs next time
        held = recoil.holding("", frame, row, seen.pieces, reach)
        above = [ident for ident in sorted(held) if ident in tasks and tasks[ident]["state"] == "open"]
        kind = _held_back(seen, row, state, now) or (state and state[0])
        left = kind in ("failed", "reopened", *steps.MISSED, *review.MENDABLE, SHUT) or unchecked
        extra_failed = kind == "failed" and row["words"] in extras
        extra_failed = extra_failed or (kind in (*review.MENDABLE, SHUT) and row["words"] in kept_extras)
        if extra_failed or (left and above):
            found[(kind, row["words"])] = {row["words"]}
    for place, thing, _ in hold.pacts(seen.tree, seen.sets):  # a contract that did not hold: the pieces across it open
        sides = _crossed(seen.lasts.get(claims.hold_tick(place, thing), {}))
        if sides and (seen.on or claims.hold_tick(place, thing) in failed):
            found[("contract", thing["words"])] = set(sides)
    found.update({("whole", said): {said} for said, (got, _) in _wholes(seen).items() if got == "gap"})
    found = {cause: said for cause, said in found.items() if cause[0] != "whole" or cause[1] not in others}
    left_open = settle.left(seen) if any(found.values()) else set()
    return {cause: said for cause, said in found.items() if not said or said - left_open}


def _wholes(seen: Seen) -> dict:
    """What was said of each task's own words, by them, where the rows under it passed."""
    rows = {("", claims.row_id("", each)): each["words"] for each in seen.tree.frames[""]["claims"]}
    return {rows[key]: told for key, told in seen.whole.items()}


def _held_back(seen: Seen, row: dict, state: Optional[tuple], now) -> Optional[str]:
    """What keeps a step from its review that its worker can mend: a secret in its code, nothing changed for it at all,
    or a file nobody can read."""
    if state is None or now is None or not now.done or now.moved:
        return None
    if now.shut and state[0] == "unread":
        return SHUT
    how = {"state": state[0], "plan": claims.plan_of(row), "address": now.address}
    cause = settle.cause(seen.where, how)
    return cause if cause in review.MENDABLE else None


def _stands_now(project: Path, where: Path, now: str) -> str:
    """The work as it stands, or as the snapshot `now` has it where it cannot be taken again."""
    try:
        return work.snapshot(project, where)
    except (work.Filters, work.GitFailed, OSError):
        return now


def _told_elsewhere(held: work.Chain, began: Optional[str]) -> list:
    """Each turn's end of another session since this turn began that told what changed while its commands ran."""
    at = held.index(began)
    return [] if at is None else [snap for snap in held.snaps[at + 1 :] if snap.wrote]


def _still_as_told(project: Path, where: Path, elsewhere: list, tree: str) -> set:
    """The paths each such turn's end told that stand in a snapshot as it left them: told by content, so one changed
    again since is news."""
    found = set()
    for snap in elsewhere:
        left, there = (work.entries(project, where, each, list(snap.wrote)) for each in (snap.tree, tree))
        found |= {path for path in snap.wrote if left.get(path) == there.get(path)}
    return found


def _commands_wrote(
    project: Path,
    where: Path,
    session: str,
    rows: list,
    now: str,
    before: Optional[str],
    elsewhere: list,
    owners: Optional[dict],
) -> tuple:
    """What changed while a turn's end's commands ran, from the work as it stood `before` the first of them, None where
    none ran: the paths, but those another session's calls alone changed, as that one tells them; the tree the turn is
    kept at; and the owners followed to it, each line that changed no piece's (`piece.follow`). The turn is kept at the
    work as it left it, `now`, with these and with what a turn's end `elsewhere` told meanwhile. Any other change since
    is no turn's, a hand's while the commands waited for another check, and is the next turn's end's to tell. Where the
    work cannot be taken again, the turn is kept as it stood before them."""
    known = {row["commit"] for row in rows if isinstance(row.get("commit"), str)}
    meanwhile = [snap for snap in elsewhere if snap.commit not in known]
    if before is None and not meanwhile:
        return [], now, owners
    after = _stands_now(project, where, now)
    moved = set(work.changed(project, where, now, after))
    wrote = sorted(moved.intersection(work.changed(project, where, before, after))) if before else []
    since = [row for row in _recorded(where) if row.get("session") != session and row not in rows] if wrote else []
    theirs = beside.theirs_alone(project, where, since, before, after, wrote) if since else ()
    wrote = [path for path in wrote if path not in theirs]
    told = _still_as_told(project, where, meanwhile, after)
    paths = [*wrote, *sorted(moved & told - {*wrote})]
    there = work.entries(project, where, after, paths)
    kept = work.joined(project, where, now, {path: there.get(path) for path in paths}, after)
    return wrote, kept, owners if owners is None or kept == now else piece.follow(project, where, owners, now, kept)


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


def _outside_last(tree: claims.Tree, rows: list) -> dict:
    """What the newest turn's end kept of the files outside the plan (`_outside_row`): nothing once a plan is approved
    after it, which a piece it did not know shows."""
    turns = [row for row in rows if row.get("event") == "turn"]
    return _outside_of(tree, turns[-1]) if turns else {}


def _outside_of(tree: claims.Tree, row: dict) -> dict:
    """What one row kept of the files outside the plan, where no plan was approved since."""
    kept = row.get("outside")
    if "" not in tree.frames or not isinstance(kept, dict) or not isinstance(kept.get("pieces"), list):
        return {}
    return kept if {cid for _, cid in piece.of(tree)} <= set(kept["pieces"]) else {}


def _outside_held(tree: claims.Tree, rows: list) -> dict:
    """What the newest turn's end kept of them, and beside it what each kept that died before it told them."""
    last, died = _outside_last(tree, rows), [_outside_of(tree, row) for row in steps.died(rows)]
    return _outside_joined([last, *died]) if any(died) else last


def _outside_joined(held: list) -> dict:
    """What several turns' ends kept of them as one, each file as it stood before by the first of those that says so."""
    return {
        **{
            name: sorted({path for each in held for path in each.get(name) or [] if isinstance(path, str)})
            for name in ("paths", "unlinked")
        },
        "before": {path: at for each in reversed(held) for path, at in _outside_before(each).items()},
    }


def _told_since(rows: list, heard: Optional[list]) -> Optional[dict]:
    """The newest turn's end the log holds now, where it was told after the rows `heard` were read; else None."""
    newest, last = (
        next((row for row in reversed(those) if row.get("event") == "turn"), None) for those in (rows, heard or [])
    )
    return None if heard is None or newest == last else newest


def _outside_since(where: Path, heard: Optional[list], mine: Optional[dict], ended: Optional[str]) -> Optional[dict]:
    """What a turn's end keeps of the files outside the plan: `mine`, by the rows `heard` it read as it began, and what
    the newest turn's end told since kept, as another window's does while this one reviews. Each reader takes the newest
    row alone, so what either left out would be forgotten. How a file stood before is told by the one saved first, and
    the plan's pieces by the one saved last: what the other kept is let go where a plan was approved between them."""
    rows = _recorded(where)
    told = _told_since(rows, heard) or {}
    theirs = told.get("outside")
    if not isinstance(theirs, dict) or not isinstance(theirs.get("pieces"), list) or mine is None:
        return mine
    saved = {row.get("commit"): n for n, row in enumerate(rows) if row.get("event") == "ended"}
    first, last = sorted(((theirs, told.get("ended")), (mine, ended)), key=lambda one: saved.get(one[1], len(rows)))
    held = [each for each, _ in (first, last) if {*last[0]["pieces"]} <= {*each["pieces"]}]
    joined = _outside_joined(held)
    return _outside_row(joined["paths"], joined["unlinked"], last[0]["pieces"], joined["before"])


def _never_told(tree: claims.Tree, rows: list) -> set:
    """The files outside the plan of each turn's end that died before it told them, less those the newest one told."""
    told = _outside_last(tree, rows).get("paths") or []
    return {path for row in steps.died(rows) for path in _outside_of(tree, row).get("paths") or []}.difference(told)


def _outside_before(kept: dict) -> dict:
    """Of what a turn's end kept (`_outside_held`), by path, how each file stood before it was first changed for no
    piece: its mode and object, None for one that was not there."""
    before = kept.get("before")
    held = before.items() if isinstance(before, dict) else ()
    return {path: at for path, at in held if at is None or isinstance(at, str)}


def _stands(project: Path, where: Path, tree: str, paths: list) -> dict:
    """By path, its mode and object in a snapshot, as one text; None for one it does not hold."""
    there = work.entries(project, where, tree, paths)
    return {path: ":".join(there[path]) if path in there else None for path in paths}


def _only_opened(project: Path, where: Path, trees: list, paths: list) -> set:
    """Those of `paths` nobody could read at the first of these snapshots, and that hold at the last what they held as
    they were first read after it: to make a file readable is no change of it, and what was written in it while it was
    closed was told as it was written. One taken away is none."""

    def shut(stood: Optional[str]) -> bool:
        return stood is not None and work.is_shut(work.lines_of(project, where, stood.partition(":")[2]))

    then = _stands(project, where, trees[0], paths) if paths else {}
    found = set()
    for path in (path for path in paths if shut(then[path])):
        later = (_stands(project, where, tree, [path])[path] for tree in trees[1:])
        read = next((stood for stood in later if not shut(stood)), None)
        if read is not None and read == _stands(project, where, trees[-1], [path])[path]:
            found.add(path)
    return found


def _back(project: Path, where: Path, owners, tree: str, stood: dict) -> set:
    """Of the files changed for no piece, by how each `stood` before, those that hold no such change in a snapshot: put
    back whole, or but for the lines a piece changed there since (`piece.as_stood`)."""
    there = _stands(project, where, tree, sorted(stood))
    return {
        path
        for path, at in stood.items()
        if there[path] == at or (there[path] and piece.as_stood(project, where, owners, path, at, there[path]))
    }


def _stood(project: Path, where: Path, owners, paths: set, before: dict) -> dict:
    """By path, how each file changed for no piece stood before its first such change: as the last turn's end kept
    it, `before`, else as the tree that change began at holds it (`piece.Owners.stood`)."""
    trees: dict = {}
    for path in sorted(paths - before.keys()):
        if path in getattr(owners, "stood", {}):
            trees.setdefault(owners.stood[path], []).append(path)
    found = dict(before)
    for tree, those in trees.items():
        found.update(_stands(project, where, tree, those))
    return found


def _outside_kept(seen: Seen, rows: list) -> list[str]:
    """The files the newest turn's end told outside the plan, where they still are: none a piece carried since took
    whole, as the owners the newest turn's end kept show; and none gone, blank, or put back as it stood before, in the
    work as it stands. What is read never turns on them; they are told in the block and counted on the band."""
    kept = _outside_held(seen.tree, rows)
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
        before = {path: at for path, at in _outside_before(kept).items() if path in paths and path in there}
        followed = piece.owners_at(seen.project, seen.where, seen.snap) if before else None
        back = _back(seen.project, seen.where, followed, seen.snap, before)
        paths = [path for path in paths if path in there and path not in blank and path not in back]
    return paths


def _unlinked_kept(tree: claims.Tree, rows: list, paths: list) -> list[str]:
    """Of the files kept outside the plan, those the newest turn's end told as changed while a task stood open: each
    keeps the line it was first told by, so a task settled since never words it again."""
    held = _outside_held(tree, rows).get("unlinked")
    return [path for path in paths if isinstance(held, list) and path in held]


def _aways(paths: list, unlinked: list) -> list[str]:
    """The person's lines for files changed while no piece was carried: those changed while a task stood open as not
    linked to a task, the rest as outside one."""
    rest = len(paths) - len(unlinked)
    return [*([words.not_linked(len(unlinked))] if unlinked else []), *([words.outside_plan(rest)] if rest else [])]


def _outside_row(paths: list, unlinked: list, pieces: list, before: dict) -> dict:
    """What a turn's row keeps of the files outside the plan: the files, the plan's pieces then, which of them were
    changed while a task stood open, and how each stood before, one gone since among them."""
    more = {"unlinked": unlinked, "before": before}
    return {"paths": paths, "pieces": pieces, **{key: held for key, held in more.items() if held}}


def _carried_before(rows: list, session: str) -> dict:
    """The piece an earlier turn of the session left carried, with no done since, as `steps.declared` gives a
    turn's own: a carry lasts until its done or the next carry. Nothing where none stands."""
    last = machine.turn_start(rows, session)
    claim = piece.carried_on(rows[: last + 1], session)
    found = [
        row
        for row in rows[: last + 1]
        if row.get("event") == "carries" and row.get("session") == session and row.get("claim") == claim
    ]
    return {(found[-1].get("place"), claim): found[-1].get("words")} if claim is not None and found else {}


def _undeclared(seen: Seen, ours: list[str], mine: dict, finished: dict, strayed, theirs) -> list[str]:
    """The paths of this turn's own change in a root of pieces that it changed while no piece was carried, so that
    their work is no piece's: all of it where the turn declared no piece, else each a stretch outside every window
    changed (`piece.turn_owners`); but none of `theirs`, which only other sessions at work changed and which they tell.
    Told at the turn's end, to the person and the session alike."""
    if not _pieced(seen) or _all_apart(seen):
        return []
    return [path for path in ours if path not in theirs and (path in strayed or not (mine or finished))]


def _turned(
    project: Path,
    where: Path,
    held: work.Chain,
    began: Optional[str],
    now: str,
    changed: list[str],
    found: Optional[str] = None,
) -> tuple[list[str], list[str]]:
    """The paths of `changed`, the change since the last turn's end, that this session's turn itself changed, from
    the snapshot of its prompt, and those that changed before that prompt alone, outside the turn. One that began with
    no prompt owns what changed since the work its first call `found`: a command the person runs by `!` begins one, and
    what that changed is theirs. Where the chain holds no beginning of it, all of `changed` is the turn's."""
    at = held.index(began)
    if at is None:
        return list(changed), []
    ours = set(work.changed(project, where, found or held.snaps[at].tree, now))
    return [path for path in changed if path in ours], [path for path in changed if path not in ours]


def _with_meanwhile(
    project: Path, where: Path, held: work.Chain, began: Optional[str], now: str, changed: list[str], owners
) -> list[str]:
    """The change a turn's end tells of: `changed`, since the last turn's end, and where that was another session's,
    inside this turn, what this turn changed before it too, but what only other sessions changed (`Owners.beside`)."""
    at = held.index(began)
    if owners is None or at is None or all(snap.kind != "turn" for snap in held.snaps[at + 1 :]):
        return changed
    mine = work.changed(project, where, held.snaps[at].tree, now)
    return sorted({*changed, *(path for path in mine if path not in owners.beside)})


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
    each a plan's contract opened across it, with those across it apart. The turn's end takes the same for the
    tasks, so none passes while a contract under it does not hold."""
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


def _ruled(
    project: Path,
    where: Path,
    held: work.Chain,
    rows: list,
    event: dict,
    seen: Seen,
    now: str,
    found: Optional[str] = None,
) -> tuple[Optional[dict], set, set]:
    """The person's path rules as this turn's end finds them (`hold.broken`), the keys of those with other files broken
    than the last turn's end left, and of those with a file broken since. None where git cannot give a tree of them, as
    one gone: each rule is then held to this turn's change alone, and what was broken is carried on."""
    before, session = hold.last_rules(held), _session(event)
    turns = [n for n, snap in enumerate(held.snaps) if (snap.kind, snap.session) == ("turn", session)]
    # a turn its own end held open went on from there, as the host marks it: no prompt of the person's began it
    prompt = held.index(getattr(_began(held, session), "commit", None))
    at = turns[-1] if turns and event.get("stop_hook_active") else prompt
    try:
        files = hold.broken(project, where, held, rows, at, seen.tree, seen.ticks, seen.sets, now, found)
    except work.GitFailed:
        return None, set(), set()
    moved = {key for key, each in files.items() if set(each) != set(before.get(key, {}))}
    return files, moved, {key for key in moved if set(files[key]) - set(before.get(key, {}))}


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


def _attempts(seen: Seen) -> dict:
    """What each reviewer asked once a step said, by the step as `steps.handles` keys it: kept with its attempt, so it
    stays to be read whatever the step was mended to since. Nothing where the record of that cannot be trusted."""
    found: dict = {}
    try:
        held = once.kept(seen.where) if seen.tree.frames else []
    except once.Unsure:
        return found
    for attempt in held:
        key = ("", attempt["step"])
        moved = getattr(seen.pieces.get(key), "address", None) != attempt["address"]
        by = {
            "by": {name: attempt.get(name) for name in ("model", "effort")},
            **({"saw": words.ONCE["saw"]} if moved else {}),
        }
        looked = [(name, {**once.said(attempt, name), **by}) for name in attempt["lenses"]]
        found.setdefault(key, []).extend(words.once_kept(looked))
    return found


def _place_told(seen: Seen, place: str, handles: dict, attempts: dict) -> list[str]:
    frame = seen.tree.frames[place]
    lines, unticked = [words.at(place)], 0
    # in a root of pieces, a task the block says more of than open is told as the block tells it: its state, why, and
    # the way on; one due and not yet read keeps its own line, which says so
    found = _task_rows(seen) if place == "" else []
    tasks = {said: (state, detail) for _, _, said, state, detail, _ in found if state != "open" or detail}
    extras = {said for _, extra, said, state, *_ in found if extra and state == "open"}  # a step, told as its task
    owed = steps.owed_of(_recorded(seen.where)) if seen.on else set()
    for claim in frame["claims"]:
        key = (place, claims.row_id(place, claim))
        standing = seen.shown[key]
        if standing.tension == "project":
            unticked += 1
            continue
        line = str  # of a row something is left to do for
        if tasks.get(claim["words"], ("rests",))[0] not in ("rests", "rest"):
            against = recoil.PLANNED if standing.mismatch else None
            lines.append(words.task_told(claim["words"], *tasks[claim["words"]], against))
        else:
            tension = "open" if claim["words"] in extras else standing.tension
            tension = "unread" if _to_run(seen, key) else tension  # done again since it was opened
            said = words.claim(tension, claim["words"], recoil.PLANNED, standing.mismatch, claim)
            why, line = _status_why(seen, key, owed), Spare if tension in OVER else str
            lines.append(line(words.SEP.join([said, why]) if why else said))
            parts = getattr(seen.pieces.get(key), "parts", ()) if standing.tension == "open" else ()
            lines += [words.read_line(row, got, "fulfilled", told_) for row, got, told_ in parts if got == "gap"]
        lines += [line(words.handle(handles[key]))] if key in handles else []
        lines += attempts.get(key, [])
    if unticked:
        lines.append(words.projects_here(unticked, claims.file_of(place)))
    for each in frame["holds"]:  # each check, and under one an amend put there what those before it gave
        lines.append(Spare(words.hold(each, approval.hold_is_persons(seen.ticks, place, each))))
        lines += [Spare(words.under(said)) for said in amends.before(seen.where, claims.plan_of(each), each)]
    lines += _drift_told(seen, place)
    here = [each for each in seen.lasts.values() if each["place"] == place]
    lines += [words.last_failed(each["result"], each["name"], each["kind"]) for each in here]
    return lines


def _status_why(seen: Seen, key: tuple, owed: set) -> Optional[str]:
    """Why a row the status tells as not read, not reviewed or skipped is, so no row stands without a state or a reason:
    its step not done or too large to review, a file of it nobody can read, its review owed to the next turn's end,
    later work that took its lines over, no review kept for a step done, which waits for its next done, or why no review
    could answer for it. The check off is said in the status's head; any other row needs no reason."""
    tension, now = seen.shown[key].tension, seen.pieces.get(key)
    claim = next(each for each in seen.tree.frames[key[0]]["claims"] if claims.row_id(key[0], each) == key[1])
    if tension in recoil.UNANSWERED:
        if recoil.accepted(claim):
            return words.ACCEPTED_WHY
        return now.answer["why"] if now is not None and now.answer is not None else None
    if _to_run(seen, key):
        return words.BLOCK_TO_RUN
    if tension != "unread":
        return now.answer["why"] if claim["words"] in too_large(seen) else None
    why = _why_unread(seen, key, {})
    if why == "undone":
        return words.NOT_READ_STATES["undone"]
    if now is not None and now.shut:
        return words.SHUT_WHY
    if key in owed:
        return words.BLOCK_DUE
    if why is None and now is not None and claim["step"] is not None:
        return words.NO_REVIEW_KEPT
    return why if why not in (None, "off", words.NO_WORK) else None


def _to_run(seen: Seen, key: tuple) -> bool:
    """Whether a row with no answer yet is one of a piece declared done whose check is still to run: never told as not
    done, nor as open again since the done before."""
    return seen.shown[key].tension in ("unread", "opened") and key in seen.to_run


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
        words.still_failed(each["result"], each["name"], each["kind"])
        for key, each in sorted(seen.lasts.items())
        if key not in ran
    ]
    found += [seen.tree.faults[place] for place in sorted(seen.tree.faults)]
    found += [words.approved_apart(claims.file_of(""), len(seen.apart))] if seen.apart else []
    found += [words.cannot_read(seen.shut)] if seen.shut else []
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
    """Why a claim of the person's was not read, where it was not: the check off, opened by a change since its last
    done, not ticked, its piece not done, or the reason this turn's end gave; None where it was answered, or nothing
    more is known than that no answer for it stands."""
    tension = seen.shown[key].tension
    if tension == "opened":
        return "opened"
    if tension == "project":
        return "unticked"
    if tension != "unread":
        return None
    if key in seen.pieces and not seen.pieces[key].done:  # a row of a piece waits for its piece to be done
        return words.BLOCK_TO_RUN if _to_run(seen, key) else "undone"
    if not seen.on:
        return "off"
    if any(why == words.BLOCK_TO_RUN for _, _, why in getattr(seen.pieces.get(key), "parts", ())):
        return words.BLOCK_TO_RUN  # what it passed on was changed or replaced since, so it is looked at once more
    place, cid = key
    claim = next(each for each in seen.tree.frames[place]["claims"] if claims.row_id(place, each) == cid)
    why = unread[key][1] if key in unread else None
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
    outside: Sequence[str] = (),
) -> str:
    ways = ways if ways is not None else recoil.borne(seen.tree, changed)
    skipped = {_row_key(seen, said) for said in _done_unread(seen)}  # done, and only the switch keeps its review
    counts = {key: 0 for key in (*TENSION, "documents")}  # documents alone: neither passed nor open
    whys = _whys(seen, [key for key in ways if key not in skipped], unread)
    for key in ways:
        tension = "skipped" if key in skipped else seen.shown[key].tension
        counts[tension if tension in counts else "open"] += 1
    uncovered = _outside(seen, changed, seen.snap or work.snapshot(seen.project, seen.where))
    left = [*uncovered, *outside] or _holes(seen)  # a file outside the plan, one an earlier turn left there too
    ready = not left and _at_rest(seen)
    return words.turn(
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


def _held_unkept(rows: list, now: str) -> tuple[set, set]:
    """Each command that held in a turn's end that could not be committed, by the digest of its tick and the address, as
    the row of that turn keeps it: the history has none of it, and run again it would do twice whatever it does. And
    apart, those of the newest turn's end of all where the work stands as they left it: run once more there as a plan
    ended, they are not for that same end."""
    newest = next((row for row in reversed(rows) if machine.ends_turn(row)), {})
    same = newest.get("held", ()) if newest.get(machine.UNKEPT) and newest.get("held_at") == now else ()
    return {key for row in rows if row.get(machine.UNKEPT) for key in row.get("held", ())}, {*same}


def _base(held: work.Chain, began: Optional[str]) -> Optional[work.Snap]:
    """The work the last turn's end saw, of any session, so work that landed between turns counts too; before any,
    where this session's turn `began`: from the chain of the hooks' own snapshots, never from a log row."""
    for snap in reversed(held.snaps):
        if snap.kind == "turn":
            return snap
    at = held.index(began)
    return None if at is None else held.snaps[at]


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


BROKE_STEPS = 12  # how much of the way to where a hook broke its row keeps: its last steps, as one may call itself
TURN_SECONDS = 30  # how long a turn's end waits for another's to commit its turn, which takes a moment
MARK_SECONDS = 5  # how long a commit waits for another's: a commit takes a moment, a prompt's hook 30 s in all
MARK_TRIES = 5  # how many times one passed by another's is made again after it


class _Passed(Exception):
    """Another's snapshot became the newest while this one was made, so this one is made again after it."""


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
    alone: bool = True,
    **more,
) -> Optional[str]:
    """A snapshot committed to the chain, and the chain's head written to name it, as the hooks' own write: one commit
    at a time, the head read and written under a lock of their own, so a prompt's and a turn's end's at once never
    leave one out of the chain. Held past MARK_SECONDS by another, it commits all the same, after any that became the
    newest meanwhile. None where the watch's lock cannot be had: a head no hook recorded would be told as another
    hand's, and the history before it read as none, so the head stays as it was. Nor is a turn committed that did not
    have its lock `alone`."""
    if not alone:
        return None

    def write() -> None:
        if work.head(where) != newest:
            raise _Passed()
        machine.write_whole(where / machine.SNAPSHOTS, commit + "\n")

    with contextlib.ExitStack() as one:
        with contextlib.suppress(machine.Locked):
            one.enter_context(machine.waited(where, machine.MARK_LOCK, time.monotonic() + MARK_SECONDS))
        kept = (addresses, checked, owners, left)
        for _ in range(MARK_TRIES):
            newest = work.head(where)
            commit = work.mark(project, where, tree, kind, session, began, carries, done, *kept, **more)
            with contextlib.suppress(_Passed):
                return commit if watch.kept(where, (machine.SNAPSHOTS,), write, optional=True) else None
    return None


FILTERED = (words.FILTERS_ASKED, words.FILTERS_UNTRUSTED)


def _band(
    project: Path,
    session: str,
    line: str,
    seen: Optional[Seen],
    anchor: Optional[dict] = None,
    alert=None,
    unapproved=AS_WAS,
    checked: bool = False,
    asks=AS_WAS,
    tasks=AS_WAS,
    keeps: Optional[str] = None,
) -> None:
    """The band's line: what the event said, the tension with what needs the person's eye, counted anew where the
    event saw the frame and otherwise as the last line had them, and the alert the band shows in their place, a
    failure or another hand's change: None for none, AS_WAS for the one the last line had. Work done while a proposal
    waited stays, AS_WAS, while the band's newest look names one of its proposals as still in the picker, and what the
    last turn's end left to ask the person, `asks`, stays until the next. `tasks`, the open ones with what stands of
    the additions where a marker moved them, stand in place of the last line's. `keeps` is this event's alone."""
    where = machine.folder(project)
    held = machine.live(where, session)
    if unapproved is AS_WAS:
        was, waits = held.get("unapproved"), watch.waiting(where, session) or []
        unapproved = was if isinstance(was, dict) and set(was.get("proposals") or []) & set(waits) else None
    if seen is None:
        flags = held.get("flags") if isinstance(held.get("flags"), dict) else {}
        if not isinstance(held.get("tension"), dict):
            with contextlib.suppress(work.Filters, work.GitFailed):  # stopped before any snapshot: it still says why
                seen = see(project)
                flags = _flags(seen)  # which looks at the work too, where `see` with the check off does not
        was = held.get("tension") if isinstance(held.get("tension"), dict) else dict.fromkeys(TENSION, 0)
        tension = was if seen is None else _tension(seen)
    else:
        tension, flags = _tension(seen), _flags(seen)
    if seen is None:
        parts = held.get("parts") if isinstance(held.get("parts"), dict) else None
        was = held.get("faults")
        faults = [each for each in was if isinstance(each, str)] if isinstance(was, list) else []
        stands = [str(each) for each in (alert, line) if each in FILTERED][:1]  # for /frame-loop, with no alert too
        faults = [*(each for each in faults if each not in FILTERED), *stands] if stands else faults
        was = held.get("tasks") if isinstance(held.get("tasks"), list) else []
        beyond = held.get("added") if isinstance(held.get("added"), dict) else None
        tasks, beyond = (was, beyond) if tasks is AS_WAS else tasks
    else:
        parts, faults = _parts(seen), _open_faults(seen)  # each standing fault, for /frame-loop while it stands
        tasks, beyond = _open_tasks(seen), _beyond(seen)
    if alert is AS_WAS:
        alert = held.get("alert") if isinstance(held.get("alert"), str) else None
    alert = None if isinstance(alert, Aside) else alert
    asks = held.get("asks") if asks is AS_WAS else asks
    told = (anchor, flags, alert, unapproved, parts, faults, tasks, checked, asks, keeps, beyond)
    machine.set_live(where, session, line, tension, time.time(), *told)


def _asked(event: dict) -> dict:
    """The digest of the person's message as the band keeps it in their request, so a ledger answers only a request
    they sent (`ledger.standing`); nothing where the prompt is not text."""
    said = event.get("prompt")
    return {"asked": ledger.asked_digest(ledger.folded(said))} if isinstance(said, str) and said.strip() else {}


def _by_itself(event: dict, woken: bool) -> dict:
    """The mark of a message nobody sent by hand, as the band names it, or as it holds what a check of the session
    sent back for: it begins no new count of repairs."""
    return {"automatic": True} if event.get(AUTOMATIC) or woken else {}


def prompts(where: Path, current: bool = True) -> set:
    """The digests of the messages the person sent, as the prompt hook kept them in rows the watch recorded. With
    `current`, only those after the newest approval: a new plan answers the request that stands, never one an approval
    finished. A plan brought back with a reason asks for every message, since it answers the request it was approved
    under."""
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
        rows = [row for row in rows if watch.after(row, boundary)]
    return {row["asked"] for row in rows}


def as_it_stands(project: Path) -> Optional[dict]:
    """The line as the hooks would write it now, with no event's sentence: for a session whose own line is not yet
    written, so the band has what is open to say; None where the work cannot be seen, as with Git filters untrusted.
    It writes nothing."""
    try:
        seen = see(project)
        flags = _flags(seen)  # which looks at the work too, where `see` with the check off does not
    except work.Filters:
        return None
    return {
        "line": "",
        "tension": _tension(seen),
        "flags": flags,
        "faults": _open_faults(seen),
        "tasks": _open_tasks(seen),
        "added": _beyond(seen),
        "parts": _parts(seen),
    }


def _beyond(seen: Seen) -> Optional[dict]:
    """What stands of what the plans' work added, for /frame-loop: how many as its first line counts them, and a row
    for each and for what was not reviewed; `left` while one is to settle, for the picker to let go of a proposal they
    turned down whole (`settle.busy`). None where it has nothing to say."""
    stand = added.standing(seen)
    rows = [(said, facts) for said, facts, _ in words.added_rows(stand, quiet=True)]
    left = {"left": True} if rows and settle.additions(seen) else {}
    return {"counted": words.added_count(stand), "rows": rows, **left} if rows else None


def _open_tasks(seen: Seen) -> list:
    """The person's tasks that neither passed nor were closed by them, nor settled as documents alone, as the picker
    numbers them, each as the block tells it, for /frame-loop to list: [number, words, state, why or null, whether an
    extra]."""

    def waits(under: list) -> bool:  # nothing keeps it open but a check still to run
        return bool(under) and all(text.endswith(f"{words.SEP}{words.BLOCK_TO_RUN}") for _, text in under)

    return [
        [n, said, state, detail or (words.BLOCK_TO_RUN if state == "open" and waits(under) else None), extra_]
        for n, extra_, said, state, detail, under in _task_rows(seen)
        if state not in ("rests", "rest", "documents")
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
    passed at the address now, of how many, and how many pieces have not passed, those waiting on the switch apart.
    A piece of documents alone is never read, so it counts in none of them."""
    if not _pieced(seen):
        return None
    passed = total = open_ = 0
    for key in piece.of(seen.tree):
        if seen.shown[key].tension == "documents":
            continue
        parts = getattr(seen.pieces.get(key), "parts", ())
        passed, total = passed + sum(1 for _, outcome, _ in parts if outcome == "rests"), total + len(parts)
        if seen.shown[key].tension not in recoil.SETTLED and not _waiting(seen, key):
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
    found["unlinked"] = len(_unlinked_kept(seen.tree, rows, outside))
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


def _band_anyway(event, said: str, alert=None) -> None:
    """The band's line says a failure too, and its alert but where another is given, where the event names a project;
    a failure in that is let be, since the hook has already failed once and must still answer."""
    try:
        project = _project_anyway(event)
        if project is not None:
            _band(project, _session(event), said, None, alert=said if alert is None else alert)
    except Exception:
        pass


def _project_anyway(event) -> Optional[Path]:
    """The project an event names, even where git cannot say."""
    try:
        return work.root(str(event.get("cwd") or ""))
    except (work.GitFailed, work.GitMissing):
        return work.nearest(Path(_named_folder(event) or str(event.get("cwd") or "")))


def _note_broke(event, error: Exception) -> None:
    """A row of the log for a hook that broke, so its cause can be found: which event it was, the kinds of the error
    and of what it came from, and the way there through the tool's own code, each step its file, line and function. No
    value of the project's is in it, as an error's own words may hold one. A failure in that is let be, as above."""
    try:
        project = _project_anyway(event)
        if project is None:
            return
        kinds, each = [], error
        while each is not None and len(kinds) < BROKE_STEPS:
            code = errno.errorcode.get(getattr(each, "errno", None))
            kinds.append(" ".join(filter(None, [type(each).__name__, code])))
            each = each.__cause__ or each.__context__
        way, at = [], error.__traceback__
        while at is not None:
            code = at.tb_frame.f_code
            if Path(code.co_filename).parent == Path(__file__).parent:
                way.append(f"{Path(code.co_filename).name}:{at.tb_lineno} {code.co_name}")
            at = at.tb_next
        row = {"event": "broke", "session": _session(event), "hook": str(event.get("hook_event_name") or "")}
        watch.kept(machine.folder(project), (), rows=({**row, "error": kinds, "where": way[-BROKE_STEPS:]},))
    except Exception:
        pass


def _tension(seen: Seen) -> dict:
    """The tree's tension over the person's own rows: in a root of pieces, the rows above and each extra piece, as
    the picker numbered them, since the other pieces are the session's and their rows above tell them. A row of
    documents alone is counted neither passed nor open, and one skipped with the check off as skipped."""
    counts = dict.fromkeys(TENSION, 0)
    off = set() if seen.on else {_row_key(seen, said) for _, _, said, state, *_ in _task_rows(seen) if state == "off"}
    for key in _counted(seen):
        tension = "skipped" if key in off else seen.shown[key].tension
        if tension != "documents":
            counts[tension if tension in counts else "open"] += 1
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


def _ended(event: dict) -> float:
    """When the session's last turn ended, however it did, as the band says it; 0 where it says none."""
    given = event.get(ENDED)
    return given if type(given) in (int, float) else 0


def _running(event: dict) -> Optional[list]:
    """The agents that still run as a turn ended, as the band says it; none where it says nothing of them."""
    given = event.get(RUNNING)
    return given if isinstance(given, list) else None


def _agent(event: dict) -> str:
    """The subagent an event comes from, as the host names it; empty for the session's own."""
    return str(event.get("agent_id") or "")


def _works_in(event: dict) -> Optional[Path]:
    """The project the session works in, as `_host_project` finds it; before a call, the one its last event went to,
    as the host passes nothing on there of what the band adds."""
    last = machine.session_projects(_session(event))[-1:] if event.get("hook_event_name") == "PreToolUse" else []
    return next((each for each in last if each.is_dir()), None) or _host_project(event)


def _named_folder(event: dict) -> Optional[str]:
    """The session's folder: as the band says it with the event, since the host goes on naming the one the session began
    in once it moved into a worktree; else as the host names it. None where neither names one, or none whole."""
    said = event.get(ROOT)
    if isinstance(said, str) and Path(said).is_absolute():
        return said
    named = os.environ.get(HOST_PROJECT)
    return named if named and Path(named).is_absolute() else None


def _host_project(event: dict) -> Optional[Path]:
    """The top of the repository the band or the host names as the session's folder, as the band's calls run in it: so
    an event goes to the project the session works in, never in silence to wherever its shell has moved, even where the
    watch began again and vouches for no start. None where neither names a folder, or one in no repository, or one that
    holds its own machine folder."""
    named = _named_folder(event)
    if named is None:
        return None
    try:
        top = work.root(named)
    except work.GitMissing:
        return None
    return top if top is not None and not machine.held_by(top) else None


def _began_here(project: Path) -> bool:
    """Whether the session began in this very project, as the host goes on naming the folder it did. The door of
    Crossings stands there whatever project the session moved to, so no line of one goes into another's home."""
    return _host_project({}) == project


def _tool(event: dict) -> str:
    return str(event.get("tool_name") or "")


def _command(event: dict) -> str:
    """A shell call's command, where the call is one; empty otherwise."""
    given = event.get("tool_input") if event.get("tool_name") == "Bash" else None
    command = given.get("command") if isinstance(given, dict) else None
    return command if isinstance(command, str) else ""


def _context(name: str, text: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": text}}
