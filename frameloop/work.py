"""The work as git sees it: the project's root, the working tree as a git tree, the tree id of each place, and the
paths a change between two trees touched. Who made a change, and in which session, does not matter here.
"""

from __future__ import annotations

import contextlib
import functools
import json
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import NamedTuple, Optional

from frameloop import claims, host, machine, now

LINK = "120000"  # the mode git gives a symbolic link
OBJECTS = "objects"  # the store of the tool's snapshots, in the machine folder
HIDDEN = "hidden"  # the paths a snapshot holds though git hides them, by the tree or blob git gives them
GITLINK = "160000"  # the mode git gives a submodule, and the snapshot a repository of its own under the project
LINGER_SECONDS = 0.2  # what a command's output is waited for once the command has ended
GIT_SECONDS = 20  # a clean filter or a lock can hold git forever, and a hook past its time gives no answer at all
FILTER_CONFIG = r"^filter\..*\.(clean|process)$"  # configured commands Git may run while it adds files


class GitFailed(Exception):
    """git gave no answer where the work had to be read."""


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


def run(command: str, cwd: Path, seconds: float) -> Ran:
    """Runs a command of what holds in a process group of its own, its output read and dropped as it comes, so none
    of it is held. Where the command has ended but what it started still holds the output, that group is stopped and
    waited for once more, and lingers only where it still holds it. One still running at its time is stopped with its
    group where the system allows."""
    ready = host.shell(command)
    if ready is None:
        return Ran(None, False, False)
    line, through_shell = ready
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
    drain = threading.Thread(target=_drop, args=(child.stdout,), daemon=True)
    drain.start()
    timed_out = False
    try:
        with now.ticking():  # inside a run, the band is told it lives while the command runs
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
    return Ran(code, True, drain.is_alive())


def _drop(output) -> None:
    """Reads a command's output to its end and keeps none of it."""
    with contextlib.suppress(OSError, ValueError):
        while output.read(1 << 16):
            pass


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
    that cannot be started at all raises GitMissing. Its error output is dropped, or, given `errors`, its lines are
    added there where it ended."""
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
            out, err = child.communicate(given, timeout=seconds)
    except subprocess.TimeoutExpired:
        _stop(child.pid)
        child.wait()
        child.stdout.close()
        if child.stderr is not None:
            child.stderr.close()
        return None, b""
    if errors is not None:
        errors += (err or b"").decode("utf-8", "replace").splitlines()
    return (None, b"") if halted else (child.returncode, out)


def ask(
    command: list,
    cwd: Path,
    seconds: float,
    given: Optional[bytes] = None,
    stoppable: bool = True,
    errors: Optional[list] = None,
) -> tuple[Optional[int], bytes]:
    """A program the reading asks (the writer, Gadfly), run as git is and its output kept: no exit code where it did
    not finish in time or could not be started. Inside a run the person switched off, a `stoppable` one, a call to
    a model, is never started, and one under way is stopped: no exit code either, and `now.halted` says why."""
    if stoppable and now.halted():
        return None, b""
    try:
        return _spawn(command, cwd, seconds, None, given, stoppable, errors)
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
    """git's answer, or None where it failed; `more` is set in its environment beside what this process has."""
    code, out = _spawn(
        ["git", *args], Path(cwd), GIT_SECONDS, _git_env(more), None if given is None else given.encode("utf-8")
    )
    return out.decode("utf-8", "surrogateescape") if code == 0 else None


def _git_env(more: Optional[dict] = None) -> dict:
    """The environment a git child runs in: this process's, less what would point it at another repository, so the
    project is the one its folder lies in, and `more` set beside it. The person's own git settings stay."""
    return {**{name: value for name, value in os.environ.items() if name not in ELSEWHERE}, **(more or {})}


def _filter_commands(project: Path) -> bool:
    """Whether Git has a clean or process filter command configured for this project."""
    code, out = _spawn(["git", "config", "--get-regexp", FILTER_CONFIG], project, GIT_SECONDS, _git_env())
    if code not in (0, 1):
        raise GitFailed()
    return code == 0 and bool(out.strip())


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
    """The top of the git repository a folder lies in; None outside one. Where git cannot be run, GitMissing."""
    if not cwd or not Path(cwd).is_dir():
        return None
    top = git(cwd, "rev-parse", "--show-toplevel")
    return Path(top.rstrip("\r\n")).resolve() if top else None


def snapshot(project: Path, scratch: Path) -> str:
    """The working tree as a git tree, tracked and untracked files alike, without the root's .frame: the frame is
    the claims, never the work. It goes through an index of the tool's own, made in the machine folder from a copy
    of the person's, and writes its objects to the tool's own store, so their index, their files and their .git are
    never touched."""
    if not machine.filters_on(scratch) and _filter_commands(project):
        raise Filters()
    real = Path(_must(git(project, "rev-parse", "--git-path", "index")).rstrip("\r\n"))
    real = real if real.is_absolute() else project / real
    machine.folders(scratch)
    objects = store(project, scratch)
    mine = scratch / f"index-{os.getpid()}-{threading.get_ident()}-{time.time_ns()}"
    try:
        if real.exists():
            # The copy keeps the index's own time: a newer one hides git's racy-clean check, and a same-size edit
            # made within the second of the index's last write would read as unchanged.
            shutil.copy2(real, mine)
        indexed = {**objects, "GIT_INDEX_FILE": str(mine)}
        _reveal(project, indexed)
        listed = _must(git(project, "ls-files", "-o", "--exclude-standard", "-z", more=indexed)).split("\0")
        hidden, nested = _hidden(project, indexed)
        nested += [name.rstrip("/") for name in listed if name.endswith("/") and _repository(project / name)]
        others = [f":(top,exclude,literal){name}" for name in nested]
        _must(git(project, "add", "-A", "--", ".", *others, more=indexed))
        if hidden:
            _must(
                git(
                    project,
                    "add",
                    "--force",
                    "--pathspec-from-file=-",
                    "--pathspec-file-nul",
                    more=indexed,
                    given="".join(f":(top,literal){name}\0" for name in hidden),
                )
            )
        # A repository of its own under the project is counted by its HEAD, as a submodule is, so a commit there
        # opens the place it lies in; one with no commit yet stands as an empty tree, so its coming opens it too.
        for name in sorted(set(nested)):
            head = git(project / name, "rev-parse", "--verify", "-q", "HEAD") or _empty_tree(project, objects)
            _must(
                git(project, "update-index", "--add", "--cacheinfo", f"{GITLINK},{head.strip()},{name}", more=indexed)
            )
        tree = _without_frame(project, objects, _must(git(project, "write-tree", more=indexed)).strip())
        _keep_hidden(project, scratch, tree, hidden, objects)
        return tree
    finally:
        machine.remove(mine)
        machine.remove(Path(f"{mine}.lock"))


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


def _hidden(project: Path, indexed: dict) -> tuple[list[str], list[str]]:
    """The files hidden from git by a rule the repository does not hold, which are work all the same: a line of
    .git/info/exclude, or a .gitignore git does not track. A file the repository's own .gitignore files leave out,
    or the person's own excludes file outside it, stays out. Also the repositories of their own found among them."""
    ignored = [
        name
        for name in _must(
            git(project, "ls-files", "-o", "-i", "--exclude-standard", "--directory", "-z", more=indexed)
        ).split("\0")
        if name
    ]
    if not ignored:
        return [], []
    said = git(
        project,
        "check-ignore",
        "-v",
        "-z",
        "--no-index",
        "--stdin",
        more=indexed,
        given="".join(f"{name}\0" for name in ignored),
    )
    fields = (said or "").split("\0")
    tracked = set(_must(git(project, "ls-files", "-z", more=indexed)).split("\0"))
    exclude = Path(_must(git(project, "rev-parse", "--git-path", "info/exclude")).rstrip("\r\n"))
    exclude = (exclude if exclude.is_absolute() else project / exclude).resolve()
    found, nested = [], []
    for source, _, _, name in zip(fields[0::4], fields[1::4], fields[2::4], fields[3::4]):
        rule = Path(source) if Path(source).is_absolute() else project / source
        inside = rule.resolve() == exclude or (project in rule.resolve().parents and source not in tracked)
        if not inside:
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
    return found, nested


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


def hidden_changed(where: Path, before: str, after: str, changed: list[str]) -> list[str]:
    """The changed paths a snapshot recorded as hidden under a rule the repository does not hold at either end."""
    hidden_paths = hidden(where, before) | hidden(where, after)
    return [path for path in changed if path in hidden_paths]


def _repository(folder: Path) -> bool:
    return os.path.lexists(folder / ".git")


def _empty_tree(project: Path, objects: dict) -> str:
    return _must(git(project, "mktree", "-z", more=objects, given="")).strip()


def trees(project: Path, where: Path, tree: str, places: list[str]) -> dict[str, Optional[str]]:
    """The id of each place in a snapshot, whatever the place is there: a folder by its tree id, and a file or a
    submodule by its mode and object id, so a rewrite, a change of mode or a submodule moved on changes it. A place
    that holds no work, or is a link, whose work lies elsewhere, has None, and no reading of it stands."""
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
    listed = _must(git(project, "ls-tree", "-r", "-l", "-z", tree, more=objects))
    small = {}
    for entry in filter(None, listed.split("\0")):
        meta, path = entry.split("\t", 1)
        mode, kind, oid, size = meta.split()
        if (
            path in wanted
            and kind == "blob"
            and mode in ("100644", "100755")
            and size.isdigit()
            and int(size) <= BLANK_BYTES
        ):
            small[path] = (oid, int(size))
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


def changed(project: Path, where: Path, before: str, after: str) -> list[str]:
    """The paths a change between two snapshots touched: added, changed or removed."""
    if before == after:
        return []
    listed = _must(
        git(project, "diff-tree", "-r", "-z", "--name-only", "--no-renames", before, after, more=store(project, where))
    )
    return [path for path in listed.split("\0") if path]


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
    owners: Optional[tuple] = None  # by path, each line's owner as runs (owner, count), or UNREAD; None: not kept
    adopted: tuple = ()  # each piece that took work done since its plan's approval, as (claim id, commit it began at)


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
    try:
        said = claims.plain_bytes(where.parents[2], where / HEAD, 128).decode("utf-8").strip()
    except (OSError, ValueError, claims.NotPlain, claims.TooLarge):
        return None
    return said if re.fullmatch(r"[0-9a-f]{40,64}", said) else None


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
    adopted: Optional[dict] = None,
) -> str:
    """A snapshot committed into the tool's own store, the chain's head its parent: what the work was at a prompt or a
    turn's end, for whose session, and for a turn's end where that session's turn began, what it declared, the pieces
    it declared done with the address of each and what their commands gave there, and in a root of pieces the owner
    of each line the pieces changed (`piece.turn_owners`). Gives the commit; the hooks write it as the head, as their
    own write."""
    parent = head(where)
    objects = {**store(project, where), **_STAMP}
    known = parent is not None and git(project, "cat-file", "-e", f"{parent}^{{commit}}", more=objects) is not None
    lost = not known and os.path.lexists(where / HEAD)  # a head that names no commit here: the chain begins again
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
            **({"adopted": dict(sorted(adopted.items()))} if adopted else {}),
            **({"lost": True} if lost else {}),
        },
        sort_keys=True,
    )
    return _must(
        git(project, "commit-tree", tree, *(["-p", parent] if known else []), "-m", said, more=objects)
    ).strip()


UNREAD = "*"  # a path whose lines are not followed, as a file past TEXT_BYTES or not text: its owners are unknown
TEXT_BYTES = 262144  # a file larger than this is not read line by line for who changed which line


def _owners(said) -> Optional[tuple]:
    """A snapshot's owners as its commit keeps them, each path's runs in their form, or UNREAD; None where it keeps
    none, or keeps them out of form."""
    if not isinstance(said, dict):
        return None
    found = []
    for path, runs in sorted(said.items()):
        if runs == UNREAD:
            found.append((path, UNREAD))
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


def lines(project: Path, where: Path, tree: str, path: str):
    """A file's lines at a snapshot, each with its end, as git keeps them: [] where it is not there, and UNREAD where
    it is past TEXT_BYTES or is not text."""
    objects = store(project, where)
    size = git(project, "cat-file", "-s", f"{tree}:{path}", more=objects)
    if size is None:
        return []
    if int(size.strip() or 0) > TEXT_BYTES:
        return UNREAD
    text = git(project, "cat-file", "blob", f"{tree}:{path}", more=objects)
    if text is None:
        return UNREAD
    try:
        text.encode("utf-8")  # `git` keeps bytes that are not UTF-8 as escapes, which do not encode again
    except UnicodeEncodeError:
        return UNREAD
    return UNREAD if "\0" in text else text.splitlines(keepends=True)


def chain(project: Path, where: Path) -> Chain:
    """The chain of snapshots from the head back, by git's own first parents, oldest first: no log row decides it."""
    top = head(where)
    if top is None:
        return Chain([], False, (where / HEAD).exists())
    listed = git(
        project,
        "log",
        "--first-parent",
        f"-n{CHAIN_COMMITS + 1}",
        "--format=%H%x1f%T%x1f%s%x1e",
        top,
        more=store(project, where),
    )
    if listed is None:
        return Chain([], False, True)
    snaps = []
    for entry in filter(None, (each.strip("\n") for each in listed.split("\x1e"))):
        commit, tree, subject = (entry.split("\x1f") + ["", ""])[:3]
        try:
            said = json.loads(subject)
        except ValueError:
            said = None
        if not isinstance(said, dict) or said.get("kind") not in ("prompt", "turn"):
            return Chain(list(reversed(snaps)), True, True)  # a commit that is no snapshot of the hooks' ends it
        carries = said.get("carries") if isinstance(said.get("carries"), list) else []
        done = said.get("done") if isinstance(said.get("done"), list) else []
        addresses = said.get("addresses") if isinstance(said.get("addresses"), dict) else {}
        checked = said.get("checked") if isinstance(said.get("checked"), dict) else {}
        owners = _owners(said.get("owners"))
        adopted = said.get("adopted") if isinstance(said.get("adopted"), dict) else {}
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
                owners,
                tuple((key, value) for key, value in sorted(adopted.items()) if isinstance(value, str)),
            )
        )
    cut = len(snaps) > CHAIN_COMMITS
    return Chain(list(reversed(snaps[:CHAIN_COMMITS])), cut, False)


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
        raise GitFailed()
    return said
