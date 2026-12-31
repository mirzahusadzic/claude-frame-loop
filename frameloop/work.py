"""The work as git sees it: the project's root, the working tree as a git tree, the tree id of each place, and the
paths a change between two trees touched. Who made a change, and in which session, does not matter here.
"""

from __future__ import annotations

import atexit
import contextlib
import functools
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import threading
import time
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import claims, host, machine, now, watch

LINK = "120000"  # the mode git gives a symbolic link
OBJECTS = "objects"  # the store of the tool's snapshots, in the machine folder
HIDDEN = "hidden"  # the paths a snapshot holds though git hides them, by the tree or blob git gives them
NAMED_BYTES = 8192  # of a worktree's `.git` file, which holds one path
GITLINK = "160000"  # the mode git gives a submodule, and the snapshot a repository of its own under the project
LINGER_SECONDS = 0.2  # what a command's output is waited for once the command has ended
GIT_SECONDS = 20  # a clean filter or a lock can hold git forever, and a hook past its time gives no answer at all
FILTER_CONFIG = r"^filter\..*\.(clean|process)$"  # configured commands Git may run while it adds files


class GitFailed(Exception):
    """git gave no answer where the work had to be read; the last line it said of why, where it said one."""


class GitMissing(Exception):
    """git could not be run at all: it is not on the PATH, or it may not be started."""


class Filters(Exception):
    """A snapshot would run Git filters the person has not trusted."""


class Ran(NamedTuple):
    """How a command of what holds ended: its exit code, None where it did not finish in time or could not start;
    whether it started at all; and whether something it started still held its output once it had ended."""

    code: Optional[int]
    started: bool
    lingers: bool
    tail: str = ""  # the last lines it printed, as text, for a failure's cause


WINDOW_SECONDS = 20  # the most a command waits, within its own time, for the watch to record its run


def run(command: str, cwd: Path, seconds: float) -> Ran:
    """Runs a command of what holds in a process group of its own, its output read and dropped as it comes, so none
    of it is held. Where the command has ended but what it started still holds the output, that group is stopped and
    waited for once more, and lingers only where it still holds it. One still running at its time is stopped with its
    group where the system allows. It runs as a call out in the watch, so nothing it starts writes as the person's own
    hand; where the watch cannot record that within the command's own time, WINDOW_SECONDS at most, it is not
    started, and the time waited is the command's."""
    ready = host.shell(command)
    if ready is None:
        return Ran(None, False, False)
    began = time.monotonic()
    with watch.commanding(machine.folder(cwd), min(seconds, WINDOW_SECONDS)) as may:
        return _ran(*ready, cwd, seconds - (time.monotonic() - began)) if may else Ran(None, False, False)


def _ran(line, through_shell: bool, cwd: Path, seconds: float) -> Ran:
    try:
        child = subprocess.Popen(
            line,
            cwd=cwd,
            shell=through_shell,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            **host.group(),
        )
    except OSError:
        return Ran(None, False, False)
    kept: list = []
    drain = threading.Thread(target=_drop, args=(child.stdout, kept), daemon=True)
    drain.start()
    timed_out = False
    try:
        # the band told it lives; the person's off stops it, and so does an OK or a message of theirs that waits
        with now.ticking(lambda: _stop(child.pid), now.commands_stop):
            code: Optional[int] = child.wait(timeout=seconds)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(OSError):
            _stop(child.pid)
        with contextlib.suppress(subprocess.TimeoutExpired):
            child.wait(timeout=LINGER_SECONDS)
        code = None
        timed_out = True
    drain.join(LINGER_SECONDS)
    if not timed_out and drain.is_alive():
        with contextlib.suppress(OSError):
            _stop(child.pid)
        drain.join(LINGER_SECONDS)
    if not drain.is_alive():
        child.stdout.close()
    return Ran(code, True, drain.is_alive(), _tail(kept))


TAIL_BYTES = 1 << 14  # the most of a command's output kept, from its end
TAIL_LINES = 20  # the lines of it told: the session's alone, so a whole list may stand (a line the session reads)


def _drop(output, kept: list) -> None:
    """Reads a command's output to its end, keeping its last TAIL_BYTES in `kept`."""
    last = bytearray()
    with contextlib.suppress(OSError, ValueError):
        while chunk := output.read(1 << 16):
            last = (last + chunk)[-TAIL_BYTES:]
    kept.append(bytes(last))


def _tail(kept: list) -> str:
    """The last TAIL_LINES lines a command printed, as text."""
    text = kept[0].decode("utf-8", "replace") if kept else ""
    return "\n".join(text.splitlines()[-TAIL_LINES:])


def _stop(group: int) -> None:
    """Stops a process group; a POSIX group already gone is no error, and Windows reports a tree it cannot stop."""
    if host.WINDOWS:
        host.stop(group)
        return
    with contextlib.suppress(OSError):
        host.stop(group)


def _spawn(
    command: list,
    cwd: Path,
    seconds: float,
    env: Optional[dict] = None,
    given: Optional[bytes] = None,
    stoppable: bool = False,
    errors: Optional[list] = None,
) -> tuple[Optional[int], bytes]:
    """Runs git in a process group of its own and keeps its output. One still running at its time is stopped with
    all it started, and has no exit code, and so is a `stoppable` one inside a run the person switched off; git
    that cannot be started at all raises GitMissing. Its error output is dropped, or put in `errors` where given."""
    try:
        command = host.program(command)
        child = subprocess.Popen(
            command,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL if given is None else subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL if errors is None else subprocess.PIPE,
            **host.group(),
        )
    except OSError as error:
        raise GitMissing() from error
    halted: list = []

    def halt() -> None:  # the person's switch off: the program is stopped with all it started, at once
        halted.append(True)
        _stop(child.pid)

    try:
        with now.ticking(halt if stoppable else None):  # inside a run, the band is told how it goes meanwhile
            out, said = child.communicate(given, timeout=seconds)
    except subprocess.TimeoutExpired:
        _stop(child.pid)
        child.wait()
        child.stdout.close()
        return None, b""
    if errors is not None:
        errors.append(said)
    return (None, b"") if halted else (child.returncode, out)


def ask(
    command: list, cwd: Path, seconds: float, given: Optional[bytes] = None, more: Optional[dict] = None
) -> tuple[Optional[int], bytes]:
    """A call to a model, run as git is and its output kept: no exit code where it did not finish in time or could not
    be started. Inside a run the person switched off, none is started, and one under way is stopped: no exit code
    either, and `now.halted` says why. `more` goes into its environment beside what is there."""
    if now.halted():
        return None, b""
    try:
        return _spawn(command, cwd, seconds, {**os.environ, **more} if more else None, given, stoppable=True)
    except GitMissing:
        return None, b""


# What would point a git child at another repository than the folder it runs in, from the environment it inherits.
ELSEWHERE = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_PREFIX",
    "GIT_COMMON_DIR",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_NAMESPACE",
    "GIT_CEILING_DIRECTORIES",
)


def git(cwd, *args: str, more: Optional[dict] = None, given: Optional[str] = None) -> Optional[str]:
    """git's answer, or None where it failed; `more` is set in its environment beside what this process has. An
    answer that is a function of object ids alone (`_pure`) is kept for the rest of the event, and where this process
    can make it from the objects its own batch reader reads (`_served`), no git is started for it."""
    key = _pure(cwd, args, more, given)
    if key is not None and key in _KEPT:
        return _KEPT[key]
    said = _served(Path(cwd), args, more, given) if key is not None else UNSERVED
    if said is UNSERVED:
        code, out = _ran_git(args, Path(cwd), more, None if given is None else given.encode("utf-8"))
        said = out.decode("utf-8", "surrogateescape") if code == 0 else None
    if key is not None and said is not None and not _lacks(args, said):  # nor a failure: it may yet be written
        _KEPT[key] = said
    return said


_LAST = [""]  # the last line git gave of why it failed, as it last ran; none where it did not fail or said nothing
_LAST_SAID: list = []  # each line git gave beside its answer, as it last ran
OPENED = re.compile(r"open\sdirectory\s'(.+/)'")  # how git warns of a folder nobody can look into


def _ran_git(args: tuple, cwd: Path, more: Optional[dict], given: Optional[bytes] = None) -> tuple:
    """git run once, as (exit code, output), the last line it gave of a failure kept for GitFailed, no hint of its."""
    errors: list = []
    _LAST[0] = ""
    code, out = _spawn(["git", *args], cwd, GIT_SECONDS, _git_env(more), given, errors=errors)
    lines = [line.strip() for each in errors for line in each.decode("utf-8", "replace").splitlines()]
    _LAST_SAID[:] = lines
    if code != 0:
        _LAST[0] = next((line for line in reversed(lines) if line and not line.startswith("hint:")), "")
    return code, out


def _lacks(args: tuple, said: str) -> bool:
    """Whether a batch answer found an object missing, which is not kept, as it may yet be written within the event;
    a blob whose bytes hold such a line is asked again too, which costs a lookup and nothing else."""
    return args in (("cat-file", "--batch"), ("cat-file", "--batch-check")) and " missing\n" in said


# What an event asks git again and again, kept for the rest of it: each answer that is a function of object ids
# alone, by the folder, the environment and the question; each tree read, by its id; each chain read, by its log.
# Object ids name their content, so none of it can go stale while the objects stay; a new event lets it all go
# (`forget`), as a hook's process ends with its event and a test's runs many.
_KEPT: dict = {}
_TREES: dict = {}
_CHAINS: dict = {}
_ONCE: dict = {}
UNSERVED = object()  # what `_served` gives where git itself must answer
HEX = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")  # a whole object id, of SHA-1 or of SHA-256
NAME = re.compile(r"([0-9a-f]{40}(?:[0-9a-f]{24})?)(?::(.+)|\^\{commit\})?", re.S)  # an object, a path in it, a peel
CAT = {"-s": "check", "-e": "check", "blob": "batch"}  # each lookup by name, and the reader that answers it
LISTINGS = {
    ("ls-tree", "-z"): "plain",
    ("ls-tree", "-r", "-z"): "files",
    ("ls-tree", "-r", "-z", "--name-only"): "names",
    ("ls-tree", "-r", "-t", "-z"): "trees",
}
DIFF = ("diff-tree", "-r", "-z", "--name-only", "--no-renames")
LOG_FORMAT = "--format=%H%x1f%T%x1f%s%x1e"  # the chain's log: each commit, its tree and what it said


def forget() -> None:
    """Lets go of what the last event kept, and closes its batch readers: what a new event asks, git answers anew."""
    _KEPT.clear()
    _TREES.clear()
    _CHAINS.clear()
    _SHUT.clear()
    _ONCE.clear()
    for reader in list(_READERS.values()):
        reader.close()
    _READERS.clear()


def once(key: tuple, made):
    """What `made` works out from whole object ids alone, kept by its `key` for the rest of the event."""
    if key not in _ONCE:
        _ONCE[key] = made()
    return _ONCE[key]


def _pure(cwd, args: tuple, more: Optional[dict], given: Optional[str]) -> Optional[tuple]:
    """The key an answer is kept by, where the question is a function of whole object ids alone: an object's size, its
    bytes or whether it is there, by its id, a path in a tree or a commit's peel; a tree's listing; the difference of
    two trees; the chain of first parents from a commit. None for every other question, which git answers each time."""
    shape = _shape(args, given)
    return None if shape is None else (str(cwd), tuple(sorted((more or {}).items())), args, given)


def _shape(args: tuple, given: Optional[str]) -> Optional[str]:
    """Which of the questions `_pure` keeps an answer to these arguments ask; None for any other."""
    if len(args) == 3 and args[0] == "cat-file" and args[1] in CAT and given is None and NAME.fullmatch(args[2]):
        return "cat"
    if args in (("cat-file", "--batch"), ("cat-file", "--batch-check")) and given is not None:
        names = given.split("\n")
        return "batch" if names[-1] == "" and all(HEX.fullmatch(name) for name in names[:-1]) else None
    if given is not None:
        return None
    if len(args) >= 2 and args[:-1] in LISTINGS and HEX.fullmatch(args[-1]):
        return "listing"
    literal = args[:1] == ("--literal-pathspecs",) and len(args) >= 5 and "--" in args
    if literal and args[1 : args.index("--") - 1] in (("ls-tree", "-z"), ("ls-tree", "-r", "-z")):
        return "spec" if HEX.fullmatch(args[args.index("--") - 1]) else None
    if len(args) == 7 and args[:5] == DIFF and HEX.fullmatch(args[5]) and HEX.fullmatch(args[6]):
        return "diff"
    log = len(args) == 5 and args[:2] == ("log", "--first-parent") and args[3] == LOG_FORMAT
    if log and re.fullmatch(r"-n[0-9]+", args[2]) and HEX.fullmatch(args[4]):
        return "log"
    return None


class _Unserved(Exception):
    """A question the batch reader cannot answer as git itself would: git answers it."""


def _served(cwd: Path, args: tuple, more: Optional[dict], given: Optional[str]):
    """git's answer to a question `_pure` keeps, made in this process from the objects its batch reader reads, as git
    itself gives it byte for byte; None where git would fail, UNSERVED where git itself must answer."""
    shape = _shape(args, given)
    try:
        if shape == "cat":
            return _cat(cwd, more, args[1], args[2])
        if shape == "batch":
            return _batch(cwd, more, args[1] == "--batch", given.split("\n")[:-1])
        if shape == "listing":
            return _listing(cwd, more, LISTINGS[args[:-1]], args[-1])
        if shape == "spec":
            cut = args.index("--")
            return _specified(cwd, more, args[2] == "-r", args[cut - 1], args[cut + 1 :])
        if shape == "diff":
            return "".join(f"{path}\0" for path in _diffed(cwd, more, args[5], args[6]))
    except _Unserved:
        pass
    return UNSERVED


def _cat(cwd: Path, more: Optional[dict], asked: str, name: str) -> Optional[str]:
    """`cat-file -s`, `-e` or `blob` of one name: its size, nothing, or its bytes; None where it is not there."""
    found = _read(cwd, more, CAT[asked], [name])[0]
    if found is None:
        return None
    _, kind, size, content = found
    if asked == "-s":
        return f"{size}\n"
    if asked == "-e":
        return ""
    if kind == "tag":  # git peels a tag to what it names: git answers
        raise _Unserved()
    return content.decode("utf-8", "surrogateescape") if kind == "blob" else None


def _batch(cwd: Path, more: Optional[dict], whole: bool, names: list) -> str:
    """`cat-file --batch` or `--batch-check` given whole object ids, each answer as git gives it."""
    out = b""
    for name, found in zip(names, _read(cwd, more, "batch" if whole else "check", names)):
        if found is None:
            out += name.encode("ascii") + b" missing\n"
            continue
        oid, kind, size, content = found
        out += f"{oid} {kind} {size}\n".encode("ascii") + (content + b"\n" if whole else b"")
    return out.decode("utf-8", "surrogateescape")


def _listing(cwd: Path, more: Optional[dict], form: str, tree: str) -> str:
    """`ls-tree` of a whole tree: its own entries, every file below it, or every file and folder below it."""
    if form == "plain":
        return "".join(f"{mode} {kind} {oid}\t{name}\0" for mode, kind, oid, name in _tree(cwd, more, tree))
    walked = _walk(cwd, more, tree, "", form == "trees")
    if form == "names":
        return "".join(f"{path}\0" for _, _, _, path in walked)
    return "".join(f"{mode} {kind} {oid}\t{path}\0" for mode, kind, oid, path in walked)


def _specified(cwd: Path, more: Optional[dict], deep: bool, tree: str, asked: tuple) -> str:
    """`ls-tree` of a tree with literal paths: the entry at each path, or with `deep` each file at or below it, in
    git's order. A folder asked beside a path below it is left out by git, so such a question is git's own."""
    if not asked or not all(_plain_path(path) for path in asked):
        raise _Unserved()
    if not deep and any(other.startswith(path + "/") for path in asked for other in asked):
        raise _Unserved()
    found: dict = {}
    for path in asked:
        entry = _entry(cwd, more, tree, path)
        if entry is None:
            continue
        if deep and entry[1] == "tree":
            found.update({each[3]: each for each in _walk(cwd, more, entry[2], path + "/", False)})
        else:
            found[path] = (*entry, path)
    ordered = sorted(found.values(), key=lambda each: _ordered(each[3]))
    return "".join(f"{mode} {kind} {oid}\t{path}\0" for mode, kind, oid, path in ordered)


def _diffed(cwd: Path, more: Optional[dict], before: str, after: str) -> list:
    """The paths `diff-tree -r --name-only --no-renames` gives between two trees, in its order. A submodule's change
    is git's own to tell, as the project's .gitmodules may tell it to look past one."""
    found: list = []

    def compare(old: Optional[str], new: Optional[str], prefix: str) -> None:
        sides = [
            {(name, kind == "tree"): (mode, kind, oid) for mode, kind, oid, name in _tree(cwd, more, side)}
            if side
            else {}
            for side in (old, new)
        ]
        for key in set(sides[0]) | set(sides[1]):
            was, now_ = sides[0].get(key), sides[1].get(key)
            if was == now_:
                continue
            if key[1]:
                compare(was and was[2], now_ and now_[2], f"{prefix}{key[0]}/")
            elif "commit" in (was and was[1], now_ and now_[1]):
                raise _Unserved()
            else:
                found.append(prefix + key[0])

    compare(before, after, "")
    return sorted(found, key=_ordered)


def _ordered(path: str) -> bytes:
    """A path's place in git's order of a tree read whole: its bytes, as every folder in it ends in a slash."""
    return path.encode("utf-8", "surrogateescape")


def _plain_path(path: str) -> bool:
    """Whether a path is one git gives back as it was asked: from the top, each step a name."""
    return bool(path) and all(step not in ("", ".", "..") for step in path.split("/"))


MODES = {b"100644": "blob", b"100755": "blob", b"120000": "blob", b"40000": "tree", b"160000": "commit"}


def _tree(cwd: Path, more: Optional[dict], tree: str) -> list:
    """A tree's own entries as `ls-tree` gives them, (mode, kind, id, name), read once an event. One that is not
    there, is no tree, or holds a mode or an order git would not write is git's own to read."""
    key = (str(cwd), tuple(sorted((more or {}).items())), tree)
    if key in _TREES:
        return _TREES[key]
    found = _read(cwd, more, "batch", [tree])[0]
    if found is None or found[1] != "tree":
        raise _Unserved()
    content, width, entries, at, last = found[3], len(tree) // 2, [], 0, b""
    while at < len(content):
        space, end = content.find(b" ", at), content.find(b"\0", at)
        if space < 0 or end < space or end + 1 + width > len(content):
            raise _Unserved()
        mode, name = content[at:space], content[space + 1 : end]
        if mode not in MODES or not name or b"/" in name or name in (b".", b".."):
            raise _Unserved()
        order = name + b"/" if MODES[mode] == "tree" else name
        if order <= last:
            raise _Unserved()
        last = order
        oid = content[end + 1 : end + 1 + width].hex()
        entries.append((mode.decode("ascii").zfill(6), MODES[mode], oid, name.decode("utf-8", "surrogateescape")))
        at = end + 1 + width
    _TREES[key] = entries
    return entries


def _walk(cwd: Path, more: Optional[dict], tree: str, prefix: str, trees: bool) -> list:
    """Every entry below a tree, each folder's own before what it holds, in git's order: each file and submodule,
    and with `trees` each folder too, as (mode, kind, id, path)."""
    found = []
    for mode, kind, oid, name in _tree(cwd, more, tree):
        if kind != "tree" or trees:
            found.append((mode, kind, oid, prefix + name))
        if kind == "tree":
            found += _walk(cwd, more, oid, f"{prefix}{name}/", trees)
    return found


def _entry(cwd: Path, more: Optional[dict], tree: str, path: str) -> Optional[tuple]:
    """The entry at a path of a tree, as (mode, kind, id); None where no entry lies there."""
    *folders, last = path.split("/")
    for name in folders:
        step = next((entry for entry in _tree(cwd, more, tree) if entry[3] == name and entry[1] == "tree"), None)
        if step is None:
            return None
        tree = step[2]
    return next((entry[:3] for entry in _tree(cwd, more, tree) if entry[3] == last), None)


_READERS: dict = {}  # each long-lived reader of this event, by folder, environment and kind
READERS = 8  # readers alive at once: an event asks one store, a test's process many, so the oldest is closed


def _read(cwd: Path, more: Optional[dict], kind: str, names: list) -> list:
    """Each name's object as the event's own reader of that kind gives it: `batch`, its header and bytes; `check`, its
    header alone. (id, kind, size, bytes), or None where git has no such object; a name it reads its own way alone is
    git's to answer."""
    key = (str(cwd), tuple(sorted((more or {}).items())), kind)
    if key not in _READERS:
        while len(_READERS) >= READERS:
            _READERS.pop(next(iter(_READERS))).close()
        _READERS[key] = _Reader(cwd, _git_env(more), BATCH if kind == "batch" else BATCH_CHECK)
    said = _READERS[key].ask(names)
    if any(each is UNSERVED for each in said):
        raise _Unserved()
    return said


BATCH = ("cat-file", "--batch")  # each object's header and bytes, asked one after another for as long as it runs
BATCH_CHECK = ("cat-file", "--batch-check")  # each object's header alone, so a large file is never read to size it


class _Reader:
    """One `git cat-file` in batch mode, started at its first question and asked every later one of the event. One
    that has ended, or gives no answer within GIT_SECONDS, is stopped and asked no more: git answers each question
    then, as it did before there was a reader."""

    def __init__(self, cwd: Path, env: dict, command: tuple):
        self.lock = threading.Lock()
        try:
            self.child: Optional[subprocess.Popen] = subprocess.Popen(
                host.program(["git", *command]),
                cwd=cwd,
                env=env,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                **host.group(),
            )
        except OSError:
            self.child = None
        self.whole = command == BATCH

    def ask(self, names: list) -> list:
        asked = [_named(name) for name in names]
        with self.lock:
            if self.child is None or None in asked:
                raise _Unserved()
            said: list = []
            asking = threading.Thread(target=self._exchange, args=(asked, said), daemon=True)
            asking.start()
            with now.ticking():
                asking.join(GIT_SECONDS)
            if asking.is_alive() or len(said) != len(asked):
                self.close()
                raise _Unserved()
            return said

    def _exchange(self, asked: list, said: list) -> None:
        """Asks each name in turn and reads its answer whole; a broken answer leaves `said` short."""
        child = self.child
        try:
            for name in asked:
                child.stdin.write(name + b"\n")
                child.stdin.flush()
                head = child.stdout.readline()
                if head == name + b" missing\n":
                    said.append(None)
                    continue
                if head == name + b" ambiguous\n" or re.fullmatch(rb"[0-9a-f]+ submodule\n", head):
                    said.append(UNSERVED)  # a name git reads its own way alone: a submodule's path names no object
                    continue
                fields = re.fullmatch(rb"([0-9a-f]{40}(?:[0-9a-f]{24})?) ([a-z]+) ([0-9]+)\n", head)
                if fields is None:
                    return
                size = int(fields[3])
                content = child.stdout.read(size + 1) if self.whole else b"\n"
                if len(content) != (size + 1 if self.whole else 1) or not content.endswith(b"\n"):
                    return
                said.append((fields[1].decode("ascii"), fields[2].decode("ascii"), size, content[:-1]))
        except (OSError, ValueError):
            return

    def close(self) -> None:
        """Ends the reader: its input closed, so git ends, and stopped with its group where it does not."""
        child, self.child = self.child, None
        if child is None:
            return
        with contextlib.suppress(OSError):
            child.stdin.close()
        try:
            child.wait(timeout=LINGER_SECONDS)
        except subprocess.TimeoutExpired:
            _stop(child.pid)
            with contextlib.suppress(subprocess.TimeoutExpired):
                child.wait(timeout=LINGER_SECONDS)
        with contextlib.suppress(OSError):
            child.stdout.close()


def _named(name: str) -> Optional[bytes]:
    """A name as a batch reader is asked it, one line; None for one it cannot be asked."""
    try:
        asked = name.encode("utf-8", "surrogateescape")
    except UnicodeError:
        return None
    return asked if asked and b"\n" not in asked and b"\r" not in asked else None


atexit.register(forget)


def _git_env(more: Optional[dict] = None) -> dict:
    """The environment a git child runs in: this process's, less what would point it at another repository, so the
    project is the one its folder lies in, and `more` set beside it. The person's own git settings stay."""
    return {**{name: value for name, value in os.environ.items() if name not in ELSEWHERE}, **(more or {})}


def filter_commands(project: Path) -> list[str]:
    """Each clean or process filter command Git has configured for this project, by its name and what it runs."""
    code, out = _ran_git(("config", "--get-regexp", FILTER_CONFIG), project, None)
    if code not in (0, 1):
        raise GitFailed(_LAST[0])
    return [line for line in out.decode("utf-8", "replace").splitlines() if line.strip()] if code == 0 else []


def store(project: Path, where: Path) -> dict:
    """Where git keeps the objects of the tool's snapshots: a store of the tool's own in the machine folder, which
    reads the project's objects beside it and writes nothing among them, so no untracked file, secret or not, lands
    in the person's .git."""
    mine = machine.folders(where / OBJECTS)
    return {"GIT_OBJECT_DIRECTORY": str(mine), "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(_objects(project))}


@functools.lru_cache(maxsize=8)
def _objects(project: Path) -> Path:
    """The project's own object folder, asked of git once a process."""
    theirs = Path(_must(git(project, "rev-parse", "--git-path", "objects")).rstrip("\r\n"))
    return theirs if theirs.is_absolute() else project / theirs


def root(cwd: str) -> Optional[Path]:
    """The top of the git repository a folder lies in; None outside one. Where git cannot be run, GitMissing, and where
    a repository is there that it cannot read, GitFailed. Each event asks it first, so what the event before kept is
    let go here (`forget`)."""
    forget()
    if not cwd or not Path(cwd).is_dir():
        return None
    top = git(cwd, "rev-parse", "--show-toplevel")
    if top is None and nearest(Path(cwd)) is not None and git(cwd, "rev-parse", "--is-inside-work-tree") is None:
        raise GitFailed(_LAST[0])  # not a bare repository nor a .git folder, which git reads and says holds no work
    return Path(top.rstrip("\r\n")).resolve() if top else None


def nearest(folder: Path) -> Optional[Path]:
    """The nearest folder, this one or one above it, that holds a repository by its entry alone, read or not."""
    folder = folder.resolve()
    return next((each for each in (folder, *folder.parents) if _repository(each)), None)


def snapshot(project: Path, scratch: Path) -> str:
    """The working tree as a git tree, tracked and untracked files alike, without the root's .frame: the frame is
    the claims, never the work. It goes through an index of the tool's own in the machine folder, kept between events
    where the watch vouches for it and made from a copy of the person's otherwise, and writes its objects to the
    tool's own store, so their index, their files and their .git are never touched. A file nobody can read stops
    nothing: it stands as it was last read, under a line of SHUT where it was written since, and is told (`unread`)."""
    if not machine.filters_on(scratch) and filter_commands(project):
        raise Filters()
    real = Path(_must(git(project, "rev-parse", "--git-path", "index")).rstrip("\r\n"))
    real = real if real.is_absolute() else project / real
    machine.folders(scratch)
    objects = store(project, scratch)
    mine = scratch / f"index-{os.getpid()}-{threading.get_ident()}-{time.time_ns()}"
    try:
        reused = _reuse_index(scratch, real, mine)
        since = mine.stat().st_mtime if mine.exists() else 0.0
        indexed = {**objects, "GIT_INDEX_FILE": str(mine)}
        fresh = {**objects, "GIT_INDEX_FILE": str(real)} if reused else indexed
        _reveal(project, indexed)
        listed = _must(git(project, "ls-files", "-o", "--exclude-standard", "-z", more={**fresh, "LC_ALL": "C"}))
        listed, closed = listed.split("\0"), _closed_folders()
        hidden, shaded, excluded, tracked_ignored = _hidden(project, fresh)
        # those git sees, for it to leave out: one under a rule it leaves by itself, and it refuses to be told to
        plain = [name.rstrip("/") for name in listed if name.endswith("/") and _repository(project / name)]
        nested = {*shaded, *plain}
        own = {name for name in nested if _own_worktree(project, project / name)}  # its work is that worktree's
        if reused:
            _drop_excluded(project, indexed, [*excluded, *sorted(own)])
        forced = sorted({name for name in (*hidden, *tracked_ignored) if os.path.lexists(project / name)})
        if not _added(project, indexed, plain, forced):
            closed += _past(project, scratch, indexed, plain, hidden, forced, since)
        _SHUT[str(scratch)] = sorted(name for name in closed if not name.startswith(f"{claims.FRAME}/"))
        # A repository of its own under the project is counted by its HEAD, as a submodule is, so a commit there
        # opens the place it lies in; one with no commit yet stands as an empty commit, so its coming opens it too.
        # It takes the place of what the kept index still holds there, as the files of a folder taken out for it.
        for name in sorted(nested - own):
            head = git(project / name, "rev-parse", "--verify", "-q", "HEAD") or _no_commit(project, objects)
            entry = f"{GITLINK},{head.strip()},{name}"
            _must(git(project, "update-index", "--add", "--replace", "--cacheinfo", entry, more=indexed))
        tree = _without_frame(project, objects, _must(git(project, "write-tree", more=indexed)).strip())
        _keep_hidden(project, scratch, tree, hidden, objects)
        _keep_index(scratch, mine)
        return tree
    finally:
        machine.remove(mine)
        machine.remove(Path(f"{mine}.lock"))


def _added(project: Path, indexed: dict, without: list[str], forced: list[str]) -> bool:
    """Whether git took all the work into the tool's index, but for the paths `without`, and those git hides."""
    calls = [(("-A",), [".", *(f":(top,exclude,literal){name}" for name in without)])]
    calls += [(("--force",), [f":(top,literal){name}" for name in forced])] if forced else []
    return all(
        git(
            project,
            "add",
            *flags,
            "--pathspec-from-file=-",
            "--pathspec-file-nul",
            more=indexed,
            given="".join(f"{each}\0" for each in paths),
        )
        is not None
        for flags, paths in calls
    )


# How the first line begins of a file nobody can read that was written since it was last read, as a snapshot holds it:
# when it was written and its size, so writing it again changes the work, over the lines it had as it was last read,
# so each keeps its owner and the first line is the window's that last wrote the file.
SHUT = "\x01frame-loop\x01unread\x01"
_SHUT: dict = {}  # by machine folder, what nobody could read as this event's newest snapshot was made


def unreadable(project: Path, path: str) -> bool:
    """Whether a file is there and nobody here can read it, or look whether it is."""
    at = project / path
    try:
        if stat.S_ISREG(os.lstat(at).st_mode):
            at.open("rb").close()
    except (FileNotFoundError, NotADirectoryError):
        return False
    except OSError:
        return True
    return False


def _no_file(at: Path) -> bool:
    """Whether a pipe, a socket or a device stands here."""
    try:
        mode = os.lstat(at).st_mode
    except OSError:
        return False
    return not (stat.S_ISREG(mode) or stat.S_ISLNK(mode) or stat.S_ISDIR(mode))


def unread(where: Path) -> list[str]:
    """The files the event's newest snapshot could not read, and the folders it could not look into, in order."""
    return _SHUT.get(str(where), [])


def is_shut(text) -> bool:
    """Whether a file's lines at a snapshot are those of one nobody could read, written since it was last read."""
    return text != UNREAD and bool(text) and text[0].startswith(SHUT)


def _closed_folders() -> list[str]:
    """The folders git, asked last for the files it does not know, warned it could not look into, each with its `/`."""
    return [each[1] for line in _LAST_SAID if (each := OPENED.search(line))]


def _past(
    project: Path, where: Path, indexed: dict, nested: list[str], hidden: list[str], forced: list[str], since: float
) -> list[str]:
    """Takes in the work where git could not take all of it, as nobody can read some of its files, and gives those. One
    the tool's index lacks, or that was written since it was last read, enters it under a line of SHUT; any other
    keeps its entry, as only who may read it changed. A file git knows with a pipe, a socket or a device now in its
    place is gone, as git keeps none. Where git fails on anything else, GitFailed."""
    said = _must(git(project, "ls-files", "-m", "-o", "--exclude-standard", "-z", more=indexed)).split("\0")
    left = sorted({name for name in (*said, *forced) if name and unreadable(project, name)})
    listed = _must(git(project, "ls-files", "-s", "-z", more=indexed)).split("\0")
    known = {name: meta.split(" ")[:2] for meta, name in (each.split("\t", 1) for each in listed if each)}
    _drop_excluded(project, indexed, [name for name in known if _no_file(project / name)])
    without = [*nested, *(name for name in left if name in known or name not in hidden)]  # git refuses to skip a hidden
    if not _added(project, indexed, without, [name for name in forced if name not in left]):
        raise GitFailed(_LAST[0])
    given = ""
    for name in left:
        mode, held = known.get(name, ("100644", None))
        text = _closed(project, indexed, project / name, held, since)
        given += f"{mode} {blob(project, where, text)}\t{name}\0" if text is not None else ""
    _must(git(project, "update-index", "-z", "--index-info", more=indexed, given=given))
    return left


def _closed(project: Path, indexed: dict, at: Path, held: Optional[str], since: float) -> Optional[str]:
    """What a snapshot is to hold of a file nobody can read, where the tool's index has it as the object `held`: a
    line of SHUT over the text it was last read with, none of one that is no text or past TEXT_BYTES. None where it
    was not written since, by its time, or its size where it took the place of another, or nobody can look."""
    try:
        now = os.lstat(at)
    except OSError:
        return None  # in a folder nobody can look into
    line = f"{SHUT}{now.st_mtime_ns}\x01{now.st_size}\n"
    if held is None:
        return line
    size = int(_must(git(project, "cat-file", "-s", held, more=indexed)))
    text = _must(git(project, "cat-file", "blob", held, more=indexed)) if size <= TEXT_BYTES else "\0"
    if text.startswith(SHUT):
        return None if text.startswith(line) else line + text.split("\n", 1)[1]
    if now.st_mtime <= since and now.st_size == size:
        return None
    return line if "\0" in text else line + text


def _reuse_index(where: Path, real: Path, mine: Path) -> bool:
    """Makes the tool's index at `mine` from the one the watch vouches for in `where`, or from the person's where it
    is gone, cut short or not vouched for. Gives whether the kept index was used. The copy keeps the index's own time:
    a newer one hides git's racy-clean check, and a same-size edit made within the second of the index's last write
    would read as unchanged."""
    kept = where / machine.INDEX
    try:
        raw = machine.mine(where, machine.INDEX, machine.RECORD_BYTES)
        if len(raw) >= 32 and raw.startswith(b"DIRC") and watch.own(where, machine.INDEX, raw, strict=True):
            mine.write_bytes(raw)
            shutil.copystat(kept, mine)
            return True
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        machine.remove(mine)
    if real.exists():
        shutil.copy2(real, mine)
    return False


def _keep_index(where: Path, mine: Path) -> None:
    """Moves the index this snapshot built into `where` as the watch's own record, with one rename under its lock. One
    built while this process holds that lock, as at an approval, is let go: the lock would be waited for in vain."""
    if machine.holding():
        return
    try:
        machine.mine(where, machine.WATCH, watch.WATCH_BYTES)
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return

    def write() -> None:
        if host.WINDOWS:
            machine.folders(where)
            host.replace(mine, where / machine.INDEX)
            return
        with host.open_folder(machine.home(), where) as folder:
            host.replace(mine.name, machine.INDEX, src_dir_fd=folder, dst_dir_fd=folder)

    with contextlib.suppress(OSError):
        watch.kept(where, (machine.INDEX,), write, optional=True)


def _drop_excluded(project: Path, indexed: dict, names: list[str]) -> None:
    """Takes from the tool's index the paths the person's index leaves ignored by a tracked or outside rule, so a
    rule that came since the index was last kept hides them now as it would a fresh copy, and what an index kept
    before holds of another worktree of the project's. Forced, as a file changed
    since it was staged is refused otherwise, and only the tool's own index is touched, never a file."""
    if not names:
        return
    _must(
        git(
            project,
            "rm",
            "--cached",
            "-r",
            "-f",
            "--ignore-unmatch",
            "--quiet",
            "--pathspec-from-file=-",
            "--pathspec-file-nul",
            more=indexed,
            given="".join(f":(top,literal){name}\0" for name in names),
        )
    )


def _reveal(project: Path, indexed: dict) -> None:
    """Clears, in the tool's copy of the index, the marks that tell git not to look at a file: assume-unchanged and
    skip-worktree, for each such file that is there to look at, so its work is the snapshot's like any other's."""
    tagged = [
        entry.split(" ", 1) for entry in _must(git(project, "ls-files", "-v", "-z", more=indexed)).split("\0") if entry
    ]
    for flag, marked in (
        ("--no-assume-unchanged", lambda tag: tag.islower()),
        ("--no-skip-worktree", lambda tag: tag == "S"),
    ):
        paths = [path for tag, path in tagged if marked(tag) and os.path.lexists(project / path)]
        if paths:
            _must(
                git(
                    project, "update-index", "-z", flag, "--stdin", more=indexed, given="".join(f"{p}\0" for p in paths)
                )
            )


def _hidden(project: Path, indexed: dict) -> tuple[list[str], list[str], list[str], list[str]]:
    """The files hidden from git by a rule the repository does not hold, which are work all the same: a line of
    .git/info/exclude, or a .gitignore git does not track. A file the repository's own .gitignore files leave out,
    or the person's own excludes file outside it, stays out. Also the repositories of their own found among them,
    the paths left out, and the paths the person's index tracks though a rule ignores them. One the index still holds
    past a link is no file of the project's, and git answers for none where it is asked of one."""
    past = _beyond(project)
    ignored = [
        name
        for name in _must(
            git(project, "ls-files", "-c", "-o", "-i", "--exclude-standard", "--directory", "-z", more=indexed)
        ).split("\0")
        if name and not past((project / name).parent)
    ]
    ruled = _rules(project, ignored, indexed, "--no-index")
    if not ruled:
        return [], [], [], []
    tracked = {name for name in _must(git(project, "ls-files", "-z", more=indexed)).split("\0") if name}
    exclude = Path(_must(git(project, "rev-parse", "--git-path", "info/exclude")).rstrip("\r\n"))
    exclude = (exclude if exclude.is_absolute() else project / exclude).resolve()
    found, nested, excluded, forced = [], [], [], []
    for source, _, name in ruled:
        if name in tracked:
            forced.append(name)
            continue
        rule = Path(source) if Path(source).is_absolute() else project / source
        inside = rule.resolve() == exclude or (project in rule.resolve().parents and source not in tracked)
        if not inside or _tools_cache(rule):  # a known tool's cache, ignoring itself whole, is no one's work
            excluded.append(name.rstrip("/"))
            continue
        under = (
            [name]
            if not name.endswith("/")
            else [
                each
                for each in _must(
                    git(project, "ls-files", "-o", "-z", "--", f":(top,literal){name}", more=indexed)
                ).split("\0")
                if each
            ]
        )
        for each in under:
            (nested if each.endswith("/") and _repository(project / each) else found).append(each.rstrip("/"))
    return found, nested, excluded, forced


CACHES = (".ruff_cache", ".pytest_cache", ".mypy_cache")  # tool caches that write a .gitignore of `*` in themselves


def _tools_cache(rule: Path) -> bool:
    """Whether a rule is a known tool's cache folder ignoring itself whole, by a .gitignore of its own holding `*`
    alone, as ruff, pytest and mypy write it. Any other folder hidden so, or a cache hiding less than all, is work."""
    if rule.name != ".gitignore" or rule.parent.name not in CACHES:
        return False
    try:
        text = rule.read_text("utf-8", errors="replace")[:4096]
    except OSError:
        return False
    return [each.strip() for each in text.splitlines() if each.strip() and not each.strip().startswith("#")] == ["*"]


def _keep_hidden(project: Path, where: Path, tree: str, names: list[str], objects: dict) -> None:
    """Keeps the paths a snapshot holds though a rule the repository does not hold hides them, by each tree or blob
    git gives them. The root names a path from the top; a folder's name the path within it; a hidden file itself is
    marked by its blob, so a change in a place that is only that file has no content to give."""
    if not names:
        return
    entries = [
        entry for entry in _must(git(project, "ls-tree", "-r", "-t", "-z", tree, more=objects)).split("\0") if entry
    ]
    folders, files = {}, {}
    for entry in entries:
        meta, path = entry.split("\t", 1)
        mode, kind, oid = meta.split(" ")
        if kind == "tree":
            folders[path] = oid
        elif kind == "blob":
            files[path] = mode, oid
    found: dict[str, set[str]] = {}
    for name in names:
        held = files.get(name)
        if held is None:
            continue
        _, oid = held
        found.setdefault(tree, set()).add(name)
        found.setdefault(oid, set()).add("")
        parts = name.split("/")
        for n in range(1, len(parts)):
            above = folders["/".join(parts[:n])]
            found.setdefault(above, set()).add("/".join(parts[n:]))
    for oid, held in found.items():
        machine.keep_json(where / HIDDEN / f"{oid}.json", sorted(held))


def hidden(where: Path, tree: str) -> set[str]:
    """The paths a snapshot hid under a rule the repository does not hold, by its tree id or by the blob of a place
    that is one hidden file; none where the snapshot recorded none or its record cannot be read."""
    held = machine.read_json(where, where / HIDDEN / f"{tree.rsplit(':', 1)[-1]}.json")
    return {name for name in held if isinstance(name, str)} if isinstance(held, list) else set()


def hides(project: Path, paths, bare: Path) -> set[str]:
    """The paths a rule the repository does not hold hides as Git's rules stand now: a line of .git/info/exclude or of
    the person's own excludes file, or a .gitignore git does not track. A path git tracks is hidden by none. What
    `hidden` keeps may be gone or another hand's, so what leaves the machine is held to this too. Git answers for none
    where one path lies past a link or in a submodule, so those are asked of it apart, from the empty folder `bare` and
    with no index, where neither is: by every rule but those of a .gitignore."""
    if not paths:
        return set()
    held = [line.partition("\t") for line in _must(git(project, "ls-files", "-s", "-z")).split("\0") if line]
    kept = {path for _, _, path in held}
    past = _beyond(project, [path for mode, _, path in held if mode.startswith(GITLINK)])
    far = {path for path in paths if past((project / path).parent)}
    found = _ruled(project, [path for path in paths if path not in far], None, kept)
    if far:
        home = _must(git(project, "rev-parse", "--absolute-git-dir")).rstrip("\n")
        there = {"GIT_DIR": home, "GIT_WORK_TREE": str(bare), "GIT_INDEX_FILE": str(bare / "index")}
        found |= _ruled(bare, sorted(far), there, kept)
    return found - kept


def _beyond(project: Path, apart=()):
    """Whether a folder of the project lies past a link, or in one of the submodules `apart`, as a function that looks
    at each folder once."""
    known = {**{project / path: True for path in apart}, project: False}

    def past(folder: Path) -> bool:
        if folder not in known:
            known[folder] = past(folder.parent) or os.path.islink(folder)
        return known[folder]

    return past


def _ruled(at: Path, paths: list, more: Optional[dict], kept: set) -> set[str]:
    """The paths a rule in none of the files `kept` hides, as git answers from the folder `at`."""
    ruled = _rules(at, paths, more)
    return {path for source, rule, path in ruled if source not in kept and not rule.startswith("!")}


def _rules(at: Path, paths: list, more: Optional[dict], *how: str) -> list:
    """Each path an ignore rule meets, as (the rule's file, the rule, the path), git asked from the folder `at` of
    every one at once, each given from there, so it reads none of its own signs in a name. Its 1 says no rule meets
    any, and any other failure is a refusal, never an answer."""
    given = "".join(f"./{path}\0" for path in paths).encode("utf-8", "surrogateescape")
    code, out = _ran_git(("check-ignore", "-v", "-z", *how, "--stdin"), at, more, given) if paths else (0, b"")
    if code not in (0, 1):
        raise GitFailed(_LAST[0])
    fields = out.decode("utf-8", "surrogateescape").split("\0")
    return [(source, rule, path[2:]) for source, rule, path in zip(fields[0::4], fields[2::4], fields[3::4])]


def marked(project: Path, where: Path, tree: str, name: str, paths) -> set[str]:
    """The paths of a snapshot that its own .gitattributes, and the person's own attributes, set `name` for, read
    through an index made from that tree, so what the files say since changes nothing."""
    mine = where / f"index-{os.getpid()}-{threading.get_ident()}-{time.time_ns()}"
    indexed = {**store(project, where), "GIT_INDEX_FILE": str(mine)}
    given = "".join(f"{path}\0" for path in paths)
    try:
        _must(git(project, "read-tree", tree, more=indexed))
        out = _must(git(project, "check-attr", "--cached", "-z", "--stdin", name, more=indexed, given=given))
    finally:
        machine.remove(mine)
        machine.remove(Path(f"{mine}.lock"))
    fields = out.split("\0")
    return {path for path, value in zip(fields[0::3], fields[2::3]) if value in ("set", "true")}


def hidden_changed(where: Path, before: str, after: str, changed: list[str]) -> list[str]:
    """The changed paths a snapshot recorded as hidden under a rule the repository does not hold at either end."""
    hidden_paths = hidden(where, before) | hidden(where, after)
    return [path for path in changed if path in hidden_paths]


def _repository(folder: Path) -> bool:
    return os.path.lexists(folder / ".git")


def _own_worktree(project: Path, folder: Path) -> bool:
    """Whether a repository's folder is another worktree of the project's own, as Claude Code makes one inside it: its
    `.git` is a file that names a folder among the worktrees of the project's repository."""
    at = folder / ".git"
    if not at.is_file():
        return False
    with contextlib.suppress(OSError, ValueError), at.open("rb") as held:
        said = os.fsdecode(held.read(NAMED_BYTES))
        kept = (folder / said.partition("gitdir: ")[2].rstrip("\r\n")).resolve().parent
        return kept.name == "worktrees" and kept.parent == _objects(project).parent.resolve()
    return False


def _empty_tree(project: Path, objects: dict) -> str:
    return _must(git(project, "mktree", "-z", more=objects, given="")).strip()


def _no_commit(project: Path, objects: dict) -> str:
    """The id a repository with no commit yet stands under: an empty commit's, in the project's own kind of id. No
    store holds one, so git takes it for a commit it cannot see, as it takes any submodule's."""
    kind = hashlib.sha1 if len(_empty_tree(project, objects)) == 40 else hashlib.sha256
    return kind(b"commit 0\0").hexdigest()


def trees(project: Path, where: Path, tree: str, places: list[str]) -> dict[str, Optional[str]]:
    """The id of each place in a snapshot, whatever the place is there: a folder by its tree id, and a file or a
    submodule by its mode and object id, so a rewrite, a change of mode or a submodule moved on changes it. A place
    that holds no work, or is a link, whose work lies elsewhere, has None, and no review of it stands."""
    found: dict[str, Optional[str]] = {place: None for place in places}
    if "" in found:
        found[""] = tree
    asked = [place for place in places if place != ""]
    if asked:
        listed = _must(
            git(project, "--literal-pathspecs", "ls-tree", "-z", tree, "--", *asked, more=store(project, where))
        )
        for entry in filter(None, listed.split("\0")):
            meta, path = entry.split("\t", 1)
            mode, kind, oid = meta.split(" ")
            if path in found and mode != LINK:
                found[path] = oid if kind == "tree" else f"{mode}:{oid}"
    return found


def entries(project: Path, where: Path, tree: str, paths: list[str]) -> dict[str, tuple[str, str]]:
    """Each of `paths` a snapshot holds, by its mode and object id."""
    if not paths:
        return {}
    listed = _must(
        git(project, "--literal-pathspecs", "ls-tree", "-r", "-z", tree, "--", *paths, more=store(project, where))
    )
    found = {}
    for entry in filter(None, listed.split("\0")):
        meta, path = entry.split("\t", 1)
        mode, _, oid = meta.split(" ")
        found[path] = (mode, oid)
    return found


def blob(project: Path, where: Path, text: str) -> str:
    """The object id of a text, written into the tool's own store as it is, with no filter of the project's."""
    return _must(
        git(project, "hash-object", "-w", "--no-filters", "--stdin", more=store(project, where), given=text)
    ).strip()


def rewritten(project: Path, where: Path, tree: str, files: dict) -> str:
    """A snapshot as `tree` holds it, with each path of `files` set to its (mode, object id), or taken out where it is
    None: a tree of the tool's own store, which no snapshot of the work holds."""
    if not files:
        return tree
    objects = store(project, where)
    return _rewritten(project, objects, tree, {tuple(path.split("/")): entry for path, entry in files.items()})


def joined(project: Path, where: Path, tree: str, files: dict, other: str) -> str:
    """A snapshot to be kept as `rewritten` makes it, with `files` as the snapshot `other` has them: each path either
    held though git hides it stays known as hidden in it, so no review is ever sent one."""
    made = rewritten(project, where, tree, files)
    if made not in (tree, other):
        names = sorted(hidden(where, tree) | hidden(where, other))
        _keep_hidden(project, where, made, names, store(project, where))
    return made


KINDS = {GITLINK: "commit", "040000": "tree"}  # the kind of object git gives each mode; every other mode is a blob


def _rewritten(project: Path, objects: dict, tree: Optional[str], files: dict) -> str:
    held = {}
    listed = _must(git(project, "ls-tree", "-z", tree, more=objects)) if tree else ""
    for entry in filter(None, listed.split("\0")):
        meta, name = entry.split("\t", 1)
        mode, kind, oid = meta.split(" ")
        held[name] = (mode, kind, oid)
    empty = _empty_tree(project, objects)
    for name in sorted({parts[0] for parts in files}):
        here = {parts[1:]: entry for parts, entry in files.items() if parts[0] == name}
        if () in here:
            entry = here[()]
            if entry is None:
                held.pop(name, None)
            else:
                held[name] = (entry[0], KINDS.get(entry[0], "blob"), entry[1])
            continue
        below = held.get(name)
        made = _rewritten(project, objects, below[2] if below and below[1] == "tree" else None, here)
        if made == empty:  # a folder left with nothing in it is no folder
            held.pop(name, None)
        else:
            held[name] = ("040000", "tree", made)
    given = "".join(f"{mode} {kind} {oid}\t{name}\0" for name, (mode, kind, oid) in sorted(held.items()))
    return _must(git(project, "mktree", "-z", more=objects, given=given)).strip()


def paths(project: Path, where: Path, tree: str) -> list[str]:
    """Every path a snapshot holds, a file each."""
    listed = _must(git(project, "ls-tree", "-r", "-z", "--name-only", tree, more=store(project, where)))
    return [path for path in listed.split("\0") if path]


BLANK_BYTES = 4096  # a file larger than this is not read for whether it is blank, and so is work


def blank(project: Path, where: Path, tree: str, paths: list[str]) -> set[str]:
    """The paths among `paths` that a snapshot holds as plain files with nothing in them but whitespace, an empty
    file among them: no work. A file past BLANK_BYTES is not read for it; a link or a submodule is never blank."""
    wanted = set(paths)
    if not wanted:
        return set()
    objects = store(project, where)
    # the whole tree listed, never the paths asked: a change of many files would pass the command line's limit
    # where git itself answers, and the event's reader has most of its trees read already
    files = {}
    for entry in filter(None, _must(git(project, "ls-tree", "-r", "-z", tree, more=objects)).split("\0")):
        meta, path = entry.split("\t", 1)
        mode, kind, oid = meta.split(" ")
        if path in wanted and kind == "blob" and mode in ("100644", "100755"):
            files[path] = oid
    sizes = _sizes(project, objects, sorted(set(files.values())))
    small = {path: (oid, sizes[oid]) for path, oid in files.items() if oid in sizes and sizes[oid] <= BLANK_BYTES}
    found = {path for path, (_, size) in small.items() if size == 0}
    asked = sorted({oid for oid, size in small.values() if size})
    if not asked:
        return found
    said = _must(git(project, "cat-file", "--batch", more=objects, given="".join(f"{oid}\n" for oid in asked)))
    out = said.encode("utf-8", "surrogateescape")  # the bytes git gave, whole: the decoding kept every byte
    empty, at = set(), 0
    for oid in asked:  # each answer is its header line "<oid> blob <size>", the object's bytes, and a line feed
        end = out.find(b"\n", at)
        head = out[at:end].split() if end >= 0 else []
        if len(head) != 3 or head[0] != oid.encode("ascii") or not head[2].isdigit():
            raise GitFailed()
        size, at = int(head[2]), end + 1
        if not out[at : at + size].strip():
            empty.add(oid)
        at += size + 1
    return found | {path for path, (oid, size) in small.items() if size and oid in empty}


def _sizes(project: Path, objects: dict, oids: list) -> dict:
    """Each blob's size, by its id, as git's own batch check gives it, without reading it; none for one the store
    does not hold, as `ls-tree -l` gives it no size."""
    if not oids:
        return {}
    said = _must(git(project, "cat-file", "--batch-check", more=objects, given="".join(f"{oid}\n" for oid in oids)))
    found, lines_ = {}, said.split("\n")
    if len(lines_) != len(oids) + 1 or lines_[-1]:
        raise GitFailed()
    for oid, line in zip(oids, lines_):  # each answer is its header line "<oid> <kind> <size>", or "<oid> missing"
        head = line.split()
        if head == [oid, "missing"]:
            continue
        if len(head) != 3 or head[0] != oid or not head[2].isdigit():
            raise GitFailed()
        found[oid] = int(head[2])
    return found


def changed(project: Path, where: Path, before: str, after: str) -> list[str]:
    """The paths a change between two snapshots touched: added, changed or removed."""
    if before == after:
        return []
    listed = _must(
        git(project, "diff-tree", "-r", "-z", "--name-only", "--no-renames", before, after, more=store(project, where))
    )
    return [path for path in listed.split("\0") if path]


# What git's own log of HEAD says of a commit made here, and of a move that only sets the work to another commit.
MADE_HERE = re.compile(r"(commit(\s\([\w-]+\))?|cherry-pick|revert|am):")
SET_TO = re.compile(r"(checkout|reset):|[^:]*\(start\):")
MOVES = 64  # how many of its last moves are read


def moved_since(project: Path, where: Path, since: float, was: str, now: str, paths: list[str]) -> tuple[set, dict]:
    """Those of the `paths` changed from `was` to `now` that the disk shows touched since a moment, by a file's own
    time or, once gone, by its folder's, with each that came from one of those, as a folder moved keeps its files'
    times; and, where there is any, what stands at each path now."""
    found = {path for path in paths if _touched(project, path, since)}
    if not found:
        return found, {}
    before, after = entries(project, where, was, sorted(found)), entries(project, where, now, paths)
    left = {entry for path, entry in before.items() if path not in after}
    return found | {path for path in paths if after.get(path) in left}, after


def by_calls(project: Path, where: Path, since: float, was: str, now: str, paths: list[str]) -> list[str]:
    """Those of the `paths` changed from `was` to `now` that calls out since a moment changed themselves: each the disk
    shows touched since then (`moved_since`), less each that git brought in meanwhile (`_brought_in`)."""
    found, after = moved_since(project, where, since, was, now, paths)
    if not found:
        return []
    log = _brought(project, where, since)
    brought = _as_brought(project, where, found if log is None else log, found, after)
    return [path for path in paths if path in found and path not in brought]


def brought_since(project: Path, where: Path, commit: str, now: str, paths: list[str]) -> set:
    """Those of the paths that git brought in since a snapshot was committed, and that stand in `now` as it did. None
    of them where git's log goes on past the moves read, as one committed here may be among them."""
    held = git(project, "cat-file", "--batch", more=store(project, where), given=f"{commit}\n") if paths else None
    made = re.search(r"^committer\s.*\s(\d+)\s[+-]\d+$", held or "", re.M)
    if made is None:
        return set()
    log = _brought(project, where, float(made.group(1))) or set()
    return _as_brought(project, where, log, set(paths), entries(project, where, now, paths))


def _as_brought(project: Path, where: Path, brought: set, paths: set, after: dict) -> set:
    """Those of the paths that stand as git brought them: as HEAD has it, each it `brought` in, as a pull or a change
    of branch does, and each a merge still open brought (`_merging`)."""
    merging = {path for path, entry in _merging(project, where, paths).items() if after.get(path) == entry}
    theirs = (paths - merging) & brought
    head = entries(project, where, "HEAD", sorted(theirs)) if theirs else {}
    return merging | {path for path in theirs if after.get(path) == head.get(path)}


def _merging(project: Path, where: Path, touched: set) -> dict:
    """Those of the paths touched that a merge not committed yet brings, each as the other side left it, none where it
    took the path away: git's log of HEAD says nothing of them until its commit. Empty where no merge is open."""
    other = (git(project, "rev-parse", "-q", "--verify", "MERGE_HEAD") or "").strip()
    base = (git(project, "merge-base", "HEAD", other) or "").strip() if other else ""
    if not base:
        return {}
    paths = [path for path in changed(project, where, base, other) if path in touched]
    return {**dict.fromkeys(paths), **entries(project, where, other, paths)}


def _touched(project: Path, path: str, since: float) -> bool:
    """Whether a file changed since a moment, by the times the system keeps, one of which no program sets."""
    at = project / path
    while not os.path.lexists(at):
        at = at.parent
    held = os.lstat(at)
    return max(held.st_mtime, held.st_ctime) >= since


def _brought(project: Path, where: Path, since: float) -> Optional[set]:
    """The paths git's moves of HEAD brought in from elsewhere since a moment, by git's own log of HEAD, whose times are
    whole seconds. A commit, a pick or a revert made here brings none, and of a merge only what was resolved by hand is
    made here; a pull, a merge or a change of branch brings each path it moved, but one a commit made here changed,
    where a merge or a rebase carries it on, or the move sets it to what that commit left. None where the log goes on
    past the moves read."""
    said = git(project, "reflog", "show", "-n", str(MOVES), "--date=unix", "--format=%H%x09%gd%x09%gs", "HEAD") or ""
    moves = []
    for commit, at, what in (line.split("\t", 2) for line in said.splitlines()):
        when = re.search(r"\{(\d+)", at)
        moves.append((commit, what))
        if when is None or int(when.group(1)) < int(since):
            break  # where HEAD stood before them
    else:
        if len(moves) == MOVES:
            return None
    brought: set = set()
    made: dict = {}  # each path a commit made here changed, as it left it
    for (before, _), (commit, what) in zip(moves[::-1], moves[-2::-1]):
        moved = set(changed(project, where, before, commit))
        now = entries(project, where, commit, sorted(moved)) if moved else {}
        here = _resolved(project, commit) & moved if MADE_HERE.match(what) else set()
        made.update({path: now.get(path) for path in here})
        kept = {path for path in moved & made.keys() if not SET_TO.match(what) or now.get(path) == made[path]}
        brought = (brought | moved) - here - kept
    return brought


def _resolved(project: Path, commit: str) -> set:
    """The paths a commit changed itself: of a merge, those that stand as none of its parents has them."""
    listed = _must(git(project, "diff-tree", "-c", "-r", "-z", "--root", "--name-only", "--no-commit-id", commit))
    return {path for path in listed.split("\0") if path}


class Kept:
    """What a snapshot keeps of who changed which line, as its commit's text holds it. It is read only where it is asked
    for, and once: it is nearly all of a long history's text, and few of its snapshots are asked."""

    def __init__(self, text: str) -> None:
        self.text: Optional[str] = text
        self.held: Optional[tuple] = None

    def read(self) -> Optional[tuple]:
        if self.text is not None:
            with contextlib.suppress(ValueError):  # no JSON, as no hook writes it: none are kept
                self.held = _owners(json.loads(self.text))
            self.text = None
        return self.held


class Snap(NamedTuple):
    """A snapshot the hooks committed into the tool's own store: its commit, its tree, its kind (prompt or turn), the
    session it was made for, and for a turn's end the commit of that session's prompt and the claims it declared."""

    commit: str
    tree: str
    kind: str
    session: str
    began: Optional[str]
    carries: tuple
    lost: bool = False  # begun again here, as the head named a commit that could not be found
    done: tuple = ()  # the pieces the session declared done in the turn this snapshot ends
    addresses: tuple = ()  # each of those pieces with its address as the turn left it, as (claim id, address)
    checked: tuple = ()  # each of their commands that ran, as (digest of its tick and the address, its result)
    kept: Optional[Kept] = None  # who changed which line, unread until `owners` asks for it; None: not kept
    adopted: tuple = ()  # each piece that took in work of an earlier turn, with the commit that work began at
    left: tuple = ()  # each piece at its done as the turn's commands began, with its address as they left the work
    windows: Optional[tuple] = None  # each stretch of the turn as (whose it was, the tree it left); None: not kept
    taken: tuple = ()  # by path, each stretch a piece's window took out, as a Cut
    rules: dict = {}  # by the key of each path rule of the person's, each file broken, with what it should stand as
    later: tuple = ()  # each command that gave way to the person, as (its tick, the addresses it was to run at)
    wrote: tuple = ()  # each path that changed while its commands ran, told as such at that turn's end
    whole: bool = False  # ended by a release that asks about each task in its own words (`whole`)

    @property
    def owners(self) -> Optional[tuple]:
        """By path, each line's owner as runs (owner, count), a Whole or UNREAD; None where none are kept."""
        return None if self.kept is None else self.kept.read()


class Cut(NamedTuple):
    """A stretch a piece's window took out of a path: where its place starts and ends now, whose window took it, whether
    it put nothing there, where it stood in the tree it was taken out of, and its digest, empty where others took its
    place until another window puts any of it back."""

    first: int
    last: int
    by: str
    alone: bool
    tree: str
    start: int
    end: int
    said: str


class Chain(NamedTuple):
    """The hooks' snapshots, oldest first, as far back as CHAIN_COMMITS reach; `cut` where older ones are past that
    bound, and `lost` where the head was there and could not be followed."""

    snaps: list
    cut: bool
    lost: bool

    def index(self, commit: Optional[str]) -> Optional[int]:
        return next((n for n, snap in enumerate(self.snaps) if snap.commit == commit), None)


CHAIN_COMMITS = 4096  # snapshots a chain is followed back through at most; past them, the line says so
HEAD = machine.SNAPSHOTS  # the file in the machine folder that names the chain's newest commit
_STAMP = {
    "GIT_AUTHOR_NAME": "frame-loop",
    "GIT_AUTHOR_EMAIL": "frame-loop@localhost",
    "GIT_COMMITTER_NAME": "frame-loop",
    "GIT_COMMITTER_EMAIL": "frame-loop@localhost",
}


def head(where: Path) -> Optional[str]:
    """The chain's newest commit as the machine folder names it; None where there is none in its form."""
    return _head(where)[0]


def _head(where: Path) -> tuple[Optional[str], bool]:
    """The newest commit in its form, and whether a hook's own write left those bytes."""
    try:
        raw = claims.plain_bytes(where.parents[2], where / HEAD, 128)
        own = machine.vouched(where, HEAD, raw, fresh=True)
        said = raw.decode("utf-8").strip()
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return None, False
    return (said, own) if re.fullmatch(r"[0-9a-f]{40,64}", said) else (None, False)


def _headed(where: Path) -> bool:
    """Whether the chain had a head: a file stands there, whoever wrote it, or the watch still keeps the digest of the
    one a hook wrote, as where another hand took the file away."""
    from frameloop import watch

    if os.path.lexists(where / HEAD):
        return True
    held, how = watch._read(where)
    return how == "ok" and bool(held.get(watch.CONTENT, {}).get(HEAD))


def mark(
    project: Path,
    where: Path,
    tree: str,
    kind: str,
    session: str,
    began: Optional[str] = None,
    carries: tuple = (),
    done: tuple = (),
    addresses: Optional[dict] = None,
    checked: Optional[dict] = None,
    owners: Optional[dict] = None,
    left: Optional[dict] = None,
    windows: tuple = (),
    taken: Optional[dict] = None,
    adopted: Optional[dict] = None,
    rules: Optional[dict] = None,
    later: list = (),
    wrote: list = (),
) -> str:
    """A snapshot committed into the tool's own store, the chain's head its parent: what the work was at a prompt or a
    turn's end, for whose session, and for a turn's end where that session's turn began, what it declared, the pieces
    it declared done with the address of each and what their commands gave there, in a root of pieces the owner of
    each line the pieces changed, with what else those owners hold (`piece.Owners`), each piece whose address the
    commands' write moved, with the address they left it at (`piece.left_by_commands`), each that took in work of an
    earlier turn, with the commit that work began at (`piece.turn_owners`), each path rule of the person's with its
    broken files (`hold.broken`), each command left for the next turn's end (`hold.GAVE_WAY`), and each path that
    changed while its commands ran. A turn's end says too that each task is asked about in its own words since, so a
    plan done before stands as it did. Gives the commit; the hooks write it as the head, as their own write."""
    parent, held = _head(where)
    parent = parent if held else None
    objects = {**store(project, where), **_STAMP}
    # asked of the store alone, as every other lookup is, so the event's one batch reader answers it
    asked = store(project, where)
    known = parent is not None and git(project, "cat-file", "-e", f"{parent}^{{commit}}", more=asked) is not None
    lost = not known and _headed(where)  # a head gone, or one that names no commit here: the chain begins again
    said = json.dumps(
        {
            "kind": kind,
            "session": session,
            "began": began,
            "carries": sorted(carries),
            **({"done": sorted(done)} if done else {}),
            **({"addresses": dict(sorted(addresses.items()))} if addresses else {}),
            **({"checked": dict(sorted(checked.items()))} if checked else {}),
            **({"owners": dict(sorted(owners.items()))} if owners is not None else {}),
            **({"left": dict(sorted(left.items()))} if left else {}),
            **({"windows": [list(each) for each in windows]} if windows else {}),
            **({"taken": taken} if taken else {}),
            **({"adopted": dict(sorted(adopted.items()))} if adopted else {}),
            **({"rules": rules} if rules else {}),
            **({"later": [[key, *at] for key, at in later]} if later else {}),
            **({"wrote": sorted(wrote)} if wrote else {}),
            **({"whole": True} if kind == "turn" else {}),
            **({"lost": True} if lost else {}),
        },
        sort_keys=True,
    )
    # given on its input, as a turn that changed thousands of files says more than one argument may hold
    return _must(
        git(project, "commit-tree", tree, *(["-p", parent] if known else []), more=objects, given=f"{said}\n")
    ).strip()


UNREAD = "*"  # a path whose lines are not followed and whose owner is not known, as past a tree gone from the store
TEXT_BYTES = 2097152  # a file larger than this is not read line by line for who changed which line


class Whole:
    """A path whose lines are not followed, as a file past TEXT_BYTES or not text, held whole: `by`, the piece whose
    window last changed it, or none's; and `left`, each piece whose window changed it, with the object its window last
    left there, as sorted (claim id, object) pairs, and under UNREAD the object each piece held it by while its owner
    was not known. A change in another window passes it on and leaves those as they were, so no former owner opens.
    A plain value, never set after it is made, as `dataclasses` would slow every hook's start."""

    __slots__ = ("by", "left")

    def __init__(self, by: Optional[str], left: tuple = ()):
        self.by, self.left = by, left

    def __eq__(self, other) -> bool:
        return isinstance(other, Whole) and (self.by, self.left) == (other.by, other.left)

    def __hash__(self) -> int:
        return hash((self.by, self.left))


def _owners(said) -> Optional[tuple]:
    """A snapshot's owners as its commit keeps them, each path's runs in their form, a Whole, or UNREAD; None where it
    keeps none, or keeps them out of form."""
    if not isinstance(said, dict):
        return None
    found = []
    for path, runs in sorted(said.items()):
        if runs == UNREAD:
            found.append((path, UNREAD))
            continue
        if isinstance(runs, dict):
            whole = _whole_of(runs)
            if whole is None:
                return None
            found.append((path, whole))
            continue
        if not isinstance(runs, list) or not all(
            isinstance(run, list)
            and len(run) == 2
            and (run[0] is None or isinstance(run[0], str))
            and isinstance(run[1], int)
            and not isinstance(run[1], bool)
            and run[1] > 0
            for run in runs
        ):
            return None
        found.append((path, tuple((owner, count) for owner, count in runs)))
    return tuple(found)


def _windows(said) -> Optional[tuple]:
    """A turn's windows as its commit keeps them, each (whose, tree); None where it keeps none, or out of form."""
    if not isinstance(said, list) or not all(
        isinstance(each, list) and len(each) == 2 and all(isinstance(part, str) for part in each) for each in said
    ):
        return None
    return tuple((owner, tree) for owner, tree in said)


def _taken(said) -> tuple:
    """What a commit keeps as taken out, by path, each stretch a Cut; none out of form."""
    found, form = [], [int, int, str, bool, str, int, int, str]
    for path, held in sorted(said.items()) if isinstance(said, dict) else ():
        if not isinstance(held, list) or not all(
            isinstance(each, list) and [type(part) for part in each] == form for each in held
        ):
            return ()
        found.append((path, tuple(Cut(*each) for each in held)))
    return tuple(found)


def _path_rules(said) -> dict:
    """The path rules a commit keeps, each with its broken files by path; none out of form, as an older release's."""
    if not isinstance(said, dict) or not all(
        isinstance(files, dict) and all(each is None or isinstance(each, str) for each in files.values())
        for files in said.values()
    ):
        return {}
    return said


def _whole_of(said: dict) -> Optional[Whole]:
    """A path held whole as a commit keeps it, `by` and `left`; None out of its form."""
    left = said.get("left")
    if (
        set(said) != {"by", "left"}
        or not (said["by"] is None or isinstance(said["by"], str))
        or not isinstance(left, list)
        or not all(
            isinstance(pair, list)
            and len(pair) == 2
            and isinstance(pair[0], str)
            and (pair[1] is None or isinstance(pair[1], str))
            for pair in left
        )
        or len({pair[0] for pair in left}) != len(left)
    ):
        return None
    return Whole(said["by"], tuple(sorted((piece, obj) for piece, obj in left)))


def lines(project: Path, where: Path, tree: str, path: str):
    """A file's lines at a snapshot, each with its end, as git keeps them: [] where it is not there, and UNREAD where
    it is past TEXT_BYTES or is not text."""
    found = lines_of(project, where, f"{tree}:{path}")
    return [] if found is None else found


def lines_of(project: Path, where: Path, name: str):
    """The lines of an object by the name git knows it by, as `lines` gives them; None where there is none."""
    objects = store(project, where)
    size = git(project, "cat-file", "-s", name, more=objects)
    if size is None:
        return None
    if int(size.strip() or 0) > TEXT_BYTES:
        return UNREAD
    text = git(project, "cat-file", "blob", name, more=objects)
    if text is None:
        return UNREAD
    try:
        text.encode("utf-8")  # `git` keeps bytes that are not UTF-8 as escapes, which do not encode again
    except UnicodeEncodeError:
        return UNREAD
    return UNREAD if "\0" in text else text.splitlines(keepends=True)


def chain(project: Path, where: Path) -> Chain:
    """The chain of snapshots from the head back, by git's own first parents, oldest first: no log row decides it."""
    top, own = _head(where)
    if top is None:
        lost = _headed(where)
        return Chain([], lost, lost)  # a head another hand wrote or took away is a cut chain, never a fallback pass
    listed = git(
        project,
        "log",
        "--first-parent",
        f"-n{CHAIN_COMMITS + 1}",
        LOG_FORMAT,
        top,
        more=store(project, where),
    )
    if listed is None:
        return Chain([], False, True)
    if listed not in _CHAINS:  # the same log read again in an event is parsed once: its answer is kept (`git`)
        _CHAINS[listed] = _parsed(listed)
    snaps, cut, lost = _CHAINS[listed]
    return Chain(_only_trusted(snaps, own), cut, lost)


def _only_trusted(snaps: list, own: bool) -> list:
    """A chain whose head the watch did not vouch for, as that head alone with every decision it could make emptied:
    its kind and session stay for a parser to read, while its tree is the one before it and it carries, does, checks,
    owns and adopts nothing. No older snapshot stays to declare a done or a check the forged head did not own."""
    if own or not snaps:
        return list(snaps)
    top = snaps[-1]
    return [
        top._replace(
            tree=snaps[-2].tree if len(snaps) > 1 else top.tree,
            began=None,
            carries=(),
            lost=False,
            done=(),
            addresses=(),
            checked=(),
            kept=None,
            adopted=(),
            left=(),
            windows=None,
            taken=(),
            rules={},
            later=(),
        ),
    ]


# In a snapshot's record, the key it begins to say who changed which line by, and the two that may come after it.
OWNERS, RULES, SESSION = (f", {json.dumps(key)}: " for key in ("owners", "rules", "session"))


def _record(text: str) -> tuple:
    """A snapshot's record as (what it says, who changed which line), the second left as its text (`Kept`). It ends
    before the key that follows it, in the order `mark` writes them. A file may be named as such a key is, but a cut
    there leaves a brace too many, which is no JSON, so the next is tried, and last the record is read whole."""
    start, end = text.find(OWNERS), text.rfind(f'}}{SESSION}"')
    for stop in (text.rfind(f"}}{RULES}{{", 0, end + 1), end) if start >= 0 else ():
        if stop > start:
            with contextlib.suppress(ValueError):
                return json.loads(text[:start] + text[stop + 1 :]), Kept(text[start + len(OWNERS) : stop + 1])
    try:
        said = json.loads(text)
    except ValueError:
        return None, None
    held = said.get("owners") if isinstance(said, dict) else None
    return said, None if held is None else Kept(json.dumps(held))


def _later(said) -> tuple:
    """The commands a turn's end left for the next, as its commit keeps them; one out of form is let go."""
    return tuple(
        (each[0], tuple(each[1:]))
        for each in (said if isinstance(said, list) else ())
        if isinstance(each, list) and len(each) > 1 and all(isinstance(part, str) for part in each)
    )


def _parsed(listed: str) -> tuple:
    """The chain a log gives, as (its snapshots oldest first, whether it is cut, whether it is lost)."""
    snaps = []
    for entry in filter(None, (each.strip("\n") for each in listed.split("\x1e"))):
        commit, tree, subject = (entry.split("\x1f") + ["", ""])[:3]
        said, kept = _record(subject)
        if not isinstance(said, dict) or said.get("kind") not in ("prompt", "turn"):
            return tuple(reversed(snaps)), True, True  # a commit that is no snapshot of the hooks' ends it
        carries = said.get("carries") if isinstance(said.get("carries"), list) else []
        done = said.get("done") if isinstance(said.get("done"), list) else []
        addresses = said.get("addresses") if isinstance(said.get("addresses"), dict) else {}
        checked = said.get("checked") if isinstance(said.get("checked"), dict) else {}
        adopted = said.get("adopted") if isinstance(said.get("adopted"), dict) else {}
        left = said.get("left") if isinstance(said.get("left"), dict) else {}
        wrote = said.get("wrote") if isinstance(said.get("wrote"), list) else []
        snaps.append(
            Snap(
                commit,
                tree,
                said["kind"],
                str(said.get("session") or ""),
                said.get("began") if isinstance(said.get("began"), str) else None,
                tuple(each for each in carries if isinstance(each, str)),
                said.get("lost") is True,
                tuple(each for each in done if isinstance(each, str)),
                tuple((key, value) for key, value in sorted(addresses.items()) if isinstance(value, str)),
                tuple((key, value) for key, value in sorted(checked.items()) if isinstance(value, str)),
                kept,
                tuple((key, value) for key, value in sorted(adopted.items()) if isinstance(value, str)),
                tuple((key, value) for key, value in sorted(left.items()) if isinstance(value, str)),
                _windows(said.get("windows")),
                _taken(said.get("taken")),
                _path_rules(said.get("rules")),
                _later(said.get("later")),
                tuple(each for each in wrote if isinstance(each, str)),
                said.get("whole") is True,
            )
        )
    cut = len(snaps) > CHAIN_COMMITS
    return tuple(reversed(snaps[:CHAIN_COMMITS])), cut, False


def changes(project: Path, where: Path, held: Chain, start: int, place: str) -> list[tuple[int, str, str]]:
    """Each step of the chain after `start` in which a place changed, oldest first, as (its index, the place's id
    before it, after it): only the difference between two of the hooks' own snapshots, each next to the one before."""
    found = []
    for n in range(start + 1, len(held.snaps)):
        before, after = (trees(project, where, held.snaps[k].tree, [place])[place] for k in (n - 1, n))
        if before != after:
            found.append((n, before, after))
    return found


def fallback(project: Path, where: Path) -> tuple[str, str]:
    """A base that exists, where the last turn's end's tree is gone from git: the head commit's tree, and before the
    first commit an empty tree, with which of the two it is."""
    objects = store(project, where)
    head = git(project, "rev-parse", "--verify", "-q", "HEAD^{tree}", more=objects)
    if head:
        return _without_frame(project, objects, head.strip()), "head"
    return _empty_tree(project, objects), "empty"


def _without_frame(project: Path, objects: dict, tree: str) -> str:
    entries = [entry for entry in _must(git(project, "ls-tree", "-z", tree, more=objects)).split("\0") if entry]
    kept = [entry for entry in entries if entry.split("\t", 1)[1] != claims.FRAME]
    if len(kept) == len(entries):
        return tree
    return _must(git(project, "mktree", "-z", more=objects, given="".join(f"{entry}\0" for entry in kept))).strip()


def _must(said: Optional[str]) -> str:
    if said is None:
        raise GitFailed(_LAST[0])
    return said
