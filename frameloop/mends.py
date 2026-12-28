"""What a draft of a plan is mended of before its form is read, so that a small mistake never sends a plan back.

A mend changes the form alone: an id, a link, a label, a field, which step a row stands in. What changes what counts
as evidence is never guessed: a command is not written, joined or cut, work with no check is asked of the person, and
a reason that fits two tasks goes back. Nor is a label ever made up or changed for another: the agent sorts the request
by the sieve, and one it left out goes back to it. Each mend is told in one line, the row and what it is now
(`words.mended`), and a sound draft comes back as it was sent. Nothing here runs once the person approved.
"""

from __future__ import annotations

import re
from collections import Counter, deque
from pathlib import Path
from typing import Optional

from frameloop import claims, ledger, piece, steps, words

ROW = (*ledger.ITEM_KEYS, ledger.REPLACES)  # the fields of a row, in a short answer or a full one
QUOTES = str.maketrans("", "", "«»\"'“”„‘’`")
YES = ("true", "1", "yes", "on")  # what a row's opening is sent as where it is meant so
USES = {  # what each kind of check that runs holds beside its words; it is checked in one go, and never opened later
    "command": ("command",),
    "untouched": ("paths",),
    "contract": ("command", *ledger.CONTRACT_KEYS),
}

UNSAID = {"how": "seen", "words": words.READ_ASK}  # the check of work sent with none, asked of the person


def mended(
    project: Path, draft: dict, held: Optional[dict] = None, once: bool = True, done: frozenset = frozenset()
) -> tuple[dict, list[str]]:
    """A draft with its small mistakes mended, and the line that tells each; `held` is the plan of the frame that a
    draft with a reason brings back, and `done` its finished tasks, by their words. Rows stand in the order they were
    sent, any made here after them, so the form names a row by the place the agent gave it; one sent twice is kept
    once, but without `once`."""
    told: list = []
    out = _fields(draft, (*ledger.DRAFT_KEYS, *ledger.PAIRS), str(draft.get("title")), told)
    rows = out.get("items")
    if not isinstance(rows, list):
        return _title(out, [], told), told
    bare = {
        n: each for n, each in enumerate(rows) if not (isinstance(each, dict) and claims.is_text(each.get("words")))
    }
    if bare:  # no row, or one with no words: the plan goes back, and names these alone, the rest of it mended
        ids = {n: each.get("id") if isinstance(each, dict) else None for n, each in bare.items()}
        whole = [{"id": ids[n], "words": f"{n}"} if n in bare else each for n, each in enumerate(rows)]
        out, _ = mended(project, {**out, "items": whole}, held, once=False, done=done)
        return {**out, "items": [bare.get(n, row) for n, row in enumerate(out["items"])]}, []
    rows, commands = map(list, zip(*(_row(project, each, told) for each in rows))) if rows else ([], [])
    rows, commands, again = _once(rows, commands, told) if once else (rows, commands, [])
    rows, names = _idents(rows, told)
    for sent, n in again:  # what names a row sent twice names the one that was kept
        names[sent] = list(dict.fromkeys([*names.get(sent, []), rows[n]["id"]]))
    find = _finder(rows, names)
    rows = _with_tasks(_as_served(rows, out.get("order"), find, held), find, draft.get("reason"), held, told)
    find = _finder(rows, {**{row["id"]: [row["id"]] for row in rows}, **names})
    rows = [_rests(project, row, find, told) for row in rows]
    rows = _unlooped(_turned(rows, told), told)
    rows, beside = _beside(rows, commands, told)
    out = _title({**out, "items": rows}, rows, told)
    return _only_listed(_less_finished(_steps(out, find, beside, told), held, done, told), held, told), told


def near(said) -> str:
    """Words as they compare where only their case, their spaces, their quotes and the stop at their end differ."""
    return " ".join(said.translate(QUOTES).casefold().split()).rstrip(".!?…") if isinstance(said, str) else ""


# What a reason is about.


def reasoned(draft: dict, frame: Optional[dict]) -> tuple[dict, list[str], list[str]]:
    """A draft whose reason names each row of the frame by its words, where it named one by words that differ in form
    alone, or by a number, a handle or an id that is one row's; the line that tells each; and a fault for each name
    that fits more than one, as which was meant is the agent's to say. A name no row has stays as it was sent."""
    told: list = []
    reason = draft.get("reason")
    if not isinstance(reason, dict):
        return draft, told, []
    reason = _fields(reason, ("words", "about", "kept"), str(draft.get("title")), told)
    if claims.is_text(reason.get("words")) and claims.UNSHOWN.search(reason["words"]):
        reason["words"] = _line(reason["words"])
        told.append(words.mended(reason["words"], "line"))
    about = reason.get("about")
    if frame is None or about is None:
        return {**draft, "reason": reason}, told, []
    fits, now, faults = _named_by(frame), [], []
    for sent in about if isinstance(about, list) else [about]:
        name = sent.get("words", sent.get("id")) if isinstance(sent, dict) else sent
        rows = fits(name)
        if len(rows) > 1:
            faults.append(words.reason_two(str(name), rows))
        elif rows and rows != [sent]:
            told.append(words.mended(rows[0], "meant", name=str(name)))
        now.append(rows[0] if len(rows) == 1 else sent)
    if now and all(isinstance(each, str) for each in now):
        now = list(dict.fromkeys(now))
    return {**draft, "reason": {**reason, "about": now if isinstance(about, list) else now[0]}}, told, faults


def _named_by(frame: dict):
    """What finds the words of the rows of a frame a name fits: its own words, else words near them, else each row that
    has it as its number, in the frame or in its plan, as its handle or as its id. A check's own words and id give the
    step it stands under (`_step_of`), as a row of a step is what a plan is brought back about."""
    tree, named, rows, checks = claims.Tree(frames={"": frame}), {}, [], {}

    def name(key, said: str) -> None:
        if key is not None and said not in named.setdefault(key, []):
            named[key].append(said)

    for claim in frame["claims"]:
        labels = claim.get("ledger") or {}
        for each, ident in [(claim, labels.get("id")), *((part, part.get("id")) for part in labels.get("parts") or [])]:
            rows.append(each["words"])
            name(ident, each["words"])
    for hold in frame["holds"]:
        said = _step_of(frame, hold)
        checks.setdefault(hold["words"], []).append(said)
        name((hold.get("ledger") or {}).get("id"), said)
    handles = steps.handles(tree)
    for claim in frame["claims"]:
        name(handles.get(("", claims.row_id("", claim))), claim["words"])
    for handle, check in steps.check_handles(tree).items():
        name(handle, check.words if check.hold is None else check.row["words"])
    for scope in [frame, *(claims.only(frame, plan) for plan in sorted(claims.plans(frame)))]:
        for n, _, said in piece.numbered(claims.Tree(frames={"": scope}))[0]:
            name(str(n), said)

    def fits(sent) -> list:
        said = _key(sent)
        if said is None or said in rows:
            return [said] if said else []
        if said in checks:
            return list(dict.fromkeys(checks[said]))
        for each in (said, MARKS.sub("", said.strip())):  # as it is, then without the marks the picker puts before it
            found = [row for row in dict.fromkeys(rows) if near(row) == near(each)] if near(each) else []
            found = found or [step for row, under in checks.items() if near(row) == near(each) for step in under]
            if near(each) and found:
                return list(dict.fromkeys(found))
        return named.get(CALLED.sub("", said.strip()).rstrip("."), [])

    return fits


def _step_of(frame: dict, hold: dict) -> str:
    """The step a check of the frame stands under, by its words: a command's own, a contract's that provides, and a path
    rule's the first that serves a task it rests on. A rule no step serves, as one the person gave, keeps its own."""
    if "untouched" not in hold:
        return hold["piece"] if "piece" in hold else hold["contract"]["provider"]
    scope = claims.only(frame, claims.plan_of(hold))
    ids = {ref.get("id") for ref in (hold.get("ledger") or {}).get("rests") or []}
    tasks = [each for each in scope["claims"] if (each.get("ledger") or {}).get("id") in ids - {None}]
    return next((said for task in tasks for said in ledger.above_parts(scope, task)), hold["words"])


MARKS = re.compile(r"^(?:\d+[a-z]?[.):]?\s+)?(?:Extra:\s*)?")  # as the picker draws them, «3  Extra: …»
CALLED = re.compile(r"^(?:task|row|extra|step)\s+|^#", re.IGNORECASE)  # before a number, a handle or an id


def _as_served(rows: list, order, find, held: Optional[dict]) -> list:
    """The rows, those of a step of the plan brought back resting on the tasks that step served as the person approved
    it, where none of them rests on any row: its task was left off, and nothing says that the step serves it no more."""
    served: dict = {}
    for task in held["claims"] if held else []:
        if task["owner"] == "parts" and task["narrows"] is None:
            for said in ledger.above_parts(held, task):
                served.setdefault(near(said), []).append(task["words"])

    def bare(row: dict) -> bool:
        links = _listed(row.get("rests"))
        return all(isinstance(ref, dict) and ref.get("kind") in ("lines", "external") for ref in links)

    under: dict = {}
    for step in _listed(order):
        tasks = served.get(near(step.get("words")), []) if isinstance(step, dict) else []
        carried = {ident for each in _listed(step.get("carries")) for ident in find(each)} if tasks else set()
        if all(bare(row) for row in rows if row["id"] in carried):
            under.update({ident: tasks for ident in carried})
    return [
        {**row, "rests": [*_listed(row.get("rests")), *under[row["id"]]]} if row["id"] in under else row for row in rows
    ]


def _with_tasks(rows: list, find, reason, held: Optional[dict], told: list) -> list:
    """The rows, and after them each task of the plan brought back that a row still rests on and none of them is, as
    the person approved it. A task the reason names that nothing here rests on stays in the frame as it is, and that is
    told: this plan lays out none of it."""
    if not held:
        return rows
    tasks = [claim for claim in held["claims"] if claim["owner"] == "parts" and claim["narrows"] is None]
    links = [ref for row in rows for ref in _listed(row.get("rests"))]
    names = [name for ref in links for name in ([ref.get("id"), ref.get("words")] if isinstance(ref, dict) else [ref])]
    about = ledger.abouts(reason.get("about")) if isinstance(reason, dict) else []
    out = []
    for task in tasks:
        ident, said = (task.get("ledger") or {}).get("id"), task["words"]
        if ident is None or any(row["id"] == ident or near(row["words"]) == near(said) for row in rows):
            continue
        if any(not find(name) and (name == ident or near(name) == near(said)) for name in names if name is not None):
            out.append(_as_approved(task, held))
            told.append(words.mended(said, "kept"))
        elif said in about:
            told.append(words.mended(said, "stays"))
    return [*rows, *out]


def _less_finished(draft: dict, held: Optional[dict], done: frozenset, told: list) -> dict:
    """A draft without each finished task of the plan brought back that it only repeats: its reason is not about the
    task, and each row it has under it the plan holds there too. The task and all of its work stay as they are, so
    nothing is asked about it, and a row the draft forgot there leaves nothing. A draft that has other work alone."""
    items = {row["id"]: row for row in map(ledger.set_out, draft["items"]) if isinstance(row.get("id"), str)}
    if not held or not done or not any(map(ledger.works, items.values())):
        return draft
    under = _under_tasks(held, set(ledger.abouts(draft["reason"].get("about"))))
    tasks = {ident for ident, row in items.items() if row["words"] in done and row["words"] in under}
    rests = {ident: _tasks_of(items, ident) for ident in items}
    before = None
    while tasks != before:  # one with a row of its own, or a row that serves another task too, is laid out again
        before = tasks
        tasks = {
            at
            for at in tasks
            if all(
                on <= tasks and _checked(items[row]) in under[items[at]["words"]]
                for row, on in rests.items()
                if at in on
            )
        }
    gone = {row for row, on in rests.items() if on & tasks}
    left = [row for row in draft["items"] if row.get("id") not in gone]
    if not gone or not any(ledger.works(ledger.set_out(row)) for row in left):
        return draft
    told += [words.mended(items[at]["words"], "stays") for at in items if at in tasks]
    order = [{**step, "carries": [at for at in step["carries"] if at not in gone]} for step in draft["order"]]
    return {**draft, "items": left, "order": [step for step in order if step["carries"]]}


def _under_tasks(held: dict, named: set) -> dict:
    """By the words of each task of a plan, how each row, command and item found under it is checked (`_checked`), but
    of a task the `named` words are about, as its own, one of its rows' or of a step that serves it."""
    reached, found = ledger.reach(held), {}
    tasks = {task["ledger"]["id"]: task["words"] for task in held["claims"] if "id" in (task.get("ledger") or {})}
    rows = [
        (part, claim["words"]) for claim in held["claims"] for part in (claim.get("ledger") or {}).get("parts") or []
    ]
    rows += [({**_ran(hold), "id": (hold.get("ledger") or {}).get("id")}, hold.get("piece")) for hold in held["holds"]]
    rows += [({**each, "check": None}, None) for each in held.get(claims.FOUND) or []]
    for said in tasks.values():
        found[said] = {_checked({"words": said, "check": None})}
    about = {said for said in found if said in named}
    for row, step in rows:
        for said in {tasks[at] for at in reached.get(row.get("id"), ()) if at in tasks}:
            found[said].add(_checked(row))
            about |= {said} if {row["words"], step} & named else set()
    return {said: rows for said, rows in found.items() if said not in about}


def _ran(hold: dict) -> dict:
    """A check of the frame that runs, or a path rule, as a row of a draft has it."""
    if "untouched" in hold:
        return {"words": hold["words"], "check": {"how": "untouched", "paths": hold["untouched"]}}
    how = "contract" if "contract" in hold else "command"
    return {"words": hold["words"], "check": {"how": how, "command": hold["command"]}}


def _checked(row: dict) -> tuple:
    """A row by its words and how it is checked: what is run or held, or what the person is asked."""
    check = row.get("check") or {}
    by = check.get("command") or check.get("paths") or (check.get("words") if check.get("how") == "person" else None)
    return near(row["words"]), check.get("how"), tuple(by) if isinstance(by, list) else by


def _tasks_of(items: dict, ident: str) -> set:
    """The ids of the tasks of a draft that a row serves, at any depth, itself one where it is a task."""
    seen, walk = set(), [ident]
    while walk:
        at = walk.pop()
        if at in items and at not in seen:
            seen.add(at)
            walk += _on(items[at])
    return {at for at in seen if ledger.declared(items[at])}


def _only_listed(draft: dict, held: Optional[dict], told: list) -> dict:
    """A draft without each task of the plan brought back that it only lists, nothing in it resting on the task: its
    work stands as approved, or the person left it for later. Laid out again it would lose that work, or be asked
    again. A draft with no work lists what it closes."""
    rows = draft["items"]
    if not held or not any(ledger.works(ledger.set_out(row)) for row in rows):
        return draft
    tasks = [claim for claim in held["claims"] if claim["owner"] == "parts" and claim["narrows"] is None]
    known = {near(task["words"]) for task in tasks if ledger.above_parts(held, task)}
    known |= {near(each["words"]) for each in held.get(claims.FOUND) or [] if each["provenance"] == "declared"}
    on = {ident for row in rows for ident in _on(row)}
    lists = [
        row
        for row in rows
        if near(row["words"]) in known and row["id"] not in on and not ledger.works(ledger.set_out(row))
    ]
    told += [words.mended(row["words"], "stays") for row in lists]
    return {**draft, "items": [row for row in rows if row not in lists]}


def _listed(sent) -> list:
    return sent if isinstance(sent, list) else [] if sent is None else [sent]


def _as_approved(task: dict, held: dict) -> dict:
    """A task of the frame as a row of a draft: its words and labels, and the check of its own a step carries."""
    labels = task["ledger"]
    row = {**ledger.kept_labels(labels), "words": task["words"], "check": None, "opening": False}
    parts = [part for claim in held["claims"] for part in (claim.get("ledger") or {}).get("parts") or []]
    for part in parts:
        if part["id"] == labels["id"]:
            row.update(check=part["check"], opening=part["check"] is None)
    for hold in held["holds"]:
        if (hold.get("ledger") or {}).get("id") == labels["id"] and "command" in hold:
            row["check"] = {"how": "command", "words": hold["words"], "command": hold["command"]}
    return row


# Words, fields and labels.


def _line(said):
    """Words over several lines, or with marks that show nothing, as the one line they read as, and the separator of
    the tool's own lines drawn as a dash; words in their form, and what is no text, as they were sent."""
    if not claims.is_text(said) or claims.shows(said):
        return said
    shown = claims.UNSHOWN.sub("", " ".join(said.split()))
    return words.unseparated(" ".join(shown.split()))


def _fields(held: dict, known: tuple, said: str, told: list, what: str = "fields") -> dict:
    """What `held` gives under the fields the form knows; any other is left out, as nothing would read it."""
    extra = [str(key) for key in held if key not in known]
    if extra:
        told.append(words.mended(said, what, names=words.listed(extra)))
    return {key: value for key, value in held.items() if key in known}


def _title(draft: dict, rows: list, told: list) -> dict:
    """A title on one line; an empty one takes the words of the first task, else of the first row, else of what the
    reason is about. With none of them it is left for the form to name."""
    sent, reason = draft.get("title"), draft.get("reason")
    tasks = [row["words"] for row in rows if ledger.declared(row)]
    about = ledger.abouts(reason.get("about")) if isinstance(reason, dict) else []
    said = [_line(each) for each in (sent, *tasks, *(row["words"] for row in rows), *about)]
    title = next((each for each in said if claims.is_text(each) and each.strip()), sent)
    if title == sent:
        return draft
    told.append(words.mended(title, "title"))
    return {**draft, "title": title}


def _row(project: Path, sent: dict, told: list) -> tuple[dict, Optional[str]]:
    """A row on one line, with the form's own fields, check and labels, and the command that stood beside its check."""
    said = _line(sent["words"])
    if said != sent["words"]:
        told.append(words.mended(said, "line"))
    row = _fields({**sent, "words": said}, ROW, said, told)
    if not isinstance(row.get("opening", False), bool):
        row["opening"] = str(row["opening"]).strip().lower() in YES
    row, beside = _check(project, row, told)
    return _unchecked(_risked(_labels(row, told), told), told), beside


def _check(project: Path, row: dict, told: list) -> tuple[dict, Optional[str]]:
    """How a row is checked, in the form of its kind of check, and the command that stood beside one that runs none,
    which checks something of its own. A check that says nothing is none, and one whose kind nothing it holds shows is
    left for the form to name: how a row is checked is never guessed."""
    sent, said = row.get("check"), row["words"]
    check = {"how": sent} if isinstance(sent, str) else sent
    if not isinstance(check, dict):
        return (row if check else {**row, "check": None}) if "check" in row else row, None
    check = {key: value for key, value in check.items() if value not in (None, "", [])}
    how = _how(check)
    if how is None:
        return (row if check else {**row, "check": None}), None
    if how != check.get("how") or isinstance(sent, str):
        check["how"] = how
        told.append(words.mended(said, "how", how=how))
    beside = check.pop("command", None) if "command" not in USES.get(how, ()) else None
    check = _fields(check, ("how", "words", *USES.get(how, ())), said, told, "unused")
    check = _check_words(check, said, told)
    for key in ("paths", "dependents"):
        if isinstance(check.get(key), str):
            check[key] = [check[key]]
    if isinstance(check.get("paths"), list):
        check["paths"] = [_rule(project, each, said, told) for each in check["paths"]]
    if row.get("opening"):  # what a review or a command answers for is settled by it, with nothing left to the person
        told.append(words.mended(said, "one-go"))
        row = {**row, "opening": False}
    return {**row, "check": check}, beside


def _risked(row: dict, told: list) -> dict:
    """An unknown sent as needing opening, with no check, is a risk: the person takes it as they approve the plan, and
    is asked about it no second time."""
    if row.get("role") != "unknown" or not row.get("opening") or row.get("check") is not None:
        return row
    told.append(words.mended(row["words"], "risk"))
    return {**row, "opening": False}


def _unchecked(row: dict, told: list) -> dict:
    """Work that says in no way how it is checked, or by a kind nothing it holds shows, read in the change where the
    person says that is enough: which check it needs is theirs to say, never guessed here."""
    full = ledger.set_out(row)
    check = full["check"]
    said = check is not None and not (isinstance(check, dict) and _how(check) is None)
    if said or full.get("provenance") != "proposed" or full["opening"] or full.get("role") == "unknown":
        return row
    told.append(words.mended(row["words"], "unchecked"))
    return {**row, "check": UNSAID}


def _how(check: dict) -> Optional[str]:
    """The kind of a check: the one it names, else the one that what it holds belongs to."""
    named = _known(check.get("how"), ledger.CHECKS)
    if named or "command" not in check:
        return named or ("untouched" if "paths" in check else None)
    return "contract" if any(key in check for key in ledger.CONTRACT_KEYS) else "command"


def _check_words(check: dict, said: str, told: list) -> dict:
    """The words of a check on one line, the row's own where it has none, with nothing told: they say the same of it.
    A question with no words is told, as the row's are no question and it goes back."""
    line = _line(check.get("words"))
    if line is None and check["how"] == "seen":  # filled in as the ledger is set out (`ledger.set_out`)
        return check
    if line is None and check["how"] == "person":
        told.append(words.mended(said, "check-words"))
    elif line is not None and line != check["words"]:
        told.append(words.mended(said, "line"))
    return {**check, "words": said if line is None else line}


def _rule(project: Path, sent, said: str, told: list):
    """A path of a path rule, one in full inside the project as the project writes it; any other as it was sent."""
    full = claims.is_text(sent) and Path(sent).is_absolute()
    path = _inside(project, sent) if full else None
    if path is None:
        return sent
    told.append(words.mended(said, "path", path=path))
    return path


CHANGE = ("target", "now", "ends_review", "command", "reason")  # what one change of an amend may hold


def amended(held, said_of) -> tuple[dict, list[str], bool]:
    """An amend as a list of changes, each with its reason on one line and its command by itself, and the line that
    tells each mend, by `said_of`, which gives the words of the row a change names. One change sent by itself, as a
    release before took it with a check of whatever kind that holds a command, is a list of one, and the last of the
    answer says so. That a review ends is no slip to mend: no field is read as saying it but the one that does. What
    is no object is left as it was sent, and so is a field beside the list, which would be a change lost."""
    told: list = []
    if not isinstance(held, dict):
        return held, told, False
    alone = "changes" not in held
    sent = [held] if alone else held["changes"]
    if not isinstance(sent, list):
        return held, told, alone
    changes = [_change(each, said_of(each), told) if isinstance(each, dict) else each for each in sent]
    return {**({} if alone else held), "changes": changes}, told, alone


def _change(held: dict, said: str, told: list) -> dict:
    """One change of an amend: its command out of the check it was sent in, and its reason on one line."""
    check = held.get("check")
    if isinstance(check, dict) and "command" in check and "command" not in held:
        held = {**{key: value for key, value in held.items() if key != "check"}, "command": check["command"]}
        if check.get("how", "command") != "command":
            told.append(words.mended(said, "how", how="command"))
        _fields(check, ("how", "command"), said, told, "unused")
    held = _fields(held, CHANGE, said, told)
    if claims.is_text(held.get("reason")) and claims.UNSHOWN.search(held["reason"]):
        held["reason"] = _line(held["reason"])
        told.append(words.mended(said, "line"))
    return held


def _inside(project: Path, path: str) -> Optional[str]:
    """A path as git names it from the top of the project, one in full too; None where it is not inside it."""
    for top in (project, project.resolve()):
        try:
            return claims.path_pattern(Path(path).relative_to(top).as_posix())
        except ValueError:
            continue
    return claims.path_pattern(path)


def _known(sent, allowed: tuple) -> Optional[str]:
    """The word of a list that was sent, in whatever case and with a space or a dash for its underscore."""
    said = re.sub(r"[\s-]+", "_", sent.strip().lower()) if isinstance(sent, str) else sent
    return next((each for each in allowed if each == said), None)


def _kind(row: dict) -> str:
    """What the plan holds a row as, by its labels and its check: a task, what the person asked for; work, proposed,
    checked, to be opened or unknown; or what was found."""
    if ledger.declared(row):
        return "task"
    proposed = row.get("provenance") == "proposed" or row.get("role") == "unknown"
    return "work" if proposed or row.get("check") is not None or row.get("opening") is True else "found"


def _labels(row: dict, told: list) -> dict:
    """Each label of a row as its list spells it, where it was sent in another case or with a space or a dash. One left
    out, or of no list, stays so, and the form sends the plan back for it: how a row is sorted is the agent's to say."""
    spelt = {key: _known(row.get(key), allowed) for key, allowed in ledger.LISTS.items()}
    now = {key: said for key, said in spelt.items() if said is not None and said != row[key]}
    if now:
        told.append(words.mended(row["words"], "labels", labels=words.listed([f"{k} {v}" for k, v in now.items()])))
    return {**row, **now}


# What a row is called, and what it rests on.


def _key(sent) -> Optional[str]:
    """An id as it was sent, a number by its digits."""
    return str(sent) if isinstance(sent, (str, int)) and not isinstance(sent, bool) else None


def _once(rows: list, commands: list, told: list) -> tuple[list, list, list]:
    """The rows with each sent twice kept once, the command beside each, and each id a row left out was sent under
    with the place of the one kept. What was found gives way to a task or work in its words, and a row to one that asks
    the person more (`_asks`), so nothing is built unasked for having been sent twice. Two rows whose checks differ both
    stay, for the form to name: which of them is meant is the agent's to say. One sent with no check takes the check of
    the other, and asks whether reading is enough only where reading is all that stands."""
    out, beside, places, again, bare = [], [], {}, [], set()
    for row, command in zip(rows, commands):
        unsaid = (row.get("check") or None) == UNSAID
        row = {**row, "check": None} if unsaid else row
        n = next((n for n in places.get(row["words"], []) if _alike(out[n], beside[n], row, command)), None)
        if n is None:
            n = len(out)
            places.setdefault(row["words"], []).append(n)
            out.append(row)
            beside.append(command)
        else:
            kept, left = (row, out[n]) if _asks(row) > _asks(out[n]) else (out[n], row)
            told.append(words.mended(row["words"], "once"))
            again += [(_key(each["id"]), n) for each in (kept, left) if _key(each.get("id")) is not None]
            check = kept.get("check") or left.get("check")
            out[n] = {**kept, **({"check": check} if check else {})}
            if _kind(left) != "found" or _kind(kept) != "task":  # a task rests on nothing the agent found
                rests = [one for sent in (kept, left) for one in _listed(sent.get("rests"))]
                out[n] = {**out[n], "rests": [one for k, one in enumerate(rests) if one not in rests[:k]]}
            beside[n] = beside[n] or command
        if unsaid:
            bare.add(n)
    for n in bare:
        if _open(out[n]) or _runs(out[n]):  # another question stands, or a check that says how: no word of this one
            line = words.mended(out[n]["words"], "unchecked")
            told[:] = [each for each in told if each != line]
        else:
            out[n] = {**out[n], "check": UNSAID}
    return out, beside, again


def _asks(row: dict) -> tuple:
    """How much a row asks of the person, against another in its words: work or a task before what was found, then that
    it stays open, a risk, or, of what was found, to leave it for later."""
    theirs = row.get("provenance") == "declared"
    return _kind(row) != "found", row.get("opening") is True, row.get("role") == "unknown", theirs


def _open(row: dict) -> bool:
    """Whether a row asks the person to leave it open or to take it as a risk."""
    return row.get("opening") is True or row.get("role") == "unknown"


def _runs(row: dict) -> bool:
    """Whether a row has a check that is no reading of the change."""
    check = row.get("check")
    return bool(check) and not (isinstance(check, dict) and _how(check) == "seen")


def _alike(row: dict, command, other: dict, beside) -> bool:
    """Whether two rows in the same words are one sent twice: one of them only found, or both of a kind and checked
    alike, or one of them with no check to tell them apart. A row left open or a risk is never one with a row that
    is run or asked, as the one that stayed could not say both."""
    if "found" in (_kind(row), _kind(other)):
        return True
    if _open(row) != _open(other) and (_runs(row) or _runs(other)):
        return False
    said = [each["check"] for each in (row, other) if each.get("check")]
    checks = [{"words": row["words"], **each} if isinstance(each, dict) else each for each in said]
    runs = {each for each in (command, beside) if each is not None}
    return _kind(row) == _kind(other) and checks[1:] in ([], checks[:1]) and len(runs) < 2


def _idents(rows: list, told: list) -> tuple[list, dict]:
    """The rows, each under an id in its form that no other has, and by each id sent the ids that stand for it now: an
    id given to two rows names them both."""
    own = {row["id"] for row in rows if isinstance(row.get("id"), str) and ledger.ID.fullmatch(row["id"])}
    out, used, names = [], set(), {}
    for row in rows:
        sent, ident = _key(row.get("id")), row.get("id")
        if sent != ident or ident not in own or ident in used:
            ident = _free(sent or "", own | used)
            told.append(words.mended(row["words"], "id", id=ident))
        used.add(ident)
        if sent is not None:
            names.setdefault(sent, []).append(ident)
        out.append({**row, "id": ident})
    return out, names


def _free(sent: str, taken: set) -> str:
    """The id nearest to the one sent that is in its form and not taken: a letter first, then `<id>.<n>`."""
    base = re.sub(r"[^A-Za-z0-9_.-]+", "-", sent).strip("-") or "1"
    base = (base if base[0].isalpha() else f"N{base}")[:28]
    return next(each for each in (base, *(f"{base}.{n}" for n in range(2, len(taken) + 3))) if each not in taken)


def _finder(rows: list, names: dict):
    """What finds the rows a name means: each one its id was given to, else the one alone whose words it is."""
    said: dict = {}
    for row in rows:
        said.setdefault(near(row["words"]), []).append(row["id"])

    def find(sent) -> list:
        key = _key(sent)
        alike = said.get(near(key), []) if near(key) else []
        return names.get(key) or (alike if len(alike) == 1 else [])

    return find


def _on(row: dict) -> list:
    """The ids of the rows a row rests on."""
    return [ref["id"] for ref in row.get("rests") or [] if ref["kind"] == "item"]


def _rests(project: Path, row: dict, find, told: list) -> dict:
    """What a row rests on, each link in its form: another row, lines of a file as they are there, or words. A link to
    a row that is not here is dropped, and the others stay. A link that only follows its row's new id is told there."""
    sent = row.get("rests")
    if sent is None:
        return {**row, "rests": []} if "rests" in row else row
    kept: list = []
    for one in sent if isinstance(sent, list) else [sent]:
        links = _links(project, one, find)
        others = [ref for ref in links if ref.get("id") != row["id"]]
        if not links:
            name = (one.get("id") or str(one.get("words") or "").strip() or one) if isinstance(one, dict) else one
            told.append(words.mended(row["words"], "nothing", id=str(name)))
        elif not others:
            told.append(words.mended(row["words"], "loop", id=row["id"]))
        elif others != [one] and not (isinstance(one, dict) and set(one) == {"kind", "id"} and one["kind"] == "item"):
            told += [words.mended(row["words"], "rests", link=_named(ref)) for ref in others]
        kept += others if others == [one] else [ref for ref in others if ref not in kept]  # one row named twice over
    return {**row, "rests": kept}


def _named(ref: dict) -> str:
    """A link as a line tells it."""
    if ref["kind"] == "lines":
        return f"{ref['path']}:{ref['from']}-{ref['to']}"
    return ref.get("id") or ref["words"]


A_NAME = re.compile(r"[A-Za-z]{0,2}[-_]?\d{1,3}(?:[._-]\d{1,3})*[a-z]?")  # as `T1` or `UP1.2` name a row, `PEP8` none
SPAN = re.compile(r"(.+?)(?::(\d+)(?:-(\d+))?)?")  # a file, and maybe its lines, as `notes.py:3-9` writes them


def _links(project: Path, one, find) -> list:
    """The links one that was sent means, whatever its form: none where it names a row and no row has the name."""
    ref = one if isinstance(one, dict) else {"id": one}
    kind, path = ref.get("kind"), ref.get("path")
    if kind == "item" and "id" in ref or path is None and kind != "external":
        named = find(ref.get("id")) or find(ref.get("words"))
        if named or kind == "item":
            return [{"kind": "item", "id": ident} for ident in named]
    said = _line(path or ref.get("words") or _key(ref.get("id")))
    if not claims.is_text(said) or not said.strip():
        return []
    first, last = ref.get("from"), ref.get("to")
    if path is None and "id" in ref:  # a link by its bare name: a file with its lines, or words
        path, first, last = SPAN.fullmatch(said).groups()
    lines = _lines(project, _line(path), first, last) if path is not None and kind != "external" else None
    if not lines and kind != "external" and A_NAME.fullmatch(said):  # the name of a row there is not
        return []
    return [lines or {"kind": "external", "words": said}]


def _lines(project: Path, path: str, first, last) -> Optional[dict]:
    """Lines of a file of the project, put in order and cut at its end, the whole of it where none of it is named; none
    where the file is not there."""
    place = _inside(project, path)
    count = ledger.lines_in(project, place) if place else 0
    ends = [int(n) for n in (first, last) if type(n) is int or isinstance(n, str) and n.isdecimal()]
    ends = sorted(min(max(n, 1), count) for n in ends) if ends and min(ends) <= count else [1, count]
    return {"kind": "lines", "path": place, "from": ends[0], "to": ends[-1]} if count else None


def _turned(rows: list, told: list) -> list:
    """A task the person declared rests on no work: where one was sent so, the work rests on it instead."""
    now = {row["id"]: row for row in rows}
    full = {ident: ledger.set_out(row) for ident, row in now.items()}
    for ident, item in full.items():
        proposed = [each for each in _on(item) if full[each].get("provenance") == "proposed"]
        for work in proposed if item.get("provenance") == "declared" else []:
            now[ident] = _unlinked(now[ident], work)
            if ident not in ledger.rested_on(now, work):
                rests = [*(now[work].get("rests") or []), {"kind": "item", "id": ident}]
                now[work] = {**now[work], "rests": rests}
            told.append(words.mended(item["words"], "served", id=work))
    return list(now.values())


def _unlinked(row: dict, ident: str) -> dict:
    return {**row, "rests": [ref for ref in row["rests"] if ref.get("id") != ident]}


def _unlooped(rows: list, told: list) -> list:
    """Rows that rest on each other in a round keep the links that lead to a task, and lose the one that closes it."""
    now = {row["id"]: row for row in rows}
    users: dict = {ident: [] for ident in now}
    for ident, row in now.items():
        for on in _on(row):
            users[on].append(ident)
    tasks = [ident for ident, row in now.items() if ledger.declared(row)]
    near: dict = {}  # each row by how soon it is met from the tasks, along what rests on them
    for start in [*tasks, *now]:
        ahead = deque([start])
        while ahead:
            at = ahead.popleft()
            if at not in near:
                near[at] = len(near)
                ahead.extend(users[at])
    for ident in now:
        for on in _on(now[ident]):
            if near[on] > near[ident] and ident in ledger.rested_on(now, on):
                now[ident] = _unlinked(now[ident], on)
                told.append(words.mended(now[ident]["words"], "loop", id=on))
    return list(now.values())


def _beside(rows: list, commands: list, told: list) -> tuple[list, dict]:
    """The rows, and after them each command that stood beside a row's check as work of its own, in that row's words
    and for the same task; with the id of each by the id of the row it stood beside. It has the labels of that row, but
    is proposed where the person declared the row, as how it is checked is the agent's."""
    out, beside = list(rows), {}
    for row, command in zip(rows, commands):
        if command is None:
            continue
        beside[row["id"]] = ident = _free(row["id"], {each["id"] for each in out})
        theirs = ledger.declared(row)
        labels = {key: row[key] for key in ledger.LISTS if key in row}
        labels = {**labels, "provenance": "proposed"} if theirs else labels
        serves = [{"kind": "item", "id": row["id"]}] if theirs else row.get("rests") or []
        check = {"how": "command", "words": row["words"], "command": command}
        out.append({"id": ident, "words": row["words"], **labels, "rests": serves, "check": check})
        told.append(words.mended(row["words"], "beside"))
    return out, beside


# The steps.


def _steps(draft: dict, find, beside: dict, told: list) -> dict:
    """The steps of a draft: each with words of its own, carrying work alone, each row in the later step that names it,
    all the work in some step, and in the order their rows rest. Where a row is out of its form, the form names that
    first."""
    items = [ledger.set_out(row) for row in draft["items"]]
    try:
        for n in range(len(items)):
            ledger.in_form(items, n, "items")
    except claims.Unformed:
        return draft
    work = {item["id"]: item["words"] for item in items if ledger.worked(item)}
    sent, reason = draft.get("order"), draft.get("reason")
    closes = isinstance(reason, dict) and {item["words"] for item in items} == set(ledger.abouts(reason.get("about")))
    if not work or sent == [] and closes:  # the named tasks alone, with no step: a close of them
        return draft
    steps = _carried(sent if isinstance(sent, list) else [sent], work, find, beside, told) if sent else []
    if not steps:
        return _one_step(draft, items, work, told)
    called = _called(steps, items, told)
    _taken_in(steps, items, work, beside, told)
    steps = _ordered(steps, items, draft["title"], told)
    return {**draft, "items": _joined(draft["items"], steps, called, find, told), "order": steps}


def _one_step(draft: dict, items: list, work: dict, told: list) -> dict:
    """A draft with no steps, all its work in one: in the title's words, as a short answer's is with nothing told
    (`ledger.expanded`), else in a row's where a task has the title's."""
    title = ledger.title_step(draft["title"])
    names = [said for said in (title, *work.values()) if len(said) <= ledger.ROW_CHARS]
    said = next((each for each in names if _own(each, list(work), items, [])), words.WHOLE_STEP)
    if said == title and draft.get("order") is None:
        return draft
    told.append(words.mended(said, "whole"))
    return {**draft, "order": [{"words": said, "carries": list(work)}]}


def _taken_in(steps: list, items: list, work: dict, beside: dict, told: list) -> None:
    """Each row to work that no step carries put in a step of its own, the last, in its words; where a task or a step
    has those, in the last step there is. Of a risk nothing is told, as nobody works on it and it stands closed once
    the person approves."""
    carried = {ident for step in steps for ident in step["carries"]}
    risks = {item["id"] for item in items if item["role"] == "unknown" and not item["opening"]}
    for ident, said in work.items():
        if ident in carried:
            continue
        carries = [each for each in (ident, beside.get(ident)) if each]
        carried |= set(carries)
        if _own(said, carries, items, steps):
            steps.append({"words": said, "carries": carries})
            if ident not in risks:
                told.append(words.mended(said, "alone"))
        else:
            told.append(words.mended(said, "last", step=str(steps[-1]["words"])))
            steps[-1]["carries"] += carries


def _step(sent, n: int, told: list) -> tuple[dict, str]:
    """A step on one line, with the form's own fields alone, a bare name being a step of that row; and what it is told
    by, its words, or its number where it has none."""
    step = sent if isinstance(sent, dict) else {"words": None, "carries": [sent]}
    said = _line(step.get("words"))
    if said != step.get("words"):
        told.append(words.mended(said, "line"))
    name = str(said or words.NO_NAME_STEP.format(n=n))
    step = _fields({**step, "words": said}, ledger.STEP_KEYS, name, told)
    carries = step.get("carries")
    listed = carries if isinstance(carries, list) else [] if carries is None else [carries]
    return {**step, "carries": [each.get("id") if isinstance(each, dict) else each for each in listed]}, name


def _carried(sent: list, work: dict, find, beside: dict, told: list) -> list:
    """Each step with the work it carries, `work` by its ids, and with a row the command that stood beside it. An id two
    rows were given, named by two steps, is one of them in each; a row named by two steps stays in the later; and a step
    left with no work is left out."""
    steps, names = map(list, zip(*(_step(each, n, told) for n, each in enumerate(sent, 1))))
    times = Counter(_key(each) for step in steps for each in step["carries"])
    turn: Counter = Counter()
    for step, name in zip(steps, names):
        carries: list = []
        for each in step["carries"]:
            key, ids = _key(each), find(each)
            if times[key] > 1 and len(ids) > 1:
                ids = ids[turn[key] :][:1] or ids[-1:]
            turn[key] += 1
            found = [ident for ident in [*ids, *(beside.get(each) for each in ids)] if ident in work]
            if not found:
                told.append(words.mended(name, "dropped", id=str(each)))
            carries += [ident for ident in found if ident not in carries]
        step["carries"] = carries
    last = {ident: k for k, step in enumerate(steps) for ident in step["carries"]}
    for k, step in enumerate(steps):
        for ident in [each for each in step["carries"] if last[each] != k]:
            told.append(words.mended(work[ident], "later", step=names[last[ident]]))
        step["carries"] = [each for each in step["carries"] if last[each] == k]
        if not step["carries"]:
            told.append(words.mended(names[k], "empty"))
    return [step for step in steps if step["carries"]]


def _own(said, carries: list, items: list, steps: list) -> bool:
    """Whether words can be a step's own: none of these steps has them, nor a task or a row it does not carry."""
    if not claims.is_text(said) or not said.strip() or said in ledger.step_words(steps):
        return False
    return not ledger.others_words({"words": said, "carries": carries}, items)


def _called(steps: list, items: list, told: list) -> dict:
    """Each step with no words of its own given those of a row it carries; and by the words sent, the words now. One
    whose rows have none to give is left for the form to name."""
    called = {}
    for k, step in enumerate(steps):
        if _own(step["words"], step["carries"], items, steps[:k]):
            continue
        rows = [item["words"] for item in items if item["id"] in step["carries"]]
        said = next((each for each in rows if _own(each, step["carries"], items, steps)), None)
        if said is not None:
            called[str(step["words"])] = said
            step["words"] = said
            told.append(words.mended(said, "called"))
    return called


def _ordered(steps: list, items: list, title: str, told: list) -> list:
    """The steps, each after those its rows rest on, else as they were sent. A task's own check waits for the work under
    it, so none stands after a task it rests on. Steps that rest on each other have no right order, and keep the one
    they came in."""
    tasks = {item["id"] for item in items if ledger.declared(item)}
    at = {ident: k for k, step in enumerate(steps) for ident in step["carries"] if ident not in tasks}
    under: list = [set() for _ in steps]
    for item in items:
        if item["id"] in at:
            under[at[item["id"]]] |= {at[on] for on in _on(item) if on in at} - {at[item["id"]]}
    if all(on < k for k, each in enumerate(under) for on in each):
        return steps
    deep = [_beyond(under, k) for k in range(len(steps))]
    left, out = list(range(len(steps))), []
    while left:
        out.append(next(k for k in left if not any(on in left and k not in deep[on] for on in under[k])))
        left.remove(out[-1])
    if out == sorted(out):
        return steps
    told.append(words.mended(title, "order"))
    return [steps[k] for k in out]


def _beyond(under: list, start: int) -> set:
    """Every step a step rests on, at any depth."""
    seen, ahead = set(), [start]
    while ahead:
        for on in under[ahead.pop()] - seen:
            seen.add(on)
            ahead.append(on)
    return seen


def _joined(rows: list, steps: list, called: dict, find, told: list) -> list:
    """Each contract naming the steps it joins by their words, where it named one by a row that step carries, by its
    words near enough, or by the words it was sent under. A name no step has is left for the form to name."""
    at = {ident: step["words"] for step in steps for ident in step["carries"]}
    alike = {near(said): said for said in ledger.step_words(steps)}

    def step(sent: str) -> str:
        said = called.get(sent, sent)
        carried = [at[ident] for ident in find(sent) if ident in at]
        return said if said in at.values() else alike.get(near(said)) or next(iter(carried), sent)

    out = []
    for row in rows:
        check = row.get("check") or {}
        if check.get("how") == "contract":
            provider = step(check["provider"])
            others = [each for each in dict.fromkeys(map(step, check["dependents"])) if each != provider]
            if [provider, *others] != [check["provider"], *check["dependents"]]:
                told.append(words.mended(row["words"], "steps", steps=words.listed([provider, *others])))
                row = {**row, "check": {**check, "provider": provider, "dependents": others}}
        out.append(row)
    return out
