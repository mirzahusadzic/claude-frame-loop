"""The writer: the change in a place, between two tree ids, told as an account. The account is a short numbered list
of claims, each one plain sentence saying one thing a person using or running the software could observe after the
change and not before, its details inside that same line; it quotes nothing, and code, not the writer, names the
files. A change that makes the software do nothing new is told in one line that says so.

Code holds the writer to that after it answers (`formed`). A line that quotes (backticks, a name of the change's own
code taken whole, a path), that speaks of the code's state before the change, that tells what the change does not do
or what is absent, that tells housekeeping, or that tells a detail of a thing an earlier line tells, is a fault: the
account is asked once more with each fault named, and a line still at fault in the second answer is dropped. Never
more than one further call. The checks are patterns, so they catch the plain forms of each, not every wording.
A word the person wrote in a requirement at the place, an option, a command or a file name among them, is never a
quote: it is what they asked to observe. The check learns those words; the writer never does.

In Claude the writer is one call of Opus through the person's own `claude -p`:
no tools, no MCP, no slash commands, no session kept, one turn. Its session loads nothing of the person's own: safe
mode turns off their plugins, hooks, MCP servers and CLAUDE.md, no settings file is read, and every hook is turned
off by the settings it is given; their login is kept. So a private change passes through none of their plugins.
Policy set by an organisation still applies, as it always does. It runs in a folder of the machine folder that
holds no frame, where the tool's own hooks stand aside even if loaded. The change reaches it only as screen.cut
leaves it. An account is kept under a digest of the rules that made it. When those rules change it is written again at
the next reading that needs it; the account of the older rules stays beside it and is never read as current.

Each line still at fault in the answer that stands is kept in that account as its line and fault. It is kept for a
maintainer to inspect on this machine alone, and is never put in a claim, reading span, model prompt or line to a
person.
"""

from __future__ import annotations

import ast
import concurrent.futures
import difflib
import hashlib
import json
import re
import shutil
import time
from pathlib import Path
from typing import NamedTuple, Optional, Sequence

from frameloop import claims, intent, machine, now, screen, watch, words, work

MODEL = "claude-opus-5-5"  # the one step that reads the code: the readers see only its lines
FORM = 8  # raised with every change to what faults or formed find
FORM_SOURCE = "af2ce9fa8ca12026499c1b301685f38b6d61bc57adb389fbe07e1cb35ee69d7d"  # pinned by tests/test_account.py
WRITER_SECONDS = 180  # the writer's own bound, or the turn's time left where that is shorter
WRITERS = 8  # the writer calls of one account asked at once: the code's, and one for each section of the docs'
SHAPE = 4  # raised with every change to how a change is cut into the writer's calls, or what each call is sent
REGION_LINES = 30  # around a change in code that is neither Python nor a page, the lines its context tells each way
SECTION_CHARS = 16_000  # a page of the docs past this is told in sections, a call each, split at its headings
# Where a page's change may be cut into sections: before a heading, kept, added or taken out, or a hunk of the diff.
HEADING = re.compile(r"^(?:[-+\x20]#{1,6}\x20|@@)")
LIMIT = 400000  # a writer's call is given no more of a file's change than this: a longer one is read in parts
FOLDER, WRITER_FOLDER = machine.ACCOUNTS, "writer"
NUMBERED = re.compile(r"^\s*\d{1,3}[.)]\s+(\S.*?)\s*$")
# A program a person runs by its interpreter, as they type it: the interpreter, then the file it runs.
RUNNER = re.compile(r"(?i)(?<![\w/.-])(?:python3?|py|node|deno|bun|ruby|perl|php|bash|sh|zsh)\x20+(\S+)")
# A script of the change run as a program of its own, as `notes.py add` or running ./notes.py --list: at the start of
# a backticked command, or after a word that says it is run, with a space after it. «Command» says nothing is run.
DIRECT = re.compile(r"(?i)(?:(?<=`)|(?<=\brun\x20)|(?<=\bruns\x20)|(?<=\brunning\x20))(?:\./)?([^\s`]+)(?=\x20)")
# A name as code writes it: an option, a call, or a word joined by an underscore, a dot or an inner capital.
TOKEN = re.compile(r"(?<![\w-])--?[A-Za-z][\w-]*|[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?:\(\))?")
SLASHED = re.compile(r"\w[\w.-]*/[\w./-]*\w")
# What a line says of the code before the change, rather than of what the change made it do. A word of what still
# holds now, as "still", "unchanged" or "remains", tells the present, and is no mark of the past.
PAST = re.compile(
    r"(?i)\b(?:no\x20longer|any\x20?more|previously|formerly|originally|used\x20to|instead\x20of|"
    r"rather\x20than|until\x20now|as\x20before|than\x20before|before\x20(?:this|the)\x20change|"
    r"as\x20it\x20did|changes?\x20from|changed\x20from|"
    r"replac(?:es|ed|ing)|in\x20place\x20of|w(?:as|ere)\x20\w+ing|had\x20been)\b"
)
QUOTED = re.compile(r'"[^"\n]+"|“[^”\n]+”|‘[^’\n]+’|(?<![\w’])\'[^\'\n]+\'(?!\w)')  # a literal, quoted
BACKTICKED = re.compile(r"`[^`\n]*`")
HIDES = re.compile(f"[{words.UNSHOWN}]|{words.STRAY}")  # a control, a separator, or a mark that hides or turns text
EDGES = "\"'“”‘’«»`.,;:!?()[]{}<>"  # what a word of the person's is read without, at either end
# What names a piece of code next to a word, as "the greet function" names greet.py's code by its file.
CODE_NOUNS = r"(?:function|method|module|file|class|script|helper|routine|procedure|command|handler)s?"
# The forms the instruction keeps out of the change's own account, beside quoting and the past (`formed`). A line's
# main clause runs to its first word that leads another clause, and from its first comma where it opens with one, so
# "it stops when no name is given" tells what the software does, and "it does not stop" what it does not.
LEADS = (
    r"(?:when|whenever|if|unless|where|wherever|once|after|before|while|until|because|since|given|without|that|"
    r"which|who|whose)"
)
OPENS_LEAD, TO_LEAD = re.compile(rf"(?i)^\W*{LEADS}\b"), re.compile(rf"(?i)\b{LEADS}\b")
NEGATED = re.compile(
    r"(?i)\b(?:not|never|cannot)\b|n['’]t\b|^\W*(?:no|nothing|none|neither|nor)\b|"
    r"^\W*there\x20(?:is|are|was|were)\x20no\b|\b(?:the|this)\x20change\b.*\b(?:no|nothing|none)\b"
)
# A negation of the person's own words, with the word before it and the word after, as «does not show» in their «a
# number --list does not show»: in a line's main clause it is theirs, no mark of what the change does not do.
THEIR_NEGATION = re.compile(r"(?i)[\w'’-]+\s+(?:not|never|cannot)\s+[\w-]+|[\w-]+n['’]t\s+[\w-]+")
# A contrast of the person's after a mark, as «such as 5, not 005»: «not 005» is theirs, whatever mark stands before it.
THEIR_CONTRAST = re.compile(r"(?i)[^\w\s]\s*((?:not|never)\s+[\w-]+)")
MADE = r"(?:project|repository|package|module|script|(?:source|python|documentation)\x20files?)"
HOUSEKEEPING = re.compile(
    r"(?i)\bdoc\x20?strings?\b|\b(?:code|source|inline|header)\x20comments?\b|"
    r"\bcomments?\x20(?:in|to)\x20the\x20(?:code|source|script|module|functions?)\b|"
    r"\b(?:re)?format(?:s|ted|ting)?\x20(?:of\x20)?(?:the\x20)?(?:code|source|script|module)\b|\bwhitespace\b|"
    r"\bindentation\b|\brenam(?:es|ed|ing)\x20(?:a\x20|an\x20|the\x20|its\x20)?(?:\w+\x20)?"
    r"(?:variable|function|method|class|module|file|parameter|field|constant)(?:s|es)?\b|"
    r"\b(?:variable|function|method|class|module|parameter|field|constant)(?:s|es)?\x20(?:is|are|was|were)\x20renamed\b|"
    rf"\b(?:the|this)\x20change\x20(?:creates|adds|sets\x20up|introduces|moves|starts|initiali[sz]es)\x20"
    rf"(?:a\x20|an\x20|the\x20)?(?:new\x20)?(?:\w+\x20)?{MADE}\b|"
    rf"\b{MADE}s?\x20(?:is|are|was|were)\x20(?:created|added|moved|set\x20up|initiali[sz]ed)\b|"
    rf"\bnew\x20(?:\w+\x20)?{MADE}s?\x20(?:is|are|was|were)\x20(?:created|added)\b"
)
POINTS_BACK = re.compile(
    r"(?i)^\W*(?:this|that|these|those|such|its|their|they|the\x20same)\b(?!\x20(?:change|commit)\b)"
)
OPENING = re.compile(r"(?i)^\W*the\x20([a-z][\w-]*\x20[a-z][\w-]*)\b")  # its first two words after "the"
KINDS = {"A": "added", "D": "deleted"}  # every other status a change gives a path is a modification
ALONE = '{"disableAllHooks":true}'  # the writer's own settings: no hook of any settings file runs
# Where each file's stretch of a change begins, with its names.
FILE_HEAD = re.compile(r"^diff\x20--git\x20(.*)$", re.M)
# Each input a writer did not answer in time, by the deadline of the reading that asked it: that reading, a turn's
# end, does not ask it the same again, as each claim at a place reads the same account.
_LATE: set = set()


def _rules() -> str:
    """The rules an account is written under: the writer's asks, its instruction, its model and the form check's
    number, in a fixed order so a change to any of them makes another account."""
    faults = [
        words.FAULT_QUOTES,
        words.FAULT_PAST,
        words.FAULT_NEGATIVE,
        words.FAULT_HOUSEKEEPING,
        words.FAULT_DETAIL,
        words.FAULT_SEP,
    ]
    held = json.dumps(
        [
            words.WRITER_ASK,
            words.WRITER_INSTRUCTION,
            words.WRITER_AGAIN,
            *faults,
            MODEL,
            FORM,
            words.WRITER_DOCS,
            SECTION_CHARS,
            SHAPE,
            REGION_LINES,
            words.WRITER_PART,
            words.MOVED,
            words.NOTHING_NEW_ALONE,
            intent.FORM,
        ],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return hashlib.sha256(held.encode("utf-8")).hexdigest()


RULES = _rules()


class Scope(NamedTuple):
    """What an account is cut to: the paths it may tell, and for a reading's context, the tree of the latest change it
    serves, each path told only near that change, so the context grows with the change and never with the project.
    With no `near`, each path is told as the change has it: a piece's own files of a change that touched others."""

    paths: tuple
    near: Optional[str] = None


def empty(project: Path, where: Path) -> str:
    """The tree that holds nothing: the side of a change where a place was not there."""
    return _git(project, where, "mktree", given="").strip()


def kept(where: Path, before: str, after: str, scope: Optional[Scope] = None, plan: str = "") -> Optional[dict]:
    """The account of the rules that stand now, kept for these two tree ids and this scope; None where there is none
    of those rules in its form, or none a hook wrote. An account of other rules, or an old name with no rules in it, is
    left where it is and never read as this account. With a plan, the account kept under that plan's own folder of
    accounts."""
    held = _read(where, where / _name(before, after, RULES, scope, plan))
    return held if _held(held, before, after, RULES) and held.get("scope") == _scoped(scope) else None


def _read(where: Path, path: Path) -> Optional[dict]:
    """A record of the writer's read once, as every record here is, and only where the bytes read are those a hook's
    own write left (`watch.own`): one another hand wrote, well formed or not, is left where it is and never read."""
    name = path.relative_to(where).as_posix()
    try:
        raw = machine.mine(where, name, machine.RECORD_BYTES)
        return claims.strict(raw.decode("utf-8")) if watch.own(where, name, raw) else None
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return None


def _scoped(scope: Optional[Scope]) -> Optional[list]:
    """A scope as an account keeps it, or None for an account of the whole change."""
    return None if scope is None else [sorted(scope.paths), scope.near]


def current(where: Path, plans=None) -> list[dict]:
    """Every account of the rules that stand now kept in a machine folder, by its name, in name order. An account of
    other rules, or of version 1 with none in its name, is not read here: it stays for the record and for a maintainer's
    inspection, while the next reading that needs that work writes the current account beside it. With no plans given,
    the joined plan's flat accounts alone; with plans, the flat ones where "" is among them and each named plan's own
    accounts/<digest>/*.json, so only records of plans still in the frame are read."""
    with watch.event():
        if plans is None:
            return _current_in(where, where / FOLDER, "")
        found = _current_in(where, where / FOLDER, "") if "" in plans else []
        for plan in sorted({each for each in plans if each}):
            found += _current_in(where, where / FOLDER / machine.plan_folder(plan), plan)
        return found


def _current_in(where: Path, folder: Path, plan: str) -> list[dict]:
    """Every account of the rules that stand now kept directly under `folder`, which holds the joined plan's flat
    accounts or one plan's own, by name, in name order."""
    if not folder.is_dir() or folder.is_symlink():
        return []
    found = []
    for path in sorted(folder.glob("*.json")):
        if not path.name.endswith(f"-{RULES[:12]}.json"):
            continue
        held = _read(where, path)
        if isinstance(held, dict):
            before, after = held.get("before"), held.get("after")
            if (
                isinstance(before, str)
                and isinstance(after, str)
                and path.name == Path(_name(before, after, RULES, _scope_of(held.get("scope")), plan)).name
                and _held(held, before, after, RULES)
            ):
                found.append(held)
    return found


def _scope_of(kept) -> Optional[Scope]:
    """The scope an account keeps, as `_scoped` keeps one; None for an account of the whole change, or one not so."""
    if not (isinstance(kept, list) and len(kept) == 2 and isinstance(kept[0], list)):
        return None
    paths, near = kept
    if not all(isinstance(each, str) for each in paths) or not (near is None or isinstance(near, str)):
        return None
    return Scope(tuple(paths), near)


def filename(held: dict, plan: str = "") -> str:
    """The path of an account from a machine folder, by the rules its own field names; with a plan, under that
    plan's own folder of accounts."""
    held_rules = held.get("rules")
    rules = held_rules if isinstance(held_rules, str) and re.fullmatch(r"[0-9a-f]{64}", held_rules) else None
    return _name(held.get("before"), held.get("after"), rules, _scope_of(held.get("scope")) if rules else None, plan)


def lost(held: dict) -> int:
    """How many lines an account dropped, read from version 2's lines or version 1's number."""
    dropped = held.get("dropped") if isinstance(held, dict) else None
    return (
        len(lost_lines(held)) if isinstance(dropped, list) else dropped if type(dropped) is int and dropped >= 0 else 0
    )


def lost_lines(held: dict) -> list[dict]:
    """The lines an account of version 2 dropped, in the writer's order; none where version 1 kept only a number."""
    dropped = held.get("dropped") if isinstance(held, dict) else None
    return (
        [
            each
            for each in dropped
            if isinstance(each, dict) and isinstance(each.get("line"), str) and isinstance(each.get("fault"), str)
        ]
        if isinstance(dropped, list)
        else []
    )


def _held(held, before: str, after: str, rules: str) -> bool:
    """Whether a value is an account in its form, of these two trees and these rules. Version 1's number of dropped
    lines and version 2's lines are both read; the version is otherwise the current one."""
    if not (
        isinstance(held, dict)
        and held.get("before") == before
        and held.get("after") == after
        and held.get("rules") == rules
    ):
        return False
    claims = held.get("claims")
    lines = bool(
        isinstance(claims, list) and claims and all(isinstance(c, str) and c and "\n" not in c for c in claims)
    )
    dropped = held.get("dropped")
    old_dropped = held.get("version") == 1 and type(dropped) is int and dropped >= 0
    new_dropped = (
        held.get("version") == 2
        and isinstance(dropped, list)
        and all(
            isinstance(each, dict)
            and set(each) == {"line", "fault"}
            and isinstance(each.get("line"), str)
            and each.get("line")
            and "\n" not in each.get("line")
            and isinstance(each.get("fault"), str)
            and each.get("fault")
            for each in dropped
        )
    )
    pages = held.get("pages")  # none where the account is older than the pages: every line is then the code's
    paged = pages is None or (
        isinstance(pages, list)
        and len(pages) == len(claims or [])
        and all(page is None or (isinstance(page, str) and page) for page in pages)
    )
    return lines and paged and isinstance(held.get("files"), dict) and (old_dropped or new_dropped)


def refused(
    project: Path, where: Path, before: str, after: str, scope: Optional[Scope] = None, plan: str = ""
) -> Optional[str]:
    """The kind of the secret that keeps the change between two tree ids, within its scope where it has one, from
    being sent at all, as make would find it; None where it may be sent, or its account is kept already. With a plan,
    the account kept under that plan's own folder of accounts."""
    if kept(where, before, after, scope, plan) is not None:
        return None
    try:
        old, new = _objects(project, where, before, after)
        diff = _diff(project, where, before, after, old, new, scope)
    except work.GitFailed:
        return None  # make says why
    sent, cut = screen.cut(diff)
    return cut if sent is None else None


def touched(project: Path, where: Path, before: str, after: str) -> set:
    """Every path a change between two trees touched; none where git cannot tell, as make then says why."""
    try:
        old, new = _objects(project, where, before, after)
        return {path for paths in _files(project, where, before, after, old, new).values() for path in paths}
    except work.GitFailed:
        return set()


def make(
    project: Path,
    where: Path,
    before: str,
    after: str,
    deadline: float,
    asked: Sequence[str] = (),
    place: str = "",
    scope: Optional[Scope] = None,
    plan: str = "",
) -> tuple[Optional[dict], Optional[str]]:
    """The account of the change between two tree ids of a place under the rules that stand now: kept, or written now.
    An account of other rules is left where it is. Where there is none, why, in words: a writer late, with the
    change's size and its largest files under `place`. `asked` are the words of the requirements the person approved
    at the place: a word of theirs in a line is never a quote of code. With a `scope`, only its paths are told, each
    near the change its `near` tree ends: a reading's context, which grows with the change and not the project."""
    held = kept(where, before, after, scope, plan)
    if held is not None:
        return held, None
    try:
        old, new = _objects(project, where, before, after)
        diff = _diff(project, where, before, after, old, new, scope)
        files = _files(project, where, before, after, old, new, scope)
        near = None if scope is None else scope.near
        code, docs, read = _apart(project, where, (before, after, old, new), files, place, near)
    except work.GitFailed:  # a submodule's commits are not in the store, and nothing else is to be had of them
        return None, words.GIT_UNSHOWN
    sent, cut = screen.cut(diff)
    if sent is None:
        return None, words.secret(cut)
    # The person's words go to the form check alone, never to the writer: it writes without knowing what was asked,
    # or the check would read the writer's echo of the requirement as the work's. And the writer never reads the
    # intent beside the code (intent.py): what the code does is told from the code alone, the docs apart.
    # Each page of the docs is a call of its own, a long one cut into sections. The code is one call while it is short;
    # past SECTION_CHARS each file is a call of its own, cut the same way, and told which other files the change
    # touches, so a long change is told at the grain of its files and no call outgrows the writer's time. The calls
    # are asked side by side, at most WRITERS at once.
    whole = "".join(text for _, text in code)
    files_ = [(None, whole)] if len(whole) <= SECTION_CHARS else code
    touched = [path for path, _ in code] if len(files_) > 1 else []
    parts = []
    for text, instruction, page in (
        *((section, words.WRITER_INSTRUCTION, p) for p, t in files_ for section in _sections(t)),
        *((section, words.WRITER_DOCS, p) for p, t in docs for section in _sections(t)),
    ):
        if not text:
            continue
        part, found = screen.cut(text)
        if part is None:
            return None, words.secret(found)
        coded = instruction == words.WRITER_INSTRUCTION and touched
        parts.append((part, instruction, page, words.writer_part(page, touched) if coded else ""))

    large = next(((page, len(part)) for part, _, page, _ in parts if len(part) > LIMIT), None)
    if large is not None:  # read whole or not at all: refused as a secret is, and owed as it is
        return None, words.change_too_large(large[0] or "", large[1], LIMIT)

    def in_form(lines: list) -> list:
        return formed(lines, sent, files, asked)

    def told(each: tuple) -> tuple:
        part, instruction, _, context = each
        return _written(where, words.WRITER_ASK, context + _fitted(part), instruction, in_form, deadline)

    # Each call's answer is kept by what it was given, so a turn's end that runs out of time keeps what it was told,
    # and the next asks only the rest. They are kept here, one by one, once every call has returned.
    keys = [
        _part_name(before, after, instruction, context + part, asked, plan) for part, instruction, _, context in parts
    ]
    answers = [_part_kept(where, key) for key in keys]
    todo = [n for n, answer in enumerate(answers) if answer is None]
    with concurrent.futures.ThreadPoolExecutor(max_workers=WRITERS) as pool:
        for n, answer in zip(todo, pool.map(told, [parts[n] for n in todo])):
            answers[n] = answer
    for n in todo:
        said, asked_, lost, back = answers[n]
        if asked_ is not None:
            held = {"said": said, "calls": asked_, "dropped": lost, "sent": back}
            watch.kept(where, (keys[n],), lambda key=keys[n], held=held: machine.keep_json(where / key, held))
    # Each line keeps the file it tells, a page of the docs or a file of a long change's code, so a reading takes a
    # file's lines only where the file is its own. A short change's code, told whole, keeps none.
    claims, pages, calls, dropped, sent_back = [], [], 0, [], []
    for (_, _, page, _), (said, asked_, lost, back) in zip(parts, answers):
        if asked_ is None:
            given = "".join(each for each, *_ in parts)  # all the writer was given, told by size and files
            return None, _late(place, given, (old, new) != (before, after)) if said == words.WRITER_LATE else said
        claims, pages, calls, dropped = claims + said, pages + [page] * len(said), calls + asked_, dropped + lost
        sent_back += back
    if not calls:  # tests, comments or docstrings alone: nothing a writer could tell of what the software does
        claims, pages = [words.NOTHING_NEW_ALONE], [None]
    elif not claims:  # every line of every call broke the rules: a call whose lines all did gives up its own alone
        return None, words.WRITER_FAULTED
    # The dropped lines stay only in this file: no page, reading span, writer prompt or session is made from them.
    account = {
        "version": 2,
        "before": before,
        "after": after,
        "rules": RULES,
        "claims": claims,
        "pages": pages,
        "scope": _scoped(scope),
        "files": files,
        "cut": cut,
        "model": MODEL,
        "calls": calls,
        "dropped": dropped,
        "sent": sent_back,  # each line of a first answer sent back, with the rule it broke, so the rate can be mended
        "stripped": read["stripped"],
        "untold": read["untold"],
    }
    name = _name(before, after, RULES, scope, plan)
    watch.kept(where, (name,), lambda: machine.keep_json(where / name, account))  # the hook's own, recorded
    return account, None


def _apart(
    project: Path, where: Path, sides: tuple, files: dict, place: str, near: Optional[str] = None
) -> tuple[list, list, dict]:
    """The change told apart, as its writer may read it: the code's, each file apart with its comments and docstrings
    taken out (intent.stripped); the docs', each page whole and apart; and how each code path was read, and the tests
    left untold. A hidden path's content is never read, as in _diff; a file not read as text is git's own diff of it,
    read as it is. With `near`, each file is told only near the change that ends at that tree (`_near`), and a file
    that change does not touch, or one not read as text, is not told. A run of at least three non-trivial lines that
    one file loses and another gains, or the same file loses and gains elsewhere, is told once where it now stands, as
    moved from the path it left."""
    before, after, old, new = sides
    hidden = set().union(*(work.hidden(where, side) for side in sides))
    whole = (old, new) != (before, after)  # a place that is one file: its two objects are the file's
    code, docs, stripped, untold = [], [], {}, []
    ready = []  # each code file's two stripped texts, or the git diff of one not read as text
    full = {
        path: place if whole else "/".join(filter(None, (place, path))) for paths in files.values() for path in paths
    }
    made = _generated(project, sorted(full.values()))
    for path in sorted(full):
        named = place if whole else path
        if "" in hidden or path in hidden:
            continue
        found = intent.kind(named)
        if found == intent.TEST or full[path] in made:
            untold.append(named)
            continue
        was, now = _text(project, where, old, path), _text(project, where, new, path)
        if near is not None and not whole:
            now = None if now is None else _near(project, where, new, near, path, named, now)
            if not now:
                continue
        if was is None or now is None:
            text, how = (
                _diff(project, where, before, after, old, new)
                if whole
                else _git(
                    project,
                    where,
                    "diff",
                    "--no-ext-diff",
                    "--no-textconv",
                    "--no-renames",
                    "--no-color",
                    old,
                    new,
                    "--",
                    f":(top,literal){path}",
                ),
                intent.NONE,
            )
            text = _readable(text)
        else:
            how = None
            if found == intent.CODE:
                (was, _), (now, how) = intent.stripped(named, was), intent.stripped(named, now)
                if _bare(was) == _bare(now):  # comments, docstrings or blank lines alone changed: nothing to tell
                    was = now
            text = "".join(_unified(named, was, now))
        if found == intent.DOC:
            docs.append((named, text))
        elif was is None or now is None:
            ready.append((named, None, None, text))
        else:
            ready.append((named, was, now, ""))
        if found == intent.CODE:
            stripped.setdefault(how, []).append(named)
    moves = _moved([(named, was, now) for named, was, now, _ in ready if was is not None and now is not None])
    # a move's `taken` counts the lines of its source's text before, and its `stood` those of its target's text
    # after, so each is cut from that side alone, as the same numbers name other lines in the other text
    left, came, marks = {}, {}, {}
    for move in moves:
        left.setdefault(move.source, set()).update(move.taken)
        came.setdefault(move.target, set()).update(move.stood)
        moved = words.MOVED.format(n=len(move.taken), path=words.inert(move.source))
        marks.setdefault(move.target, {}).setdefault(move.stood[0], []).append(moved)
    for named, was, now, text in ready:
        if was is not None and now is not None:
            was = _without(was, left.get(named, set()), {})
            now = _without(now, came.get(named, set()), marks.get(named, {}))
            text = "".join(_unified(named, was, now))
        code.append((named, text))
    return code, docs, {"stripped": stripped, "untold": untold}


class _Moved(NamedTuple):
    source: str
    taken: tuple
    target: str
    stood: tuple


def _trivial(line: str) -> bool:
    """Whether a line is too common to move code by itself: blank, punctuation alone, a bare return or control, or
    an import."""
    said = line.strip()
    return (
        not said
        or said in ("return", "return;", "else:", "try:", "finally:", "pass", "break", "continue")
        or not any(character.isalnum() for character in said)
        or said.split(None, 1)[0] in ("import", "from")
    )


def _changes(was: str, now: str) -> tuple[list, list]:
    """The non-trivial lines of one file's removed and added stretches, each line kept with where it stood."""
    old, new = was.splitlines(), now.splitlines()
    gone, came = [False] * len(old), [False] * len(new)
    matcher = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for tag, old_at, old_end, new_at, new_end in matcher.get_opcodes():
        if tag in ("delete", "replace"):
            gone[old_at:old_end] = [True] * (old_end - old_at)
        if tag in ("insert", "replace"):
            came[new_at:new_end] = [True] * (new_end - new_at)

    def runs(lines, moved):
        found, run = [], []
        for n, line in enumerate(lines):
            if _trivial(line):
                continue
            if moved[n]:
                run.append((n, line.rstrip()))
            else:
                if len(run) >= 3:
                    found.append(tuple(run))
                run = []
        if len(run) >= 3:
            found.append(tuple(run))
        return found

    return runs(old, gone), runs(new, came)


def _moved(files: list) -> list:
    """Each exact run of at least three non-trivial lines one code file lost and another gained, or the same file lost
    and gained elsewhere, longest first and never sharing a line with another move. A run still at its source is no
    removed stretch, so a copy stays told as added."""
    removed, added = [], []
    for path, was, after_text in sorted(files):
        gone, came = _changes(was, after_text)
        removed += [(path, run) for run in gone]
        added += [(path, run) for run in came]
    stays = {
        path: [line.rstrip() for line in after_text.splitlines() if not _trivial(line)] for path, _, after_text in files
    }
    found = []
    for source, was in removed:
        text = tuple(line for _, line in was)
        for target, after_text in added:
            if source != target and _stays(stays[source], text):
                continue
            matcher = difflib.SequenceMatcher(
                None, [text for _, text in was], [text for _, text in after_text], autojunk=False
            )
            for old_at, new_at, count in matcher.get_matching_blocks():
                if count < 3:
                    continue
                taken = tuple(was[old_at + n][0] for n in range(count))
                stood = tuple(after_text[new_at + n][0] for n in range(count))
                if source != target or taken != stood:
                    found.append(_Moved(source, taken, target, stood))
    found.sort(key=lambda move: (-len(move.taken), move.source, move.taken, move.target, move.stood))
    used_from, used_to, kept = set(), set(), []
    for move in found:
        left = {(move.source, n) for n in move.taken}
        here = {(move.target, n) for n in move.stood}
        if left & used_from or here & used_to:
            continue
        kept.append(move)
        used_from |= left
        used_to |= here
    return kept


def _stays(lines: list, run: tuple) -> bool:
    """Whether a run of lines still stands whole in one file, as a copy left at its source."""
    return any(tuple(lines[n : n + len(run)]) == run for n in range(len(lines) - len(run) + 1))


def _without(text: str, gone: set, marks: dict) -> str:
    """A text with the lines at `gone` taken out, and each sentence at its line before the first line still shown."""
    found = []
    for n, line in enumerate(text.splitlines(keepends=True)):
        found += [f"{said}\n" for said in marks.get(n, [])]
        if n not in gone:
            found.append(line)
    return "".join(found)


# A hunk of `git diff -U0`, by where its lines stood: its first line and how many.
HUNK = re.compile(r"^@@\x20-(\d+)(?:,(\d+))?\x20\+", re.M)
PAGE_HEADING = re.compile(r"#{1,6}\s")


def _near(project: Path, where: Path, base: str, near: str, path: str, named: str, text: str) -> str:
    """A file as it stood at `base`, cut to what lies near the change from there to `near`: in Python each top-level
    statement the change touches, whole, so the cut still parses and its intent comes out exactly; in a page each
    section the change touches, heading to heading; elsewhere REGION_LINES each way of each changed line. Empty where
    the change does not touch the file."""
    changed = _changed(project, where, base, near, path)
    if not changed:
        return ""
    lines = text.splitlines(keepends=True)
    spans = _python_spans(text, changed) if named.endswith((".py", ".pyi")) else None
    if spans is None:
        around = [(a - REGION_LINES, b + REGION_LINES) for a, b in changed]
        spans = _page_spans(lines, changed) if intent.kind(named) == intent.DOC else around
    wanted = sorted({n for a, b in spans for n in range(max(a, 1), min(b, len(lines)) + 1)})
    return "".join(lines[n - 1] for n in wanted)


def _changed(project: Path, where: Path, base: str, near: str, path: str) -> list:
    """The lines of a file that a change touched, as they stood: each as (first, last), from 1; a line added after
    the n-th as (n, n)."""
    said = _git(
        project,
        where,
        "diff",
        "-U0",
        "--no-ext-diff",
        "--no-textconv",
        "--no-renames",
        "--no-color",
        base,
        near,
        "--",
        f":(top,literal){path}",
    )
    found = []
    for head in HUNK.finditer(said):
        first = max(int(head.group(1)), 1)
        found.append((first, first + max(int(head.group(2) or 1), 1) - 1))
    return found


def _python_spans(text: str, changed: list) -> Optional[list]:
    """The top-level statements of Python that stand near a change, each by its first and last line, decorators in:
    every one that is no function or class, as its imports and constants, so the cut never reads as a module using
    names it never imports; and each function or class the changed lines touch. A changed line between them is told
    with its lines around. None where the text does not parse."""
    try:
        body = ast.parse(text).body
    except (SyntaxError, ValueError):
        return None
    nodes = [
        (min([node.lineno, *(each.lineno for each in getattr(node, "decorator_list", []))]), node.end_lineno)
        for node in body
    ]
    defined = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    spans = [span for span, node in zip(nodes, body) if not isinstance(node, defined)]
    for a, b in changed:
        hit = [(first, last) for first, last in nodes if first <= b and last >= a]
        spans += hit or [(a - REGION_LINES, b + REGION_LINES)]
    return spans


def _page_spans(lines: list, changed: list) -> list:
    """The sections of a page that the changed lines touch, each from its heading to the line before the next."""
    starts = sorted({1, *(n for n, line in enumerate(lines, 1) if PAGE_HEADING.match(line))})
    bounds = [(first, (starts[k + 1] - 1) if k + 1 < len(starts) else len(lines)) for k, first in enumerate(starts)]
    return [(first, last) for first, last in bounds if any(first <= b and last >= a for a, b in changed)]


def _sections(text: str) -> list:
    """A page's change as its writer is given it: whole where it is short; else in sections of about SECTION_CHARS,
    each beginning at a heading or a hunk, with the page's own lines before its first hunk at the head of each. A
    stretch with no heading that would pass LIMIT is cut at a line, so a large new file is read in parts, all of it;
    only one line past LIMIT stays whole, and is refused."""
    if len(text) <= SECTION_CHARS:
        return [text]
    lines = text.splitlines(keepends=True)
    start = next((n for n, line in enumerate(lines) if line.startswith("@@")), len(lines))
    head = sum(len(line) for line in lines[:start])
    found, now, size = [], [], 0
    for line in lines[start:]:
        if now and (size >= SECTION_CHARS and HEADING.match(line) or head + size + len(line) > LIMIT):
            found, now, size = found + [now], [], 0
        now, size = now + [line], size + len(line)
    return ["".join(lines[:start] + each) for each in [*found, now]]


def _part_name(before: str, after: str, instruction: str, part: str, asked: Sequence[str], plan: str = "") -> str:
    """Where one call's answer is kept: by the rules, the two trees, its instruction, what it was given and the
    person's words its lines were held against; with a plan, under that plan's own folder of accounts."""
    held = json.dumps([RULES, before, after, instruction, part, sorted(asked)], ensure_ascii=False)
    name = f"part-{hashlib.sha256(held.encode('utf-8')).hexdigest()[:40]}.json"
    return f"{FOLDER}/{name}" if plan == "" else f"{FOLDER}/{machine.plan_folder(plan)}/{name}"


def _part_kept(where: Path, key: str) -> Optional[tuple]:
    """One call's answer kept by an earlier reading, as `_written` gives it; None where there is none in its form. A
    call kept before its record held what was sent back is read as having sent none back."""
    held = _read(where, where / key)
    if not (
        isinstance(held, dict) and set(held) in ({"said", "calls", "dropped"}, {"said", "calls", "dropped", "sent"})
    ):
        return None
    said, calls, dropped, back = held["said"], held["calls"], held["dropped"], held.get("sent", [])
    lines = isinstance(said, list) and all(isinstance(c, str) and c and "\n" not in c for c in said)
    lost, sent = (
        isinstance(each, list)
        and all(
            isinstance(one, dict) and set(one) == {"line", "fault"} and all(isinstance(v, str) for v in one.values())
            for one in each
        )
        for each in (dropped, back)
    )
    told = bool(said or dropped)  # a call says something, or every line it said was dropped
    good = lines and lost and sent and told and type(calls) is int and calls in (1, 2)
    return (said, calls, dropped, back) if good else None


def _generated(project: Path, paths: list) -> set:
    """The paths the project marks as made by a program, `linguist-generated` in its .gitattributes: what makes them
    is told already, so the writer never reads them, as it never reads a test."""
    out = work.git(project, "check-attr", "-z", "--stdin", "linguist-generated", given="".join(f"{p}\0" for p in paths))
    fields = (out or "").split("\0")
    return {fields[n] for n in range(0, len(fields) - 2, 3) if fields[n + 2] in ("set", "true")}


def _readable(text: str) -> str:
    """git's own diff of a file not read as text, as the writer can be given it: each byte that is not UTF-8, which
    git's answer keeps as an escape no text can carry, shown as the replacement character."""
    return text.encode("utf-8", "surrogateescape").decode("utf-8", "replace")


def _bare(text: str) -> list[str]:
    """A text's lines that hold anything, as code is compared once its intent is out."""
    return [line.rstrip() for line in text.splitlines() if line.strip()]


def _text(project: Path, where: Path, side: str, path: str) -> Optional[str]:
    """A file's text on one side of a change: empty where it is not there, None where it is past work.TEXT_BYTES or
    is not text."""
    held = work.lines(project, where, side, path) if path else _blob(project, where, side)
    return None if held == work.UNREAD else "".join(held)


def _blob(project: Path, where: Path, side: str):
    """A file place's lines by its object, read as work.lines reads a path."""
    text = work.git(project, "cat-file", "blob", side, more=work.store(project, where))
    if text is None or len(text) > work.TEXT_BYTES or "\0" in text:  # none: unread, as work.lines has it
        return work.UNREAD
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return work.UNREAD
    return text.splitlines(keepends=True)


def _unified(path: str, was: str, now: str) -> list[str]:
    """The change of one file between two texts, as git shows it."""
    if was == now:
        return []
    lines = difflib.unified_diff(
        was.splitlines(keepends=True),
        now.splitlines(keepends=True),
        fromfile=f"a/{path}" if was else "/dev/null",
        tofile=f"b/{path}" if now else "/dev/null",
    )
    head = " ".join(("diff", "--git", f"a/{path}", f"b/{path}")) + "\n"  # as git heads each file's stretch
    return [head, *(line if line.endswith("\n") else line + "\n" for line in lines)]


def _written(where: Path, ask: str, given: str, instruction: str, check, deadline: float) -> tuple:
    """The writer's numbered lines, held to `check`: asked once, and once more with each fault named where any line
    is at fault; a line still at fault is dropped, and the writer is never asked a third time. The second answer
    stands unless it leaves fewer lines free of faults than the first, which then stands in its place. Gives the lines,
    the calls made, the dropped lines with their faults in the order of the answer that stands, and each line of a
    first answer sent back with the rule it broke; or why there are none, None and no lines."""
    left = deadline - time.monotonic()
    if left <= 0:
        return words.NO_TIME, None, [], []
    late = (deadline, instruction, hashlib.sha256(given.encode("utf-8")).hexdigest())
    if late in _LATE:  # it did not answer this in time in this reading, and is not asked the same again in it
        return words.WRITER_LATE, None, [], []
    said, why = _write(where / WRITER_FOLDER, ask, given, min(WRITER_SECONDS, left), instruction)
    if why == words.WRITER_LATE:
        _LATE.add(late)
    if why is not None:
        return why, None, [], []
    claims = _numbered(said)
    if not claims:
        return words.WRITER_FAILED, None, [], []  # an answer with no numbered line is no answer
    if screen.secret_in(*claims):
        return words.secret(screen.secret_in(*claims)), None, [], []
    found, calls, back = check(claims), 1, []
    left = deadline - time.monotonic()
    if found and left > 0:  # asked once more, each fault named; never a third time
        back = [{"line": claim, "fault": fault} for claim, fault in found]  # what the first answer broke
        again = words.writer_again(found)
        again, why = _write(where / WRITER_FOLDER, again, given, min(WRITER_SECONDS, left), instruction)
        calls, better = 2, _numbered(again) if why is None else []
        if better and not screen.secret_in(*better):
            found_again = check(better)
            if _free(better, found_again) >= _free(claims, found):
                claims, found = better, found_again  # else the first answer stands: it left more lines free
    held = {claim for claim, _ in found}
    kept_ = [claim for claim in claims if claim not in held]
    dropped = [{"line": claim, "fault": fault} for claim, fault in found if claim not in kept_]
    return (
        kept_,
        calls,
        dropped,
        back,
    )  # where every line broke the rules, none: the account goes on without this call's


def _late(place: str, sent: str, whole: bool) -> str:
    """A writer that did not answer in time, told with the change its calls were given: its size, and each file's
    stretch of it by name and size, the largest first; a place that is a file by its own name, as its stretch names
    objects."""
    sized = [("" if whole else path, n) for path, n in _sizes(sent)]
    return words.writer_late(place, len(sent), sized)


def _sizes(sent: str) -> list[tuple[str, int]]:
    """Each file of a change by the characters of its own stretch, from its header to the next, the largest first."""
    heads = list(FILE_HEAD.finditer(sent))
    ends = [head.start() for head in heads[1:]] + [len(sent)]
    sized = [(_named(head.group(1)), end - head.start()) for head, end in zip(heads, ends)]
    return sorted(sized, key=lambda each: (-each[1], each[0]))


def _named(head: str) -> str:
    """A path as git's header names it, once a side and the same path twice, as renames are not followed: each side
    as it stands, or read back from git's escapes where git quoted it; a side's prefix taken off where the two sides
    differ in theirs, so a person's configuration with no prefix keeps the whole path."""
    if head.startswith('"') and head.endswith('"'):
        sides = [_unquoted(side) for side in re.split(r'"\x20"', head[1:-1], maxsplit=1)]
    else:
        half = (len(head) - 1) // 2
        sides = [head[:half], head[half + 1 :]]
    old, new = sides[0], sides[-1]
    return old[2:] if old[1:2] == new[1:2] == "/" and old[:1] != new[:1] else old


def _unquoted(text: str) -> str:
    """A name as git quotes it, read back: its escapes, octal bytes among them, as the UTF-8 they stand for."""
    held = text.encode("latin-1", "backslashreplace").decode("unicode_escape", "replace")
    return held.encode("latin-1", "replace").decode("utf-8", "replace")


def _free(claims: list[str], found: list[tuple[str, str]]) -> int:
    """How many lines of an answer are free of faults."""
    return len(claims) - len(found)


def _name(before: str, after: str, rules: Optional[str], scope: Optional[Scope] = None, plan: str = "") -> str:
    """Where an account is kept: by its two tree ids, the first twelve hex of its scope's digest where it has one, and
    the first twelve hex of its rules. An account from before rules were kept has the old name, with no rules. With a
    plan, under that plan's own folder of accounts."""
    if rules is None:
        base = f"{before}-{after}.json"
    elif scope is None:
        base = f"{before}-{after}-{rules[:12]}.json"
    else:
        digest = hashlib.sha256(json.dumps(_scoped(scope)).encode("utf-8")).hexdigest()
        base = f"{before}-{after}-{digest[:12]}-{rules[:12]}.json"
    return f"{FOLDER}/{base}" if plan == "" else f"{FOLDER}/{machine.plan_folder(plan)}/{base}"


def faults(claims: list[str], diff: str, files: dict, asked: Sequence[str] = ()) -> list[tuple[str, str]]:
    """Each line of an account that breaks the writer's rules, with its fault: `quotes`, where it holds a backtick, a
    quoted literal, a path of the change or any slashed path, a file of the change named as code ("the greet
    function" for greet.py), or a name of the change's own code taken whole; `past`, where it speaks of what the code
    did before the change. A word that stands in `asked`, the person's own requirements, is never a quote, nor a
    literal or a path made of such words alone."""
    names = {token for token in TOKEN.findall(_code_changed(diff)) if _coded(token)}
    held = [path for each in files.values() for path in each if path]
    paths = {*held, *(path.rsplit("/", 1)[-1] for path in held)}
    stems = {name.split(".", 1)[0] for name in (path.rsplit("/", 1)[-1] for path in held) if name.split(".", 1)[0]}
    named = [
        re.compile(rf"(?i)\b{re.escape(stem)}\x20+{CODE_NOUNS}\b|\b{CODE_NOUNS}\x20+{re.escape(stem)}\b")
        for stem in stems
    ]
    theirs = _pieces(asked)
    found = []
    for claim in claims:
        plain = _ran(_unasked(claim, theirs), paths)
        quoted = (
            _quoting(plain)
            or SLASHED.search(plain)
            or any(_holds(plain, path) for path in paths)
            or any(token in names for token in TOKEN.findall(plain))
            or any(each.search(plain) for each in named)
        )
        if quoted:
            found.append((claim, "quotes"))
        elif PAST.search(plain):  # the person's own words, as "notes saved before this", are never the past's mark
            found.append((claim, "past"))
    return found


def _code_changed(diff: str) -> str:
    """The lines a diff adds or takes out of code, never of a page of the docs: a word of a page, as macOS, is prose
    there, never a name of the change's code."""
    kept, page = [], False
    for line in diff.splitlines():
        head = FILE_HEAD.match(line)
        if head:
            page = intent.kind(head.group(1).rsplit(" b/", 1)[-1]) == intent.DOC
        elif line[:1] in "+-" and not line.startswith(("+++", "---")) and not page:
            kept.append(line[1:])
    return "\n".join(kept)


def _pieces(asked: Sequence[str]) -> list[str]:
    """The words of the person's requirements as they wrote them, each without the marks at its ends, longest first."""
    found = {piece.strip(EDGES) for said in asked for piece in said.split()}
    return sorted((piece for piece in found if any(c.isalnum() for c in piece)), key=lambda each: (-len(each), each))


def _unasked(claim: str, pieces: list[str]) -> str:
    """A line with each of the person's words taken out where it stands whole: not as a piece of a longer name, a
    path or a file name."""
    for piece in pieces:
        claim = re.sub(rf"(?<![\w/.-]){re.escape(piece)}(?![\w/-]|\.\w)", "", claim)
    return claim


def _quoting(line: str) -> bool:
    """Whether a line quotes: a literal between quotation marks or backticks with a word in it, or a backtick."""
    found = [each.group() for each in QUOTED.finditer(line)] + BACKTICKED.findall(line)
    return any(re.search(r"\w", each) for each in found) or "`" in BACKTICKED.sub("", line)


def formed(claims: list[str], diff: str, files: dict, asked: Sequence[str] = ()) -> list[tuple[str, str]]:
    """Each line of the change's own account at fault: by `faults`; then, unless it is the one line of a change that
    makes the software do nothing new, `negative`, where its main clause tells what the change does not do or what is
    absent, the person's own negations in `asked` spared, and `housekeeping`, where it tells that a project or files
    were made or moved, a docstring or comment, formatting or naming; then `detail`, where it opens by pointing back,
    or with "the" and two words an earlier line free of faults brought in with "a" or "an": a detail of that line's
    thing, which belongs inside it."""
    found = dict(faults(claims, diff, files, asked))
    theirs = _negations(asked)
    for claim in claims:
        if claim in found or claim.startswith(words.NOTHING_NEW):
            continue
        if NEGATED.search(_spared(_main(claim), theirs)):
            found[claim] = "negative"
        elif HOUSEKEEPING.search(claim):
            found[claim] = "housekeeping"
    clean: list[str] = []
    for claim in claims:
        if claim not in found and _detail(claim, clean):
            found[claim] = "detail"
        elif claim not in found:
            clean.append(claim)
    return [(claim, found[claim]) for claim in claims if claim in found]


def _negations(asked: Sequence[str]) -> list[str]:
    """Each negation of the person's requirements as they wrote it, with a word on each side, longest first."""
    found = {each.group().lower() for said in asked for each in THEIR_NEGATION.finditer(said)}
    found |= {each.group(1).lower() for said in asked for each in THEIR_CONTRAST.finditer(said)}
    return sorted(found, key=lambda each: (-len(each), each))


def _spared(main: str, theirs: list[str]) -> str:
    """A main clause with each of the person's own negations taken out where it stands."""
    for said in theirs:
        main = re.sub(r"(?i)" + r"\s+".join(map(re.escape, said.split())), " ", main)
    return main


def _main(claim: str) -> str:
    """A line's main clause: from its first comma where it opens with a clause of its own, to its next word that
    leads another clause."""
    if OPENS_LEAD.match(claim):
        claim = claim.split(",", 1)[1] if "," in claim else ""
    led = TO_LEAD.search(claim)
    return claim[: led.start()] if led else claim


def _detail(claim: str, before: list[str]) -> bool:
    if POINTS_BACK.match(claim):
        return True
    opened = OPENING.match(claim)
    if opened is None:
        return False
    thing = r"\s+".join(map(re.escape, opened.group(1).split()))
    brought = re.compile(rf"(?i)\ban?\s+(?:[\w-]+\s+){{0,2}}{thing}\b")
    return any(brought.search(each) for each in before)


def _coded(token: str) -> bool:
    """Whether a word is written as code writes a name, not as a sentence does: a call, a word with an underscore, or
    one in lower case joined by a dot or holding a capital. A capital first is a name of the world. An option, a word
    that begins with a dash, is what a person types, and is code only by one of the other signs."""
    if token.endswith("()") or "_" in token:
        return True
    return token[:1].islower() and ("." in token or any(c.isupper() for c in token))


def _ran(claim: str, paths: set) -> str:
    """A line with each file of the change it names as a program a person runs taken out, as `python3 notes.py`, or
    run as a program of its own, as `notes.py add`: a command as they type it, which the writer is asked to write so,
    never a quote."""

    def spared(found: re.Match) -> str:
        return "" if found.group(1).rstrip(".,;:") in paths else found.group(0)

    return DIRECT.sub(spared, RUNNER.sub(spared, claim))


def _holds(claim: str, path: str) -> bool:
    return re.search(rf"(?<![\w/.-]){re.escape(path)}(?![\w/-])", claim) is not None


def _numbered(said: str) -> list[str]:
    """The writer's numbered lines, each with every mark that hides or turns text taken out, so the reader is shown
    only what a person would see; or, where it answered one line alone that begins as the one line of a change that
    makes the software do nothing new, which the instruction asks for as one line and a writer leaves unnumbered, that
    line."""
    lines = [HIDES.sub("", found.group(1)) for found in map(NUMBERED.match, said.splitlines()) if found]
    alone = [HIDES.sub("", line).strip() for line in said.splitlines() if HIDES.sub("", line).strip()]
    return lines or (alone if len(alone) == 1 and alone[0].startswith(words.NOTHING_NEW) else [])


def _objects(project: Path, where: Path, before: str, after: str) -> tuple[str, str]:
    """The two objects git compares for a change in a place: a folder's two trees as they are; a file's, whose id is
    its mode and object, by its objects, a side where it was not there as the empty file."""
    if ":" not in before and ":" not in after:
        return before, after
    nothing, blank = empty(project, where), _git(project, where, "hash-object", "-w", "--stdin", given="").strip()
    return tuple(blank if side == nothing else side.split(":", 1)[-1] for side in (before, after))


def _diff(
    project: Path, where: Path, before: str, after: str, old: str, new: str, scope: Optional[Scope] = None
) -> str:
    """The change between two objects as git stores it, within the scope's paths where it has one, less every path a
    snapshot recorded as hidden under a rule the repository does not hold at either end. A hidden file that is a place
    of its own, or a scope with no path, has no change to give."""
    hidden = set().union(*(work.hidden(where, side) for side in (before, after, old, new)))
    if "" in hidden or (scope is not None and not scope.paths):
        return ""
    flags = ["diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--no-color", old, new]
    return _git(project, where, *flags, *_pathspec(hidden, scope))


def _pathspec(hidden: set, scope: Optional[Scope]) -> list:
    """The paths a git call about a change is held to: the scope's alone where it has one, and none hidden."""
    kept_ = [f":(top,literal){path}" for path in sorted(scope.paths)] if scope is not None else []
    hid = [f":(top,exclude,literal){path}" for path in sorted(hidden)]
    return ["--", *kept_, *hid] if kept_ or hid else []


def _files(
    project: Path, where: Path, before: str, after: str, old: str, new: str, scope: Optional[Scope] = None
) -> dict:
    """The paths the change touched, within the scope's where it has one, by code, each under what it did: added,
    deleted or modified; for a place that is a file, the place itself, named by the empty path."""
    if (old, new) != (before, after):
        nothing = empty(project, where)
        return {"added" if before == nothing else "deleted" if after == nothing else "modified": [""]}
    if scope is not None and not scope.paths:
        return {}
    listed = _git(
        project,
        where,
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        "--name-status",
        "--no-renames",
        "-z",
        old,
        new,
        *_pathspec(set(), scope),
    ).split("\0")
    found: dict = {}
    for status, path in zip(listed[0::2], listed[1::2]):
        found.setdefault(KINDS.get(status[:1], "modified"), []).append(path)
    return found


def _git(project: Path, where: Path, *args: str, given: Optional[str] = None) -> str:
    """git on the snapshots, whose objects lie in the tool's own store."""
    said = work.git(project, *args, more=work.store(project, where), given=given)
    if said is None:
        raise work.GitFailed()
    return said


def _fitted(text: str) -> str:
    """The change as the writer reads it, whole, since one past LIMIT is never asked: put between two fence lines that
    name it as data, each marked with the change's own digest, which no change can hold, so nothing in it can close
    the fence and speak outside it."""
    fence = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]  # the change's own digest, which it cannot hold
    return words.WRITER_DATA.format(fence=fence, change=text)


def _write(
    folder: Path, ask: str, text: str, seconds: float, instruction: str = words.WRITER_INSTRUCTION
) -> tuple[str, Optional[str]]:
    """The writer's one answer to what its input holds, asked in `ask` under `instruction`, or why there is none."""
    if now.halted():  # the check was switched off while it ran: no writer starts after it
        return "", now.stopped_why()
    machine.folders(folder)
    now.writer_called()  # counted as it starts, whatever it answers
    program = shutil.which("claude")
    if program is None:
        return "", words.WRITER_MISSING
    command = [
        program,
        "-p",
        ask,
        "--model",
        MODEL,
        "--system-prompt",
        instruction,
        "--tools",
        "",
        "--safe-mode",
        "--setting-sources",
        "",
        "--settings",
        ALONE,
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--no-session-persistence",
        "--max-turns",
        "1",
        "--output-format",
        "json",
    ]
    code, out = work.ask(command, folder, seconds, given=text.encode("utf-8"))
    if code is None:
        return "", now.stopped_why() if now.halted() else words.WRITER_LATE
    try:
        said = json.loads(out.decode("utf-8", "replace"))
    except ValueError:
        return "", words.WRITER_FAILED
    if not isinstance(said, dict):
        return "", words.WRITER_FAILED
    result = said.get("result")
    if code != 0 or said.get("is_error") or not isinstance(result, str) or not result.strip():
        return "", words.WRITER_FAILED
    return result, None
