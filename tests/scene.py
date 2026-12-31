"""A made-up project for a test: a git repository in a temporary folder, frame files written into it, the person's
ticks made through machine.approve as the band will make them, and the hooks driven in this process.
"""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from unittest import mock

from frameloop import approval, claims, finish, hooks, ledger, machine, proposal, recoil, steps, words, work

ROOT = Path(__file__).resolve().parent.parent

STEP = {"maker": "a-made-up-maker", "lines": ["Each client has a count of its own.", "A request adds one to it."]}
TURNED = ["A client shares a count with others.", "A request adds nothing to it."]
PAIR = "the pair"  # a claim's step by default: STEP, and the claim reversed with TURNED, made for its own words
OF = "Requests are counted per client and reset each day."
# The made-up shop's two pieces at the root.
C = "Requests are counted per client."
D = "Each client is shown its count."
FILES = ("limits/count.py", "auth/client.py", "web/page.py", "README.md")


def _pattern(template):
    """A template of words.py as a pattern: a count is digits, any other slot is anything but the separator of a
    turn's line and the characters no line of the tool's holds, so that no slot swallows the pieces after it or hides
    a line inside itself."""
    slot = f"(?:(?!{re.escape(words.SEP)})[^{words.UNSHOWN}])*"
    pieces = re.split(r"(\{[a-z]+\})", template)
    return re.compile("".join(r"\d+" if p == "{n}" else slot if p.startswith("{") else re.escape(p) for p in pieces))


# Every template of words.py that can be a line, and each fault whole as words.FAULTS declares it: never one said
# only inside another (words.INSIDE), as the bare shape of a fault, which any line of two colons would match.
PATTERNS = [_pattern(template) for _, said in words.TOLD for template in said if template not in words.INSIDE]
PATTERNS += [_pattern(template) for template in words.FAULTS]
PATTERNS += [_pattern(getattr(words, name)) for name in sorted(words.COMPOSED)]  # made of the lists' words


# How the person's block at a turn's end begins, where a check ran: its time and spend, or that a check failed.
BLOCK = (f"{words.BLOCK_NAME}{words.SEP}",)


def unmade(text):
    """The lines of a text that no template of words.py makes, whole or as the pieces of a turn's line. A line is cut
    at a line feed alone, so a line that hides another separator is one no template makes."""

    def made(piece):
        return any(pattern.fullmatch(piece) for pattern in PATTERNS)

    def joined(pieces):
        """Whether the pieces are templates set side by side, one that holds the separator itself among them."""
        starts = (words.SEP.join(pieces[:n]) for n in range(1, len(pieces) + 1))
        return not pieces or any(made(start) and joined(pieces[n:]) for n, start in enumerate(starts, 1))

    return [line for line in text.split("\n") if not joined(line.split(words.SEP))]


def told_pieces(text):
    """Every piece of a turn's end's text: the pieces of its line, joined by SEP, and each line after it, as each fault
    is a line of its own."""
    lines = text.splitlines()
    return [*lines[0].split(words.SEP), *lines[1:]] if lines else []


def timeless(text):
    """A text with how long each run's spend took said as 0 s, so a test can hold the rest of it exactly."""
    took = r"\d+ m \d+ s|\d+ m|\d+ s"
    head, tail = words.TOOK_READING.split("{took}")[0], words.TOOK_READING.split("{took}")[1].split("{")[0]
    return re.sub(f"({re.escape(head)})(?:{took})({re.escape(tail)})", r"\g<1>0 s\g<2>", text)


def texts(out):
    """Every text a hook's answer hands the session or the person."""
    return [
        text
        for text in (out.get("systemMessage"), out.get("hookSpecificOutput", {}).get("additionalContext"))
        if text is not None
    ]


def pair(said, step=STEP):
    """A step with the claim reversed kept beside it, as an examination keeps one: the reversal's words made from the
    claim's, and its own lines."""
    return {**step, "reversal": {"words": words.NOT_SO.format(words=said), "lines": list(TURNED)}}


def claim(said, owner="work", narrows=None, predicts="fulfilled", state="open", step=PAIR, **more):
    step = pair(said) if step == PAIR else step
    return {
        "words": said,
        "of": OF,
        "narrows": narrows,
        "owner": owner,
        "step": step,
        "predicts": predicts,
        "state": state,
        **more,
    }


def under(place, said):
    """What a part's claim quotes of the claim above it."""
    return {"place": place, "words": said}


def frame(place, held, holds=()):
    """A frame of pieces, as version 2 of the frame file holds one: each row of its work a piece, or put with one."""
    return {"version": claims.PIECES, "place": place, "claims": list(held), "holds": list(holds)}


ASKED = "Keep the notes in the order they came, and check it all."  # the person's request a test ledger answers
SEEN = {"how": "seen"}  # seen in the work, its check's words the item's own


def entry(
    ident,
    said,
    check=SEEN,
    rests=(),
    role="implementation",
    provenance="proposed",
    status="proposed",
    layer="implementation",
    opening=False,
):
    """An item of a ledger as the session lays it out, by default proposed work seen in the work."""
    return {
        "id": ident,
        "words": said,
        "layer": layer,
        "role": role,
        "provenance": provenance,
        "status": status,
        "rests": list(rests),
        "check": {**SEEN, "words": said} if check is SEEN else check,
        "opening": opening,
    }


def by_command(said, command):
    return {"how": "command", "words": said, "command": command}


def by_paths(said, paths):
    return {"how": "untouched", "words": said, "paths": list(paths)}


def on_item(ident):
    return {"kind": "item", "id": ident}


def declared(ident, said, rests=()):
    """A commitment the person declared, as the session lays their request out."""
    return entry(ident, said, None, rests, "commitment", "declared", "established", "user_posture")


def lay(items, order, title="Notes", reason=None, asked=None, laid=True):
    """The band's draft of a ledger: the session's title, items, order and reason, the person's request, and the
    digest of the prompt the band gave for it, or none where it gave none. With no request given, ASKED, the words
    of each commitment it declares said in it too, as a person who declared them said them."""
    if asked is None:
        theirs = [item["words"] for item in items if isinstance(item, dict) and item.get("provenance") == "declared"]
        asked = " ".join([ASKED, *theirs])
    return {
        "title": title,
        "items": list(items),
        "order": [{"words": said, "carries": list(carries)} for said, carries in order],
        "reason": reason,
        "asked": asked,
        "laid": ledger.laid_of(asked) if laid else None,
    }


def plan(said=C, rest=D, command=None, reason=None):
    """The smallest plan a test lays out, as the band's draft of its ledger: the piece `said` with the row `rest` put
    with it and, given `command`, a check of the piece by it. Nothing it rests on is declared, so it is asked as
    extra."""
    items = [entry("Y", rest)]
    if command is not None:
        items.append(entry("K", "The tests pass.", by_command("Run them.", command)))
    return lay(items, [(said, [each["id"] for each in items])], reason=reason)


def planned(*args, **more):
    """The proposal `propose` builds from `plan`, and keeps."""
    return ledger.proposal_of(plan(*args, **more))


def alert(said: str) -> str:
    """A line of the tool's as the person's block holds it under its tasks: indented, without the tool's name."""
    return words.alerted(words.BLOCK_NAME, [said]).split("\n", 1)[1]


def shown(out) -> str:
    """What the person is shown of a turn's end: its block, which at a turn held open is the reason the host shows."""
    return out.get("reason", "") if out.get("decision") == "block" else out.get("systemMessage", "")


def told_rows(block) -> list:
    """The person's report, a line a row and single-spaced: what stands on a line of its own under a row, as a
    reviewer's sentence or where a finding is, joined to it as a piece of the line."""
    found = []
    for line in block.split("\n"):
        said = " ".join(line.split())
        if line.startswith(" " * 8) and found:  # no mark and no state: more of the row above
            found[-1] = f"{found[-1]}{words.SEP}{said}"
        else:
            found.append(said)
    return found


def passing(*pieces):
    """A command for each piece named, that always holds: a piece its commands alone show passes only where it has
    one, and every one held at its done."""
    return [{"words": f"The checks of «{said}» pass.", "command": "true", "piece": said} for said in pieces]


def shop(scene, holds=(), approve=True, on=True):
    """The made-up shop, committed: a plan at the root of two pieces, C and D, each shown by its commands alone, with
    the holds given; every thing in it ticked by the person, and the check on, unless asked otherwise."""
    scene.frame(frame("", [claim(C, step=None), claim(D, step=None)], holds))
    for path in FILES:
        scene.write(path)
    scene.commit()
    if approve:
        scene.approve("")
    machine.set_switch(scene.where, on)
    return scene


def never_finished(test) -> None:
    """No plan of this test counts as finished, though each step of it is done: it holds how a step stands while a
    step of its plan is still to come. How a finished plan stands is in `test_finished_stays_closed`."""
    noted = mock.patch.object(finish, "note", return_value={})
    noted.start()
    test.addCleanup(noted.stop)


_SESSIONS = itertools.count(1)


class Scene:
    def __init__(self, test, name="shop"):
        self.test = test
        held = tempfile.TemporaryDirectory(prefix="project-")
        test.addCleanup(held.cleanup)
        self.outside = Path(held.name).resolve()
        self.project = self.outside / name  # the project's folder, by a name a test may give it
        self.project.mkdir()
        self.session = f"a-made-up-session-{next(_SESSIONS)}"  # one a scene, as each real session has its own id
        self.word = {"approved.json": None, "switch": None}  # the band's store: nothing kept yet
        self.git("init", "-q", "-b", "main")

    @property
    def where(self) -> Path:
        return machine.folder(self.project)

    def git(self, *args, cwd=None) -> str:
        done = subprocess.run(
            ["git", *args], cwd=cwd or self.project, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout

    def write(self, path, text="made up\n") -> None:
        file = self.project / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, "utf-8")

    def frame(self, held) -> None:
        self.write(claims.file_of(held["place"]), json.dumps(held, indent=1) + "\n")

    def commit(self, message="Work") -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def approve(self, *places) -> None:
        """The person's ticks of each place, as the writer makes them: every thing in it, and it as a set."""
        tree = claims.load(self.project)
        for place in places:
            frame = tree.frames[place]
            machine.approve(self.where, claims.ticks(place, frame), {place: approval.set_of(frame)})

    def trees(self) -> dict:
        return work.trees(
            self.project, self.where, work.snapshot(self.project, self.where), claims.load(self.project).places()
        )

    def snapped(self, *args) -> str:
        """git, as the tool runs it on its own snapshots, whose objects lie in the machine folder's store."""
        more = work.store(self.project, self.where)
        done = subprocess.run(
            ["git", *args],
            cwd=self.project,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, **more},
        )
        return done.stdout

    def told_unread(self, told, said, why, n=1, predicts="fulfilled") -> None:
        """A claim the change bears on that was not read, as a turn's end tells it: counted with why on the turn's own
        line, n of them for that why, or, where the check could not run, as a fault line of its own after it; its own
        line kept from the person, and told to the session alone."""
        lines = told if isinstance(told, list) else told.splitlines()
        own = words.read_line(said, "unread", predicts, why)
        if words.failed_check(why):
            self.test.assertIn(words.check_failed(n, why), lines[1:])
        else:
            self.test.assertIn(words.not_read(why, n), lines[0].split(words.SEP))
        self.test.assertNotIn(own, lines)
        turn = [row for row in machine.logged(self.where) if row.get("event") == "turn"][-1]
        self.test.assertIn(own, turn.get("aside") or [])

    def row(self, place, said) -> dict:
        """The frame's row of these words."""
        return next(each for each in claims.load(self.project).frames[place]["claims"] if each["words"] == said)

    def standing(self, place, said, plan=None) -> recoil.Standing:
        plan = claims.plan_of(self.row(place, said)) if plan is None else plan
        return hooks.see(self.project).shown[(place, claims.claim_id(place, said, plan))]

    def hook(self, name, **more) -> dict:
        event = {"hook_event_name": name, "cwd": str(self.project), "session_id": self.session, **more}
        said = hooks.respond(json.dumps(event))
        return json.loads(said) if said else {}

    def notice(self, session=None) -> str:
        """The message the host begins a turn with once a check of the session sent back for something: its words."""
        rows = [row for row in machine.logged(self.where) if row.get("session") == (session or self.session)]
        way = next((row["way"] for row in reversed(rows) if row.get("way")), "a made-up notice")
        return f"<task-notification>\n<summary>Stop hook feedback</summary>\n{way}\n</task-notification>"

    def unknown(self, name) -> str:
        """What a marker that names no step here is answered, with the handles it may name."""
        return words.carries_unknown(name, self.project.name, steps.known_handles(claims.load(self.project)))

    def call(self, change, tool="Bash", call="call-1") -> dict:
        """A tool call: the hook before it, the change it makes, and what the hook after it says."""
        self.hook("PreToolUse", tool_name=tool, tool_use_id=call, tool_input={})
        change()
        return self.hook("PostToolUse", tool_name=tool, tool_use_id=call, tool_input={}, tool_response={})

    def turn(self, change) -> str:
        """A prompt, the change, and the turn's end; what the turn's end told in sentences: what the session is told at
        its next prompt, and what the person reads where no check ran, as the person reads the check as a block."""
        self.hook("UserPromptSubmit", prompt="Made up.")
        change()
        before = len(machine.logged(self.where)) if self.where.exists() else 0
        out = shown(self.hook("Stop", stop_hook_active=False))
        rows = machine.logged(self.where)[before:] if self.where.exists() else []
        turns = [row for row in rows if row.get("event") == "turn"]
        return turns[-1].get("said", "") if turns and out.startswith(BLOCK) else out

    def ended(self, **more) -> str:
        """The turn's end hook alone; what it told in sentences, as `turn` gives them."""
        before = len(machine.logged(self.where)) if self.where.exists() else 0
        out = shown(self.hook("Stop", **{"stop_hook_active": False, **more}))
        rows = machine.logged(self.where)[before:] if self.where.exists() else []
        turns = [row for row in rows if row.get("event") == "turn"]
        return turns[-1].get("said", "") if turns and out.startswith(BLOCK) else out

    def person(self, change) -> str:
        """A prompt, the change, and the turn's end; what the person read of it."""
        self.hook("UserPromptSubmit", prompt="Made up.")
        change()
        return shown(self.hook("Stop", stop_hook_active=False))

    def by_hand(self, *argv, marked=False, cwd=None, given=""):
        """`python3 -m frameloop`, run from the project as the band or the person runs it, or from `cwd`, with `given`
        on its input: its exit code, and its answer read as JSON where it is JSON. Marked, it runs as a hook's child
        would."""
        env = {**os.environ, "PYTHONPATH": str(ROOT), **({machine.IN_HOOK: "1"} if marked else {})}
        done = subprocess.run(
            [sys.executable, "-m", "frameloop", *argv],
            cwd=cwd or self.project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            input=given,
        )
        try:
            return done.returncode, json.loads(done.stdout)
        except ValueError:
            return done.returncode, done.stdout.rstrip("\n")

    def propose(self, held, current: bool = False, waiting=()) -> dict:
        """A proposal written to a file of the agent's and passed to `propose`; what `propose` answered. A ledger's
        request is first sent by the person, each message the prompt hook has not kept yet. With `current`, every
        message is sent again where the request no longer stands, as the band asks for it before a plan is presented.
        `waiting`, the ids of the plans that stay in the picker beside it. A ledger that names its prompt by one digest
        and meets another, as its request stands no more or is the one its plan was approved under, is sent again as
        the answer to that one; what the band sends, a list of each prompt it gave, is sent as it is."""
        ledger_ = held.get(proposal.LEDGER) if isinstance(held, dict) and held.get("kind") == "piece" else held
        if isinstance(ledger_, dict) and "kind" not in ledger_ and isinstance(ledger_.get("asked"), str):
            asked = ledger_["asked"]
            again = current and ledger.standing(asked, hooks.prompts(self.where)) != asked
            self.sent(asked, again=again)
        beside = ["--waiting", ",".join(waiting)] if waiting else []
        said = self.by_hand("propose", str(self.drafted(held)), *beside)[1]
        met = said.get("laid") if isinstance(said, dict) and said.get("id") is None else None
        if met is None or ledger_ is not held or not isinstance(held.get("laid"), str):
            return said
        return self.by_hand("propose", str(self.drafted({**held, "laid": [met]})), *beside)[1]

    def drafted(self, held) -> Path:
        """The file a draft is sent in."""
        file = self.outside / "proposal.json"
        file.write_text(held if isinstance(held, str) else json.dumps(held), "utf-8")
        return file

    def sent(self, asked: str, again: bool = False) -> None:
        """Each message of a request, sent by the person through the prompt hook, where it was not kept already."""
        kept = hooks.prompts(self.where, current=False)  # every message ever sent, not only the request that stands
        for line in [each for each in asked.split("\n") if each.strip() and not words.left_out_note(each)]:
            if again or ledger.asked_digest(line) not in kept:
                self.hook("UserPromptSubmit", prompt=line)
                kept = hooks.prompts(self.where, current=False)

    def picked(self, held, *ticked_and_more) -> dict:
        """A proposal kept, and what the person picked of it written by the writer; what `approve` answered, less the
        word it carries for the band."""
        said = self.approving(self.propose(held, current=True)["id"], *ticked_and_more)[1]
        return {key: value for key, value in said.items() if key != "word"}

    def approving(self, ref, *rest, marked=False):
        """`approve` as the band runs it at the person's press: with the digests `show` gave the picker of what it
        showed."""
        code, shown = self.by_hand("show", ref)
        return self.by_hand(
            "approve", ref, *rest, "--shown", shown["shown"] if code == 0 else "none:none", marked=marked
        )

    def pressed(self, *argv) -> dict:
        """The band's own write at the person's press: `approve` or `switch` run, and the word it answers kept as the
        band keeps it in the host's store."""
        code, said = self.approving(*argv[1:]) if argv[0] == "approve" else self.by_hand(*argv)
        word = said.get("word") if code == 0 else None
        if word is not None:  # a switch's own half alone: another hand may have written the other since the last look
            self.word = {**self.word, "switch": word["switch"]} if argv[0] == "switch" and self.word else word
        return said

    def look(self, word=None):
        """The band's look, as it runs at each prompt and before each turn's end: the word it keeps sent to `look`;
        its exit code and answer."""
        held = self.word if word is None else word
        return self.by_hand("look", given=json.dumps(held))

    def fakes(self, claude=None) -> None:
        """The stand-in's scenario for this test (tests/bin/claude), and the file each call it is given is kept in."""
        given = {"FAKE_LOG": str(self.outside / "calls.jsonl")}
        if claude is not None:
            path = self.outside / "fake_claude.json"
            path.write_text(json.dumps(claude), "utf-8")
            given["FAKE_CLAUDE"] = str(path)
        patched = mock.patch.dict(os.environ, given)
        patched.start()
        self.test.addCleanup(patched.stop)

    def calls(self, added=False) -> list:
        """Each review the stand-in was asked for, in order, of a step or of tasks in their own words; or with `added`
        each call about what a plan's work added, which a plan takes beside them as it ends. Nothing else asks a
        model."""
        try:
            lines = (self.outside / "calls.jsonl").read_text("utf-8").splitlines()
        except OSError:
            return []
        made = [json.loads(line) for line in lines]
        return [call for call in made if ("approved" in json.loads(call["stdin"])) == added]

    def shell(self, command, call="call-shell") -> dict:
        """A shell call holding a command, as the session makes one: what the hook after it says."""
        given = {"command": command}
        self.hook("PreToolUse", tool_name="Bash", tool_use_id=call, tool_input=given)
        return self.hook("PostToolUse", tool_name="Bash", tool_use_id=call, tool_input=given, tool_response={})

    def done(self, *said, plan=None) -> None:
        """The session's word that each piece of these words is done, a shell call each, as the session makes it."""
        named = steps.handles(claims.load(self.project))
        for each in said:
            plan_ = claims.plan_of(self.row("", each)) if plan is None else plan
            handle = named[("", claims.claim_id("", each, plan_))]
            self.shell(f": frame-loop done {handle}", call=f"done-{handle}-{uuid.uuid4().hex[:6]}")

    def lefted(self) -> list:
        """The files kept beside the frame for finished plans, by name, in order."""
        folder = self.project / claims.FRAME / claims.RETIRED
        try:
            return sorted(path.name for path in folder.iterdir() if path.is_file())
        except OSError:
            return []

    def framed(self, place="") -> dict:
        """The frame of one place as the tool reads it."""
        return claims.load(self.project).frames[place]

    def with_plan(self, held, plan) -> dict:
        """A frame with every row, hold and found item marked by one plan."""
        found = dict(held)
        found["claims"] = [{**row, "plan": plan} for row in held.get("claims", [])]
        found["holds"] = [{**hold, "plan": plan} for hold in held.get("holds", [])]
        if claims.FOUND in held:
            found[claims.FOUND] = [{**each, "plan": plan} for each in held.get(claims.FOUND, [])]
        return found

    def ticked(self, ref, ticked, seen, finished=frozenset()):
        """An approval written by the writer with the finished plans given, beside the finished ones."""
        return proposal.tick(self.project, self.where, ref, list(ticked), seen, finished=set(finished))

    def declare(self, place, said, plan=None) -> dict:
        """The session's declaration that its work in this turn carries a claim, by the claim's handle."""
        plan = claims.plan_of(self.row(place, said)) if plan is None else plan
        handle = steps.handles(claims.load(self.project))[(place, claims.claim_id(place, said, plan))]
        return self.shell(f": frame-loop carries {handle}", call=f"declare-{handle}")
