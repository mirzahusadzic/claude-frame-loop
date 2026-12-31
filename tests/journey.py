"""Journeys: what the person sees, frame by frame, from the real hooks and command line, held to a storyboard.

A storyboard (tests/journeys/<name>.txt) is plain text, a step a line: `you type` a line the person sends,
`you press` a key of the picker, `the session` what the scripted session does, `you see` what the tool then shows,
and `at rest` the band once the turn has ended. A line that begins with spaces goes on the step above it.

This half drives the real hooks and the real command line through the journey, in a pinned home with the stand-ins,
with a stand-in for the band that asks the command line what hooks/band.tsx asks at each host event. It holds what the
hooks show the person to the storyboard, and writes the record (tests/journeys/records.ts): each answer of the command
line and each file the band reads, by frame. The host's kit (tests/journeys.test.tsx) replays that record against the
band itself, draws what it draws, and holds it to the same storyboard.

    python3 tests/journey.py <name>      what the tool shows, frame by frame, as a storyboard would say it
    python3 tests/journey.py --write     the record made again from every storyboard
"""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from scene import ROOT, Scene, by_command, declared, entry, lay, on_item

from frameloop import claims, hooks, ledger, lens, machine, models, proposal, steps, words

sys.path.insert(0, str(ROOT / "scripts"))
from told import band as told_band  # noqa: E402  (scripts/ on the path first)

HERE = Path(__file__).resolve().parent / "journeys"
RECORDS = HERE / "records.ts"
SESSION = "journey"  # the session's id, the same in both halves
PROJECT, MACHINE, DATA = "/made-up/shop", "/made-up/machine", "/made-up/plugin-data"  # what each real folder is named
NOTHING = {"approved.json": None, "switch": None}  # the band's word where it keeps none
BEGAN = 1000  # when a run began, in seconds, as the record keeps it: the kit's clock starts there
TOLD_AT = 2000.5  # when the first report of a check was told, as the record keeps it, each after it a second later
KINDS = ("you type", "you press", "the session", "you see", "at rest")
# The picker's keys a journey presses, beside o, which approves: the digits show a group.
KEYS_PRESSED = ("tab", "y", "enter", "h", "1", "2", "3", "4")
# A time the hooks say, after the words that lead it in each sentence that says one: the block's head, with how many
# tasks were not reviewed where any was, and the line of the band.
TOOK = re.compile(
    "("
    + "|".join(
        (
            re.escape(words.BLOCK_TASKS_HEAD.split("{tasks}")[1])
            + r"(?: · \d+ (?:not reviewed|skipped))*"
            + re.escape(words.SEP),
            re.escape(words.TOOK_READING.split("{took}")[0]),
        )
    )
    + r")(?:\d+ m \d+ s|\d+ m|\d+ s)"
)
TOOL = "mcp__frame-loop__propose"


COLUMN = 14  # where a step's text begins, on its first line and on each line that goes on


def parsed(text):
    """A storyboard's steps, in order: each its kind and its text from the column on, a line that goes on folded into
    it with a line feed and its own indent kept."""
    steps = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        kind = next((each for each in KINDS if line.startswith(each)), None)
        lead = line[len(kind) if kind else 0 : COLUMN]
        if lead.strip() or (kind is None and not steps):
            raise ValueError(f"not a step of a storyboard: {line!r}")
        if kind is None:
            steps[-1]["text"] += "\n" + line[COLUMN:].rstrip()
            continue
        steps.append({"kind": kind, "text": line[COLUMN:].rstrip()})
    return steps


class Band:
    """The band's calls, as hooks/band.tsx makes them at each host event, against the real command line; each
    recorded in the frame it falls in, as the band will ask it."""

    def __init__(self, scene):
        self.scene = scene
        self.data = scene.outside / "plugin-data"
        self.word = None  # the host's store: nothing kept yet
        self.asked, self.fresh, self.laid = "", False, []
        self.open = None  # the proposal the picker holds: its id and the digest it was shown by
        self.asks = None  # what the picker asks by itself, as the band's line names it, held alike
        self.times = []  # when each check's report was told, which the record keeps as TOLD_AT and on
        self.frames = []
        self.told = []  # what the session was told by the walk's hooks and the propose call, apart from the record

    def frame(self, step):
        self.frames.append({"step": step, "calls": [], "files": {}, "saw": [], "draft": None})

    def names(self, text):
        """A text as the record keeps it: each real folder named as the kit names it, and each time the hooks say said
        as no time, so the record is the same on a machine of any speed."""
        text = TOOK.sub(r"\g<1>0 s", text)
        for real, made in (
            (self.scene.where, MACHINE),
            (self.scene.project, PROJECT),
            (self.data, DATA),
        ):
            for each in {str(real), str(Path(real).resolve())}:
                text = text.replace(each, made)
        for n, at in enumerate(self.times):
            text = text.replace(repr(at), repr(TOLD_AT + n))
        return text

    def run(self, verb, *args, stdin=None):
        """`hooks/hand.sh <verb>` as the band runs it, from the project's folder: its answer, recorded."""
        env = {**os.environ, "PYTHONPATH": str(ROOT)}
        argv = [str(self.data / "drafts" / f"{SESSION}.json") if arg == "{draft}" else arg for arg in args]
        done = subprocess.run(
            [sys.executable, "-m", "frameloop", verb, *argv],
            cwd=self.scene.project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            input=stdin if stdin is not None else "",
        )
        shown = [self.names(arg) for arg in argv]
        answer = {"exitCode": done.returncode, "stdout": self.names(done.stdout), "stderr": ""}
        self.frames[-1]["calls"].append({"verb": verb, "args": shown, "stdin": stdin, "answer": answer})
        try:
            return done.returncode, json.loads(done.stdout)
        except ValueError:
            return done.returncode, None

    def hook(self, name, **more):
        out = self.scene.hook(name, **more)
        said = out.get("systemMessage")
        if said:
            self.frames[-1]["saw"].append({"from": name, "text": self.names(said)})
        context = out.get("hookSpecificOutput", {}).get("additionalContext")
        if context:
            self.told.append(self.names(context))
        if (
            out.get("decision") == "block"
        ):  # the host shows the block's reason to the person, and hands it the model too
            self.frames[-1]["saw"].append({"from": name, "text": self.names(out.get("reason", ""))})
            self.told.append(self.names(out.get("reason", "")))
        return out

    def held(self):
        return self.open["id"] if self.open else ""

    def look(self):
        """The band's look: the word it keeps sent to `look`, with the proposals its picker holds."""
        if self.word is None:  # a first look: the copies' digests, and nothing taken, as the band's witness kept none
            self.run("look", stdin="")
            self.word = NOTHING
        self.run("look", "--session", SESSION, "--waiting", self.held(), stdin=_compact(self.word))

    def keep(self, answer):
        if answer and isinstance(answer.get("word"), dict):
            self.word = answer["word"]  # a switch's holds the word's other half as the look just before left it

    def files(self):
        """Each file the band reads at a frame's end, as it stands: the live file, as the line it answers, and each
        proposal it holds; and the report of each check that ended, said to be drawn."""
        kept = self.frames[-1]["files"]
        calls = self.frames[-1]["calls"]
        calls[:] = [call for call in calls if call["verb"] != "line"]  # the band asks it once, at the frame's end
        self.told_at()
        code, line = self.run("line", SESSION)
        if code == 0 and line and line.get("line") is not None:
            self.draws(line)
            kept[f"{MACHINE}/live/{SESSION}.json"] = self.names(_compact(line))  # read only to see it changed
            self.asks = self.shown(line["asks"]) if line.get("asks") else None  # the picker opens it by itself
        if self.open:
            path = self.scene.where / "proposals" / f"{self.open['id']}.json"
            kept[f"{MACHINE}/proposals/{self.open['id']}.json"] = path.read_text("utf-8")

    def told_at(self):
        """When each report that waits for the band was told, so the record can name it."""
        self.times += [
            each["at"] for each in machine.reports(self.scene.where, SESSION) if each["at"] not in self.times
        ]

    def draws(self, line):
        """The band draws the reports of a line, and says so."""
        if line["reports"]:
            self.run("drawn", SESSION, repr(line["reports"][-1]["at"]))

    # The host's events, each as the band and the hooks meet it.

    def start(self):
        self.run("where")
        self.run("models")  # which version each Claude model is, as the stand-in tells it
        self.look()
        self.hook("SessionStart", source="startup")

    def command(self, args):
        code, said = self.run("switch", args) if args in ("on", "off") else (None, None)
        self.keep(said)
        return said.get("said") if said else None

    def prompt(self, text, composer=True):
        """A prompt: the person's own line, gathered as the request and looked at first; or the band's own submit,
        which passes no hook of the band's, so no look comes before the hooks'."""
        if composer:
            anew = self.fresh or not self.asked
            self.asked = text if anew else f"{self.asked}\n{text}"
            self.fresh = False
            self.look()
        return self.hook("UserPromptSubmit", prompt=text)

    def propose(self, fields, call):
        """The propose tool: the band's draft of what the session sent, kept as the Python side reads it."""
        draft = {**fields, "asked": self.asked, "laid": self.laid}
        path = self.data / "drafts" / f"{SESSION}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(draft, indent=2) + "\n", "utf-8")
        self.frames[-1]["draft"] = draft
        given = {"tool_name": TOOL, "tool_use_id": call, "tool_input": fields}
        self.hook("PreToolUse", **given)
        code, got = self.run("propose", "{draft}", *(["--waiting", self.held()] if self.open else []))
        self.told += [self.names(got[key]) for key in ("lay", "said") if got and isinstance(got.get(key), str)]
        met = (got or {}).get("laid")  # the prompt it was given, or the request a kept plan stands under
        self.laid = [*(each for each in self.laid if each != met), met] if met else self.laid
        if got and got.get("id"):
            self.open = self.shown(got["id"])
        self.hook("PostToolUse", **given, tool_response={})
        return got

    def shown(self, ident):
        """A proposal as the band asks it of `show` before it draws it: what an approval of it needs."""
        _, got = self.run("show", ident)
        lenses = ",".join(each["name"] for each in got["lenses"] if each["on"])
        return {"id": ident, "shown": got["shown"], "items": len(got["proposal"]["items"]), "lenses": lenses}

    def changed(self, text):
        """Their change, typed in the line under a row: the band's own submit, which passes no hook of the band's, so
        no look comes before the hooks'; the picker holds the proposal, closed while the session answers."""
        return self.hook("UserPromptSubmit", prompt=text)

    def approve(self):
        """Their OK on the plan the picker holds, or on what it asks by itself, which begins no turn."""
        held = self.open or self.asks
        ticked = ",".join(str(n) for n in range(held["items"]))
        self.look()  # first, so no other hand's change goes into the word with it
        lenses = ["--lenses", held["lenses"]] if held["lenses"] else []
        code, said = self.run("approve", held["id"], "--ticked", ticked, "--shown", held["shown"], *lenses)
        self.keep(said)
        if not self.open:
            return None
        self.fresh, self.open = True, None
        self.prompt(said["said"], composer=False)  # the approval's sentence, which the band submits as a prompt
        return said

    def stop(self):
        """The turn's end: the band's look, its check, again where it sends the work back as the host then begins a turn
        by itself, with the band's line caught as a run in it first writes, and the band's look as the main turn
        completes."""
        self.look()  # before the turn's end hook
        backs = []
        with mock.patch.object(machine, "set_now", self._caught(machine.set_now)):
            way = self.check()
            while way is not None and len(backs) < 2:
                backs.append(self.names(way))  # the report, which the session reads as the person does
                self.hook("UserPromptSubmit", prompt=way, **{hooks.AUTOMATIC: True})  # the host's notice of it
                way = self.check(stop_hook_active=True)  # the session answers it, and its turn ends again
        self.look()  # as the main turn completes
        self.frames[-1]["ended"] = True  # the kit raises the turn's end here
        if backs:
            self.frames[-1]["sent back"] = backs

    def check(self, stop_hook_active=False):
        """The two hooks of a turn's end as the host runs them: the one it waits for, marked by the band, and the one
        in the background, whose report the person reads. What goes to the session, or None where nothing does."""
        given = {"stop_hook_active": stop_hook_active, hooks.BEHIND: True}
        self.hook("Stop", **given)
        event = {"hook_event_name": "Stop", "cwd": str(self.scene.project), "session_id": SESSION, **given}
        with mock.patch.object(hooks, "DRAWN_SECONDS", 0.0):  # the band draws it at the frame's end
            way = hooks.behind(json.dumps(event))
        said = machine.reports(self.scene.where, SESSION)[-1]["said"]
        if said:
            self.frames[-1]["saw"].append({"from": "Stop", "text": self.names(said)})
        if way is not None:
            self.told.append(self.names(way))
        return way

    def _caught(self, write):
        """machine.set_now, and as each run of the turn's end first writes what runs, the line the band then reads: kept
        in order under the frame's `running`, its times and its process fixed, so the record is the same on every
        machine. A run's first write is the first after the last run was taken out, so the person's commands and the
        reading after them are each kept. A report that stands there is drawn then, as one before a turn's second end
        is."""
        between = [True]  # no run is in the live file now

        def caught(where, session, now, spent=None):
            done = write(where, session, now, spent)
            frame = self.frames[-1]
            if done and now is None:
                between[0] = True
            elif done and between[0]:
                between[0] = False
                code, line = self._line()
                if code == 0 and line and line.get("now"):
                    line["now"] = {**line["now"], "began": BEGAN, "at": BEGAN, "until": BEGAN + 600, "pid": 1}
                    self.told_at()
                    stdout, asked = self.names(json.dumps(line, ensure_ascii=False)), len(frame["calls"])
                    self.draws(line)
                    drawn, frame["calls"][asked:] = frame["calls"][asked:], []
                    asks = {"verb": "line", "args": [SESSION], "stdin": None, "answer": _ran(0, stdout)}
                    frame.setdefault("running", []).append(
                        {
                            "calls": [asks, *drawn],
                            "files": {f"{MACHINE}/live/{SESSION}.json": self.names(_compact(line))},
                        }
                    )
            return done

        return caught

    def _line(self):
        env = {**os.environ, "PYTHONPATH": str(ROOT)}
        done = subprocess.run(
            [sys.executable, "-m", "frameloop", "line", SESSION],
            cwd=self.scene.project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
        )
        try:
            return done.returncode, json.loads(done.stdout)
        except ValueError:
            return done.returncode, None


def _compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _ran(code, stdout):
    return {"exitCode": code, "stdout": stdout, "stderr": ""}


# The journeys' made-up project and session, each by its storyboard's name.

NOTES = HERE / "notes"  # the notes tool before and after its one change, which the bench builds its project from too


def _row_id(tree, place, said):
    """The id of the row of these words, in its own plan."""
    row = next(each for each in tree.frames[place]["claims"] if each["words"] == said)
    return claims.row_id(place, row)


def _kept_plan(fields, asked):
    """The plan id the next stored proposal gets: the first sixteen hex of its bytes, with proposal id 1."""
    held = {**ledger.proposal_of({**fields, "asked": asked, "laid": ledger.laid_of(asked)}), "id": "1"}
    raw = (json.dumps(held, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    return proposal.shown(raw)[:16]


class Check:
    """A step of the session's that tells what the session was told, held once its turn has ended: `test` gives the
    fault, or None. With `kit`, what it holds is the band's own text, which only the kit sees: the step goes into the
    record for the kit to hold."""

    def __init__(self, test, kit=False):
        self.test, self.kit = test, kit


def _ledger(items, order, title):
    held = lay(items, order, title=title, asked="", laid=False)
    return {key: held[key] for key in ("title", "items", "order", "reason")}


def _first_plan(band):
    """A first plan: a request, laid out and proposed as one piece of one part and one command, approved, worked and
    read."""
    scene = band.scene
    scene.write("notes.py", "notes = []\n")
    scene.write("pass", "")
    scene.commit()
    piece = "The list keeps the order notes came in."
    items = [
        declared("UP1", "Notes are listed in the order they came."),
        entry("IM1", "The list prints the notes oldest first.", rests=[{"kind": "item", "id": "UP1"}]),
        entry("EV1", "The list tests pass.", by_command("Run them.", "test -f pass"), [{"kind": "item", "id": "IM1"}]),
    ]
    fields = _ledger(items, [(piece, ["IM1", "EV1"])], "Notes in order")

    def work():
        tree = claims.load(scene.project)
        handle = steps.handles(tree)[("", _row_id(tree, "", piece))]
        scene.shell(f": frame-loop carries {handle}", call="m1")
        scene.call(lambda: scene.write("notes.py", "notes = sorted(notes, key=added)\n"), tool="Write", call="w1")
        scene.shell(f": frame-loop done {handle}", call="m2")

    return {
        "actions": {
            "lays the request out": lambda: band.propose({"title": fields["title"]}, "p1"),
            "proposes its plan": lambda: band.propose(fields, "p2"),
            "changes the list and declares its piece done": work,
        },
    }


# The storyboards' small plan: two tasks, the first carried by a piece of three parts and a command, the second by a
# piece of two parts.
TASKS = ("Notes are listed in the order they came.", "Notes can be exported.")
PIECES = ("The list keeps the order notes came in.", "Notes leave as files.")
PARTS = (
    (
        "The list shows notes in the order they came.",
        "A new note appears last in the list.",
        "The README says the list keeps the order notes came in.",
    ),
    ("The export writes one file per note.", "An export keeps a file that is already there."),
)
# What a lens found in the second piece's work, at the line of its change that skips a file already there.
SAME_NAME = "Two notes whose words make the same name leave as one file, and the second is lost with nothing said."
# A row the person reads in plain words, its check worded as the finished change would tell it.
CHECKED = {PARTS[0][2]: "README.md tells that the list keeps the order notes came in."}
TWO_TASKS = """you type      /frame-loop on
you type      Notes are listed in the order they came, and notes can be exported.
the session   lays the request out
the session   proposes its plan
you press     o
"""


def _two_tasks(band, missing=(), failing=False, reviews=(), lenses=()):
    """The storyboards' plan, laid out, proposed and approved before their first frame, with the check on; the rows
    named in `missing` answered no by the stand-in reviewer and every other yes, or its calls answered as `reviews`
    says, in turn, and each task asked about in its own words yes. `failing`, the first piece's command fails, as the
    file it looks for is not there. `lenses`, those ticked for the plan beside Scope."""
    scene = band.scene
    for name in ("notes.py", "README.md"):
        scene.write(name, (NOTES / "before" / name).read_text("utf-8"))
    if not failing:
        scene.write("pass", "")
    scene.commit()
    items = [declared(f"UP{n}", said) for n, said in enumerate(TASKS, 1)]
    order = []
    for n, (piece, parts) in enumerate(zip(PIECES, PARTS), 1):
        ids = [f"IM{n}{k}" for k in range(1, len(parts) + 1)]
        items += [
            entry(
                ident,
                said,
                *([{"how": "seen", "words": CHECKED[said]}] if said in CHECKED else []),
                rests=[{"kind": "item", "id": f"UP{n}"}],
            )
            for ident, said in zip(ids, parts)
        ]
        if n == 1:
            items.append(
                entry(
                    "EV1",
                    "The list tests pass.",
                    by_command("Run them.", "test -f pass"),
                    [{"kind": "item", "id": "IM11"}],
                )
            )
            ids.append("EV1")
        order.append((piece, ids))
    fields = _ledger(items, order, "Notes in order, and exported")
    _kept_plan(fields, "Notes are listed in the order they came, and notes can be exported.")

    def done(pieces=PIECES):
        tree, handles = claims.load(scene.project), steps.handles(claims.load(scene.project))
        if lenses:
            plan = tree.frames[""]["claims"][0]["plan"]
            machine.set_lenses(scene.where, plan, (lens.SCOPE, *lenses), (plan,))
        listed = (
            (NOTES / "before" / "notes.py").read_text("utf-8").replace("notes.insert(0, text)", "notes.append(text)")
        )
        after = {name: (NOTES / "after" / name).read_text("utf-8") for name in ("notes.py", "README.md")}
        stages = [{"notes.py": listed}, after]  # the list's order, then the export's code and its page
        for n, piece in enumerate(pieces, 1):  # each piece writes its stage while carried, the last every one left
            handle = handles[("", _row_id(tree, "", piece))]
            scene.shell(f": frame-loop carries {handle}", call=f"c{n}")
            files = stages[n - 1] if n < len(pieces) else {k: v for stage in stages[n - 1 :] for k, v in stage.items()}
            for name, text in files.items():
                scene.call(lambda name=name, text=text: scene.write(name, text), tool="Write", call=f"w-{name}")
            scene.shell(f": frame-loop done {handle}", call=f"d{n}")

    def told_once():
        backs = band.frames[-1].get("sent back", [])
        if len(backs) != 1 or not all(part in backs[0] for part in missing):
            return f"the session was sent back {len(backs)} times, not once with {list(missing)}: {backs}"
        return None

    def finding_back():
        backs = band.frames[-1].get("sent back", [])
        if len(backs) != 1 or SAME_NAME not in backs[0]:
            return f"the session was sent back {len(backs)} times, not once with the finding: {backs}"
        return None

    def piece_back():
        backs = band.frames[-1].get("sent back", [])
        if len(backs) != 1 or PIECES[0] not in backs[0]:
            return f"the session was sent back {len(backs)} times, not once with the failed piece: {backs}"
        return None

    def still_failed():
        said = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1].get("said", "")
        line = words.still_failed("failed", "The list tests pass.")
        return None if line in said.splitlines() else f"the session was not told «{line}»: {said}"

    def nothing_back():
        backs = band.frames[-1].get("sent back", [])
        return f"the session was sent back: {backs}" if backs else None

    return {
        "setup": TWO_TASKS,
        "claude": {"no": list(missing), **({"reviews": list(reviews), "tasks": ["yes"]} if reviews else {})},
        "actions": {
            "lays the request out": lambda: band.propose({"title": fields["title"]}, "p1"),
            "proposes its plan": lambda: band.propose(fields, "p2"),
            "declares both pieces done": done,
            "changes the list and declares nothing": lambda: scene.call(
                lambda: scene.write("notes.py", (NOTES / "after" / "notes.py").read_text("utf-8")),
                tool="Write",
                call="w-notes.py",
            ),
            "declares both pieces done, with the check on": done,
            "declares the first piece done": lambda: done(PIECES[:1]),
            "is told the missing row once, in the same turn": Check(told_once),
            "is told the finding once, in the same turn": Check(finding_back),
            "is sent nothing back": Check(nothing_back),
            "is sent the failed piece back once, in the same turn": Check(piece_back),
            "is told the check still failed": Check(still_failed),
        },
    }


# The person's own words that became no task: a request of two sentences, the second declared and made no task of,
# with what the session found around it; and, at the person's change, the same plan with the second as a task.
SAID_TWO = "Notes are listed in the order they came. Nothing is ever deleted."


def _own_words(band):
    """A plan of one task whose second sentence the session makes no task of, a part of its piece resting on one item
    it found, two more found that nothing rests on; and the plan again with that sentence a task of its own."""
    scene = band.scene
    for name in ("notes.py", "README.md"):
        scene.write(name, (NOTES / "before" / name).read_text("utf-8"))
    scene.write("pass", "")
    scene.commit()

    def found(ident, said):  # what the session found in the code, with no check
        return {**entry(ident, said), "provenance": "source_supported", "status": "observed", "check": None}

    base = [
        declared("UP1", TASKS[0]),
        entry("IM1", PARTS[0][0], rests=[{"kind": "item", "id": "UP1"}, {"kind": "item", "id": "FD1"}]),
        entry("EV1", "The list tests pass.", by_command("Run them.", "test -f pass"), [{"kind": "item", "id": "IM1"}]),
        found("FD1", "The list is built in notes.py."),
        found("FD2", "Notes are kept in notes.json."),
        found("FD3", "The README tells how to add a note."),
    ]
    first = _ledger(
        [*base, {**declared("UP2", "Nothing is ever deleted."), "role": "consequence"}],
        [(PIECES[0], ["IM1", "EV1"])],
        "Notes in order",
    )
    task = [
        *base,
        declared("UP2", "Nothing is ever deleted."),
        entry("IM2", "Deleting a note is refused.", rests=[{"kind": "item", "id": "UP2"}]),
    ]
    again = _ledger(
        task, [(PIECES[0], ["IM1", "EV1"]), ("Delete is refused.", ["IM2"])], "Notes in order, never deleted"
    )
    return {
        "setup": "you type      /frame-loop on\n",  # both begin with the check on
        "actions": {
            "lays the request out": lambda: band.propose({"title": first["title"]}, "p1"),
            "proposes a plan that makes no task of the second sentence": lambda: band.propose(first, "p2"),
            "proposes the plan again, with the second sentence as a task": lambda: band.propose(again, "p3"),
            "is told the change once, about the row of the person's words": Check(lambda: None, kit=True),
        },
    }


def _groups(band):
    """A plan with something in each of the picker's groups: one task, carried by a piece whose parts are a question to
    the person, work seen and a risk, with a command, resting on an item found in the code."""
    scene = band.scene
    scene.write("notes.py", "notes = []\n")
    scene.write("pass", "")
    scene.commit()
    piece = "The list keeps the order notes came in."
    items = [
        declared("UP1", "Notes are listed in the order they came."),
        entry(
            "QU1",
            "Order means the time a note was added.",
            {"how": "person", "words": "You said order; I take it as the time added. OK?"},
            [on_item("UP1")],
            "interpretation",
            layer="user_posture",
        ),
        entry(
            "FD1",
            "The list is built in notes.py.",
            None,
            [{"kind": "lines", "path": "notes.py", "from": 1, "to": 1}],
            "evidence",
            "source_supported",
            "observed",
            "evidence",
        ),
        entry("IM1", "The list prints the notes oldest first.", rests=[on_item("QU1"), on_item("FD1")]),
        entry("EV1", "The list tests pass.", by_command("Run them.", "test -f pass"), [on_item("IM1")]),
        entry(
            "UN1",
            "Notes saved before this keep the order they had.",
            None,
            [on_item("IM1")],
            "unknown",
            "unverified",
            "unknown",
            "uncertainty",
        ),
    ]
    fields = _ledger(items, [(piece, ["QU1", "IM1", "EV1", "UN1"])], "Notes in order")
    return {
        "setup": "you type      /frame-loop on\n",
        "actions": {
            "lays the request out": lambda: band.propose({"title": fields["title"]}, "p1"),
            "proposes its plan": lambda: band.propose(fields, "p2"),
        },
    }


def _finished_plan(band):
    """A first plan finished and read, then a second approved: the first leaves the frame beside it, and its
    numbered rows are told after the approval."""
    first = _first_plan(band)
    task = "Notes can be searched."
    piece = "The list keeps a search of the notes."
    items = [
        declared("UP2", task),
        entry("IM2", "The list prints the notes a search finds.", rests=[on_item("UP2")]),
        entry("EV2", "The search tests pass.", by_command("Run them.", "test -f pass"), [on_item("IM2")]),
    ]
    fields = _ledger(items, [(piece, ["IM2", "EV2"])], "Search the notes")

    def search():
        tree = claims.load(band.scene.project)
        handle = steps.handles(tree)[("", _row_id(tree, "", piece))]
        band.scene.shell(f": frame-loop carries {handle}", call="search-1")
        band.scene.write("notes.py", "notes = []\nsearches = {}\n")
        band.scene.shell(f": frame-loop done {handle}", call="search-2")

    return {
        **first,
        "actions": {
            **first["actions"],
            "lays the search request out": lambda: band.propose({"title": fields["title"]}, "s1"),
            "proposes the search plan": lambda: band.propose(fields, "s2"),
            "changes the search and declares its piece done": search,
        },
    }


def _looked(rows, **found):
    """A review's whole answer: yes for each of so many rows, and what each lens asked says, a pair or none."""
    yes = {"lines": [1], "sentence": "The line changes the work.", "verdict": "yes"}
    held = {name: dict(zip(("lines", "sentence"), said or ([], ""))) for name, said in found.items()}
    return {
        "structured_output": {"items": {f"I{n}": yes for n in range(1, rows + 1)}, "lenses": held},
        "usage": {"input_tokens": 100, "output_tokens": 10},
        "total_cost_usd": 0.01,
    }


def _lens_found(band):
    """The storyboards' plan with two lenses ticked: both find nothing in the first piece, one finds something in the
    second."""
    found = (_looked(3, security=None, failures=None), _looked(2, security=None, failures=([15], SAME_NAME)))
    return _two_tasks(band, reviews=found, lenses=("security", "failures"))


JOURNEYS = {
    "a-first-plan": _first_plan,
    "the-groups": _groups,
    "your-words-left-out": _own_words,
    "your-words-a-task": _own_words,
    "the-check-was-off": _two_tasks,
    "some-passed": lambda band: _two_tasks(band, missing=(PARTS[1][0],)),
    "a-command-failed": lambda band: _two_tasks(band, failing=True),
    "work-not-declared": _two_tasks,
    "a-step-not-reviewed": lambda band: _two_tasks(band, reviews=("yes", {"exit": 1}, {"exit": 1})),
    "a-lens-found": _lens_found,
    "a-plan-finished": _finished_plan,
}


def pending(name):
    """Whether a storyboard waits for the calls that turn it: it says so in a note, and fails until they land."""
    return any(line.startswith("# pending") for line in (HERE / f"{name}.txt").read_text("utf-8").splitlines())


def walk(test, name):
    """A journey walked through the real hooks and command line: the band's record, frame by frame, and its faults.
    A turn stays open through the person's commands and the session's steps, and ends before their next prompt or
    key, at the band at rest, before a check of what the session was told, and at the story's end."""
    scene = Scene(test)
    scene.session = SESSION  # the session the band and the hooks share
    kept = models.root() / models.FILE  # one file for the whole home: each journey begins with none, and leaves none
    kept.unlink(missing_ok=True)
    test.addCleanup(kept.unlink, missing_ok=True)
    band = Band(scene)
    journey = JOURNEYS[name](band)
    scene.fakes(claude=journey.get("claude", {}))
    actions = journey["actions"]
    band.frame({"kind": "start", "text": ""})
    band.start()
    band.files()
    steps = [{**step, "setup": True} for step in parsed(journey.get("setup", ""))]
    steps += parsed((HERE / f"{name}.txt").read_text("utf-8"))
    turn = False
    line = False  # the line under a row, opened by enter, takes the next words typed as their change
    checked = []

    def end():
        nonlocal turn
        if turn:
            band.stop()
            band.files()
            turn = False

    for step in steps:
        kind, text = step["kind"], step["text"]
        if kind == "you see":
            band.frames[-1].setdefault("see", []).append(step)
            continue
        if kind == "at rest":
            end()
            band.frames[-1].setdefault("see", []).append(step)
            continue
        action = actions.get(text) if kind == "the session" else None
        if kind == "the session" and action is None:
            raise ValueError(f"no such step of the session's in {name}: {text}")
        if isinstance(action, Check) and action.kit:  # the band's own text, held by the kit: the turn goes on
            band.frames[-1].setdefault("see", []).append({**step, "owner": "told"})
            continue
        if isinstance(action, Check):
            end()
            fault = action.test()
            checked += [f"frame {len(band.frames) - 1} (the session {text}): {fault}"] if fault else []
            continue
        command = kind == "you type" and text.startswith("/frame-loop")
        if (kind == "you type" and not command and not line) or (kind == "you press" and text == "o"):
            end()
        band.frame(step)
        if step.get("setup"):
            band.frames[-1]["setup"] = True
        if command:
            band.command(text.split(" ", 1)[1] if " " in text else "")
        elif kind == "you type" and not line:
            band.prompt(text)
            turn = True
        elif kind == "you press" and text == "o":
            turn = band.approve() is not None
            line = False
        elif kind == "you press":  # a key of the picker's own: nothing asked of the command line
            if text not in KEYS_PRESSED:
                raise ValueError(f"no such key in a journey yet: {text}")
            line = text == "enter"
        elif kind == "you type" and line:  # their change, in the line under the row
            band.changed(text)
            turn, line = True, False
        else:
            if not turn:
                raise ValueError(f"the session acts only in a turn: {text}")
            action()
        band.files()
    end()
    band.faults = [*held(band), *ruled(band), *checked]  # each step's owner named, so every caller makes one record
    return band


def matches(said, text):
    """Whether what the tool showed is what a storyboard's step says: word for word, a name in braces standing for
    any words, the spaces at each line's end and every blank line left out."""
    return re.fullmatch(pattern_of(_trimmed(said)), _trimmed(text), re.S) is not None


def pattern_of(said):
    """A step's words as a pattern: a name in braces stands for any words, and one that ends «where any» for any
    words or none, with the « · » before it."""
    found = ""
    for piece in re.split(r"(\{[^{}]+\})", said):
        if piece.startswith("{") and piece.endswith("where any}") and found.endswith(re.escape(SEP_SHOWN)):
            found = found[: -len(re.escape(SEP_SHOWN))] + f"(?:{re.escape(SEP_SHOWN)}.+?)?"
        else:
            found += ".+?" if piece.startswith("{") else re.escape(piece)
    return found


def _trimmed(text):
    """A text as a storyboard holds it: each line without the spaces at its end, and no blank line."""
    return "\n".join(line.rstrip() for line in text.split("\n") if line.strip())


def held(band):
    """What the hooks showed the person, held to the storyboard frame by frame: each text of theirs is a `you see` of
    its frame, which the record then names as theirs; every other `you see` and `at rest` is the band's, for the kit
    to hold. The faults, each a line."""
    faults = []
    for n, frame in enumerate(band.frames):
        if frame.get("setup"):
            continue
        sees = [step for step in frame.get("see", []) if step["kind"] == "you see"]
        for step in sees:
            if step["text"] == NOTHING_NEW:
                step["owner"] = "nothing"  # no hook shows a thing, as each text of theirs must be a step; the kit
                # holds the band as it was
        for saw in frame["saw"]:
            found = next((step for step in sees if not step.get("owner") and matches(step["text"], saw["text"])), None)
            if found is None:
                where = f"frame {n} ({frame['step']['text'] or 'start'})"
                faults.append(f"{where}: {saw['from']} showed what no step says:\n{saw['text']}")
            else:
                found["owner"] = "hooks"
        for step in frame.get("see", []):
            step.setdefault("owner", "band")
    return faults


SEP_SHOWN = " · "  # what parts a line the tool shows
NOTHING_NEW = "nothing new"  # a step that says the tool shows the person nothing of the turn
ZERO = re.compile(r"^\s*(?:frame-loop · )?0\b")  # a line that leads with a count of nothing


def ruled(band):
    """The rules that hold over every frame of every journey, read from the storyboard's own lines, which both halves
    hold to what the tool shows: no zero leads a line, and a turn the session only talked in sends nothing back. The
    faults, each a line."""
    faults = []
    for n, frame in enumerate(band.frames):
        for step in frame.get("see", []):
            faults += [
                f"frame {n}: a zero leads a line: {line}" for line in step["text"].split("\n") if ZERO.match(line)
            ]
        if frame.get("setup"):
            continue
        if "sent back" in frame and frame["step"]["kind"] != "the session":
            faults.append(f"frame {n} ({frame['step']['text']}): a turn of talk was sent back: {frame['sent back']}")
    return faults


# The count of what the journeys show: every sentence of words.TOLD but those only the models and a maintainer read,
# and the band's fixed words; each shown where a line a storyboard holds to the screen makes it, or told where the walk
# gave it to the session. A template that is nearly all slot counts only where a storyboard names it, `# shows: NAME`.
UNSHOWN = HERE / "unshown.txt"
SKIPPED = ("To the models", "For a maintainer")
SLOT = re.compile(r"\{[^{}]*\}")
SHOWS = re.compile(r"^# shows: (.+)$", re.M)


def sentences():
    """Every sentence the tool can show a person or tell a session, as (name, text, pattern, only named, the band's): a
    words.py template by its constant's name, a fixed word of the band by its own text, set on one line."""
    names = {}
    for name, value in vars(words).items():
        if name.isupper() and isinstance(value, str):
            names.setdefault(value, name)
    found = []
    for heading, said in words.TOLD:
        if heading.startswith(SKIPPED):
            continue
        for template in said:
            fixed = sum(c.isalpha() for c in SLOT.sub("", template)) + 3 * len(
                re.findall(r"\{(?:" + "|".join(COUNTS) + r")\}", template)
            )
            found.append((names.get(template, template), template, _made(template), fixed < 4, False))
    for text in told_band():
        bounded = rf"(?<!\w){re.escape(text)}(?!\w)" if text[:1].isalnum() else re.escape(text)
        found.append((re.sub(r"\n+", " ", text), text, re.compile(bounded), sum(c.isalpha() for c in text) < 4, True))
    return found


def shown(bands):
    """By the name of each sentence, whether a journey shows it to the person, tells it to the session, or neither:
    `person`, `session` or None. Only a journey off pending counts, since only its lines are held."""
    person, session, named = [], [], set()
    for name, band in bands.items():
        if pending(name):
            continue
        named |= {
            each.strip()
            for line in SHOWS.findall((HERE / f"{name}.txt").read_text("utf-8"))
            for each in line.split(",")
        }
        for frame in band.frames:
            for step in frame.get("see", []):
                person += [line.strip() for line in step["text"].split("\n") if line.strip()]
        session += band.told
    seen = {"person": _pieces(person), "session": _pieces(session)}
    found = {}
    for name, _, pattern, only_named, band in sentences():
        found[name] = None
        if name in named:
            found[name] = "person"
            continue
        if only_named:
            continue
        for whom in ("person",) if band else ("person", "session"):  # the band's words: of a line the person sees
            if any(pattern.search(each) if band else pattern.fullmatch(each) for each in seen[whom] if each):
                found[name] = whom
                break
    return found


COUNTS = ("n", "k", "m", "passed", "total", "calls")  # the slots that hold a count, digits alone
ROW = re.compile(r"^\s*\S (\S[^·]*?)\s{2,}(\S.*)$")  # a row of the block: its mark, its state, then its words


def _made(template):
    """A template of words.py as the lines it makes: a count is digits, and any other slot anything but the separator
    of a turn's line and the characters no line of the tool's holds."""
    slot = f"(?:(?!{re.escape(words.SEP)})[^{words.UNSHOWN}])*"
    pieces = re.split(r"(\{[a-z]+\})", template)
    return re.compile(
        "".join(r"\d+" if p[1:-1] in COUNTS else slot if p.startswith("{") else re.escape(p) for p in pieces)
    )


def _pieces(texts):
    """Each line of the texts, each piece of it between the separators the tool's lines are joined by, and each
    sentence of a piece."""
    found = set()
    for text in texts:
        for line in text.split("\n"):
            for piece in [line, *line.split(SEP_SHOWN)]:
                found |= {piece.strip(), *(each.strip() for each in re.split(r"(?<=[.?:])\s+(?=[A-Z0-9])", piece))}
                row = ROW.match(piece)  # a block's row: its state, and what it says after it
                if row:
                    found |= {row.group(1).strip(), row.group(2).strip()}
    return found


def debts():
    """The sentences no journey shows yet, as the debts file keeps them: by name, the journey that will show each."""
    held = {}
    for line in UNSHOWN.read_text("utf-8").splitlines() if UNSHOWN.exists() else []:
        if line.strip() and not line.startswith("#"):
            name, _, journey = line.rpartition(" · ")
            held[name] = journey
    return held


def address_holds(address):
    """Whether a debt's address is one: `unassigned`, a journey of JOURNEYS, a class of a Python test module as
    `test_faults.StandAsideTests`, or a test of the band's by its file and title, as `view.spec.ts › its title`."""
    if address == "unassigned" or address in JOURNEYS:
        return True
    tests = HERE.parent
    if " › " in address:
        file, title = address.split(" › ", 1)
        path = next((each for each in (tests / "node" / file, tests / file) if each.is_file()), None)
        heads = re.compile(r"^test\((['`])" + re.escape(title) + r"\1", re.M)
        return path is not None and heads.search(path.read_text("utf-8")) is not None
    module, _, name = address.partition(".")
    path = tests / f"{module}.py"
    return path.is_file() and re.search(rf"^class {re.escape(name)}\b", path.read_text("utf-8"), re.M) is not None


def debts_text(found, kept):
    """The debts file made again: each sentence no journey shows, with the journey kept for it, else `unassigned`."""
    lines = [
        "# Every sentence of docs/told.md no journey shows yet, with its address: the journey that will show it,",
        "# or a named test that draws it. Before the test in vivo no sentence a person reads is unassigned; one",
        "# only a session or a command line reads may stay owed until after it.",
        "# `python3 tests/journey.py --unshown` makes it again, keeping each address.",
    ]
    lines += [f"{name} · {kept.get(name, 'unassigned')}" for name, whom in found.items() if whom is None]
    return "\n".join(lines) + "\n"


def record(bands):
    """The record as a module the kit loads: each journey's frames, its steps, and what the band is answered; a
    journey still pending is marked so, with the faults the hooks' half found, for the kit to hold it to fail."""
    body = {
        name: {"pending": pending(name), "faults": band.faults if pending(name) else [], "frames": band.frames}
        for name, band in bands.items()
    }
    text = json.dumps(body, ensure_ascii=False, indent=1, sort_keys=True)
    return (
        "// Made by tests/journey.py from the real hooks and command line: `python3 tests/journey.py --write`.\n"
        "// Never edited by hand; tests/test_journeys.py holds it to what the code makes now.\n"
        f"export const JOURNEYS: Record<string, any> = {text}\n"
    )


class _Quiet(unittest.TestCase):
    def runTest(self):  # a host for Scene's cleanups when run by hand
        pass


def _shown(band):
    for frame in band.frames:
        step = frame["step"]
        if step["kind"] != "start":
            print(f"{step['kind']:<14}{step['text']}")
        for call in frame["calls"]:
            if call["verb"] == "switch":
                print(f"{'  (said)':<14}{json.loads(call['answer']['stdout']).get('said')}")
        for saw in frame["saw"]:
            print(f"{'  (' + saw['from'] + ')':<14}" + saw["text"].replace("\n", "\n" + " " * 14))


if __name__ == "__main__":
    case = _Quiet()
    try:
        if sys.argv[1:] == ["--unshown"]:
            UNSHOWN.write_text(debts_text(shown({name: walk(case, name) for name in JOURNEYS}), debts()), "utf-8")
            print(f"wrote {UNSHOWN.relative_to(ROOT)}")
        elif sys.argv[1:] == ["--write"]:
            bands = {name: walk(case, name) for name in JOURNEYS}
            faults = [fault for name, band in bands.items() if not pending(name) for fault in band.faults]
            if faults:
                sys.exit("\n\n".join(faults))
            RECORDS.write_text(record(bands), "utf-8")
            print(f"wrote {RECORDS.relative_to(ROOT)}")
        else:
            shown = walk(case, sys.argv[1])
            _shown(shown)
            print("\n\n".join(["", *shown.faults]) if shown.faults else "\nno fault")
    finally:
        case.doCleanups()
