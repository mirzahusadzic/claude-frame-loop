"""`amend`: the check of one row of an approved plan, or of several, changed to a command. What a change may name, how
the check it takes the place of stands, and the plan rebuilt by code around the changes, for the person to approve."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import approval, claims, ledger, machine, piece, proposal, review, steps, words, work

CHANGES = "changes"  # all an amend holds once mended (`mends.amended`): no title, words, id or ledger
FIELDS = ("target", "command", "reason")  # what each change sends
NOW = "now"  # and, where a command checks the row, that command, whole
ENDS = "ends_review"  # or, where a review reads the row, true: the change ends it, and nothing else says so


class Open(NamedTuple):
    """The checks an amend may change as the frame stands, each by its handle, and what the person ticked there."""

    root: Optional[dict]
    checks: dict
    ticks: frozenset


def allowed(project: Path) -> Open:
    """Each check of an open row of a plan approved here, that the person ticked and did not close."""
    tree = claims.load(project)
    root = tree.frames.get("")
    filed = approval.read(machine.folder(project))
    if root is None:
        return Open(None, {}, frozenset())
    apart = approval.unnamed(root, filed.ticks, filed.sets) if filed.fault is None else claims.plans(root)

    def theirs(check: steps.Check) -> bool:
        if check.row["state"] != "open" or claims.plan_of(check.row) in apart:
            return False
        if check.hold is not None:
            return claims.hold_tick("", check.hold) in filed.ticks
        closed = claims.part_tick("", check.row, check.words) in filed.ticks
        return not closed and approval.claim_is_persons(filed.ticks, "", root, check.row)

    checks = {handle: check for handle, check in steps.check_handles(tree).items() if theirs(check)}
    return Open(root, checks, frozenset(filed.ticks))


def named(there: Open, change) -> Optional[str]:
    """The handle of the one check a change names, by that handle or by its row's own words, whole. None where it names
    none, or where two checks have those words, whatever else the change holds: which it means is never guessed."""
    said = change["target"]
    if said in there.checks:
        return said
    fits = [handle for handle, check in there.checks.items() if check.words == said]
    return fits[0] if len(fits) == 1 else None


def words_of(there: Open, change: dict) -> str:
    """The words of the row a change names, or what it names where that is no check here, for what is told of it."""
    said = change.get("target")
    handle = named(there, change) if isinstance(said, str) else None
    return str(said) if handle is None else there.checks[handle].words


def faults(project: Path, held, alone: bool = False) -> list[str]:
    """Each fault of an amend, every one found on its own and told in one answer: of its form, of the check it names,
    and of what it says of that check: the command that stands there, or that the review of the row ends. A command
    meant for a check at fault, sent to a row a review reads, is so told before any picker, and ends no review. No
    other project's rows or plans are told. Sent as one change, `alone`, its fields are named by themselves."""
    found: list[str] = []

    def hold(test, *given) -> None:
        try:
            test(*given)
        except claims.Unformed as unformed:
            found.append(words.unformed(unformed))

    hold(claims.keys_of, held, words.PROPOSAL_ITSELF, (CHANGES,))
    if found:
        return found
    changes = held[CHANGES]
    if not isinstance(changes, list) or not changes:
        return [words.unformed(claims.Unformed(CHANGES, "claims", changes))]
    there, before = allowed(project), []
    for n, change in enumerate(changes):
        at = "" if alone else f"{CHANGES}[{n}]"
        hold(claims.keys_of, change, at or words.PROPOSAL_ITSELF, FIELDS, (NOW, ENDS))
        if not isinstance(change, dict):
            continue
        field = {name: f"{at}.{name}" if at else name for name in (*FIELDS, NOW, ENDS)}
        for name in ("target", "command", "reason", NOW):
            if name in change:
                hold(claims.reason_line if name == "reason" else claims.one_line, change[name], field[name])
        if not claims.shows(change.get("target")) or not change["target"].strip():
            continue
        handle = named(there, change)
        if handle is None:
            hold(claims.need, False, field["target"], "amend-target", change["target"])
            continue
        check = there.checks[handle]
        first = there.checks[before[0]] if before else check
        same = claims.plan_of(check.row) == claims.plan_of(first.row)
        hold(claims.need, handle not in before, field["target"], "amend-once", check.words)
        hold(claims.need, same, field["target"], "amend-plan", check.words)
        if check.hold is None:
            hold(claims.need, change.get(ENDS) is True, field[ENDS], "amend-ends", change.get(ENDS))
            hold(claims.need, NOW not in change, field[NOW], "amend-no-now", change.get(NOW))
        else:
            hold(claims.need, change.get(ENDS, False) is False, field[ENDS], "amend-no-ends", change.get(ENDS))
            hold(claims.need, change.get(NOW) == check.command, field[NOW], "amend-now", change.get(NOW))
            hold(claims.need, change.get("command") != check.command, field["command"], "amend-other", check.command)
        before.append(handle)
    return found or _unbound(project, there, changes, "" if alone else f"{CHANGES}[0].")


def _unbound(project: Path, there: Open, changes: list, at: str) -> list[str]:
    """Why an amend whose changes are each in their form cannot be built all the same: its plan's proposal is no longer
    kept, or an id near the longest cannot take the mark of a change, which is never cut."""
    checks = [there.checks[named(there, change)] for change in changes]
    if _approved(project, there, checks) is None:
        return [words.PROPOSAL_FAULT.format(reason=words.AMEND_UNBOUND.format(field=f"{at}target"))]
    ids = _ids(there, checks, set())
    long = next((new for new in ids.values() if ledger.ID.fullmatch(new) is None), None)
    return [] if long is None else [words.unformed(claims.Unformed(f"{at}target", "ledger-id", long))]


def _approved(project: Path, there: Open, checks: list) -> Optional[dict]:
    """The proposal the plan of these checks was approved from, its ledger that of the whole plan (`approved_of`)."""
    plan = claims.plan_of(checks[0].row)
    return proposal.approved_of(machine.folder(project), there.root, plan, checks[0].ident)


def _ids(there: Open, checks: list, taken: set) -> dict:
    """By the id of each check changed, the new command's: the old one with `.amend` and the next number that is free,
    and for a row the person answered `.asked` before it, by which their answer still stands for what rests on it."""
    taken, found = taken | ledger.ids(there.root), {}
    for check in checks:
        stem = ledger.AMENDED.sub("", check.ident) + (ledger.ANSWERED if check.how == "person" else "")
        new = next(f"{stem}.amend{n}" for n in range(1, len(taken) + 2) if f"{stem}.amend{n}" not in taken)
        taken.add(new)
        found[check.ident] = new
    return found


def built(project: Path, held: dict) -> tuple[dict, dict]:
    """The approved plan with each check named given way: the draft `propose` builds, and what the amend keeps beside
    it. Each check's item becomes a command under a new id that names the one it replaces, each reference to it moved
    to that id, under the plan's own title and request, the reason about the steps the checks stand under."""
    there = allowed(project)
    changes = [(named(there, change), change) for change in held[CHANGES]]
    checks = {there.checks[handle].ident: (handle, there.checks[handle], change) for handle, change in changes}
    approved = _approved(project, there, [check for _, check, _ in checks.values()])
    led, plan = approved[proposal.LEDGER], claims.plan_of(there.checks[changes[0][0]].row)
    ids = _ids(there, [check for _, check, _ in checks.values()], {each["id"] for each in led["items"]})

    def moved(each: dict) -> dict:
        rests = [
            {**ref, "id": ids[ref["id"]]} if ref.get("kind") == "item" and ref.get("id") in ids else ref
            for ref in each["rests"]
        ]
        if each["id"] not in ids:
            return {**each, "rests": rests}
        check = {"how": "command", "words": each["words"], "command": checks[each["id"]][2]["command"]}
        return {**each, "id": ids[each["id"]], "rests": rests, "check": check, ledger.REPLACES: each["id"]}

    about = list(dict.fromkeys(check.row["words"] for _, check, _ in checks.values()))
    reasons = list(dict.fromkeys(change["reason"] for _, _, change in checks.values()))
    draft = {
        "title": approved["title"],
        "items": [moved(each) for each in led["items"]],
        "order": [{**step, "carries": [ids.get(ident, ident) for ident in step["carries"]]} for step in led["order"]],
        "reason": {"words": " ".join(reasons), "about": about[0] if len(about) == 1 else about},
        "asked": led["asked"],
        "laid": led["laid"],
        ledger.LATER: ledger.left(claims.only(there.root, plan).get(claims.FOUND)),
    }
    mark = {
        "base": proposal.amend_base(there.root, plan, there.ticks),
        proposal.CHANGES: [
            {
                "target": handle,
                "replaces": check.ident,
                "by": ids[check.ident],
                "piece": check.row["words"],
                "how": check.how,
                NOW: check.command,
                **stood(project, check),
                "reason": change["reason"],
                "why": words.amend_why(change["reason"]),
                proposal.ASK: words.AMEND_ASKS[check.how],
            }
            for handle, check, change in checks.values()
        ],
    }
    return draft, mark


def stood(project: Path, check: steps.Check) -> dict:
    """What a check gave that a change takes the place of: under `was` as the person reads it before they answer, how it
    stands now first, and under `before` as it is told from then on. Each check it took the place of itself follows."""
    said = _gave(project, check)
    earlier = before(machine.folder(project), claims.plan_of(check.row), check.hold)
    return {
        "was": [words.check_stood("now", check.how, *said, check.command), *earlier],
        "before": [words.check_stood("before", check.how, *said, check.command), *earlier],
    }


def _gave(project: Path, check: steps.Check) -> tuple[Optional[str], Optional[str]]:
    """The last result of a command, or the newest answer a review gave the row with its sentence, whatever the work
    became since; None where it never ran, or no review is kept."""
    where = machine.folder(project)
    plan, chain = claims.plan_of(check.row), work.chain(project, where)
    addresses = [dict(snap.addresses).get(claims.row_id("", check.row)) for snap in reversed(chain.snaps)]
    addresses = [each for each in addresses if each is not None]
    if check.hold is not None:
        last = machine.lasts(where).get(claims.hold_tick("", check.hold))
        held = {piece.checked_at("", check.hold, at) for at in addresses} & piece.kept(chain)
        return (last["result"] if last else "held" if held else None), None
    for at in addresses:
        kept = review.kept(where, plan, at)
        looks = ((kept or {}).get("wider") or {}).get("rows", [])
        rests, asked = {on for each in looks for on in each["on"]}, {each["words"] for each in looks}
        outcome, why = review.said(kept, check.words, rests, check.words in asked)
        if outcome is not None:
            return outcome, why
    return None, None


def before(where: Path, plan: str, hold: Optional[dict]) -> list[str]:
    """What the checks gave that a command an amend put there took the place of, the newest first, each a line: from
    the amend the person approved, so what a review objected to stays in sight once that review ended. None for any
    other check."""
    ident = ((hold or {}).get("ledger") or {}).get("id") or ""
    if ledger.AMENDED.search(ident) is None:
        return []
    given = [(command, change["before"]) for change, command in proposal.changed(where, plan) if change["by"] == ident]
    exact = [each for command, each in given if command == hold["command"]]  # the one approved, not one let go
    return next(iter(exact or [each for _, each in given]), [])


def again(project: Path, held: dict) -> Optional[dict]:
    """An amend kept before as it would be sent now. None where the check of any of its changes is not the very one the
    person was shown: gone, of another plan in the same words, moved to another step, checked in another way, or a
    command replaced since. So no change is ever turned to another check, and none is left out of what they are asked
    without a word: the whole amend goes."""
    items = {each["id"]: each for each in held[proposal.LEDGER]["items"]}
    now = {
        (each.ident, each.row["words"], each.words, each.how, each.command): handle
        for handle, each in allowed(project).checks.items()
        if claims.plan_of(each.row) == held["plan"]
    }
    changes = []
    for change in proposal.changes_of(held):
        item = items[change["by"]]
        handle = now.get((change["replaces"], change["piece"], item["words"], change["how"], change[NOW]))
        if handle is None:
            return None
        says = {ENDS: True} if change[NOW] is None else {NOW: change[NOW]}
        changes.append({"target": handle, "command": item["check"]["command"], "reason": change["reason"], **says})
    return {CHANGES: changes}


def stale(project: Path, held: dict) -> bool:
    """Whether an amend kept before is another now: its plan moved, or a check it changes stands otherwise than the
    person was shown, as where a review answered since."""
    left = again(project, held)
    return left is None or bool(faults(project, left)) or built(project, left)[1] != held[proposal.AMEND]
