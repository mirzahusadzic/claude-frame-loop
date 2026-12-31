"""What a plan's work added beyond what the person approved of that plan, apart from whether each of its tasks is
done: once every step of it stands, one call of its own asks a reviewer for it, beside the plan's approved words. It
asks for nothing the person did not say yes to, and what it finds is kept in the records alone."""

from __future__ import annotations

from typing import NamedTuple, Optional

from frameloop import approval, claims, hooks, words


class Row(NamedTuple):
    """One thing of a plan the person said yes to: its words, the step it belongs to by its claim id, None for a task,
    and the command that shows it, None where none does."""

    words: str
    step: Optional[str]
    command: Optional[str] = None


def approved(seen: hooks.Seen, plan: str) -> list[Row]:
    """What the person approved of one plan, as it stands now: each task, step and row of it, an agreed extra and a
    row a command checks as much as any other, and one they closed as it stands. Only what allows something counts. A
    risk they took says that they know of it and what was found says what is, so neither asks for any of it, nor does
    a path rule, which keeps things as they are. What was left for later stands among what was found. A row taken out
    of the plan is in the frame no more, a row another hand wrote or changed there bears no tick of theirs, and
    another plan's rows are none of this one's."""
    frame, found = seen.tree.frames[""], []
    mine = [row for row in frame["claims"] if claims.plan_of(row) == plan]
    steps = {row["words"]: claims.row_id("", row) for row in mine if claims.piece_of(frame, row) == row["words"]}
    for row in mine:
        if row.get("ground") == words.RISK_TAKEN or not approval.claim_is_persons(seen.ticks, "", frame, row):
            continue
        step = steps.get(claims.piece_of(frame, row))
        parts = (row.get("ledger") or {}).get("parts") or []
        found += [Row(row["words"], step), *(Row(part["words"], step) for part in parts if not _risk(part))]
    for hold in frame["holds"]:
        if claims.plan_of(hold) == plan and "command" in hold and approval.hold_is_persons(seen.ticks, "", hold):
            step = hold["piece"] if "piece" in hold else hold["contract"]["provider"]
            found.append(Row(hold["words"], steps.get(step), hold["command"]))
    return found


def _risk(part: dict) -> bool:
    return part.get("role") == "unknown" and part.get("check") is None
