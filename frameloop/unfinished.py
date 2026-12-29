"""A turn its session never finished, as one closed, cleared, stopped or killed in the middle of its work. The work is
kept as the session left it, so what is changed after that is none of its own; and the turn is settled at the next
message or turn's end of any session, for the step it carried."""

from __future__ import annotations

import contextlib
import os
import time
from pathlib import Path
from typing import Optional

from frameloop import beside, claims, hooks, host, machine, steps, watch, work

LEFT = "left"  # the row of a session that ended, or was stopped, in the middle of its turn: the work as it left it
HOST_PROCESS = "CLAUDE_PID"  # the host's own name for the process its session runs in, no setting
SETTLE_SECONDS = 10.0  # how long an event waits to settle a turn, as another's commit takes a moment


def leave(project: Path, where: Path, session: str) -> None:
    """Keeps the work as a session leaves it in the middle of a turn, where it is closed or its turn stopped. One closed
    after a stop has left it already, unless a call of its own came since, as an agent's that went on."""
    rows = hooks._recorded(where)
    until = watch.worked_until(where, session, ended=True)
    newest = [row for row in rows if row.get("session") == session][-1:]
    if until is None or not _in_hand(rows, session) or _left(where, newest[0], session, until):
        return
    try:
        row = {"event": LEFT, "session": session, "tree": work.snapshot(project, where)}
        watch.kept(where, (), rows=(row,), optional=True)
    except (work.Filters, work.GitFailed, OSError):
        return


def settle(project: Path, where: Path, but: str = "") -> list[str]:
    """The unfinished turn of each session that ended, all but the session `but`, settled as its own turn's end would
    have done: what it changed until then is the step's it carried, and what it declared done is done. No command runs
    here and nothing is reviewed, as a message may wait: the next turn's end does both. So another check's commands run
    on beside it. Gives what the watch told meanwhile, for the event that settles it to tell."""
    told: list = []
    for session in sorted(filter(None, beside.at_work(hooks._recorded(where)))):
        if session != but and _until(where, session) is not None:
            _settled(project, where, session, told)
    let_go(where)
    return told


def let_go(where: Path) -> None:
    """Each session killed with a call out has none any more, as its own end would have said: else that call kept the
    person's OK, on or off waiting for up to an hour. Only where its process is gone for sure, and it began no other
    since its last message here."""
    calling = watch.calling(where)
    asked = {claims.digest("row", row): row for row in machine.tail(where)} if any(calling.values()) else {}
    for session, row in calling.items():
        if _killed(asked.get(row, {})):
            with contextlib.suppress(machine.Locked):  # the next look lets go what this one could not
                watch.end(where, session, watch.SETTLED)


def _killed(asked: dict) -> bool:
    """Whether the process a session's message ran in is gone for sure."""
    return "host" in asked and host.gone(asked["host"])


def _settled(project: Path, where: Path, session: str, told: list) -> None:
    """One turn settled, by one event at a time: another that waited for it finds it done. The turns' lock is held for
    it before anything is read, so one that cannot be committed is left as it was. Whatever it meets, the event that
    settles it goes on, and the next one tries again."""
    event = {"hook_event_name": watch.SETTLED, "session_id": session, "cwd": str(project)}
    try:
        by = time.monotonic() + SETTLE_SECONDS
        with contextlib.ExitStack() as held:
            held.enter_context(machine.waited(where / machine.BEHIND, f"{hooks._plain(session)}.lock", by))
            held.enter_context(machine.waited(where, machine.TURN_LOCK, by))
            until = _until(where, session)
            if until is None:
                return
            left = _as_left(project, where, session, until)
            hooks._stop(event, project, owe=True, left_at=left, watched=told)
    except Exception:  # its own row says what it could not do
        pass


def _until(where: Path, session: str) -> Optional[float]:
    """Until when a session that ended worked on the turn it left with a step in hand. None where there is no such turn,
    or where its check is still to run or was cut, as that is its turn's own end."""
    rows = hooks._recorded(where)
    if not _in_hand(rows, session) or machine.has_mark(where, machine.BEHIND, session):
        return None
    asked = [row for row in rows if row.get("session") == session and row.get("event") == "prompt"]
    return watch.worked_until(where, session, _killed(asked[-1]))


def runs_in() -> dict:
    """The process this hook's session runs in, for the row of its prompt: a session killed has no word of its end, but
    its process is gone. Nothing where the host does not name the one that began this hook, or nothing tells it from
    another its number may be given to."""
    pid = os.getppid()
    began = host.began(pid) if os.environ.get(HOST_PROCESS) == str(pid) else None
    return {"host": {"pid": pid, "began": began, "on": host.here()}} if began else {}


def _as_left(project: Path, where: Path, session: str, until: float) -> str:
    """The work as a session left it: as its end kept it, else as far as the disk tells. Each path touched since then
    stands as the last snapshot before that has it, or as the history has it now, as a turn's end since kept it. What
    git hides of it stays known as hidden (`work.joined`)."""
    begun = watch.begun(where, until) - 1
    rows = [row for row in hooks._recorded(where) if isinstance(row.get("tree"), str)]
    was = [
        row for row in rows if row.get("commit") or _left(where, row, session, until) or not watch.after(row, begun)
    ][-1]
    if _left(where, was, session, until):
        return was["tree"]
    now = work.snapshot(project, where)
    paths = work.changed(project, where, was["tree"], now)
    later, _ = work.moved_since(project, where, until, was["tree"], now, paths)
    stood = work.entries(project, where, was["tree"], sorted(later))
    return work.joined(project, where, now, {path: stood.get(path) for path in later}, was["tree"])


def _left(where: Path, row: dict, session: str, until: float) -> bool:
    """Whether a row keeps the work as the session left it, with no call of its own since."""
    mine = row.get("event") == LEFT and row.get("session") == session
    return mine and watch.after(row, watch.begun(where, until))


def _in_hand(rows: list, session: str) -> bool:
    """Whether a session is in a turn with a step in hand: one it carries, or declared done in that turn."""
    if session not in beside.at_work([row for row in rows if row.get("session") == session]):
        return False
    named = steps.declared(rows, session) or steps.declared(rows, session, "done")
    return bool(named or hooks._carried_before(rows, session))
