"""The review of a finished step: one call to the person's own Claude, given the step's words, its rows and its numbered
change, which answers yes or no for each row and says in one sentence what it answered from. That answer is the check:
no code overrules it, and nothing in its sentence changes it.

The request was measured, so it is made here in that one form, down to the bytes: the instruction, the JSON it reads,
the form its answer is held to, and the change as git tells it, whole functions around it where they fit. What is
code is sent with its comments; tests, documents, files a program made, files git hides, files named as keys and any
stretch that holds a secret are not.

A review is kept in a file of its own at the step's address, a hook's own write, and counts only by the bytes the
watch vouches for, so one another program writes answers nothing."""

from __future__ import annotations

import contextlib
import hashlib
import json
import re
import shutil
import sys
import time
from pathlib import Path, PurePosixPath
from typing import NamedTuple, Optional

from frameloop import claims, intent, lens, limits, machine, once, piece, router, screen, watch, words, work
from frameloop import now as running

VERSION = 1  # the form of a review's record
ALONE = '{"disableAllHooks":true}'  # the settings a call is given: none of the person's
APART = (  # what keeps a start of the person's own Claude to what it is asked: nothing of theirs loaded, nothing kept
    *("--tools", ""),
    "--safe-mode",
    *("--setting-sources", ""),
    *("--settings", ALONE),
    "--strict-mcp-config",
    "--disable-slash-commands",
    "--no-session-persistence",
)
RUNS_IN = "writer"  # the empty folder of the machine folder a call is made from, where every hook stands aside
KEPT_TRIES = 3  # tries at keeping an answer that was paid for, each a wait for the watch's lock
CALL_SECONDS = 180  # one call's own bound, or the turn's time left where that is shorter
SPARE_SECONDS = 60  # what a turn's end keeps for git, its lock and its row
TRIES = 2  # a call that failed is made once more, and no more
# What Claude Code is told where a request may go out once alone: it asks the API again by itself where a call failed,
# and once more, whole, where an answer broke off as it came.
ONCE = {"CLAUDE_CODE_MAX_RETRIES": "0", "CLAUDE_CODE_DISABLE_NONSTREAMING_FALLBACK": "1"}
LATER = (words.NO_TIME, words.STOPPED, words.STOPPED_OTHER)  # why a call was not made that a later turn's end may make
NO_MODEL = 404  # what the API answers for a model the account does not have
USAGE = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
NAMED = re.compile(r"[A-Za-z0-9][\w.:/@\[\]-]{0,127}")  # a model or an effort, never an option of the command
WIDE_BYTES = 16 * 1024  # one file's change with whole functions around it is sent up to this; past it, three lines
NEAR_BYTES = 64 * 1024  # and so is a step's: past it, every file's change is told with three lines
LIMIT_BYTES = 256 * 1024  # a step's change past this is not sent
PLAIN = ("--no-color", "--no-ext-diff", "--no-textconv", "--no-renames")
WIDE = ("--unified=3", "--function-context", "--inter-hunk-context=16")
NEAR = ("--unified=3", "--inter-hunk-context=0")
BARE = ("--unified=0", "--inter-hunk-context=0")
# A file or folder that holds keys, by its name: what tools keep a sign-in in, and private keys.
KEYS = {".git-credentials", ".htpasswd", ".kube", ".netrc", ".npmrc", ".pgpass", ".pypirc", ".ssh", "auth.json"}
KEYS |= {"credentials", "id_dsa", "id_ecdsa", "id_ed25519", "id_rsa", "kubeconfig"}
KEY_ENDINGS = (".env", ".key", ".p8", ".pem", ".ppk", ".tfstate", ".tfvars", ".tfvars.json")
# A word of a file's name, or a folder's whole name, that has a file of data hold keys; code so named is code.
KEY_WORDS = {"credential", "credentials", "secret", "secrets"}
KEY_DATA = (".cfg", ".conf", ".ini", ".json", ".properties", ".toml", ".xml", ".yaml", ".yml")
# Why a step was not reviewed, as its record says beside the reason: later work took all its lines, a secret stands in
# its code or nothing was changed for it, which its worker can mend (`MENDABLE`), or anything else, which the person is
# asked about. A record with none is one an older release kept.
TAKEN, SECRET, NOTHING, ASKED = "taken", "secret", "nothing", "asked"
MENDABLE = (SECRET, NOTHING)
ADDED = re.compile(r"(?m)^\[\d+\]\x20\+(.*)$")  # a line a numbered change adds
PRIVATE = ("key", "hidden", "secret")  # why a file, or a line of one, is held back from a request
GENERATED = "linguist-generated"  # what a project marks a file a program made with: what makes it is told already
RUST_TESTS = {"tests.rs", "test.rs"}  # Rust's own names for a file of tests, which no folder marks
FILE_HEAD = re.compile(r"^diff\x20--git\x20(.*)$", re.M)  # where a file's change starts in git's own diff
HEADING = re.compile(r"(?m)^(@@\x20[^@\n]*\x20@@).*$")
# One answer: the changed lines it rests on, what they do, and yes or no.
ENTRY = {
    "type": "object",
    "additionalProperties": False,
    "required": ["lines", "sentence", "verdict"],
    "properties": {
        "lines": {"type": "array", "items": {"type": "integer"}},
        "sentence": {"type": "string"},
        "verdict": {"type": "string", "enum": ["yes", "no"]},
    },
}


class Large(Exception):
    """A step's change past LIMIT_BYTES, by its size in bytes."""


class Span(NamedTuple):
    """One stretch of a step's work: the two trees it lies between, the paths of it that are the step's own, and those
    a snapshot at either end recorded as hidden."""

    before: str
    after: str
    paths: tuple
    hidden: frozenset = frozenset()


def spans(project: Path, where: Path, held: work.Chain, cid: str, left: bool = False) -> list[Span]:
    """A finished step's work from the chain, each of its turns that changed any, two joined into one where the later
    began at the work the earlier left, so what the later undid is in neither, and one in which any step took in an
    earlier turn's edits in the place of each since those, as its windows are (`piece.walked_from`); its own lines
    alone, as `own_step` takes them, and no path of another step's. From the first turn whose work another step has
    changed since, up to the step's last done, it is one, so a review reads the work as it stands and never a line that
    is gone. That of a step its plan `left` out is one from its first turn up to now, as other steps went on with it."""
    runs: list = []
    for n in piece.turns(held, cid):
        at = piece.walked_from(held, n)
        if at is None or (held.snaps[at].tree == held.snaps[n].tree and not piece.left_in(held.snaps[n], cid)):
            continue
        while runs and runs[-1][0] >= at:
            runs.pop()
        if runs and (at < runs[-1][1] or held.snaps[runs[-1][1]].tree == held.snaps[at].tree):
            runs[-1] = (runs[-1][0], n)
        else:
            runs.append((at, n))
    done = piece.last_done(held, cid)
    upto = len(held.snaps) - 1 if left else max(runs[-1][1] if runs else 0, done[0] if done else 0)
    others = (piece.moved_by(project, where, held, cid, n, upto) or () for _, n in runs)
    since = next((k for k, by in enumerate(others) if left or set(by) - {cid}), None)
    through = since is not None  # its last span goes through turns of other steps
    if through:
        runs[since:] = [(runs[since][0], upto)]
    own = piece.own_paths(project, where, held, cid, held.snaps[runs[-1][1]].tree) if runs else None
    found = []
    for at, n in runs:
        sides = held.snaps[at].tree, held.snaps[n].tree
        hidden = frozenset(work.hidden(where, sides[0]) | work.hidden(where, sides[1]))
        if own is not None:
            every = through and (at, n) == runs[-1]
            sides = piece.own_step(project, where, held, at, n, own, frozenset({cid}), every)
        paths = tuple(path for path in work.changed(project, where, *sides) if own is None or path in own)
        if paths:
            found.append(Span(*sides, paths, hidden))
    return found


def unread(project: Path, where: Path, held: work.Chain, cid: str, tree: str) -> list[str]:
    """The step's own files a review would be sent and nobody can read now, so nothing says what they hold."""
    own = piece.own_paths(project, where, held, cid, tree) or ()
    closed = [
        path
        for path in sorted(own)
        if not _keyed(path) and _kind(path) == intent.CODE and work.unreadable(project, path)
    ]
    hidden = work.hidden(where, tree) if closed else ()
    return [path for path in closed if path not in hidden]


def change(project: Path, where: Path, held: list) -> tuple[str, dict]:
    """The change of a step's spans as a review reads it, file by file, before its lines are numbered: whole functions
    around each change while they fit, else three lines; and by path, why each path left out is. Large where even the
    plain change is past LIMIT_BYTES."""
    left: dict = {}
    sent = [(span, path) for span in held for path in _sent(project, where, span, left)]
    text = _whole(project, where, sent, WIDE, left)
    if _size(text) > NEAR_BYTES:
        text = _whole(project, where, sent, NEAR, left)
    if _size(text) > LIMIT_BYTES:
        raise Large(_size(text))
    return text, left


def _whole(project: Path, where: Path, sent: list, flags: tuple, left: dict) -> str:
    """Every file's change, one after another; with whole functions, no further than the first past NEAR_BYTES."""
    found, size = [], 0
    for span, path in sent:
        found.append(_file(project, where, span, path, flags, left))
        size += _size(found[-1])
        if flags is WIDE and size > NEAR_BYTES:
            break
    return "".join(found)


def _size(text: str) -> int:
    return len(text.encode("utf-8"))


def _papers(project: Path, where: Path, held: list, count: int, size: int, left: dict) -> str:
    """What a step's spans change in documents, for the lenses alone, its lines numbered on after the `count` of the
    code's; Large where it is past LIMIT_BYTES with the `size` of the code's. What is held back from it goes into
    `left` as with the code's."""
    kept: dict = {}
    sent = [(span, path) for span in held for path in _sent(project, where, span, kept, intent.DOC)]
    text, _ = numbered(_whole(project, where, sent, NEAR, kept), count)
    left.update({path: why for path, why in kept.items() if why in ("secret", "unlined")})
    if size + _size(text) > LIMIT_BYTES:
        raise Large(size + _size(text))
    return text


def _sent(project: Path, where: Path, span: Span, left: dict, kind: str = intent.CODE) -> list[str]:
    """The paths of a span a review may read, code or the `kind` asked for, each other one put in `left` with why."""
    hidden = span.hidden | work.hidden(where, span.before) | work.hidden(where, span.after)
    bare = machine.folders(where / RUNS_IN)  # empty, for what git answers only where nothing stands in its way
    hidden |= work.hides(project, span.paths, bare)  # the lists kept of them may be gone, or another hand's
    made, found = work.marked(project, where, span.after, GENERATED, span.paths), []
    for path in span.paths:
        why = "key" if _keyed(path) else "hidden" if path in hidden else "generated" if path in made else _kind(path)
        if why == kind:
            found.append(path)
        else:
            left[_readable(path)] = why
    return found


def readable(project: Path, where: Path, tree: str, paths) -> list[str]:
    """Those of the paths whose code a review would be sent, as the snapshot `tree` holds them."""
    return _sent(project, where, Span(tree, tree, tuple(sorted(paths))), {}) if paths else []


def _readable(text: str) -> str:
    """git's own words as a request can hold them: each byte that is not UTF-8, which git's answer keeps as an escape
    no text can carry, shown as the replacement character."""
    return text.encode("utf-8", "surrogateescape").decode("utf-8", "replace")


def _keyed(path: str) -> bool:
    """Whether a path is named as a file that holds keys, or lies in a folder so named: a file of data by a word of its
    name too, as `client_secret.json`, or by its folder's name."""
    *folders, name = parts = path.lower().split("/")
    if any(part.startswith(".env") or part in KEYS or part.endswith(KEY_ENDINGS) for part in parts):
        return True
    return name.endswith(KEY_DATA) and not KEY_WORDS.isdisjoint([*folders, *re.split(r"[^a-z]+", name)])


def _kind(path: str) -> str:
    """Whether a path is a test, a document or code, as `intent.kind` has it, Rust's own test files tests too."""
    name = PurePosixPath(path).name.lower()
    return intent.TEST if name in RUST_TESTS or name.endswith("_tests.rs") else intent.kind(path)


def _file(project: Path, where: Path, span: Span, path: str, flags: tuple, left: dict) -> str:
    """One file's change: with whole functions where they were asked for, fit and hold no secret, else with three
    lines; where those hold one, with no line around it, each stretch that holds it taken out."""
    text = _diff(project, where, span, path, flags) if flags is WIDE else None
    if text is None or _size(text) > WIDE_BYTES or screen.secret_in(text):
        text = _diff(project, where, span, path, NEAR)
    if text is None:
        raise work.GitFailed()
    if _size(text) > LIMIT_BYTES:
        raise Large(_size(text))
    if screen.secret_in(text):
        left[_readable(path)] = "secret"
        text, _ = screen.cut(_diff(project, where, span, path, BARE) or "")
        text = HEADING.sub(r"\1", text or "")
    if not numbered(text)[1]:  # its mode alone, or bytes git shows no line of
        if text:
            left[_readable(path)] = "unlined"
        return ""
    return text


def _diff(project: Path, where: Path, span: Span, path: str, flags: tuple) -> Optional[str]:
    """git's own diff of one path between a span's two trees; None where git gives none."""
    asked = ("--literal-pathspecs", "diff", *PLAIN, *flags, span.before, span.after, "--", path)
    said = work.git(project, *asked, more=work.store(project, where))
    return None if said is None else _readable(said)


def numbered(text: str, count: int = 0) -> tuple[str, int]:
    """A change with each line it adds or takes out numbered on from `count`, and the last number. A line inside a hunk
    alone is one, so no file's heading is; and a text is cut at its newlines alone, a carriage return before one
    dropped, so no other mark inside a line moves the numbers after it."""
    inside, found = False, []
    for line in text.split("\n")[:-1]:
        line = line[:-1] if line.endswith("\r") else line
        inside = line.startswith("@@ ") or (inside and not FILE_HEAD.match(line))
        if inside and line[:1] in ("+", "-"):
            count += 1
            line = f"[{count}] {line}"
        found.append(f"{line}\n")
    return "".join(found), count


def request(task: str, rows, text: str, lenses=(), scope: bool = True, papers: str = "") -> dict:
    """What a review is asked: the step's words, each row's own, and its numbered change, in the measured form. Each
    lens ticked has its question beside the rows; with Scope off the lenses stand alone, and the rows only say what
    was asked for. What the step changed in documents, `papers`, goes to lenses that stand alone, apart from the
    code: no answer to a row is ever given beside it."""
    ids = [f"I{n}" for n in range(1, len(rows) + 1)]
    data = {"task": task, "patch": text}
    asked, instruction, room = {}, words.REVIEW_INSTRUCTION, min(600 * len(rows) + 1000, 8192)
    if scope:
        data["items"] = [{"id": name, "item": said} for name, said in zip(ids, rows)]
        asked["items"] = {
            "type": "object",
            "additionalProperties": False,
            "required": ids,
            "properties": {name: ENTRY for name in ids},
        }
    else:
        data["context"], instruction, room = list(rows), words.lenses_alone(bool(papers)), 1000
        data.update({"documents": papers} if papers else {})
    if lenses:
        data["lenses"], asked["lenses"] = lens.asked(lenses), lens.form(lenses)
        instruction = f"{instruction} {words.lenses_beside()}" if scope else instruction
    return {
        "instructions": instruction,
        "prompt": json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
        "schema": {
            "type": "object",
            "additionalProperties": False,
            "required": list(asked),
            "properties": asked,
        },
        "max_output_tokens": room + lens.MORE_TOKENS * len(data.get("lenses", ())),
    }


def _secret(sent: dict) -> Optional[str]:
    """The kind of the first secret a request holds, each of its texts read as it was written. As it is sent, the sign
    for a line's end joins two lines into one word, and the one before a quote hides the key it opens."""
    left = [json.loads(sent["prompt"])]
    for each in left:  # which grows as it is read
        left.extend(each.values() if isinstance(each, dict) else each if isinstance(each, list) else ())
    return screen.secret_in(*(each for each in left if isinstance(each, str)))


class Step(NamedTuple):
    """A finished step as it is reviewed: its plan, its words, its address, the words of each row asked about, each
    step's words by its claim id, to name one that took its lines over, the lenses ticked, whether Scope is, so the
    rows are answered, what was asked for where lenses are asked with no row, each of its rows or what its commands
    show, the lenses with a reviewer of their own, by who (`lens.apart`), whether the lenses read what it changed in
    documents too, and the plans open now, whose calls written down are never let go."""

    plan: str
    words: str
    address: str
    rows: tuple
    names: Optional[dict] = None
    lenses: tuple = ()
    scope: bool = True
    shown: tuple = ()
    apart: tuple = ()
    documents: bool = False
    plans: tuple = ()


class Sent(NamedTuple):
    """What of a step's change may be sent: its code, each line numbered, and what it changed in documents, numbered on
    from there, for the lenses alone; what a record keeps of it, with why there is no code; and why the documents
    cannot go with it, where they are asked for and cannot."""

    patch: str
    papers: str
    kept: dict
    shut: Optional[str] = None

    def digest(self) -> str:
        return hashlib.sha256((self.patch + self.papers).encode("utf-8")).hexdigest()


def reviewer(event: dict) -> tuple[Optional[str], Optional[str]]:
    """The session's own model and effort, as the turn's end event names them; None for one it does not."""
    effort = event.get("effort")
    named = event.get("model"), effort.get("level") if isinstance(effort, dict) else None
    model, level = (said if isinstance(said, str) and NAMED.fullmatch(said) else None for said in named)
    return model, level


def step(
    project: Path,
    where: Path,
    held: work.Chain,
    cid: str,
    asked: Step,
    who: tuple,
    deadline: float,
    named: Optional[router.Named] = None,
) -> tuple:
    """One step's review made and kept: its record, or why it could not be asked now, which the next turn's end is
    owed; and what it took, as (model calls, tokens). A review that breaks is kept as not reviewed with what broke.
    `named`, the model the person named to review, is asked first; where it gave no answer, the record given back says
    under `instead` which it was and why, for this turn's end alone: none of that is kept."""
    try:
        machine.folders((where / name_of(asked)).parent)  # a link on the way is found before any call is paid for
        found, why, took = _review(project, where, held, cid, asked, who, deadline, named)
        if why is not None:
            return None, why, took
        instead = found.pop("instead", None)
        record = _keep(where, asked, found)
        if record is None:
            return None, words.READING_LOCKED, took
        return {**record, **({"instead": instead} if instead else {})}, None, took
    except machine.Linked:
        return None, words.MACHINE_LINKED, (0, 0)
    except Exception as broke:  # nothing of a review is worth the turn's end
        found = {"why": words.REVIEW_BROKEN.format(error=type(broke).__name__)}
        return _keep(where, asked, found) or {"rows": [{"words": said} for said in asked.rows], **found}, None, (0, 0)


def _patched(project: Path, where: Path, held: work.Chain, cid: str, asked: Step) -> Sent:
    """A step's change as it is sent; with no code, why there is none that asking again as it stands could mend."""
    papers, shut = "", None
    try:
        own = spans(project, where, held, cid)
        if not own:
            taken = piece.taken_by(project, where, held, cid, held.snaps[-1].tree)
            named = [asked.names[each] for each in taken if each in (asked.names or {})]
            why = words.taken_over(named) if named else words.NO_WORK  # that of a plan gone since is not named
            return Sent("", "", {"why": why, "cause": TAKEN if taken else NOTHING})
        text, left = change(project, where, own)
        patch, count = numbered(text)
        try:
            papers = _papers(project, where, own, count, _size(patch), left) if asked.documents else ""
        except Large as large:  # the rows are answered all the same, as none of it goes with them
            shut = words.review_too_large(large.args[0], LIMIT_BYTES, papers=True)
    except Large as large:
        why = words.review_too_large(large.args[0], LIMIT_BYTES)
        return Sent("", "", {"why": why, "large": large.args[0]})
    except work.GitFailed:
        return Sent("", "", {"why": words.GIT_UNSHOWN})
    more = {"documents": hashlib.sha256(papers.encode("utf-8")).hexdigest()} if papers else {}
    if not count:
        back, found = _private(left), _secrets(project, where, held, own, left)
        why = words.review_held_back(back) if back else words.REVIEW_NO_CODE
        why = {"why": words.secrets_at(found), "cause": SECRET} if found else {"why": why}
        return Sent("", papers, {**why, "left": left, **more}, shut)
    code = hashlib.sha256(patch.encode("utf-8")).hexdigest()
    return Sent(patch, papers, {"left": left, "lines": count, "patch": code, **more}, shut)


def _secrets(project: Path, where: Path, held: work.Chain, own: list, left: dict) -> list[tuple[str, str]]:
    """Where a secret stands now in a line the step itself added, as (path:line, its kind), never the secret: what its
    worker can take out of the code. None for one in a line it took out, or in those around its change."""
    found: list = []
    for path in dict.fromkeys(path for span in own for path in span.paths if left.get(_readable(path)) == "secret"):
        diffs = [_diff(project, where, span, path, BARE) or "" for span in own if path in span.paths]
        added = {line for text in diffs for line in ADDED.findall(numbered(text)[0])} - {""}
        text = "".join(work.lines(project, where, held.snaps[-1].tree, path) or ())
        rows = [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]
        found += [
            (f"{_readable(path)}:{first}", kind)
            for first, last, kind in screen.lines_with(text)
            if added & set(rows[first - 1 : last])
        ]
    return found


def _review(project: Path, where: Path, held: work.Chain, cid: str, asked: Step, who: tuple, deadline, named) -> tuple:
    """What a review of the step gives for its record: its answers, or why there is none that asking again as it
    stands could mend; or, apart, why it could not be asked now; and what it took. The lenses go beside the rows, but
    where the step changed documents they may read: then those go in a call of their own to the same reviewer, so no
    row is ever answered beside a document."""
    sent = _patched(project, where, held, cid, asked)
    if "large" in sent.kept or not (sent.patch or sent.papers or sent.shut):
        return sent.kept, None, (0, 0)
    more = {name: said for name, said in sent.kept.items() if name not in ("why", "cause") or asked.scope}
    found, why, split = _spent(None, None), None, asked.scope and bool(sent.papers or sent.shut or not sent.patch)
    theirs = [(None, asked.lenses)] if asked.lenses and split else []
    theirs += [(own, names) for own, names in asked.apart]
    main = asked.scope and bool(sent.patch) or not asked.scope and bool(asked.lenses) and not sent.shut
    if main:
        found, why = _once(where, asked, sent, () if split else asked.lenses, asked.scope, who, deadline, named)
    said, later = found.pop("lenses", {}), []
    said.update({name: {"why": sent.shut} for name in asked.lenses} if sent.shut else {})
    for own, names in theirs if why is None else ():
        by = {"model": own.who and own.who.model, "effort": own.who and own.who.effort} if own else None
        if sent.shut:
            said.update({name: {"why": sent.shut, **({"by": by} if by else {})} for name in names})
            continue
        if own:
            spent, late, _ = _own_call(where, asked, sent, names, own, cid, who, deadline)
        else:
            spent, late = _once(where, asked, sent, names, False, who, deadline, named)
        whose = {"by": {**by, "served": spent["served"]}} if by else {}
        told = spent.get("lenses") or {name: {"why": late or spent["why"]} for name in names}
        said.update({name: {**answer, **whose} for name, answer in told.items()})
        later += [late] if late else []
        _and(found, spent)
    if later and not main and len(later) == len(theirs):  # none could be asked now, so the step is owed
        why = later[0]
    kept = {**found, **more} if "why" in more else {**more, **found}
    return {**kept, **({"lenses": said} if said else {})}, why, (found["tries"], sum(found["tokens"].values()))


def _once(where, asked: Step, held: Sent, names, scope: bool, who: tuple, deadline, named) -> tuple:
    """One call of a step's review, about its rows with `scope` and the lenses in `names`: what `_asked` gives, with
    what each of those lenses came to where it was answered. None is made where a secret is still in it."""
    papers = "" if scope else held.papers
    sent = request(asked.words, asked.rows if scope else asked.shown or asked.rows, held.patch, names, scope, papers)
    secret = _secret(sent)
    if secret:
        return {**_spent(None, None), "why": words.secret(secret)}, None
    spent, why = _asked(where, sent, who, deadline, named)
    found = spent.pop("found", None)
    answered = names and why is None and "why" not in spent
    return {**spent, **({"lenses": lens.answers(found, names, held.patch, papers)} if answered else {})}, why


def _own_call(where, asked: Step, held: Sent, names, own: lens.Own, cid: str, who: tuple, deadline) -> tuple:
    """One call to a lens's own reviewer, held to what the person lets it use before it is sent: what `_once` gives, and
    the id it is written down under. It is written down where it is the one attempt at its step or its money is
    limited, the most it can cost set aside with it, and then no layer under it asks twice; and it is settled by what
    its answer says it took. What keeps it from being sent spends nothing."""
    named, (_, terms) = own.who, own
    none = _spent(named and named.model, named and named.effort)
    sent = request(asked.words, asked.shown or asked.rows, held.patch, names, False, held.papers)
    secret, limited = _secret(sent), terms.usd is not None
    price, most, why = None, None, words.secret(secret) if secret else limits.over(sent, terms, named)
    if why is None and (terms.once or limited):
        why = _unable(where, named, deadline)
    if why is None and limited:
        price = router.prices(machine.home_of(where)).get(named.model) if named and named.routed else None
        most = limits.most(sent, terms, named, price)
        why = words.LIMITS["unpriced"] if most is None else None
    if why is not None:
        late = why if why in LATER else None
        return {**none, "why": why}, late, None
    ident = None
    if terms.once or limited:
        by = named and named.model, named and named.effort
        call = once.Attempt(asked.plan, cid, asked.words, *by, names, asked.address, held.digest(), terms.once, most)
        whole = round(terms.usd * limits.PICO) if limited else None
        try:
            ident = once.begin(where, call, time.time(), asked.plans, whole)
        except once.Over as over:
            why = words.over_money(most / limits.PICO, over.args[0] / limits.PICO, terms.usd)
        except once.Unsure:
            why = words.ONCE["unsure"]
        if why is not None:
            return {**none, "why": why}, None, None
    took, late = _asked(where, sent, who, deadline, named, True, ident is not None, terms)
    found = took.pop("found", None)
    if late is None and "why" not in took:
        took["lenses"] = lens.answers(found, names, held.patch, held.papers)
    if ident is not None and not took["tries"] and not running.halted():  # it never left this computer
        once.unsent(where, ident)
        return took, late, None
    if ident is not None:
        kept = {name: took[name] for name in ("effort", "served", "seconds", "tokens", "cost_usd") if name in took}
        cost = limits.paid(took, price) if limited else None
        answers = took.get("lenses") or {"why": late or took["why"]}
        once.settle(where, ident, {**kept, **({} if cost is None else {"cost": cost}), "answers": answers})
    return took, late, ident


def at_once(
    project: Path, where: Path, held: work.Chain, cid: str, asked: Step, own: lens.Own, who: tuple, deadline
) -> tuple[list, tuple, list]:
    """A step's change asked of a lens's own reviewer the one time it has there, about `asked.lenses`: what each of them
    came to, as `lenses` gives a record's; what it took, as (model calls, tokens); and, where it answered, the files
    held back from it (`held_back`). The attempt is written down before it is sent (`once.begin`), and spent from then
    on: no answer, one out of its form or a call cut short is never asked again. What keeps it from being sent spends
    nothing."""
    spent, attempt, left = _spent(None, None), None, {}
    try:
        machine.folders(where / RUNS_IN)  # a link on the way is found before any call is paid for
        sent = _patched(project, where, held, cid, asked)
        left = sent.kept.get("left", {})
        why = sent.shut or (None if sent.patch or sent.papers else sent.kept["why"])
        if why is None:
            spent, why, attempt = _own_call(where, asked, sent, asked.lenses, own, cid, who, deadline)
        why = why or spent.get("why")
    except machine.Linked:
        why = words.MACHINE_LINKED
    except Exception as broke:  # nothing of a review is worth the turn's end
        why = words.REVIEW_BROKEN.format(error=type(broke).__name__)
    by = {"by": {"model": own.who and own.who.model, "effort": own.who and own.who.effort, "served": spent["served"]}}
    by.update({"attempt": attempt} if attempt else {})
    found = {"why": why} if why else spent["lenses"]
    said = [(name, {**found.get(name, found), **by}) for name in asked.lenses]
    return said, (spent["tries"], sum(spent["tokens"].values())), [] if why else _private(left)


def forecast(project: Path, where: Path, held: work.Chain, cid: str, asked: Step, own: lens.Own) -> list[str]:
    """What one more call to a lens's own reviewer would take as the step stands now, as pieces of a line, with nothing
    asked: why it would not be sent, or what it reads, the most it can cost and what is left of its money for the plan;
    or, where no price bounds it, who is billed."""
    (named, terms), change_ = own, _patched(project, where, held, cid, asked)
    why = change_.shut or (None if change_.patch or change_.papers else change_.kept["why"])
    if why is not None:
        return [why]
    sent = request(asked.words, asked.shown, change_.patch, asked.lenses, False, change_.papers)
    why = limits.over(sent, terms, named)
    if why is not None:
        return [why]
    price = router.prices(machine.home_of(where)).get(named.model) if named and named.routed else None
    most, reads = limits.most(sent, terms, named, price), words.needs_tokens(limits.about(sent, named))
    if most is None:
        return [reads, words.LIMITS["unpriced"], words.reviewer_costs(named)]
    if terms.usd is None:
        return [reads, words.up_to(most / limits.PICO)]
    call = once.Attempt(asked.plan, cid, "", named.model, named.effort, asked.lenses, "", "")
    left = once.left(once.kept(where, every=True), call, round(terms.usd * limits.PICO))
    return [reads, words.over_money(most / limits.PICO, left / limits.PICO, terms.usd)]


def _unable(where: Path, named: Optional[router.Named], deadline: float) -> Optional[str]:
    """Why the one call cannot go out now, looked at before it is written down; None where it can. It is not begun with
    less than its whole time left, since one cut short would be spent for nothing."""
    routed = named is not None and named.routed
    if running.halted():
        return running.stopped_why()
    if deadline - time.monotonic() < (router.CALL_SECONDS if routed else CALL_SECONDS):
        return words.NO_TIME
    if routed:
        why = router.unready(machine.home_of(where))
        return why and words.routed(why)
    return words.NO_CLAUDE if shutil.which("claude") is None else None


# The record.


def name_of(asked) -> str:
    """Where a step's review is kept, by its path from the machine folder: its plan's folder, then its address."""
    return "/".join(filter(None, [machine.REVIEWS, machine.plan_folder(asked.plan), f"{asked.address}.json"]))


def kept(where: Path, plan: str, address: str) -> Optional[dict]:
    """The review kept at a step's address, only where the watch vouches for its bytes as a hook's own write; None
    where there is none, or another hand wrote it."""
    name = name_of(Step(plan, "", address, ()))
    try:
        raw = machine.mine(where, name, machine.RECORD_BYTES)
        held = claims.strict(raw.decode("utf-8")) if watch.own(where, name, raw, strict=True) else None
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return None
    return held if isinstance(held, dict) and held.get("version") == VERSION else None


def any_kept(where: Path, plans: set) -> bool:
    """Whether a review of any of these plans is kept here, whoever wrote it, as a plain file reached by no link."""
    for path in (each for plan in plans for each in _kept_in(where, plan).glob("*.json")):
        with contextlib.suppress(OSError, claims.NotPlain, claims.TooLarge):
            machine.mine(where, path.relative_to(where).as_posix(), machine.RECORD_BYTES)
            return True
    return False


def _kept_in(where: Path, plan: str) -> Path:
    return where / machine.REVIEWS / machine.plan_folder(plan)


def said(
    held: Optional[dict], row: str, there=None, replaced: bool = False, passed: bool = False
) -> tuple[Optional[str], Optional[str]]:
    """What a kept review says of a row, by the row's words, as (rests, gap, large, unreviewed or skipped, why): the
    reviewer's sentence beside a no, of two looks the second's, and why there is no answer beside the last three; none
    of either where nothing is kept of the row. `there`, the addresses at which the plan's steps stand, is given where
    a yes that rests on another step's change counts too (`wider`): it stands while each step it rests on does, and
    else its check is still to come. A yes of its own step's review, or one an older release kept (`passed`), stands
    by itself but where later steps `replaced` all the code it was read in: then what the last look at it said counts,
    a no too, and with none its check is still to come."""
    found = next((each for each in held["rows"] if each["words"] == row), {}) if held else {}
    own = passed or found.get("verdict") == "yes"
    if own and not replaced:
        return "rests", None
    looks = ((held or {}).get("wider") or {}).get("rows", []) if there is not None else []
    look = next((each for each in looks if each["words"] == row), {})
    if look.get("on"):
        return ("rests", None) if set(look["on"]) <= set(there) else ("unread", words.BLOCK_TO_RUN)
    if "over" in look and "why" in look:  # a last look that could read nothing
        return "unreviewed", look["why"]
    if "over" in look and look["verdict"] == "no":
        return "gap", words.replaced(look["sentence"], look["over"])
    if own:
        return "unread", words.BLOCK_TO_RUN
    if "verdict" in found:  # a no the other steps gave too is told by that look, which had the whole plan's in view
        return "gap", words.sentence((look if look.get("verdict") == "no" else found)["sentence"])
    if "why" in found:  # not asked, as Scope was off
        return "skipped", found["why"]
    return ("large" if "large" in held else "unreviewed", held["why"]) if found else (None, None)


def lenses(held: dict) -> list[tuple]:
    """What each lens a kept review asked said, as (its name, its answer)."""
    return list(held.get("lenses", {}).items())


def held_back(held: Optional[dict]) -> list[str]:
    """The step's files a review was made without, or without a stretch of, as they are named as keys, hidden or hold
    a secret; none where nothing was reviewed, whose own reason says why."""
    return [] if held is None or held.get("why") else _private(held.get("left", {}))


def _private(left: dict) -> list[str]:
    return sorted(path for path, why in left.items() if why in PRIVATE)


def digest(where: Path, asked: Step) -> str:
    """The digest of a kept review's bytes, which the history for Crossings names its answers by."""
    return hashlib.sha256(machine.mine(where, name_of(asked), machine.RECORD_BYTES)).hexdigest()


def _keep(where: Path, asked: Step, found: dict) -> Optional[dict]:
    """A review's record written as a hook's own, beside the answers kept there for rows and lenses not asked about
    now; None where the watch's lock cannot be had, so none is written that would count for nothing. With Scope off a
    row with no answer is kept as skipped, and one answered before keeps its answer."""
    before = kept(where, asked.plan, asked.address) or {}
    given = [each for each in before.get("rows", []) if "verdict" in each]
    answers = found.pop("answers", None) or [{}] * len(asked.rows)
    if not asked.scope:
        had = {each["words"]: each for each in given}
        answers = [had.get(row, {"why": words.SCOPE_OFF}) for row in asked.rows]
    rows = [each for each in given if each["words"] not in asked.rows]
    rows += [{"words": row, **answer} for row, answer in zip(asked.rows, answers)]
    looked, said = dict(before.get("lenses", {})), found.pop("lenses", {})
    for each in lens.asked([*asked.lenses, *(name for _, names in asked.apart for name in names)]):
        name = each["id"]
        looked[name] = {"question": lens.digest(name, asked.documents), **said.get(name, {"why": found.get("why")})}
    record = {"version": VERSION, "why": None, "step": asked.words, "address": asked.address, "rows": rows, **found}
    record.update({"lenses": looked} if looked else {})
    record.update({"wider": before["wider"]} if "wider" in before else {})
    if record["why"] and "large" not in record:
        record.setdefault("cause", ASKED)
    name = name_of(asked)
    for _ in range(KEPT_TRIES):
        if watch.kept(where, (name,), lambda: machine.keep_json(where / name, record), optional=True):
            return record
    return None


# The call.


def _spent(model: Optional[str], effort: Optional[str]) -> dict:
    """What a review took before its first call, with who is to be asked."""
    spent = {"tries": 0, "model": model, "effort": effort, "served": None, "cost_usd": 0, "seconds": 0}
    return {**spent, "tokens": dict.fromkeys(USAGE, 0)}


def _and(spent: dict, more: dict) -> None:
    """What one more call of a step's review took, added to the others'; a price either was not told stays unknown."""
    told = spent["cost_usd"] is not None and more["cost_usd"] is not None
    spent["cost_usd"] = spent["cost_usd"] + more["cost_usd"] if told else None
    spent["seconds"] = round(spent["seconds"] + more["seconds"], 1)
    spent["tries"] += more["tries"]
    for name, n in more["tokens"].items():
        spent["tokens"][name] += n


def _asked(
    where: Path,
    asked: dict,
    who: tuple,
    deadline: float,
    named: Optional[router.Named] = None,
    alone: bool = False,
    once: bool = False,
    terms: lens.Terms = lens.AS_EVER,
) -> tuple[dict, Optional[str]]:
    """The review's call, made once more for the whole step where it failed or its answer lacks a yes or no; where the
    first says the account has no such model, the second names none, so the person's own default answers. A model of
    the router's the person `named` is asked first, there, and where it gave no answer the session's own Claude is, as
    with none named. A Claude model they named is asked in the session's place, and where their account has no such
    model the session's own is, as often as it ever is. With `alone`, as for a lens with a reviewer of its own, nobody
    is asked in the place of the one named; with `once`, one call is made whatever comes of it, and no layer under it
    asks again; and its answer is held to the length its `terms` allow. Gives each row's answer or why there is none,
    with who answered and what it took; and, apart, why it could not be asked in the time it had, or was stopped, which
    is no failure of it."""
    own = named if named is not None and not named.routed else None
    (model, effort), began, why, tries = own or who, time.monotonic(), None, 1 if once else TRIES
    spent = _spent(model, effort)
    if named is not None and named.routed:
        spent.update(named._asdict())
        answers, instead, later = _routed(where, asked, named, spent, deadline, once, terms)
        if answers is not None:
            return {**spent, "seconds": round(time.monotonic() - began, 1), "answers": answers}, None
        if later is not None:
            return spent, later
        if alone:
            return {**spent, "seconds": round(time.monotonic() - began, 1), "why": instead}, None
        spent.update(model=model, effort=effort, served=None, instead=(named.model, instead))
    while tries:
        left = min(CALL_SECONDS, deadline - time.monotonic())
        if left <= 0:
            return spent, why or words.NO_TIME
        if shutil.which("claude") is None:
            why = words.NO_CLAUDE
            break
        code, said = _call(where, asked, model, effort, left, once, terms)
        if running.halted():  # switched off before it or while it ran
            return spent, running.stopped_why()
        spent["tries"] += 1
        _add(spent, said)
        failed = code != 0 or bool(said.get("is_error"))
        answers = None if failed else _taken(said.get("structured_output"), asked, spent)
        if answers is not None:
            return {**spent, "seconds": round(time.monotonic() - began, 1), "answers": answers}, None
        if code is None and left < CALL_SECONDS:  # cut short by the turn's end, not by its own bound
            return spent, words.NO_TIME
        why = words.REVIEW_LATE if code is None else words.REVIEW_SILENT if failed else words.REVIEW_UNANSWERED
        tries -= 1
        if said.get("api_error_status") != NO_MODEL:
            continue
        if alone:
            why = words.UNSERVED
            break
        if own and own.model != who[0]:
            (model, effort), tries = who, TRIES
            spent.update(model=model, effort=effort, instead=(own.model, words.UNSERVED))
            own = None
        else:
            model = None
    return {**spent, "seconds": round(time.monotonic() - began, 1), "why": why}, None


def _routed(where: Path, asked: dict, named: router.Named, spent: dict, deadline, once: bool, terms) -> tuple:
    """The review asked of the model the person named, at their router: each row's answer; or why it gave none, so the
    session's own Claude is asked in its place; or, apart, why none may be asked now. It is asked once more only where
    that may mend it: an answer cut short or out of its form, or a provider that failed. A refusal, a router that is
    not there and an answer that did not come in time go to Claude at once. With `once` it is never asked once more."""
    why = router.unready(machine.home_of(where))
    if why is not None:
        return None, words.routed(why), None
    for _ in range(1 if once else TRIES):
        left = min(router.CALL_SECONDS, deadline - time.monotonic())
        if left <= 0:
            return None, None, words.NO_TIME
        code, said = _route(where, asked, named, left, once, terms)
        if running.halted():  # switched off before it or while it ran
            return None, None, running.stopped_why()
        spent["tries"] += 0 if once and said.get("why") in router.UNSENT else 1
        _add(spent, said)
        if code is None:
            return (None, None, words.NO_TIME) if left < router.CALL_SECONDS else (None, words.routed("late"), None)
        failed = code != 0 or bool(said.get("is_error"))
        answers = None if failed else _taken(said.get("structured_output"), asked, spent)
        if answers is not None:
            return answers, None, None
        why = words.routed(said.get("why", "cut"), said.get("what", "")) if failed else words.REVIEW_UNANSWERED
        if failed and not said.get("again"):
            break
    return None, why, None


def _route(where: Path, asked: dict, named: router.Named, seconds: float, once: bool, terms: lens.Terms) -> tuple:
    """One call to the person's router, by a child of this Python that asks it alone, so the time and the person's off
    end it as they end `claude`: how it ended, None where it did not in time, and what it answered."""
    if running.halted():
        return None, {}
    running.called()
    command = [sys.executable, "-I", router.__file__]
    given = router.order(machine.home_of(where), named, asked, seconds, once, terms.writes)
    code, out = work.ask(command, machine.folders(where / RUNS_IN), seconds, given=given)
    return code, _said(out)


def _call(
    where: Path, asked: dict, model: Optional[str], effort: Optional[str], seconds: float, once: bool, terms: lens.Terms
) -> tuple:
    """One call to the person's own Claude: how it ended, None where it did not in time, and what it answered. The
    request is its input alone, as it was measured, with nothing said beside it. None is made once the check is off."""
    if running.halted():
        return None, {}
    named = [*(["--model", model] if model else []), *(["--effort", effort] if effort else [])]
    form = ["--json-schema", json.dumps(asked["schema"], separators=(",", ":"))]
    command = [shutil.which("claude"), "-p", *named, *bare(asked["instructions"]), *form]
    running.called()
    folder = machine.folders(where / RUNS_IN)
    given = asked["prompt"].encode("utf-8")
    more = {**(ONCE if once else {}), **limits.cap(terms)}
    code, out = work.ask(command, folder, seconds, given=given, more=more or None)
    return code, _said(out)


def _add(spent: dict, said: dict) -> None:
    """What one call took, added to what the review spent, as the call itself tells it; a price one did not tell, as the
    router tells none for Anthropic's API, leaves the review's unknown."""
    usage, cost = said.get("usage"), said.get("total_cost_usd")
    used = {name: usage[name] for name in USAGE if type(usage.get(name)) is int} if isinstance(usage, dict) else {}
    for name, n in used.items():
        spent["tokens"][name] += n
    running.answered(sum(used.values()))
    told = type(cost) in (int, float) and spent["cost_usd"] is not None
    spent["cost_usd"] = spent["cost_usd"] + cost if told else None
    spent["served"] = _served(said) or spent["served"]


def bare(instruction: str) -> list[str]:
    """What a call to the person's own Claude is started with: one turn under the instruction alone, with no tool,
    setting, hook, server, command or kept session of theirs, and its answer as JSON."""
    return ["--system-prompt", instruction, *APART, "--max-turns", "1", "--output-format", "json"]


def _served(said: dict) -> Optional[str]:
    """The model the answer says gave it: each one its usage names, in order, or the one it names alone; None where it
    names none, never filled in from the request."""
    usage = said.get("modelUsage")
    named = sorted(key for key in usage if isinstance(key, str) and key) if isinstance(usage, dict) else []
    if not named and isinstance(said.get("model"), str) and said["model"]:
        named = [said["model"]]
    return ",".join(named)[:256] or None


def _said(out: bytes) -> dict:
    """The one JSON object the call answered; an empty one where it answered none."""
    try:
        said = json.loads(out.decode("utf-8", "replace"))
    except ValueError:
        return {}
    return said if isinstance(said, dict) else {}


def _taken(said, asked: dict, spent: dict) -> Optional[list]:
    """The answer for each row, or None as `_answers` gives it; and, kept beside what the review spent, what its lenses
    said as it came, since one out of form takes nothing from the rows."""
    answers = _answers(said, asked)
    if answers is not None and "lenses" in asked["schema"]["properties"]:
        spent["found"] = said.get("lenses")
    return answers


def _answers(said, asked: dict) -> Optional[list]:
    """The answer for each row, in the rows' order, held to the form it was asked in; None where any is out of it. With
    no row asked about, none, where the lenses are answered at all."""
    form = asked["schema"]["properties"]
    if "items" not in form:
        return [] if isinstance(said, dict) and isinstance(said.get("lenses"), dict) else None
    ids = form["items"]["required"]
    held = said.get("items") if isinstance(said, dict) and set(said) <= set(form) else None
    if not isinstance(held, dict) or set(held) != set(ids):
        return None
    found = [held[name] for name in ids]
    formed = all(
        isinstance(each, dict)
        and set(each) == set(ENTRY["required"])
        and isinstance(each["lines"], list)
        and all(type(line) is int and line >= 0 for line in each["lines"])
        and isinstance(each["sentence"], str)
        and each["verdict"] in ("yes", "no")
        for each in found
    )
    return found if formed else None
