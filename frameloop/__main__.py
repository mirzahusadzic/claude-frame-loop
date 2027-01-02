"""frame-loop's command line. `propose` keeps the agent's proposal; `approve` and `switch` are the person's own hand,
which the band calls, and refuse to run inside a hook; `show` gives a kept proposal as the picker shows it; `look` is
the band's look, which puts the person's word back where another hand changed it; `status` shows where things stand;
`where` names the machine folder, for the band to read its files in. Each answers the band in JSON, with its one
sentence under "said", but `where`, whose folder is no sentence.

    python3 -m frameloop propose <file>
    python3 -m frameloop approve <proposal id or path> --ticked 0,2,3 --shown <digest> [--lenses scope,security]
    python3 -m frameloop show <proposal id or path>
    python3 -m frameloop switch on|off [--given <seconds>]
    python3 -m frameloop filters on|off [--given <seconds>]
    python3 -m frameloop again [<name>|record yes [--given <seconds>]]
    python3 -m frameloop reviewer [<lens>] [scope|session|<model> [<effort>] [once] [reads <tokens>]
        [writes <tokens>] [usd <dollars>] [--given <seconds>]]
    python3 -m frameloop status
    python3 -m frameloop where
    python3 -m frameloop look [--session <session id> --waiting <proposal ids> [--refused <ids>]] < <their word>
    python3 -m frameloop line <session id>
    python3 -m frameloop contract check|canon <frame file>
"""

from __future__ import annotations

import contextlib
import json
import math
import os
import re
import sys
import time
from functools import partial
from pathlib import Path
from typing import Optional

from frameloop import (
    amends,
    approval,
    claims,
    hooks,
    host,
    ledger,
    lens,
    limits,
    machine,
    mends,
    models,
    once,
    piece,
    proposal,
    recipes,
    router,
    settle,
    steps,
    unfinished,
    watch,
    words,
    work,
)

# What the settings pane offers a lens's own reviewer to be held to, beside no limit: by the name the verb takes, what
# it is of (words.LIMITS), and the amounts.
OFFERS = {
    "reads": ("in", (16_000, 32_000, 64_000, 128_000)),
    "writes": ("out", (8_000, 16_000, 32_000, 64_000)),
    "usd": ("money", (0.5, 1, 2, 5, 10, 20)),
}
HAND_SECONDS = 1.0  # how long the person's answer waits at a terminal before it is tried again
RUN_COUNTS = ("tokens", "calls")  # what a run under `now` counts of its spend


def main(argv: list[str]) -> int:
    host.utf8(sys.stdout)
    try:
        return _main(argv)
    except work.Filters:
        if argv[:1] == ["status"]:
            print(words.FILTERS_UNTRUSTED)
        else:
            _answer({"said": words.FILTERS_UNTRUSTED}, 1)
        return 1
    except Exception as error:
        git = isinstance(error, work.GitFailed)
        said = words.git_failed(str(error)) if git else words.broke(error, "command")
        if argv[:1] == ["status"]:
            print(said)
        else:  # an OK's writer may have written before it broke, which `approved` looks up; git is asked before a write
            _answer({"said": said, "broke": True} if argv[:1] == ["approve"] and not git else {"said": said}, 1)
        return 1


def _main(argv: list[str]) -> int:
    if argv[:1] == ["propose"] and (len(argv) == 2 or argv[2:] == ["--again"]):  # an older band's flag, read as none
        return propose(Path(argv[1]))
    if argv[:1] == ["propose"] and len(argv) == 4 and argv[2] == "--waiting":
        return propose(Path(argv[1]), _ids(argv[3]))
    if argv[:1] == ["amend"] and len(argv) == 2:
        return amend(Path(argv[1]))
    picked = _picked(argv[2:]) if len(argv) >= 2 and argv[0] == "approve" else None
    if picked is not None:
        with watch.no_later(_try(argv[1], picked)):
            return approve(argv[1], *picked[:-1])
    picked = _picked(argv[2:]) if len(argv) >= 2 and argv[0] == "approved" else None
    tried = _try(argv[1], picked) if picked is not None and picked[1] is not None else None
    if tried is not None:
        given = sys.stdin.buffer.read().decode("utf-8", "replace")
        return approved(argv[1], *picked[:3], tried, given)
    given = _given(argv[2:]) if argv[:1] in (["switch"], ["filters"]) and argv[1:2] in (["on"], ["off"]) else None
    if given is not None:
        return (switch if argv[0] == "switch" else filters)(argv[1] == "on", *given)
    if argv == ["reviewer"]:
        return reviewer_named()
    given = _given(argv[3:]) if argv[:2] == ["reviewer", lens.DOCUMENTS] and argv[2:3] in (["on"], ["off"]) else None
    if given is not None:
        return documents(argv[2] == "on", *given)
    picked = _reviewer(argv[1:]) if argv[:1] == ["reviewer"] else None
    if picked is not None:
        return reviewer(*picked)
    if argv == [words.AGAIN["verb"]]:
        project, refused = _project()
        return _answer({"said": refused or hooks.again_told(project)}, 1 if refused else 0)
    given = _given(argv[3:]) if argv[:1] == [words.AGAIN["verb"]] and argv[2:3] == ["yes"] else None
    if given is not None:
        return again(argv[1], *given)
    if argv == ["status"]:
        project, refused = _project()
        print(refused or hooks.frame_told(project))
        return 0
    if argv == ["where"]:
        return where()
    if argv == ["models"]:
        return versions()
    if len(argv) == 2 and argv[0] == "show":
        return show(argv[1])
    if len(argv) == 2 and argv[0] == "line":
        return line(argv[1])
    if len(argv) == 2 and argv[0] == "stop":
        return stop(argv[1])
    if len(argv) == 3 and argv[0] == "drawn":
        return drawn(argv[1], argv[2])
    if len(argv) == 3 and argv[:2] in (["contract", "check"], ["contract", "canon"]):
        return contract(argv[1], Path(argv[2]))
    waits = _waits(argv[1:]) if argv[:1] == ["look"] else None
    if waits is not None:
        return look(sys.stdin.buffer.read().decode("utf-8", "replace"), waits or None)
    print(words.usage())
    return 2


def contract(verb: str, file: Path) -> int:
    """The shared contract on one frame file, wherever it lies, with no project and nothing written: `check` answers
    whether every client takes it, `{"ok", "fault"}` on one line, exiting 1 where not; `canon` prints its canonical
    text, or exits 1 with the reason on stderr where the file holds no JSON or is past the bound, read no further."""
    try:
        with file.open("rb") as held:
            data = held.read(claims.FRAME_BYTES + 1)
    except OSError:
        data = b""
        fault = words.UNREADABLE
    else:
        fault = claims.contract_fault(data)
    if verb == "check":
        print(json.dumps({"ok": fault is None, "fault": fault}, ensure_ascii=False))
        return 0 if fault is None else 1
    try:
        if len(data) > claims.FRAME_BYTES:
            raise ValueError(fault)
        frame = claims.strict(data.decode("utf-8"))
        json.dumps(frame, allow_nan=False)
        out = claims.rewritten(frame).encode("utf-8")
    except (ValueError, RecursionError):  # none, cut, no UTF-8 text or no JSON: a frame in no form has a text still
        print(fault or words.NOT_JSON, file=sys.stderr)
        return 1
    sys.stdout.flush()
    sys.stdout.buffer.write(out)  # its bytes as they are, with no newline turned into another
    sys.stdout.buffer.flush()
    return 0


def propose(file: Path, waiting=()) -> int:
    """Keeps a proposal in its form, on its first send: what the tool can mend it mends and tells, and nothing it could
    keep is sent back. A draft with no kind is the band's draft of a ledger, from which the proposal is built
    (`_laid`). `waiting`, the ids of the proposals the picker holds beside it."""
    project, refused = _project()
    if refused is not None:
        return _answer({"id": None, "path": None, "faults": [], "said": refused}, 1)
    try:
        held = claims.strict(file.read_text("utf-8"))
    except claims.Twice as twice:
        found = [words.proposal_twice(str(twice))]
    except (OSError, ValueError, RecursionError):
        found = [words.proposal_not_json(str(file))]
    else:
        if isinstance(held, dict) and "kind" not in held:
            return _laid(project, held, waiting)
        closing = isinstance(held, dict) and held.get("kind") in (proposal.CLOSE, proposal.TAKE, proposal.SETTLE)
        found = proposal.faults(held) or ([] if closing else _reason(project, held))
        if not found and closing:
            found = [words.NOT_PROPOSED]
        if not found:  # in its form it is a plan sent whole (`proposal.KINDS`), and meets every guard its ledger does
            sent = {**held[proposal.LEDGER], "title": held["title"], "reason": held["reason"]}
            return _laid(project, sent, waiting)
    return _answer({"id": None, "path": None, "faults": found, "said": words.NOT_PROPOSED}, 1)


def _laid(project: Path, draft: dict, waiting=()) -> int:
    """A ledger the session sent through the band, its request less every line no message of the person's holds or an
    approval has finished; with none left the plan is laid out all the same, and the picker asks each of its tasks. A
    plan brought back with a reason is laid out under the request it was approved under (`_approved`).
    The first call for a request keeps nothing and answers with the prompt, whatever it holds, so no plan is built that
    the agent did not sort by it. A request is all they said since the newest approval, so what they add to it before
    the next brings no prompt again, and one a plan was kept under is known by its words too (`ledger.laid_of`), as
    that plan may come back once another was approved. A title alone brings it again however often it is sent, as a long
    session may have lost what an earlier call gave, and a reason with no rows, which sorts none, needs none. Any other
    ledger is held to its form and to the files it names, and the proposal it builds is kept as any proposal is, with
    the ledger in it. A draft with no reason is one no mismatch brought, as a reason of null says.
    A change of approved work is sorted on what was approved and what was sent since, and is known by that text alone
    (`_sorted_on`), so any message since, or another plan approved, brings it anew. `change` beside a title alone names
    the plan, for that text before anything is written."""
    root = claims.load(project).frames.get("")
    change, sent = draft.get("change") or None, draft.get(ledger.SINCE)
    draft = {key: value for key, value in draft.items() if key not in ("change", ledger.SINCE)}
    rows = bool(draft.get("items") or draft.get("order"))
    if change is not None and not rows:  # with a reason too: it closes nothing
        return _change_laid(project, root, change, sent)
    if change is not None and draft.get("reason") is None:  # read as new work, the plan it names would stay as it is
        lacks = words.unformed(claims.Unformed("reason", "keys", None, (("words", "about"), ())))
        return _answer({"id": None, "path": None, "faults": [lacks], "said": words.NOT_PROPOSED}, 1)
    draft, told, faults = mends.reasoned(draft if "reason" in draft else {**draft, "reason": None}, root)
    if faults:  # a name that fits two rows, which one alone is the agent's to say
        return _answer({"id": None, "path": None, "faults": faults, "said": words.NOT_PROPOSED}, 1)
    draft = _fresh(project, draft)
    current = draft.get("reason") is None  # a new plan answers the request since the last approval
    if current and (full := _full(project)):  # a title alone too: nothing is laid out that nobody could approve
        return _answer(full, 1)
    since, shown = (), None
    if current:
        asked = ledger.standing(draft.get("asked"), hooks.prompts(machine.folder(project)))
        known = [claims.digest("laid", watch.request_boundary(machine.folder(project)))]
        known += [ledger.laid_of(asked)] if asked else []
    else:
        plan = _about_plan(root, draft["reason"].get("about") if isinstance(draft["reason"], dict) else None)
        asked, tasks = _approved(project, root, plan) or ("", [])
        known = [ledger.laid_of(asked)]
        rows = rows and plan is not None  # a name of no one plan goes back by the form, before any sieve
        if rows and not _close_draft(draft, root):
            sorted_on = _sorted_on(project, asked, tasks, sent, plan)
            shown, since = sorted_on[0]
            known = [*(ledger.laid_of(each) for each, _ in sorted_on), *([] if any(since) else known)]
    draft = {**draft, "asked": asked, **({ledger.SINCE: list(since)} if any(since) else {})}
    given = draft.get("laid")  # what the band holds of each prompt it gave this session
    met = any(each in known for each in (given if isinstance(given, list) else [given]))
    if not met if rows else draft.get("reason") is None:
        lay = {"lay": words.lay_out(shown or asked), "laid": known[0]}
        return _answer({"id": None, "path": None, "faults": [], **lay, "said": words.LAY_ANSWER}, 0)
    return _answer(*_built(project, {**draft, "laid": ledger.laid_of(asked)}, told=told, waiting=waiting))


def _change_laid(project: Path, root: Optional[dict], change, sent) -> int:
    """The sieve for a change of the plan that holds the row `change` names, before anything is written of it."""
    named, _, faults = mends.reasoned({"reason": {"about": change}}, root)
    about = named["reason"]["about"]
    plan = _about_plan(root, about)
    if faults or plan is None:
        many = faults or ledger.named_plans(root, about)  # its words fit rows of more than one plan, or none
        fault = words.unformed(claims.Unformed("change", "unique" if many else "change", change))
        return _answer({"id": None, "path": None, "faults": [fault], "said": words.NOT_PROPOSED}, 1)
    shown = _sorted_on(project, *(_approved(project, root, plan) or ("", [])), sent, plan)[0][0]
    lay = {"lay": words.lay_out(shown), "laid": ledger.laid_of(shown)}
    return _answer({"id": None, "path": None, "faults": [], **lay, "said": words.LAY_ANSWER}, 0)


def _sorted_on(project: Path, asked: str, tasks: list, sent, plan: str) -> list:
    """What a change of `plan` is sorted on, as the text the agent gets and its messages apart: those sent since that
    plan was last approved, before another one was and after. The newest first, then as each change they typed to this
    very plan in the picker found it, as the text went with that message."""
    held = sent if isinstance(sent, dict) else {}
    marks: dict = {}  # a new plan by the digest it was shown by, which gives it its id
    for its, n in (held.get("approved") or {}).items():
        marks[its[:16]] = max(n, marks.get(its[:16], 0))
    own, other = marks.pop(plan, 0), max(marks.values(), default=0)
    kept = hooks.prompts(machine.folder(project), current=False)
    said = [each for each in held.get("sent") or [] if each["n"] > own and ledger.standing(each["said"], kept)]
    left = max(held.get("n", 0) - own - len(said), 0)
    texts = []
    while True:
        parts = tuple("\n".join(each["said"] for each in said if (each["n"] > other) == late) for late in (False, True))
        if left:
            parts = ("\n".join(filter(None, (words.left_out(left), parts[0]))), parts[1])
        texts.append((words.brought_back(asked, tasks, *parts), parts))
        if not said or said[-1]["on"] != plan or said[-1]["n"] <= other:
            return texts
        said = said[:-1]


def _approved(project: Path, root: Optional[dict], plan: Optional[str]) -> Optional[tuple]:
    """The request a plan was approved under and its tasks as they stand; None where no row of it is the person's."""
    where = machine.folder(project)
    ticks = approval.read(where).ticks & watch.trust(where).ticks
    held = claims.only(root, plan) if root is not None and plan is not None else {"claims": []}
    if not any(approval.claim_is_persons(ticks, "", root, claim) for claim in held["claims"]):
        return None
    tasks = [each["words"] for each in proposal._tasks(held).values() if each["state"] != "rest"]
    return proposal.request_of(where, plan) or "", tasks


def _full(project: Path, plan: Optional[str] = None, seen: Optional[hooks.Seen] = None) -> Optional[dict]:
    """The answer to a plan that would be one more than the root holds open, a new one where `plan` is None; None
    where there is room."""
    names = _one_more(project, {"kind": "piece", **({"plan": plan} if plan is not None else {})}, seen)
    return {"id": None, "path": None, "faults": [], "said": words.third_plan(names, "propose")} if names else None


def _one_more(project: Path, held: dict, seen: Optional[hooks.Seen] = None) -> list[str]:
    """The plans open now where approving this proposal would open one more than a root holds; none for a close or an
    answer about a step, which open none."""
    seen = _beside(project, held, seen)
    return hooks.open_beside(seen, held.get("plan")) if seen is not None else []


def _beside(project: Path, held: dict, seen: Optional[hooks.Seen] = None) -> Optional[hooks.Seen]:
    """The frame and the work as they stand, looked at only where this proposal may open one plan more than a root
    holds: where it opens one at all, and the frame names as many already."""
    named = claims.plans(claims.load(project).frames.get("") or {})
    if len(named) < proposal.OPEN_PLANS or held["kind"] not in ("piece", proposal.TAKE):
        return None
    return seen or hooks.see_anyway(project)


def _fresh(project: Path, draft: dict) -> dict:
    """A plan sent again with items, its reason about a row no plan in the frame holds but a proposal offered: the
    person's no in the picker names such a row, and no mismatch with approved work brought it. It is read as a
    reason of null, a fresh plan, never refused for naming a row the frame does not hold."""
    reason = draft.get("reason")
    if not (draft.get("items") and isinstance(reason, dict) and isinstance(reason.get("about"), str)):
        return draft
    if ledger.named_plans(claims.load(project).frames.get(""), reason["about"]):
        return draft
    offered = {mends.near(said) for said in proposal.offered_words(machine.folder(project))}
    return {**draft, "reason": None} if mends.near(reason["about"]) in offered else draft


def _expanded(project: Path, draft, root: Optional[dict], waiting=()):
    """A short answer set out in full (`ledger.expanded`). Only where one of its ids is another plan's are the plans
    the approval would retire read, as their ids are free to take; else nothing of the state is read for it."""
    if root is None or not ledger.clashes(draft, root):
        return ledger.expanded(draft, root, waiting)
    return ledger.expanded(draft, claims.without(root, set(hooks.finished(hooks.see_anyway(project)))), waiting)


def _built(project: Path, draft: dict, more: Optional[dict] = None, told=(), waiting=()) -> tuple[dict, int]:
    """A ledger whose request stands, mended of its small mistakes, held to its form, and the proposal it builds kept
    as any proposal is, with the ledger in it, and `more` beside it, as an amend keeps its own. What was mended, `told`
    before and here, comes under the answer's sentence. It is held to the plans `waiting` in the picker too, as one of
    them approved first would hold its words."""
    tree = claims.load(project)
    root = tree.frames.get("")
    told = list(told)
    read = (proposal.read(machine.folder(project), ident) for ident in waiting)
    waiting = [each[0] for each in read if each]
    seen = None
    if not more and not _past_bound(draft):  # an amend lays out a ledger that was in its form as the person approved it
        reason = draft.get("reason")
        plan = _about_plan(root, reason.get("about")) if isinstance(reason, dict) else None
        held, done = None, frozenset()
        if plan is not None:
            seen, held = hooks.see_anyway(project), claims.only(root, plan)
            done = hooks.finished_tasks(seen, plan)
        draft, now = mends.mended(project, draft, held, done=done)
        told += now
    draft = _expanded(project, draft, root, waiting)  # a short answer set out in full, its ids free in every other plan
    taken = _waiting_plan(project, draft, root)
    if taken is not None:  # a reason alone naming a task of a plan approved elsewhere: that plan, taken on whole
        if full := _full(project, taken):
            return full, 1
        return _take_laid(project, draft, root, taken, told)
    if _close_draft(draft, root):  # the frame already holds every row the named tasks need
        return _close_laid(project, draft, root, told)
    if _past_bound(draft):  # what would go into the frame is past what a frame is read up to: no form work on it
        why = words.ledger_left_out(words.TOO_LARGE.format(n=claims.FRAME_BYTES))
        return {"id": None, "path": None, "faults": [why], "said": words.NOT_PROPOSED}, 1
    found = ledger.draft_faults(draft)
    if not found:
        reason = draft["reason"]
        if isinstance(reason, dict):  # whether a plan stands as it is is the tool's to tell, never the draft's
            draft = {**draft, "reason": {key: value for key, value in reason.items() if key != "kept"}}
        held = ledger.proposal_of(draft)
        about = held["reason"]["about"] if held["reason"] is not None else None
        if about is not None and len(ledger.named_plans(root, about)) > 1:  # words two plans hold bind neither
            why = words.unformed(claims.Unformed("reason.about", "unique", about))
            return {"id": None, "path": None, "faults": [why], "said": words.NOT_PROPOSED}, 1
        target = _about_plan(root, about) if about is not None else None
        scope = claims.only(root, target) if root is not None and target is not None else root
        seen = seen or hooks.see_anyway(project)
        if target is not None and (full := _full(project, target, seen)):  # one that finished would be open again
            return full, 1
        split = proposal.splits(scope, draft, hooks.too_large(seen))  # a step too large to review: it alone gives way
        if split is not None:  # its rows and its tasks by the ids the frame has, so what stays is told apart
            draft = ledger.adopted(scope, draft)
            held = {**ledger.proposal_of(draft), proposal.SPLIT: split}
            proposal.split_off(scope, split, target)
        held = _plan_at(held, target)
        named = ledger.stranded(scope, draft, held, root, ledger.beside(waiting, target))
        if named is not draft:  # an id of work its plan keeps as approved: named anew, free in every plan, so it stays
            draft, held = named, {**held, **ledger.proposal_of(named)}
        laid = held["reason"] is not None and split is None  # laid out again: the person may keep a task as it stands
        if laid and scope is not None and not ledger.stands(scope, held, held["reason"]["about"]):
            adopted = ledger.adopted(
                scope, draft
            )  # laid out as it stands, in the words the frame holds, its ids unseen
            again = _plan_at(ledger.proposal_of(adopted), target)
            if adopted != draft and ledger.stands(scope, again, held["reason"]["about"]):
                draft, held = adopted, again
        if laid and ledger.stands(scope, held, held["reason"]["about"]):
            held = ledger.proposal_of({**draft, "reason": {**held["reason"], "kept": True}})
            held = _plan_at(held, target)
        # the finished plans the approval would retire, but the one laid out again: their ids and words are free
        finished = hooks.finished(seen)
        gone = set(finished) - {target}
        live = claims.without(scope, gone) if scope is not None else None
        bare = proposal.unserved(project, held, finished) if not more else []
        if (
            bare
        ):  # a task no work would serve: a path rule's or a contract's own, or asked whether to leave it for later
            draft, bare, ruled = ledger.ruled(draft, bare)
            draft, told = ledger.later(draft, bare, scope), told + ruled
            held = {**held, **ledger.proposal_of({**draft, "reason": held["reason"]})}
            told += [words.mended(said, "unserved") for _, said in bare]
        held = {**held, **(more or {})}
        found = proposal.faults(held) or _reason(project, held) or ledger.taken(live, held)
        # never offered where the writer would refuse it, with the finished plans the approval would retire
        found = (
            found
            or ledger.words_once(
                claims.without(root, gone) if root is not None else None,
                held,  # by the item's name, or the step's
                waiting,
            )
            or proposal.left_out(project, held, finished)
        )
    if found:
        return {"id": None, "path": None, "faults": found, "said": words.NOT_PROPOSED}, 1
    kept = _kept_already(machine.folder(project), held) if more else None
    if kept is not None:  # the same amend sent again: the proposal it made, never a second
        said = "\n".join([words.proposed(kept[0]), *told])
        return {"id": kept[0], "path": str(kept[1]), "faults": [], "said": said}, 0
    if not more:  # an amend is asked as one row of its own, and takes out no command
        told += [words.mended(said, "leaves") for said in dict.fromkeys(proposal.left_by(project, held)[1])]
        told += [] if draft["asked"] else [words.NO_REQUEST]
    return _kept(project, held, "\n".join(told), {} if more or not draft["asked"] else {"laid": draft["laid"]})


def amend(file: Path) -> int:
    """Checks of an approved plan, each changed to a command that checks the same row: the plan rebuilt by code from the
    ledger it was approved from, under the request it was approved under (`amends`). Every fault comes back in one
    answer, and nothing is kept while any stands."""
    project, refused = _project()
    if refused is not None:
        return _answer({"id": None, "path": None, "faults": [], "said": refused}, 1)
    try:
        held = claims.strict(file.read_text("utf-8"))
    except claims.Twice as twice:
        return _answer(
            {"id": None, "path": None, "faults": [words.proposal_twice(str(twice))], "said": words.NOT_PROPOSED}, 1
        )
    except (OSError, ValueError, RecursionError):
        found = [words.proposal_not_json(str(file))]
        return _answer({"id": None, "path": None, "faults": found, "said": words.NOT_PROPOSED}, 1)
    held, told, alone = mends.amended(held, partial(amends.words_of, amends.allowed(project)))
    found = amends.faults(project, held, alone)
    if found:
        return _answer({"id": None, "path": None, "faults": found, "said": words.NOT_PROPOSED}, 1)
    return _answer(*_amended(project, held, told))


def _amended(project: Path, held: dict, told: list) -> tuple[dict, int]:
    draft, mark = amends.built(project, held)
    return _built(project, draft, {proposal.AMEND: mark}, told)


def _again(project: Path, ref: str) -> int:
    """A close, an amend or a take-on whose rows moved since, or a plan an id of which another holds now, built again on
    the frame as it stands and answered as `amend` and `propose` answer, with the id it is kept under now, for the
    picker to show again; told as gone where no row a close names, nor a check an amend changes, nor the plan taken on,
    is there any more. Either way nothing is written, so it exits 1. `why` says it of a plan, as its rows look the same
    to the person once it is shown again."""
    where = machine.folder(project)
    found = proposal.read(where, ref)
    held = found[0] if found is not None else {}
    if held.get("kind") in ("piece", proposal.CLOSE):
        name, gone = _now(project, held)
        if gone:
            return _gone(gone, {"written": [], "approved": 0})
        path = str(where / machine.PROPOSALS / f"{name}.json")
        why = {} if held["kind"] == proposal.CLOSE or proposal.AMEND in held else {"why": words.FRAME_MOVED}
        if why and name == held["id"]:  # the frame moved once more meanwhile: the picker holds it as it is
            return _answer({"written": [], "approved": 0, "said": words.FRAME_MOVED}, 1)
        return _answer({"id": name, "path": path, "faults": [], "said": words.proposed(name), **why}, 1)
    root = claims.load(project).frames.get("")
    if root is None or held["plan"] not in claims.plans(root):
        return _gone(words.APPROVE_WHY["amended"], {"written": [], "approved": 0})
    out, _ = _take_laid(project, {"title": held["title"], "reason": held["reason"]}, root, held["plan"], [])
    return _answer(out, 1)


def _gone(why: str, beside: dict) -> int:
    """A proposal that can never be approved now, with why, so the picker lets it go."""
    return _answer({**beside, "gone": why, "said": words.AMEND_STALE}, 1)


def _now(project: Path, held: dict) -> tuple[str, str]:
    """The id a plan, a close or an amend is kept under as things stand: its own, or that of the same built again where
    what it rests on moved. With nothing left of it, no id, and why."""
    if held["kind"] == proposal.CLOSE:
        return _close_now(project, held)
    if proposal.AMEND not in held:
        return _free_now(project, held), ""
    if not amends.stale(project, held):
        return held["id"], ""
    left = amends.again(project, held)
    if left is None or amends.faults(project, left):
        return "", words.APPROVE_WHY["amended"]
    return _amended(project, left, [])[0]["id"] or held["id"], ""  # as it was where the frame takes no plan now


def _free_now(project: Path, held: dict) -> str:
    """The id a plan is kept under as the frame stands: its own, or, where a plan approved since holds an id of it, that
    of the same plan with free ones, one for each. Which plans are finished is read only then, as their ids are free."""
    root = claims.load(project).frames.get("")
    if root is None or ledger.freed(held, root) is None:
        return held["id"]
    again = proposal.freed(project, held, hooks.finished(hooks.see_anyway(project)))
    if again is None:
        return held["id"]
    again = {key: value for key, value in again.items() if key != "id"}
    kept = _kept_already(machine.folder(project), again)
    return kept[0] if kept is not None else _keep(project, again, held["id"])[0]


def _close_now(project: Path, held: dict) -> tuple[str, str]:
    """The id a close is kept under as the frame stands: its own where every row it shows stands as shown, else that of
    the same close built again about the rows still there to close. With none left, no id, and why. A frame that is
    left out says nothing of its rows, so the close stays as it is."""
    root = claims.load(project).frames.get("")
    if root is None:
        return held["id"], ""
    named = proposal.abouts(held["reason"])
    left = proposal.closable(root, named)
    if left == named and proposal.close_stands(root, held):
        return held["id"], ""
    if not left:
        return "", words.APPROVE_WHY["amended"]
    reason = {"words": held["reason"]["words"], "about": left}
    draft = {"title": held["title"], "reason": reason, "asked": "", "laid": None}
    built, found, passed = _close_built(project, draft, root)
    if found:
        return held["id"], ""  # as it was: its OK is refused with what keeps it from being written
    return (
        (_keep(project, built)[0], "") if built is not None else ("", words.SEP.join(map(words.passed_since, passed)))
    )


def _kept_already(where: Path, held: dict) -> Optional[tuple[str, Path]]:
    """The proposal kept before that holds just this, but for its id: the same amend sent again is that one."""
    folder = where / machine.PROPOSALS
    names = (
        [match.group(1) for match in map(proposal.NAMED.fullmatch, machine.names(folder)) if match]
        if folder.is_dir()
        else []
    )
    for name in sorted(names, key=int, reverse=True):
        found = proposal.read(where, name)
        if found is not None and {key: value for key, value in found[0].items() if key != "id"} == held:
            return name, folder / f"{name}.json"
    return None


def _close_draft(draft: dict, root: Optional[dict]) -> bool:
    """Whether a draft closes only the tasks its reason names: no items, or one item a named task as it stands."""
    reason = draft.get("reason")
    if not isinstance(reason, dict):
        return False
    about = proposal.abouts(reason)
    items, order = draft.get("items"), draft.get("order")
    if items in (None, []) and order in (None, []):
        return True
    tasks = proposal._tasks(root or {"claims": []})
    named = [item.get("words") for item in items if isinstance(item, dict)] if isinstance(items, list) else []
    return (
        bool(about)
        and all(each in tasks for each in about)
        and isinstance(items, list)
        and order in (None, [])
        and len(named) == len(about)
        and len(set(named)) == len(named)
        and set(named) == set(about)
    )


def _waiting_plan(project: Path, draft: dict, root: Optional[dict]) -> Optional[str]:
    """The plan a reason alone takes on: the one plan whose rows it names, where the approval record here, read
    whole, names that plan nowhere. None for any other draft, which closes or lays out as before."""
    reason = draft.get("reason")
    if root is None or not isinstance(reason, dict) or draft.get("items") or draft.get("order"):
        return None
    filed = approval.read(machine.folder(project))
    if filed.fault is not None or machine.held_by(project):
        return None
    named = set(proposal.abouts(reason))
    plans = {claims.plan_of(claim) for claim in root["claims"] if claim["words"] in named}
    waiting = approval.unnamed(root, filed.ticks, filed.sets)
    return next(iter(plans)) if len(plans) == 1 and plans <= waiting else None


def _take_laid(project: Path, draft: dict, root: dict, plan: str, told: list) -> tuple[dict, int]:
    """A plan approved elsewhere, kept as a take-on of it whole, as the frame holds it: built from rows the frame
    already holds in their form, and leaving the frame as it stands, it has no fault of its own to answer."""
    return _kept(project, proposal.taking(root, draft["title"], draft["reason"], plan), "\n".join(told))


def _close_laid(project: Path, draft: dict, root: Optional[dict], told: list) -> tuple[dict, int]:
    """A reason-only draft, or one naming only its tasks, kept as the close of the tasks the frame holds. A task that
    has passed is left as it is, and the answer says so; where every task named has passed, nothing is kept."""
    held, found, passed = _close_built(project, draft, root)
    if found:
        return {"id": None, "path": None, "faults": found, "said": words.NOT_PROPOSED}, 1
    if held is None:
        return {"id": None, "path": None, "faults": [], "said": _told_passed(passed)}, 1
    return _kept(project, held, "\n".join(filter(None, [*told, _told_passed(passed)])))


def _close_built(project: Path, draft: dict, root: Optional[dict]) -> tuple[Optional[dict], list, list]:
    """The close a draft asks for as the frame stands, none where each task it names passed; what keeps it from being
    kept; and the tasks it names that passed."""
    found = proposal.close_faults(draft, root)
    if found:
        return None, found, []
    seen = hooks.see_anyway(project)
    named = proposal.abouts(draft["reason"])
    passed = [said for said in named if _passed(seen, said)]
    if len(passed) == len(named):
        return None, [], passed
    reason = {**draft["reason"], "about": [said for said in named if said not in passed]}
    frame = root or {"claims": [], "holds": [], claims.FOUND: []}
    held = proposal.closing(frame, draft["title"], reason, hooks.too_large(seen))
    return held, proposal.faults(held) or proposal.left_out(project, held, hooks.finished(seen)), passed


def _passed(seen: hooks.Seen, said: str) -> bool:
    """Whether the root's task of these words stands passed."""
    root = seen.tree.frames.get("") or {"claims": []}
    rows = [claim for claim in root["claims"] if claim["words"] == said and claim["narrows"] is None]
    return any(seen.shown[("", claims.row_id("", claim))].tension == "fulfilled" for claim in rows)


def _told_passed(passed: list) -> str:
    return "\n".join(words.close_passed(said) for said in passed)


def _past_bound(draft: dict) -> bool:
    """Whether the items and steps of a ledger, what a plan writes into its frame, are already past the bound a frame
    is read up to; the person's request, which no frame holds, is not counted."""
    laid = json.dumps([draft.get("items"), draft.get("order")], ensure_ascii=False, indent=1)
    return len(laid.encode("utf-8", "surrogatepass")) > claims.FRAME_BYTES


def _kept(project: Path, held: dict, told: str = "", more: Optional[dict] = None) -> tuple[dict, int]:
    """A proposal in its form kept, with what the tool mended or found passed told under its sentence, and `more` in the
    answer, as the digest its request is known by."""
    try:
        name, path = _keep(project, held)
    except claims.TooLarge:
        why = words.ledger_left_out(words.TOO_LARGE.format(n=proposal.PROPOSAL_BYTES))
        return {"id": None, "path": None, "faults": [why], "said": words.NOT_PROPOSED}, 1
    said = "\n".join(filter(None, [words.proposed(name), told]))
    return {"id": name, "path": str(path), "faults": [], "said": said, **(more or {})}, 0


def _keep(project: Path, held: dict, was: str = "") -> tuple[str, Path]:
    """A proposal kept, with a row of the work as it stood then, or as `was`, the one it was built again from, was kept;
    raises claims.TooLarge past what can be read back."""
    where = machine.folder(project)
    try:  # the work as it stands, so that its wait counts only what changes after
        tree = _kept_at(where, was) or work.snapshot(project, where)
    except (work.Filters, work.GitFailed, OSError):  # kept all the same, and its wait counts every change
        tree = None
    name, path = proposal.keep(where, held)
    if tree:
        try:
            watch.kept(where, (), rows=({"event": "proposal", "id": name, "tree": tree},))
        except (machine.Locked, OSError):  # kept all the same, and its wait counts every change
            pass
    return name, path


def _kept_at(where: Path, ident: str) -> Optional[str]:
    """The work as a proposal was kept, by the row that noted it; None where none did."""
    rows = hooks._recorded(where) if ident else []
    return next((row.get("tree") for row in rows if row.get("event") == "proposal" and row.get("id") == ident), None)


def _reason(project: Path, held: dict) -> list[str]:
    """A reframe's reason names the claim it is about by its words, a claim at the proposal's place as the frame
    stands, or in a plan a part of one of its pieces, so the picker shows it and never a digest."""
    reason = held["reason"]
    if reason is None:
        return []
    frame = claims.load(project).frames.get(held["place"]) or claims.empty_pieces(held["place"])
    known = [claim["words"] for claim in frame["claims"]]
    known += [part["words"] for claim in frame["claims"] for part in (claim.get("ledger") or {}).get("parts") or []]
    known += [hold["words"] for hold in frame["holds"]]  # a rule of the person's own, which stands under no step
    return [words.reason_unknown(each, held["place"]) for each in ledger.abouts(reason["about"]) if each not in known]


def _about_plan(frame: Optional[dict], about) -> Optional[str]:
    """The plan of the row or part the words `about` name; None where no row or part of the frame has them, or
    rows and parts of more than one plan do, since those words bind neither."""
    plans = ledger.named_plans(frame, about)
    return next(iter(plans)) if len(plans) == 1 else None


def _plan_at(held: dict, plan: Optional[str]) -> dict:
    """A proposal laid out again marked with the plan it replaces; a new plan, or no plan found, stays unmarked."""
    return held if plan is None else {**held, "plan": plan}


def approve(
    ref: str,
    ticked: list[int],
    seen: Optional[str],
    trusted: Optional[list] = None,
    lenses: Optional[tuple] = None,
) -> int:
    """The person's pick written and ticked, where the proposal is what the picker showed it by, `seen`; with no
    such digest, nothing is written, since what the person saw is not known; nor is a plan written that would be one
    more than the root holds open. `trusted`, the Git filters they let run here, none at their no, where it asked:
    their word is kept first, so the plan is written over the work as it then can be seen. `lenses`, those they ticked
    for the plan, are kept first too, so no plan stands approved with a tick of theirs lost. Its sentence is the plan in
    the person's voice; its pieces' handles go to the session."""
    project, refused = _project()
    refused = _refused(refused, "approve")
    if refused is None and seen is not None:  # before any wait: an OK for other bytes is never kept for later
        held = proposal.read(machine.folder(project), ref)
        if held is not None and proposal.shown(held[1]) != seen:
            refused = words.changed_since_shown(held[0]["id"])
    out = _out(project, "approve") if refused is None else None
    busy = out is not None  # a call out, or the lock held a moment: the band's OK waits for it, rather than tell this
    refused = refused or out or (words.NOT_SHOWN if seen is None else None)
    if refused is None:
        where = machine.folder(project)

        def finished_now():
            seen_now = hooks.see_anyway(project)
            names = _one_more(project, asked[0], seen_now) if asked is not None else []
            if names:
                raise proposal.Refused(words.third_plan(names, "approve"))
            return hooks.finished(seen_now), seen_now.tree.frames.get("")

        try:
            asked = proposal.read(where, ref)
            if asked is not None and asked[0]["kind"] == proposal.SETTLE:
                return _settled(project, where, asked, ticked, seen)
            if asked is not None and proposal.AMEND in asked[0] and amends.stale(project, asked[0]):
                return _again(project, ref)  # its plan moved, or a check it changes was answered since: shown so first
            if trusted is not None:
                _answer_filters(project, where, ref, seen, trusted)
            if lenses is not None:
                _keep_lenses(project, where, ref, seen, lenses)
            done = proposal.tick(
                project,
                where,
                ref,
                ticked,
                seen,
                strict=True,
                finished_now=finished_now,
            )
        except proposal.Stale:
            return _again(project, ref)
        except proposal.Refused as refusal:
            refused = refusal.args[0]
        except watch.CallOut as outs:
            refused, busy = _during("approve", outs.args[0]), True
        except machine.Unopened:
            refused = words.hand_unopened("approve")
        except machine.Locked:
            refused, busy = words.hand_locked("approve"), True
        except OSError:
            refused = words.UNWRITTEN
        else:
            return _answer(_written(project, done, trusted, machine.copies(where)), 0)
    return _answer({"written": [], "approved": 0, "said": refused, **({"busy": True} if busy else {})}, 1)


def _written(project: Path, done: proposal.Ticked, trusted: Optional[list], word: dict) -> dict:
    """What an approval written answers: its sentence in the person's voice, and the band's closing line."""
    if done.kind == proposal.CLOSE:  # told as an answer of theirs, as nothing was planned
        rows = [(n, extra, said, row) for n, extra, said, row, _ in done.tasks]
        said = words.steps_answered([(said, state, extra) for _, extra, said, _, state in done.tasks])
        said = f"{said}\n{words.retired(done.retired)}" if done.retired else said
    else:
        scoped = claims.only(claims.load(project).frames.get("") or claims.empty_pieces(""), done.plan)
        rows, _ = piece.numbered(claims.Tree(frames={"": scoped}))
        held = [hold for hold in scoped["holds"] if "command" in hold]
        said = words.plan_approved(rows, len(held), done.retired)
    said = f"{said}\n{words.kept_aside(done.aside)}" if done.aside else said  # told where the old one went
    # another hand's change in the frame since the person last ticked it, named as the approval takes it in
    said = f"{said}\n{words.unlike(claims.file_of(''), list(done.unlike))}" if done.unlike else said
    said = f"{said}\n{words.filters(True)}" if trusted else said  # done here, with nothing for the agent to do
    return {
        "written": [str(path) for path in done.written],
        "approved": done.count,
        "counted": words.approved_count(rows),  # both for the band's closing line
        "retired": words.retired(done.retired),
        "said": said,
        "word": word,
    }


def _try(ref: str, picked: tuple) -> Optional[watch.Try]:
    """The one attempt an OK is, by all the person answered and the time it has; None where it has none."""
    until = picked[-1]
    return None if until is None else watch.Try(until, claims.digest("approval", ref, *picked))


def approved(ref: str, ticked: list[int], seen: str, trusted: Optional[list], tried: watch.Try, given: str) -> int:
    """What became of an OK that gave the band no answer in its time: what `approve` answers where it was saved;
    `unwritten` where nothing was, and nothing can be from now on; `unknown` where nothing tells, as while the lock is
    held or cannot be opened, or once the watch was begun again, and the band asks again. It writes nothing of its own
    but the end of an approval cut short, as any event does, so a call out keeps nobody from asking. `given`, the
    person's word as the band holds it from before that OK, comes back with what the OK added: the copies here may have
    been put back to it since, or be another hand's."""
    project, refused = _project()
    if refused is not None:
        return _answer({"written": [], "approved": 0, "unknown": True, "said": refused}, 1)
    where = machine.folder(project)
    try:
        word = claims.strict(given)
    except (ValueError, RecursionError):
        word = None
    word = word if watch.word_in_form(word) else machine.copies(where)
    asked = proposal.read(where, ref)
    asks = asked is not None and asked[0]["kind"] == proposal.SETTLE and proposal.shown(asked[1]) == seen
    told, left, noes, found = [], False, None, None
    try:
        proposal.over(project, where, tried)
        if asks:
            told, left = _answers_kept(project, where, asked[0], ticked)
        if asks and not ticked:  # a no each: where all are kept they stand as answered, whoever wrote them
            noes = None if left else proposal.entry_of(where, tried, project, machine.LEFT_OPEN)
        else:
            found = proposal.approved(project, where, ref, seen, tried)
    except machine.Locked:
        return _answer({"written": [], "approved": 0, "unknown": True}, 1)
    if found is None and noes is None and not left:
        return _answer({"written": [], "approved": 0, "unwritten": True, "said": words.UNWRITTEN_IN_TIME}, 1)
    word = _worded(where, word, found.entry if found is not None else None)
    if not asks:
        return _answer(_written(project, found.done, trusted, word), 0)
    written = [str(path) for path in found.done.written] if found is not None else []
    return _answer({"written": written, "approved": len(ticked), "said": words.steps_answered(told), "word": word}, 0)


def _answers_kept(project: Path, where: Path, held: dict, ticked: list[int]) -> tuple[list, bool]:
    """Each step the picker asked about with what is kept of the person's answer on it: closed, left open, or neither,
    as one that changed since; and whether they said no to each and each no is kept."""
    kept, closed, told, noes = machine.left_open(where), proposal.settled_now(project, where, held), [], 0
    for n, (item, ask) in enumerate(zip(held["items"], held[proposal.ASKS])):
        state = words.ANSWERS["moved"]
        if n in ticked and n in closed:
            state = _came_to(item, ask, True)
        elif n not in ticked and kept.get(ask["plan"], {}).get(settle.name(item, ask)) == settle.mark(ask):
            noes, state = noes + 1, _came_to(item, ask, False)
        told.append((item["words"], state))
    return told, not ticked and noes == len(told)


def _came_to(item: dict, ask: dict, yes: bool) -> str:
    """What their answer on a step, or a row of one, came to, as the session is told it: an addition by where it stands
    too, as two may read the same, and one they said no to with what to do about it."""
    if item[proposal.ASK] == words.ADDED_KEEP:
        return words.SEP.join([ask["told"][0], words.ANSWERS["agreed" if yes else "out"]])
    accepted = words.ACCEPTED_WHY if item[proposal.ASK] == words.ACCEPT_ASK else words.ANSWERS["closed"]
    return accepted if yes else words.ANSWERS["open"]


def _worded(where: Path, word: dict, entry: Optional[dict]) -> dict:
    """The person's word with what one approval of theirs added to it, by the entry their hand left: in the very text of
    the copy here where that says the same, so no look finds it changed. As it was where it holds that already, or
    nothing tells what was added."""
    if entry is None:
        return word
    before = approval.parse(word[approval.FILE] or approval.text_of((), {}))
    gone, sets = set(entry.get("unticked", ())), {**before.sets, **entry["sets"]}
    if set(entry["ticked"]) <= before.ticks and not gone & before.ticks and sets == before.sets:
        return word
    text = approval.text_of(approval.ordered(before, gone, entry["ticked"]), sets)
    copy = machine.copies(where)[approval.FILE]
    same = copy is not None and approval.parse(copy) == approval.parse(text)
    return {**word, approval.FILE: copy if same else text}


def _settled(project: Path, where: Path, asked: tuple, ticked: list[int], seen: str) -> int:
    """The person's answers on the steps the picker asked about by itself, `ticked` those they said yes to: each as it
    was asked about, one that changed since told so and left as it is. The noes are kept first, by their own hand, and
    a step they left open is asked about again only once it changed (`settle.mark`)."""
    held, raw = asked
    if proposal.shown(raw) != seen:
        raise proposal.Refused(words.changed_since_shown(held["id"]))
    now = hooks.see_anyway(project)
    marks, yes, told = {}, [], []
    for n, (item, ask) in enumerate(zip(held["items"], held[proposal.ASKS])):
        if not settle.still(now, item, ask):
            state = words.ANSWERS["moved"]
        elif n in ticked:
            yes.append(n)
            state = _came_to(item, ask, True)
        else:
            marks.setdefault(ask["plan"], {})[settle.name(item, ask)] = settle.mark(ask)
            state = _came_to(item, ask, False)
        told.append((item["words"], state))
    if marks:
        machine.set_left_open(where, marks, claims.plans(now.tree.frames[""]))
    done = proposal.tick(project, where, held["id"], yes, seen, strict=True) if yes else None
    return _answer(
        {
            "written": [str(path) for path in done.written] if done else [],
            "approved": len(yes),
            "said": words.steps_answered(told),
            "word": machine.copies(where),
        },
        0,
    )


def show(ref: str) -> int:
    """A kept proposal as the picker shows it: the proposal; `shown`, the digest of its bytes as they were read here,
    which the band sends back with the person's pick; the switch the picker goes by; and `settled`, the questions of a
    plan the person already said yes to; `leaves`, the rows a plan laid out again would leave; `revision`, for a plan
    laid out again, the checks it held before and what it adds, revises and carries; `full`, why it cannot be
    approved while the root holds as many plans open as it may, '' where it can, and `blocking`, the rows still open in
    those plans, by which a close can make room; `filters`, each Git filter command the person has not answered for;
    `lenses`, each lens the person may tick for it; and `ticked`, what the picker says of the calls the ticks take;
    and `sieve`, the request and the sieve a change to it goes to the agent with (`_sieve_of`). A close whose rows
    moved since it was kept, as another plan was approved before it, is built again and shown as it then is, under an
    id of its own, and so is an amend whose plan moved or a check of which was answered since, and a plan an id of
    which another holds by now; with nothing left of it, `gone` says why."""
    project, refused = _project()
    held = proposal.read(machine.folder(project), ref) if refused is None else None
    if held is None:
        return _answer({"proposal": None, "said": refused or words.nothing_to_show(ref)}, 1)
    where = machine.folder(project)
    if held[0]["kind"] in ("piece", proposal.CLOSE):
        name, gone = _now(project, held[0])
        if gone:
            return _gone(gone, {"proposal": None})
        held = held if name == held[0]["id"] else proposal.read(where, name)
    seen, plan = _beside(project, held[0]), held[0].get("plan")
    return _answer(
        {
            "proposal": held[0],
            "shown": proposal.shown(held[1]),
            "check": "on" if check_on(where) else "off",
            "settled": proposal.settled(project, where, held[0]),
            "leaves": proposal.leaving(project, held[0]),
            "revision": proposal.revision(project, held[0]),
            "full": words.third_plan(names) if seen and (names := hooks.open_beside(seen, plan)) else "",
            "blocking": hooks.open_rows(seen, plan) if seen else [],
            "filters": _filters_to_ask(project, where, held[0]),
            "lenses": _lenses_told(project, where, held[0]),
            "ticked": _ticked_told(project, where, held[0]),
            "sieve": _sieve_of(project, held[0]),
        },
        0,
    )


def _sieve_of(project: Path, held: dict) -> str:
    """The request a plan answers with the sieve under it, word for word as `propose` gave it, for the band to send
    with each change the person makes to that plan; the sieve alone where no message asked for the plan, as their
    change is one now; '' for a proposal that was not sorted by it."""
    if "ledger" not in held or proposal.AMEND in held:
        return ""
    asked, plan = held["ledger"]["asked"], held.get("plan")
    if plan is not None:
        kept = _approved(project, claims.load(project).frames.get(""), plan) or ("", [])
        return words.lay_out(words.brought_back(*kept, *held["ledger"].get(ledger.SINCE, ("", ""))))
    return words.lay_out(asked) if asked else words.LAY_OUT.format(asked="").lstrip()


def _reviewers_told(where: Path) -> list[dict]:
    """Who reviews, by name alone, for the bare command to tell: none where the person chose nobody. One entry with no
    lens named where one reviewer has them all; else each lens with a reviewer of its own by itself, after Scope and
    every lens reviewed with it. Who gets the code, who is billed and how one is asked stand where they choose it."""
    who, asked = machine.arranged(where)
    rows, own = who[router.ROLE], lens.own(who, asked)
    if not own:
        return [] if rows == router.DEFAULT else [{"lenses": [], "said": words.reviewer(rows)}]
    alike = [name for name in (lens.SCOPE, *lens.OFFERED) if name not in own]
    return [
        {"lenses": alike, "said": words.reviewer(rows)},
        *({"lenses": [name], "said": words.reviewer(own[name][0])} for name in lens.OFFERED if name in own),
    ]


def _filters_to_ask(project: Path, where: Path, held: dict) -> list[str]:
    """Each Git filter command that waits for the person's yes, by its name and what it runs, asked with a plan of work
    and once; none where they answered."""
    if held.get("kind") != "piece" or proposal.AMEND in held or machine.filters_answered(where):
        return []
    try:
        return work.filter_commands(project)
    except work.GitFailed:
        return []


def _answer_filters(project: Path, where: Path, ref: str, seen: Optional[str], trusted: list) -> None:
    """The person's answer on Git filters, kept only where the proposal is the one they were shown, as the writer
    holds the plan to it, and a yes only for the very commands they were shown: with others configured since, nothing
    is trusted or written, and the picker asks again."""
    held = proposal.read(where, ref)
    if held is None or proposal.shown(held[1]) != seen:
        return  # the writer says why
    if trusted and work.filter_commands(project) != trusted:
        raise proposal.Refused(words.changed_since_shown(ref))
    machine.set_filters(where, bool(trusted), strict=True)


def _keep_lenses(project: Path, where: Path, ref: str, seen: Optional[str], lenses: tuple) -> None:
    """The person's lens ticks kept for the plan they are approving, only where the proposal is the one they were
    shown; the writer says why it is not."""
    held = proposal.read(where, ref)
    if held is None or proposal.shown(held[1]) != seen or not _lensed(held[0]):
        return
    root = claims.load(project).frames.get("")
    machine.set_lenses(where, _plan_of(held), lenses, claims.plans(root) if root is not None else ())


def _plan_of(held: tuple) -> str:
    """The plan a proposal is approved as: the one it lays out again, or a new one by the bytes shown."""
    return held[0].get("plan", proposal.shown(held[1])[:16])


def _lensed(held: dict) -> bool:
    """Whether the picker offers the lenses with a proposal: a plan of work, one taken on too, as nobody ticked any for
    it here; never one check amended nor a close."""
    return held.get("kind") in ("piece", proposal.TAKE) and proposal.AMEND not in held and bool(lens.OFFERED)


def _lenses_told(project: Path, where: Path, held: dict) -> list[dict]:
    """Each lens the picker offers with a plan, by its name, with the question it asks, whether it is ticked, and who
    reviews it: `by`, their name and who gets the code, `papers`, the same where the documents go too, and `more`, a
    line each, what stands under its details; `who`, one word that tells reviewers apart, `once` where they are asked
    once a step, and `apart` where that is a call more than the one the rows go in. Last the tick that lets them read
    documents, with what that is worth."""
    if not _lensed(held):
        return []
    (who, asked), root = machine.arranged(where), claims.load(project).frames.get("")
    stands = root is not None and held.get("plan") in claims.plans(root)
    on = lens.starts(machine.lenses(where), held.get("plan"), stands, held["kind"] == proposal.TAKE)
    own, offered = lens.own(who, asked), []
    for name in (lens.SCOPE, *lens.OFFERED):
        named, terms = own.get(name, lens.Own(who[router.ROLE]))
        alike = name not in own and name != lens.SCOPE
        by = [
            words.lens_alike(named, papers) if alike else words.lens_reviewer(named, terms, papers)
            for papers in (False, name != lens.SCOPE)  # the rows are never read with documents
        ]
        rest = (
            [words.REVIEWERS["alone"]] if alike else words.lens_details(named, terms, *_money(where, held, name, own))
        )
        offered.append(
            {
                "name": name,
                "asks": words.LENS_ASKS[name],
                "on": name in on,
                "by": by[0],
                "papers": by[1],
                "more": rest,
                "who": " ".join(filter(None, named or ())),
                "once": terms.once,
                "apart": name in own,
            }
        )
    papers = {"asks": words.LENS_ASKS[lens.DOCUMENTS], "on": lens.DOCUMENTS in on, "note": words.PAPERS["note"]}
    return [*offered, {"name": lens.DOCUMENTS, **papers}]


def _money(where: Path, held: dict, name: str, own: dict) -> tuple:
    """The most a call of a lens's own reviewer can cost, where the router's price and the person's limits bound it, and
    what is left of their money for a plan that spent some of it; None for either there is not."""
    if name not in own:
        return None, None
    named, terms = own[name]
    price = router.prices(machine.home_of(where)).get(named.model) if named and named.routed and terms.reads else None
    most, left = limits.ahead(terms, named, price), None
    if terms.usd is not None and held.get("plan"):
        whole = round(terms.usd * limits.PICO)
        by = named and named.model, named and named.effort
        with contextlib.suppress(once.Unsure):
            rest = once.left(
                once.kept(where, every=True), once.Attempt(held["plan"], "", "", *by, (name,), "", ""), whole
            )
            left = rest / limits.PICO if rest != whole else None
    return None if most is None else most / limits.PICO, left


def _ticked_told(project: Path, where: Path, held: dict) -> dict:
    """What the picker says of the calls the ticks take, a line each for the band to set the numbers and the lenses in:
    `fresh` only for a plan laid out again with steps it did not have, and `elsewhere`, a question, only for one that
    was approved elsewhere, whose looks there nobody here knows. With them the steps it keeps as they stand that count
    too (`_still_to_come`)."""
    if not _lensed(held):
        return {}
    said = {name: words.TICKED[name] for name in ("plan", "again", "papers", "later")}
    if held["kind"] == proposal.TAKE:
        said["elsewhere"] = words.TICKED["elsewhere"]
    root = claims.load(project).frames.get("") if held.get("plan") else None
    before = claims.only(root, held["plan"]) if root is not None else None
    fresh = {*_steps(held["items"])} - {*_steps(before["claims"])} if before else ()
    told = {"fresh": words.TICKED["fresh"].format(n=len(fresh))} if fresh else {}
    return {**said, **told, **_still_to_come(project, where, held)}


def _still_to_come(project: Path, where: Path, held: dict) -> dict:
    """Of the steps a plan laid out again keeps as they stand, how many a review may still be asked about: `kept`, those
    not passed, whose next done brings one, and `looks`, those passed that a reviewer asked once a step has not seen.
    One the person closed is asked about no more."""
    steps_ = [each for each in proposal.standing(project, held) if each["state"] == "open"]
    seen = hooks.see_anyway(project) if steps_ else None
    counts, place = {"kept": 0, "looks": 0}, held["place"]
    for each in steps_:
        now = seen.shown.get((place, claims.row_id(place, each)))
        if now is None or now.tension not in ("fulfilled", "documents", "rest"):
            counts["kept"] += 1
        elif now.tension != "rest":
            cid = claims.claim_id(place, each["words"], claims.plan_of(each))
            counts["looks"] += steps.look_left(where, claims.plan_of(each), cid)
    return {name: str(n) for name, n in counts.items() if n}


def _steps(rows: list) -> list[str]:
    """The words of each step among a plan's rows, by which a step is the same one when its plan is laid out again."""
    return [each["words"] for each in rows if each["owner"] == "work" and each["narrows"] is None]


def check_on(where: Path) -> bool:
    """Whether the check is on as the watch took the switch from the person: the one switch the picker goes by."""
    return watch.trust(where, take=False).switch and machine.reading_on(where)


def _given(argv: list[str]) -> Optional[list[float]]:
    """When the person gave an answer that waited since, in seconds, from `--given`: nothing for one given now, and
    None where the words are none the verb takes."""
    if not argv:
        return []
    with contextlib.suppress(ValueError):
        if len(argv) == 2 and argv[0] == "--given" and math.isfinite(float(argv[1])):
            return [float(argv[1])]
    return None


def _reviewer(argv: list[str]) -> Optional[tuple]:
    """A choice of reviewer as the verb takes it, with the lens it is for and when it was given where it waited since:
    `session`, the session's own model, or a model by its name, Claude's or the router's, and maybe an effort. A lens
    named first takes the choice alone, with how its own reviewer is asked after that one (lens.Terms), and `scope`
    gives it back to whoever reviews the rows. None where it is none of these."""
    at = argv.index("--given") if "--given" in argv else len(argv)
    said, given = argv[:at], _given(argv[at:])
    name = said.pop(0) if said and said[0] in lens.OFFERED else None
    end = next((at for at, word in enumerate(said) if word in (lens.ONCE, *lens.LIMITS)), len(said))
    said, terms = said[:end], lens.said_terms(said[end:])
    said = [said[0].lower() if said[0].isalpha() else said[0], *said[1:]] if said else said  # as it reads, «Sonnet»
    named = router.chosen(*said) if len(said) in (1, 2) else None
    if name and said == [router.AS_SCOPE] and terms == lens.AS_EVER:
        named = router.AS_SCOPE
    if given is None or terms is None or not (named or said == ["session"]) or not (name or terms == lens.AS_EVER):
        return None
    if terms.usd is not None and not getattr(named, "routed", False):  # no price is told on the person's own sign-in
        return None
    return named, name, terms, *given


def switch(on: bool, given: Optional[float] = None) -> int:
    where, kept = _by_hand("switch", _said_on(on), partial(machine.set_switch, on=on), given)
    if kept is not None:
        on = where is not None and machine.reading_on(where)
        return _answer({"switch": _said_on(on), "said": words.switched(on), **kept}, 1 if kept else 0)
    return _answer({"switch": _said_on(on), "said": words.switched(on), "word": machine.copies(where)}, 0)


def filters(on: bool, given: Optional[float] = None) -> int:
    where, kept = _by_hand("filters", _said_on(on), partial(machine.set_filters, on=on), given)
    if kept is not None:
        on = where is not None and (machine.filters_on if kept else machine.filters_written)(where)
        return _answer({"filters": _said_on(on), "said": words.filters(on), **kept}, 1 if kept else 0)
    return _answer({"filters": _said_on(on), "said": words.filters(on)}, 0)


def reviewer(named, name: Optional[str] = None, terms: lens.Terms = lens.AS_EVER, given: Optional[float] = None) -> int:
    """The person's own choice of who reviews, by the settings pane or typed, for the plan's rows or for the lens of
    that `name`: the model named, None for the session's own, or for a lens whoever reviews the rows, and how that
    lens's own is asked; the answer says the reviewer as it now stands, and why where theirs was not written."""
    write = partial(machine.set_reviewer, named=named, name=name, terms=terms)
    where, kept = _by_hand("reviewer", words.reviewer(named, name, terms), write, given)
    if kept is not None:
        named, terms = _reviews(*machine.arranged(where), name) if where is not None else (None, lens.AS_EVER)
    of = {"lens": name, lens.ONCE: terms.once, **terms.kept()} if name else {}
    said = {**_named(named), **of, "said": words.reviewer_set(named, name, terms)}
    return _answer({**said, **(kept or {})}, 1 if kept else 0)


def documents(on: bool, given: Optional[float] = None) -> int:
    """The person's own choice of whether each new plan starts with the documents ticked, by the settings pane or typed:
    the answer says how it now stands, and why where theirs was not written."""
    where, kept = _by_hand(lens.DOCUMENTS, words.PAPERS[_said_on(on)], partial(machine.set_documents, on=on), given)
    if kept is not None:
        on = where is not None and machine.lenses(where).documents
    said = {lens.DOCUMENTS: _said_on(on), "said": words.documents_set(on)}
    return _answer({**said, **(kept or {})}, 1 if kept else 0)


def again(name: str, given: Optional[float] = None) -> int:
    """The person's own hand gives a lens's own reviewer one more attempt at one step, by the name `again` told, or
    begins the record of the attempts again where it can no longer be trusted."""
    if name != once.ANEW and not re.fullmatch(rf"[0-9a-f]{{{words.AGAIN_CHARS},32}}", name):
        return _answer({"said": words.again_unknown()}, 1)  # too short to name one, or no name of one
    project, _ = _project()
    where = machine.folder(project) if project is not None else None
    attempt = None
    if name != once.ANEW and where is not None:
        with contextlib.suppress(once.Unsure):
            attempt = next((each for each in once.kept(where) if each["id"].startswith(name)), None)
    write = once.anew if name == once.ANEW else partial(once.give, name=name)
    answer = words.AGAIN["begun" if name == once.ANEW else "given"]
    try:
        _, kept = _by_hand(words.AGAIN["verb"], answer, write, given)
    except once.Unknown:
        return _answer({"said": words.again_unknown()}, 1)
    except once.Unsure:
        return _answer({"said": words.again_unsure()}, 1)
    return _answer({"said": words.again_given(attempt), **(kept or {})}, 1 if kept else 0)


def _reviews(who: dict, asked: dict, name: Optional[str]) -> tuple:
    """Who reviews the lens of that name, or the plan's rows with none, of the person's choices by check, and how that
    one is asked."""
    return (who.get(name, router.AS_SCOPE) if name else who[router.ROLE]), asked.get(name, lens.AS_EVER)


def reviewer_named() -> int:
    """Who reviews as it stands, the plan's rows and each lens offered, and who could, for the settings pane to show:
    the person's own Claude models, the session's among them, then each their router serves, or `router`, why it serves
    none. `same` is the choice that gives a lens back to whoever reviews the rows, `at` how a model and its effort
    read, `often` the words for how often a lens's own reviewer is asked, `limits` what it may be held to, `recipes` the
    arrangements that may be filled in, `recipe` the word for them, and `documents` whether each new plan starts with
    them ticked, with what that tick does and the words for either."""
    project, refused = _project()
    if refused is not None:
        return _answer({**_named(None), "said": refused}, 1)
    where = machine.folder(project)
    (who, asked), (served, why) = machine.arranged(where), router.served(machine.home_of(where))
    priced = router.prices(machine.home_of(where)) if served else {}
    own = [each.model for each in who.values() if each and not each.routed]
    offered = [*map(router.Named, dict.fromkeys([*(m for m in own if m not in router.OFFERED), *router.OFFERED]))]
    offered += [None, *map(router.Named, served)]
    lenses = [
        {
            "name": name or lens.SCOPE,
            "asks": words.LENS_ASKS[name or lens.SCOPE],
            **_named(now),
            lens.ONCE: terms.once,
            **terms.kept(),
            "who": words.reviewer(now, None, terms),
            "said": words.reviewer_set(now, name, terms),
        }
        for name, (now, terms) in ((name, _reviews(who, asked, name)) for name in (None, *lens.OFFERED))
    ]
    said = {"said": lenses[0]["said"], "router": why and words.routed(why), "at": words.REVIEWERS["effort"]}
    said["thinks"] = words.REVIEWERS["thinks"]
    said.update(same=_choice(router.AS_SCOPE), choices=[_choice(each, priced) for each in offered], lenses=lenses)
    said.update(often={each: words.REVIEWERS[each] for each in ("asked", "every", lens.ONCE)})
    said.update(limits=_limits(asked.values()), limited=words.LIMITS["row"])
    said.update(recipe=words.RECIPE["asked"], recipes=recipes.offered(served))
    papers = {"name": lens.DOCUMENTS, "asks": words.LENS_ASKS[lens.DOCUMENTS], "on": machine.lenses(where).documents}
    said[lens.DOCUMENTS] = {**papers, "said": {each: words.PAPERS[each] for each in (words.OFF, words.ON)}}
    return _answer({**_named(who[router.ROLE]), **said}, 0)


def _limits(asked) -> list[dict]:
    """What a lens's own reviewer may be held to, for the settings pane to offer: each limit by its name, what it is of,
    the words for none, and what may be picked, those the person set by hand among them."""
    found = []
    for name, (label, offers) in OFFERS.items():
        every = sorted({*offers, *(getattr(each, name) for each in asked)} - {None})
        said = [
            {
                "value": f"{n:g}" if name == "usd" else str(n),
                "said": words.limit_said(name, n),
                "whole": words.terms_said(lens.AS_EVER._replace(**{name: n}))[0],
            }
            for n in every
        ]
        found.append({"name": name, "asked": words.LIMITS[label], "none": words.LIMITS["none"], "offers": said})
    return found


def _choice(named, priced=()) -> dict:
    """One choice of reviewer for the settings pane: its model, its name, who gets the code and who is billed, how hard
    it may be told to think, and whether its calls can be held to an amount of money, as only one can whose price the
    router tells (`router.prices`)."""
    model, efforts = (named.model, named.efforts) if isinstance(named, router.Named) else (named, ())
    return {
        "model": model,
        "who": words.reviewer(named),
        "costs": words.reviewer_costs(named),
        "said": words.reviewer_offered(named),
        "efforts": list(efforts),
        "priced": model in priced,
    }


def _named(named) -> dict:
    return {"reviewer": named._asdict() if isinstance(named, router.Named) else named}


def _said_on(on: bool) -> str:
    return words.ON if on else words.OFF


def _by_hand(verb: str, answer: str, write, given: Optional[float]) -> tuple[Optional[Path], Optional[dict]]:
    """The person's own answer by a verb, in its words, written by `write`: the machine folder, and nothing more
    where it is written, else why it is not. Where only a call out or the lock keeps it, `waits` says so, and the band
    asks again until it is written; typed at a terminal, it waits here. One that waited since `given` is let go where
    the person gave a newer one since, from any window: then the reasons are empty, and theirs stands."""
    project, refused = _project()
    refused = _refused(refused, verb)
    where = machine.folder(project) if project is not None else None
    if refused is not None:
        return where, {"said": refused}
    waited, typed = "", time.time()
    while True:
        try:
            unfinished.let_go(where)
            write(where, strict=True, given=given)
            return where, None
        except watch.Answered:
            return where, {}
        except watch.CallOut as out:
            if out.args[0] == watch.COMMAND and not watch.cleared(where):  # a check's command gives way to them
                continue
            said, tool = _during(verb, out.args[0]), None if out.args[0] == watch.COMMAND else out.args[0]
        except machine.Unopened:  # no wait would ever have it
            return where, {"said": words.hand_unopened(verb)}
        except machine.Locked:
            said, tool = words.hand_locked(verb), None
        waits = words.hand_waits(verb, answer, tool)
        if not sys.stdout.isatty():
            return where, {"said": said, "busy": True, "waits": waits}
        if waits != waited:
            sys.stderr.write(f"{waits}\n")
        waited, given = waits, typed if given is None else given
        try:
            time.sleep(HAND_SECONDS)
        except KeyboardInterrupt:  # they let it go
            return where, {"said": said}


def line(session: str) -> int:
    """A session's line for the band to draw: the sentence, the tension and the counts of what needs the person's
    eye the hooks last wrote, and what runs now where a run goes on, only where the watch recorded that write as the
    file now stands; else none, and the band draws nothing. What runs, where its process no longer runs it, says
    under `ended` why: past its hook's limit, or else stopped before it finished, as a hook the host stopped leaves
    its run behind. What the session's checks and the run spent comes said, and the templates of time with it, so the
    band words neither."""
    project, refused = _project()
    if refused is not None:
        return _answer({"line": None, "said": refused}, 1)
    where = machine.folder(project)
    path = machine._live(where, session)
    held = watch.drawn(where, path)
    if held is None and not path.exists():  # none written yet, as while the session's start hook runs: as it stands
        held = hooks.as_it_stands(project)
    reports = machine.reports(where, session, held or {})  # what its checks ended with, not drawn yet
    if held is None or not isinstance(held.get("line"), str) or not isinstance(held.get("tension"), dict):
        return _answer({"line": None}, 0)
    running = held.get("now") if isinstance(held.get("now"), dict) else None
    if running is not None and not machine._elsewhere(running):
        past = not isinstance(running.get("until"), (int, float)) or running["until"] < time.time()
        running = {**running, "ended": words.NOW_PAST if past else words.NOW_STOPPED}
    if running is not None:  # what it spent so far, said here, so the band words no spend of its own
        count = {key: running[key] if type(running.get(key)) is int and running[key] > 0 else 0 for key in RUN_COUNTS}
        running = {**running, "spent": words.spent_said(count["tokens"], count["calls"])}
    waits = machine.marked(where, machine.WAITING, session, hooks.STOP_SECONDS + 60)
    if running is not None and waits and "ended" not in running:  # the person's message waits for the commands: said
        running = {**running, "said": words.SEP.join([running["said"], words.NOW_MESSAGE_WAITS])}
    flags = held.get("flags") if isinstance(held.get("flags"), dict) else {}
    if flags.get("off") and machine.reading_on(where):  # switched on since the hooks wrote: no row waits on it now
        flags = {**flags, "off": 0}
    alert = held.get("alert") if isinstance(held.get("alert"), str) else None
    if alert is not None and words.foreign_switch(alert) and watch.switched_since(where, held.get("at")):
        alert = None  # the person's own switch since: the check stands as they set it, and nothing is to be said
    unapproved = held.get("unapproved") if isinstance(held.get("unapproved"), dict) else None
    spent = machine.spent_of(held)
    parts = held.get("parts") if isinstance(held.get("parts"), dict) else None
    faults = (
        [each for each in held.get("faults") or [] if isinstance(each, str)]
        if isinstance(held.get("faults"), list)
        else []
    )
    listed = held.get("tasks") if isinstance(held.get("tasks"), list) else []
    on_now = machine.reading_on(where)
    listed = [each for each in listed if isinstance(each, list) and _task_in_form(each)]
    beyond = held.get("added") if isinstance(held.get("added"), dict) else {"counted": [], "rows": []}
    # as the block's, and what stands of the additions under them
    tasks = words.open_tasks([_switched(each, on_now) if len(each) == 5 else each for each in listed], beyond["rows"])
    return _answer(
        {
            "line": held["line"],
            "tension": _counted_on(held["tension"], listed, on_now),
            "flags": flags,
            "alert": alert,
            "now": running,
            "spent": words.spent_said(spent["tokens"], spent["calls"]),
            "units": words.TIME_UNITS,
            "unapproved": unapproved,
            "parts": parts,
            "faults": faults,
            "tasks": tasks,
            "added": beyond["counted"],  # how many additions stand, for the first line of /frame-loop
            # what the picker asks the person by itself, while a step of it is open and they left it so not
            "asks": held["asks"] if settle.standing(where, claims.load(project), held.get("asks")) else None,
            "reviewers": _reviewers_told(where),
            "check": _check_said(where, held["tension"]),
            "reports": reports,
            **({"left": True} if beyond.get("left") is True else {}),  # only while one of them is to settle
            **({"keeps": held["keeps"]} if isinstance(held.get("keeps"), str) else {}),  # only as a prompt left it
        },
        0,
    )


def _check_said(where: Path, tension: dict) -> Optional[bool]:
    """Whether the check is on, for the bare command to say where there is no row yet: the person's own switch at once,
    as their next prompt takes it, and never another hand's; None where there are rows, as it is not said there."""
    if any(type(count) is int and count > 0 for count in tension.values()):
        return None
    return watch.trust(where).switch and machine.reading_on(where)


def _switched(each: list, on: bool) -> list:
    """A task the hooks last wrote as skipped with the check off, where the person has switched it on since: open,
    read at the next turn's end, as the off flag is let go beside it."""
    return [*each[:2], "open", words.BLOCK_DUE, each[4]] if on and each[2] == "off" else each


def _counted_on(tension: dict, listed: list, on: bool) -> dict:
    """The counts of the first line as those rows read with the check on (`_switched`): a task counts as skipped only
    where its row says so still, as with Scope off, and any other counted so is open. Held to the rows and never to
    the switch alone, as a marker writes them anew and leaves the counts to the turn's end."""
    skipped, still = tension.get("skipped", 0), sum(each[2:3] == ["skipped"] for each in listed)
    if not on or skipped <= still:
        return tension
    return {**tension, "open": tension.get("open", 0) + skipped - still, "skipped": still}


def _task_in_form(each: list) -> bool:
    """An open task as the live file keeps it: [number, words, state, why or null, whether an extra], or a line older
    code wrote as [number, words]."""
    if len(each) not in (2, 5) or type(each[0]) is not int or not isinstance(each[1], str):
        return False
    return len(each) == 2 or (
        each[2] in words.TASK_STATES and (each[3] is None or isinstance(each[3], str)) and isinstance(each[4], bool)
    )


def look(given: str, waiting: Optional[tuple] = None) -> int:
    """The band's look. The band keeps the person's word, approved.json's text and the switch's as its own writes
    left them, in the host's own store, and sends it here as it looks: where a copy on this machine says other than
    it, it is put back, and what was put back is said, for the band to tell. The watch's own record is never changed
    from this input. It names too the proposals its session's picker holds, none of them approved, and the look keeps
    them with its entry. A word not in its form, as one an older release kept, is set aside: nothing is written, and
    the answer says `dropped`, for the band to take a word afresh as a first look does. With nothing sent, the copies
    as they stand and their digests, and nothing is written."""
    project, refused = _project()
    refused = _refused(refused, "look")
    if refused is not None:
        return _answer({"restored": [], "said": refused}, 1)
    where = machine.folder(project)
    if not given.strip():
        return _answer({"copies": machine.copies(where), "digests": machine.digests(where)}, 0)
    try:
        word = claims.strict(given)
    except (ValueError, RecursionError):
        word = None
    if not watch.word_in_form(word):  # as an older release kept it: set aside, for the band to start afresh
        return _answer({"restored": [], "dropped": True, "said": words.WORD_SET_ASIDE}, 0)
    try:
        restored = watch.witness(where, word, waiting)
    except machine.Locked:  # held a moment by a hook's write: the band asks again before it tells anything
        return _answer({"restored": [], "locked": True, "said": words.hand_locked("look")}, 1)
    return _answer({"restored": restored, **({"said": words.restored(restored)} if restored else {})}, 0)


def stop(session: str) -> int:
    """The person's off, asked of their session's check that runs behind the prompt before their switch can be
    written: a mark the check halts at, as at an off. It writes no word of theirs, so a call out never refuses it, and
    one another hand writes can only stop a check. Answers whether a check runs to stop."""
    project, refused = _project()
    if refused is not None:
        return _answer({"stopping": False, "said": refused}, 1)
    where = machine.folder(project)
    running = machine.marked(where, machine.BEHIND, session, hooks.STOP_SECONDS + 60)
    if running:
        machine.mark(where, machine.STOP, session)
    return _answer({"stopping": running}, 0)


def drawn(session: str, at: str) -> int:
    """The band has drawn each report of the session's checks up to the one told at `at`: a mark that keeps it from
    drawing one again, and that the check waits for before its agent goes on."""
    project, refused = _project()
    if refused is not None:
        return _answer({"drawn": False, "said": refused}, 1)
    try:
        told = float(at)
    except ValueError:
        return _answer({"drawn": False}, 2)
    machine.mark(machine.folder(project), machine.DRAWN, session, at=told)
    return _answer({"drawn": True}, 0)


def where() -> int:
    """The project's machine folder, where the band reads proposals and its line; outside a git repository there is
    none, and the refusal says why."""
    project, refused = _project()
    if refused is not None:
        return _answer({"folder": None, "said": refused}, 1)
    return _answer({"folder": str(machine.folder(project))}, 0)


def versions() -> int:
    """Which version each Claude model of the person's sign-in is now, asked of Claude Code and kept for every place
    that names a reviewer (`models.ask`): whether it is another than before, so a pane open meanwhile is read anew."""
    project, refused = _project()
    if refused is not None:
        return _answer({"changed": False, "said": refused}, 1)
    return _answer({"changed": models.ask(machine.folder(project))}, 0)


def _project() -> tuple[Optional[Path], Optional[str]]:
    """The project of the folder the command runs in, or the sentence why there is none: no git repository, or no
    git to ask."""
    try:
        project = work.root(os.getcwd())
    except work.GitMissing:
        return None, words.NO_GIT
    if project is None:
        return None, words.NOT_GIT
    return (None, words.MACHINE_INSIDE) if machine.held_by(project) else (project, None)


def _refused(refused: Optional[str], verb: str) -> Optional[str]:
    """Why the person's own hand will not write here: inside a hook, or where there is no project."""
    if os.environ.get(machine.IN_HOOK):
        return words.in_hook(verb)
    return refused


def _out(project: Path, verb: str) -> Optional[str]:
    """Why the person's own hand will not write now: a call is out on this machine, of any session, and the person
    writes only between calls. A check's command gives way to them, and a session that was killed has none out."""
    where = machine.folder(project)
    unfinished.let_go(where)
    tools = watch.cleared(where)
    return _during(verb, tools[0]) if tools else None


def _during(verb: str, tool: str) -> str:
    """A call out, or a check's command a hook runs, which is inside the hook whatever its environment now says."""
    return words.in_hook(verb) if tool == watch.COMMAND else words.during_call(verb, tool)


def _ids(listed: str) -> list[str]:
    """The ids of the proposals a picker holds, from their comma list."""
    return [each for each in listed.split(",") if each]


def _waits(rest: list[str]) -> Optional[tuple]:
    """`--session <id> --waiting <ids>`, the proposals a session's picker holds as a comma list of ids, `--refused` with
    those of them the person turned down whole, or nothing: () for nothing, (session, ids, refused) for what was given,
    None where they are not so."""
    if not rest:
        return ()
    given = dict(zip(rest[::2], rest[1::2]))
    if (
        len(rest) != 2 * len(given)
        or not {"--session", "--waiting"} <= set(given) <= {"--session", "--waiting", "--refused"}
        or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", given["--session"])
    ):
        return None
    ids, refused = _ids(given["--waiting"]), _ids(given.get("--refused", ""))
    return (given["--session"], ids, refused) if all(each.isdigit() for each in ids + refused) else None


def _picked(rest: list[str]) -> Optional[tuple]:
    """--ticked, --shown, --filters, --lenses and --until, each at most once and in any order; None where they are not
    so. The filters are `off`, the person's no, or the list of the commands they said yes to, as JSON; the lenses are
    the names they ticked, one or more; and the last is the time after which nothing is written."""
    given = dict(zip(rest[::2], rest[1::2]))
    known = {"--ticked", "--shown", "--filters", "--lenses", "--until"}
    if len(rest) % 2 or len(given) != len(rest) // 2 or not set(given) <= known:
        return None
    try:
        ticked = [int(n) for n in given.get("--ticked", "").split(",") if n.strip()]
        said = given.get("--filters")
        filters = None if said is None else [] if said == "off" else json.loads(said)
        until = float(given["--until"]) if "--until" in given else None
    except ValueError:
        return None
    if until is not None and not math.isfinite(until):
        return None
    if said not in (None, "off") and not (isinstance(filters, list) and filters):
        return None  # a yes to nothing is neither
    lenses = lens.chosen(given["--lenses"].split(",")) if "--lenses" in given else None
    if "--lenses" in given and lenses is None:
        return None
    return ticked, given.get("--shown"), filters, lenses, until


def _answer(out: dict, code: int) -> int:
    """A verb's answer: JSON for the band, and at a person's own terminal what they read of it alone."""
    plain = _read(out) if sys.stdout.isatty() else None
    print(json.dumps(out, ensure_ascii=False) if plain is None else plain)
    return code


def _read(out: dict) -> Optional[str]:
    """An answer as a person reads it: who reviews each lens and who could, its sentence with each fault it names, or
    the folder it names; None where it has none of them."""
    if "choices" in out:
        return "\n".join([*(each["said"] for each in out["lenses"]), "", *(each["said"] for each in out["choices"])])
    said = out.get("said")
    return "\n".join([said, *out.get("faults", ())]) if said else out.get("folder")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
