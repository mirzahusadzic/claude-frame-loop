"""A plan of steps for a test of their review: tasks the person declared, the steps that serve them, each step's rows
and its command, approved and with the check on, and a step's work done and declared through the real hooks. The
stand-in `claude` (tests/bin) gives each review its answers."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import contextlib
import json
from unittest import mock

from scene import Scene, by_command, by_paths, declared, entry, lay, on_item, shown

from frameloop import claims, hooks, ledger, machine, proposal

ONE, TWO = "Notes stay in order.", "Notes are found by a word."  # the person's tasks
SORTED, LISTED = "A new note goes after the last one.", "Every note is listed once."  # the rows of the step KEEPS
KEEPS, FINDS = "Notes keep their order as they come.", "A search gives each note that holds a word."
HITS = "A word gives the notes that hold it."  # the row of the step FINDS
PLAN = [(KEEPS, {SORTED: "T1", LISTED: "T1"}), (FINDS, {HITS: "T2"})]
FILES = {KEEPS: "keep.py", FINDS: "find.py"}


RULE = "The kept notes stay as they are."  # the words of a path rule, where a plan has one


def planned(test, steps=PLAN, tasks=(ONE, TWO), on=True, command="true", rule=(), files=None):
    """A scene with a plan approved: each task, each step with its rows, each resting on the task named, and a
    command of its own, but where `command` is None; and a path rule over the paths of `rule`, where any. `files`, by
    path, are there before the plan."""
    scene = Scene(test)
    for path, text in {"README.md": "A list of notes.\n", **(files or {})}.items():
        scene.write(path, text)
    approve_plan(scene, steps, tasks, command, rule)
    machine.set_switch(scene.where, on)
    scene.fakes(claude={"reviews": ["yes"]})
    scene.hook("UserPromptSubmit", prompt="Made up.")
    return scene


def approve_plan(scene, steps=PLAN, tasks=(ONE, TWO), command="true", rule=(), finished=(), lead=""):
    """The plan of `planned` kept and approved in a scene, as a plan of its own; each plan of `finished`, by its id,
    leaves the frame with that approval. Beside a plan still in the frame, each id of its own begins with `lead`."""
    items = [declared(f"{lead}T{n}", said) for n, said in enumerate(tasks, 1)]
    items += [entry(f"{lead}U", RULE, by_paths(RULE, rule))] if rule else []
    order = []
    for n, (said, rows) in enumerate(steps, 1):
        on = [on_item(lead + task) for task in rows.values()]
        mine = [entry(f"{lead}R{n}{m}", row, rests=[on[m - 1]]) for m, row in enumerate(rows, 1)]
        if command is not None:
            check = by_command("Run them.", command)
            mine.append(entry(f"{lead}C{n}", f"The tests of step {lead}{n} pass.", check, on[:1]))
        items += mine
        order.append((said, [each["id"] for each in mine]))
    plan = ledger.proposal_of(lay(items, order))
    ident, path = proposal.keep(scene.where, plan)
    scene.ticked(ident, range(len(plan["items"])), proposal.shown(path.read_bytes()), finished=finished)


def answers(scene, *said):
    """What the stand-in answers from the next review on, call after call, the last one for every call after it."""
    made = len(scene.calls())
    (scene.outside / "fake_claude.json").write_text(json.dumps({"reviews": [*(["yes"] * made), *said]}), "utf-8")


def row(verdict, sentence="The line changes the work."):
    return {"lines": [1], "sentence": sentence, "verdict": verdict}


def told(*rows, tokens=110):
    """A review's whole answer, a (verdict, sentence) a row, in the rows' order."""
    held = {f"I{n}": row(*each) for n, each in enumerate(rows, 1)}
    usage = {"input_tokens": tokens - 10, "output_tokens": 10}
    return {"structured_output": {"items": held}, "usage": usage, "total_cost_usd": 0.01}


def asked(scene):
    """The rows each review asked about, by their words, a list a call."""
    return [[each["item"] for each in json.loads(call["stdin"])["items"]] for call in scene.calls()]


@contextlib.contextmanager
def locked_out():
    """Another turn's end holds the reviews' lock, so no review can be made meanwhile."""
    waited = machine.waited

    def held(where, name, *rest):
        if name == machine.READING_LOCK:
            raise machine.Locked
        return waited(where, name, *rest)

    with mock.patch.object(machine, "waited", held):
        yield


def work(scene, said, text):
    """The step's work: its file written while it is carried, and the step declared done."""
    scene.declare("", said)
    scene.write(FILES.get(said, "more.py"), text)
    scene.done(said)


def ends(scene, **event):
    """The turn's end hook alone: what it answered, and what the person is shown of it."""
    out = scene.hook("Stop", **{"stop_hook_active": False, **event})
    return out, shown(out)


def states(scene):
    """Each row of the frame, by its words, as it stands now."""
    seen = hooks.see(scene.project)
    return {
        each["words"]: seen.shown[(place, claims.row_id(place, each))].tension
        for place, frame in seen.tree.frames.items()
        for each in frame["claims"]
    }


def session_told(scene):
    """What the session is told at its next prompt."""
    out = scene.hook("UserPromptSubmit", prompt="Made up.")
    return out.get("hookSpecificOutput", {}).get("additionalContext", "")
