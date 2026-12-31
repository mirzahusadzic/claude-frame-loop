"""A project two sessions work in at once, for the tests of whose each change is: a plan of two steps approved, a turn
of each session begun, and each session's own calls, with what the hooks before and after them are given."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import time

from reviewed import FINDS, KEEPS, ONE, ends, planned, requests, states

from frameloop import hooks, machine, words

FIRST, SECOND, THIRD = "s1", "s1-other", "s1-third"  # the sessions
PASSED = "fulfilled"
WAITS = f"· {words.OPEN} 1 {ONE} · {words.BLOCK_TO_RUN}"  # its step passed, and the plan has another still to do
CHANGED = re.compile(r"\[\d+\] [+-]")  # a line a review is given as added or taken out
HAND = "\n\ndef by_hand():\n    return 1\n"  # lines of the person's
KEPT = "def kept(notes, one):\n    notes.append(one)\n"  # the work of the step KEEPS
FOUND = "def found(notes, word):\n    return [note for note in notes if word in note]\n"  # and of FINDS


def closed(desk, session, reason="other"):
    """The session ends, as one closed or cleared does."""
    return desk.by(session).hook("SessionEnd", reason=reason)


def stopped(desk, session, ended=None):
    """The band's word of a turn the person stopped, with when it ended."""
    desk.by(session).hook("TurnStopped", **{hooks.ENDED: time.time() if ended is None else ended})


class Desk:
    def __init__(self, test, sessions=(SECOND, FIRST), **more):
        for kept in machine._session_file(FIRST).parent.glob(f"{FIRST}*.json"):
            kept.unlink()  # the sessions are new ones, as each has an id of its own, and worked in no desk before
        self.scene, self.calls = planned(test, **more), 0
        self.scene.hook("SessionEnd", reason="other")  # the one that approved the plan
        for session in sessions:
            self.prompt(session)

    def by(self, session):
        """The scene, as the session acts in it from now on."""
        self.scene.session = session
        return self.scene

    def prompt(self, session):
        return self.by(session).hook("UserPromptSubmit", prompt="Go.")

    def begins(self, session, path=None):
        """A call of the session's as it begins, as the host tells the hook before it: a file's own edit where one is
        named, else a shell call. What `ended` takes to end it."""
        self.calls += 1
        given = {"command": "made up"} if path is None else {"file_path": str(self.scene.project / path)}
        name = "Bash" if path is None else "Write"
        call = {"tool_name": name, "tool_use_id": f"call-{self.calls}", "tool_input": given}
        self.by(session).hook("PreToolUse", **call)
        return session, call

    def ended(self, begun):
        """The call ends: what the hook after it tells the session."""
        session, call = begun
        out = self.by(session).hook("PostToolUse", **call, tool_response={})
        return out.get("hookSpecificOutput", {}).get("additionalContext", "")

    def write(self, session, path, text):
        """The session's own edit of a file, whole."""
        begun = self.begins(session, path)
        self.scene.write(path, text)
        return self.ended(begun)

    def carry(self, session, said):
        self.by(session).declare("", said)

    def done(self, session, said):
        self.by(session).done(said)

    def made(self, session, said, path, text):
        """The step's work as the session makes it, and its done; its turn has not ended."""
        self.carry(session, said)
        self.write(session, path, text)
        self.done(session, said)

    def ends(self, session):
        """What the person reads of the session's turn's end, its spaces made one."""
        said = ends(self.by(session))[1]
        return "\n".join(" ".join(line.split()) for line in said.splitlines())

    def stand(self):
        found = states(self.scene)
        return found[KEEPS], found[FINDS]

    def sent(self, *names):
        """By each review of a step, which of these words its change holds in a line added or taken out."""
        found = []
        for given in requests(self.scene):
            lines = given["patch"].splitlines()
            changed = "\n".join(line for line in lines if CHANGED.match(line))
            found.append([name for name in names if name in changed])
        return found

    def strays(self, session):
        """The rows the log keeps of the session's calls."""
        rows = [json.loads(line) for line in (self.scene.where / "log.jsonl").read_text("utf-8").splitlines()]
        return [row for row in rows if row.get("event") == "stray" and row.get("session") == session]


def carried(test, sessions=(FIRST,)):
    """A desk whose first session has made the work of a step, and not declared it done."""
    desk = Desk(test, sessions)
    desk.carry(FIRST, KEEPS)
    desk.write(FIRST, "keep.py", KEPT)
    return desk


def taken_up(desk, session):
    """The session finds the step's work done, so it declares it done with nothing changed: what the person reads."""
    desk.prompt(session)
    desk.carry(session, KEEPS)
    desk.done(session, KEEPS)
    return desk.ends(session)
