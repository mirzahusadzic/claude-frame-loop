"""A short history of the check's outcomes on this machine, for Crossings to read: the newest ROWS answers of its
reviews, each by ids and labels alone, never words of the work, in one file of the machine folder whose bytes the
watch keeps, only while the person sets recoil to keep it. Nothing of frame-loop reads it back, so it moves no
outcome."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from frameloop import claims, machine, watch

NAME = machine.HISTORY  # Crossings reads it by this name and shape: another shape takes another name
VERSION = 1
ROWS = 128  # the answers it keeps, the newest last
HISTORY_BYTES = 1 << 17  # ROWS rows of ids and labels take about 40 KiB: a file past this is none of the hooks'
RECOIL_SETTING = "CLAUDE_RECOIL"  # the person's recoil, which Crossings recalls by too: off is off, nothing kept
KEEPING = ("memory", "ask")  # the values that keep a row, matched exactly; ask adds nothing more here yet


def keeping() -> bool:
    """Whether the person set recoil to keep the history: CLAUDE_RECOIL exactly memory or ask. Unset, empty or any
    other value keeps no row and leaves the rows kept before. The check's own recoil never reads it. The name
    is read here alone."""
    return os.environ.get(RECOIL_SETTING) in KEEPING


def row(claim: str, outcome: str, records: str) -> dict:
    """One answer of a review as Crossings reads it: the row's id, a source of its own, as Crossings takes a source
    once, the digest of the review's record, and what was answered."""
    return {
        "claim": claim,
        "source": claims.digest("review", records, claim)[:32],
        "records": records,
        "kind": "part",
        "predicted": "fulfilled",
        "observed": outcome,
        "baseline": "yes" if outcome == "rests" else "no",
        "repeat": None,
    }


class _Foreign(Exception):
    """The history is not the hooks' own write, so it is left as it is and recorded as nothing."""


def remember(where: Path, plan: str, given: dict, records: str) -> None:
    """The answers of a review made now added to the history, each by its row's words in `given`, the newest ROWS kept.
    Under the watch's lock, beside what another process added meanwhile; let go where the lock cannot be had, where
    the file is not the hooks' own write, or where it cannot be written, so a verdict never turns on it. Nothing at
    all while recoil is not set to keep it (`keeping`)."""
    if not keeping():
        return
    added = [row(claims.claim_id("", said, plan), outcome, records) for said, outcome in given.items()]

    def write() -> None:  # under the watch's lock: what the file holds now, read again, with these rows added
        rows = _rows(where)
        if rows is None:
            raise _Foreign()
        sources = {each["source"] for each in added}
        store(where, [*(each for each in rows if each.get("source") not in sources), *added][-ROWS:])

    try:
        watch.kept(where, (NAME,), write, optional=True)
    except (OSError, machine.Linked, _Foreign):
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
