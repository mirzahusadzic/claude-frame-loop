"""Scenes and counts for the tests that hold frame-loop to its size: frames built by code, and what one hook event
opens, parses, starts, and asks the stand-ins while it runs."""

from __future__ import annotations

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import subprocess
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import NamedTuple
from unittest import mock

from scene import Scene

from frameloop import claims, host, machine

STEP = {"maker": "code", "lines": ["A worker makes this."]}


class Counts(NamedTuple):
    """What one event did at the boundaries a scale test can count."""

    opened: int
    parsed: int
    processes: int
    claude: int
    gadfly: int


class Measure:
    """Count the files a hook opens and parses, the processes it starts, and the stand-ins it calls while it runs.

    A file is opened once for each successful ``host.open_read``; a path that is tried and absent is not opened. A
    file is parsed once for each ``claims.strict`` that starts. Processes are ``subprocess.Popen`` calls, and the
    stand-ins are counted from the suite's own call log after the event. ``reads`` keeps every logical file read path,
    including a missing one, so a test can say that a finished plan's file was not even looked for.
    """

    def __init__(self, scene: Scene):
        self.scene = scene
        self.opened = 0
        self.parsed = 0
        self.processes = 0
        self.reads: list[str] = []
        self._before = (0, 0)
        self._patches: list = []
        self._lock = threading.Lock()

    def __enter__(self):
        self._before = len(self.scene.calls("claude")), len(self.scene.calls("gadfly"))
        real_read, real_plain, real_strict, real_popen = (
            host.open_read,
            claims.plain_bytes,
            claims.strict,
            subprocess.Popen,
        )

        def opened(*args, **more):
            handle = real_read(*args, **more)
            with self._lock:
                self.opened += 1
            return handle

        def plain(top: Path, path: Path, *args, **more):
            with self._lock:
                self.reads.append(str(path))
            return real_plain(top, path, *args, **more)

        def strict(text: str):
            with self._lock:
                self.parsed += 1
            return real_strict(text)

        def popen(*args, **more):
            with self._lock:
                self.processes += 1
            return real_popen(*args, **more)

        self._patches = [
            mock.patch.object(host, "open_read", side_effect=opened),
            mock.patch.object(claims, "plain_bytes", side_effect=plain),
            mock.patch.object(claims, "strict", side_effect=strict),
            mock.patch.object(subprocess, "Popen", side_effect=popen),
        ]
        for patch in self._patches:
            patch.start()
        return self

    def __exit__(self, *_):
        for patch in reversed(self._patches):
            patch.stop()
        return False

    def counts(self) -> Counts:
        claude = len(self.scene.calls("claude")) - self._before[0]
        gadfly = len(self.scene.calls("gadfly")) - self._before[1]
        return Counts(self.opened, self.parsed, self.processes, claude, gadfly)


@contextmanager
def measured(scene: Scene):
    """The event inside the block, and the counts it made."""
    with Measure(scene) as held:
        yield held


def task_row(plan: str, number: int, task: int) -> dict:
    """A task of the person's, as one of five a plan may hold: no work under it in the event-only scenes."""
    words = f"Task {number}.{task} is done."
    return {
        "words": words,
        "of": words,
        "narrows": None,
        "owner": "parts",
        "step": None,
        "predicts": "fulfilled",
        "state": "open",
        "plan": plan,
        "ledger": {
            "id": f"T{number}_{task}",
            "layer": "user_posture",
            "role": "commitment",
            "provenance": "declared",
            "status": "established",
            "rests": [],
        },
    }


def piece_row(plan: str, number: int, task: int) -> dict:
    """A piece under the task of the same number, with one seen part the turn's end may read."""
    task_words = f"Task {number}.{task} is done."
    words = f"Piece {number}.{task} holds."
    part = {
        "id": f"P{number}_{task}",
        "words": words,
        "layer": "implementation",
        "role": "implementation",
        "provenance": "proposed",
        "status": "proposed",
        "rests": [{"kind": "item", "id": f"T{number}_{task}"}],
        "check": {"how": "seen", "words": words},
    }
    return {
        "words": words,
        "of": task_words,
        "narrows": None,
        "owner": "work",
        "step": STEP,
        "predicts": "fulfilled",
        "state": "open",
        "plan": plan,
        "ledger": {"step": 1, "rests": [{"kind": "item", "id": f"T{number}_{task}"}], "parts": [part]},
    }


def task_frame(plans: int, tasks: int = 5, pieces: bool = False) -> dict:
    """A frame of ``plans`` plans, each with ``tasks`` tasks and, where asked, a piece under each."""
    rows = []
    for number in range(plans):
        plan = f"p{number}"
        for task in range(tasks):
            rows.append(task_row(plan, number, task))
            if pieces:
                rows.append(piece_row(plan, number, task))
    return {"version": claims.PIECES, "place": "", "claims": rows, "holds": [], "found": []}


def make_scene(test, plans: int, tasks: int = 5, pieces: bool = False, on: bool = False) -> Scene:
    """A committed and ticked project with the frame built, and the switch as asked."""
    scene = Scene(test)
    scene.frame(task_frame(plans, tasks, pieces))
    scene.write("README.md")
    scene.commit()
    scene.approve("")
    machine.set_switch(scene.where, on)
    return scene


EVENTS = (
    ("SessionStart", {"source": "startup"}),
    ("UserPromptSubmit", {"prompt": "Made up."}),
    ("PreToolUse", {"tool_name": "Bash", "tool_use_id": "before", "tool_input": {}}),
    ("PostToolUse", {"tool_name": "Bash", "tool_use_id": "before", "tool_input": {}, "tool_response": {}}),
    ("PreToolUse", {"tool_name": "Bash", "tool_use_id": "failed", "tool_input": {}}),
    ("PostToolUseFailure", {"tool_name": "Bash", "tool_use_id": "failed", "tool_input": {}}),
    ("Stop", {"stop_hook_active": False}),
)


def run_events(scene: Scene) -> list[tuple[str, Counts, list[str]]]:
    """Each event of one unchanged turn, and what it did."""
    found = []
    for name, more in EVENTS:
        with measured(scene) as held:
            scene.hook(name, **more)
        found.append((name, held.counts(), held.reads))
    return found


def retired(scene: Scene, count: int) -> list[Path]:
    """Keep ``count`` finished plans beside the frame, and give each file's path."""
    folder = scene.project / claims.FRAME / claims.RETIRED
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for number in range(count):
        path = folder / f"{number:016x}.json"
        path.write_text(
            '{"version": 2, "place": "", "plan": "left-%d", "claims": [], "holds": [], "found": []}\n' % number,
            encoding="utf-8",
        )
        paths.append(path)
    return paths


def history(scene: Scene, count: int) -> list[Path]:
    """Keep one account and one readings file for each of ``count`` plans that left, and give their paths."""
    accounts = scene.where / machine.ACCOUNTS
    readings = scene.where / machine.READINGS_DIR
    paths = []
    for number in range(count):
        plan = f"left-{count}-{number:04d}"
        folder = machine.plan_folder(plan)
        account = accounts / folder / "made-up.json"
        account.parent.mkdir(parents=True, exist_ok=True)
        account.write_text("{}\n", encoding="utf-8")
        reading = readings / f"{folder}.jsonl"
        reading.parent.mkdir(parents=True, exist_ok=True)
        reading.write_text("{}\n", encoding="utf-8")
        paths += [account, reading]
    return paths


def handle_of(scene: Scene, words: str) -> str:
    """The handle of the piece whose words these are."""
    from frameloop import reading

    tree = claims.load(scene.project)
    row = next(each for each in tree.frames[""]["claims"] if each["words"] == words)
    return reading.handles(tree)[("", claims.row_id("", row))]
