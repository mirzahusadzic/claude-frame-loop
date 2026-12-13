"""A short history of the check's outcomes on this machine, for Crossings to read: the newest ROWS readings made now,
each by ids and labels alone, never words of the work, in one file of the machine folder whose bytes the watch keeps,
only while the person sets recoil to keep it. Nothing of frame-loop reads it back, so it moves no outcome."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Optional

from frameloop import claims, machine, watch

NAME = machine.HISTORY  # Crossings reads it by this name and shape: another shape takes another name
VERSION = 1
ROWS = 128  # the readings it keeps, the newest last
HISTORY_BYTES = 1 << 17  # ROWS rows of ids and labels take about 40 KiB: a file past this is none of the hooks'
SOURCE = re.compile(r"[0-9a-f]{32}")  # a run's own folder, by which its reading is read again
LEVELS = ("yes", "no", "unclear")  # the labels every frame asks (reading.LABELS): any other level is kept as null
RECOIL_SETTING = "CLAUDE_RECOIL"  # the person's recoil, which Crossings recalls by too: off is off, nothing kept
KEEPING = ("memory", "ask")  # the values that keep a row, matched exactly; ask adds nothing more here yet


def keeping() -> bool:
    """Whether the person set recoil to keep the history: CLAUDE_RECOIL exactly memory or ask. Unset, empty or any
    other value keeps no row and leaves the rows kept before. The check's own recoil never reads it. This is the only
    reading of the name."""
    return os.environ.get(RECOIL_SETTING) in KEEPING


def row(claim: str, predicted: str, observed: str, task: bool, trials: list, kept: dict) -> Optional[dict]:
    """A reading made now and kept, as one row: the row's id, the run's folder and its records' digest, a task's or
    a part's, what it predicted and what was found, and the levels of its baseline and repeat, null where a trial
    gave none or a level no frame asks. None where the run lies in no folder of its own."""
    source = Path(kept["runs"]).parent.name
    if SOURCE.fullmatch(source) is None:
        return None
    levels = dict(line.split(" ", 1) for line in trials if " " in line)
    return {
        "claim": claim,
        "source": source,
        "records": kept["records"],
        "kind": "task" if task else "part",
        "predicted": predicted,
        "observed": observed,
        "baseline": levels["baseline"] if levels.get("baseline") in LEVELS else None,
        "repeat": levels["repeat"] if levels.get("repeat") in LEVELS else None,
    }


def remember(where: Path, added: Optional[dict]) -> None:
    """The row added to the history, a run read again taking its own row's place, the newest ROWS kept. Under the
    watch's lock, beside what another process added meanwhile; let go where the lock cannot be had, where the file is
    not the hooks' own write, or where it cannot be written, so a reading never turns on it. Nothing at all while
    recoil is not set to keep it (`keeping`)."""
    if added is None or not keeping():
        return

    def write() -> None:  # under the watch's lock: what the file holds now, read again, with this row added
        rows = _rows(where)
        if rows is not None:
            store(where, [*[each for each in rows if each.get("source") != added["source"]][-(ROWS - 1) :], added])

    try:
        watch.kept(where, (NAME,), write, optional=True)
    except (OSError, machine.Linked):
        return


def store(where: Path, rows: list) -> None:
    """The history written whole, as Crossings reads it: its version, the machine folder's name, and its rows."""
    machine.keep_json(where / NAME, {"version": VERSION, "project": where.name, "rows": rows})


def _rows(where: Path) -> Optional[list]:
    """The rows the history holds: none where there is no file yet, and None where it is no plain file, is not the
    hooks' own write, or is of another version or project, so it is never taken on."""
    try:
        raw = machine.mine(where, NAME, HISTORY_BYTES)
        held = claims.strict(raw.decode("utf-8")) if watch.own(where, NAME, raw, strict=True) else None
    except FileNotFoundError:
        return []
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return None
    if not isinstance(held, dict) or held.get("version") != VERSION or held.get("project") != where.name:
        return None
    rows = held.get("rows")
    return [each for each in rows if isinstance(each, dict)] if isinstance(rows, list) else None
