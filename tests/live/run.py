"""The live run: frame-loop tried in the real Claude Code, in a terminal, as a person meets it.

    python3 tests/live/run.py                    every walk, several at once, and the record made again
    python3 tests/live/run.py <walk> ...         those walks alone, each case told; the record keeps the rest
    python3 tests/live/run.py --code <folder> <walk> ...  those walks on another copy of the plugin, with no record
    python3 tests/live/run.py --open <walk> [n]  a walk up to its case n, left open, with how to look at it
    python3 tests/live/run.py --cases            every case as JSON: what stands before, the keys, what is expected
    python3 tests/live/run.py --covered          whether each case passed on the code as it stands, with none run

A walk (tests/live/walks/<name>.json) is one session at a desk of its own (`terminal.py`): how it starts, then its
cases in order, each with what is done and what then stands on the screen, written before it is run. A stand-in
answers for the model's API and for the reviewer, so a run costs nothing and touches nothing of the person's. Each case
leaves its screen, with its colours, under tests/.work/live-screens/. It needs `claude`, `tmux` and `git`.
"""

import concurrent.futures
import hashlib
import json
import re
import shutil
import sys
import time
from functools import partial
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE))  # last, as the suite has a run.py of its own

from terminal import COLOURS, ROOT, WORK, Desk, Late, flat  # noqa: E402  (beside this file)

WALKS, PLANS, RECORD = HERE / "walks", HERE / "plans", HERE.parent / ".work" / "live-ran.json"
SCREENS = WORK / "live-screens"
TRIED = {"code": ROOT}  # the plugin each desk copies: this one, or an older one named with --code
CODE = ("frameloop/*.py", "hooks/*", "hooks/band/*", "types/*", "tests/live/plans/*")
BODY = "q7Xw2Rk9" * 13
KEYS = {  # made-up secrets, one of each kind, as a walk names them: whole in no file of the project
    "<KEY>": "AKIA" + "ABCDEFGHIJKLMNOP",
    "<API>": "sk-" + "ant-" + BODY[:32],
    "<AWS-SECRET>": "secret_access" + '_key = "' + BODY[:40] + '"',
    "<AWS-SESSION>": "session" + '_token = "' + BODY + '"',
    "<GITHUB>": "gh" + "p_" + BODY[:36],
    "<SLACK>": "xo" + "xb-" + BODY[:20],
    "<PRIVATE>": "-----BEGIN " + "RSA PRIVATE KEY-----",
    "<GOOGLE>": "AI" + "za" + BODY[:35],
    "<STRIPE>": "sk_" + "live_" + BODY[:24],
    "<WEB-TOKEN>": ".".join(("ey" + "J" + BODY[:20], "ey" + "J" + BODY[:20], BODY[:20])),
    "<ASSIGNED>": "client" + '_secret = "' + BODY[:40] + '"',
    "<RANDOM>": "q7Rk2ZpX9vLm" + "4TnB8wYc3HsD",  # the value alone, for the ways a language gives it to a name
}
AT_ONCE = 6  # sessions at a time: each is a Claude Code of its own
SECONDS = 25  # how long a case waits for what it expects


def code() -> str:
    """What a run tries, as one digest: the code, and the plans its walks begin with."""
    files = sorted({each for pattern in CODE for each in ROOT.glob(pattern) if each.is_file()})
    held = [f"{each.relative_to(ROOT)} {hashlib.sha256(each.read_bytes()).hexdigest()}" for each in files]
    return hashlib.sha256("\n".join(held).encode()).hexdigest()[:16]


def cases_of(name: str) -> str:
    """A walk's own cases as one digest, so a changed walk asks for its own run and for no other."""
    return hashlib.sha256((WALKS / f"{name}.json").read_bytes()).hexdigest()[:16]


def walk_of(name: str) -> dict:
    return json.loads((WALKS / f"{name}.json").read_text("utf-8"))


def plan_of(name: str) -> dict:
    """A plan by its file's name, or one of as many steps as its file says, each made from the one it gives."""
    plan = json.loads((PLANS / f"{name}.json").read_text("utf-8"))
    if "times" in plan:
        times, each, step = (json.dumps(plan.pop(key)) for key in ("times", "each", "step"))
        made = [[json.loads(text.replace("{n}", str(n))) for n in range(1, int(times) + 1)] for text in (each, step)]
        plan = {**plan, "items": plan["items"] + made[0], "order": made[1]}
    return plan


# What a screen says, by its parts: the pane beside the talk, its column at the right, and the rest.


def parts(screen: str, asked="") -> list:
    """The texts of a screen, each part whole and on one line, so words that wrap read as they are said. The talk begins
    at the line last sent, `asked`, where it still stands there, so nothing said before it counts."""
    lines = COLOURS.sub("", screen).split("\n")
    at = _edge(lines)
    if at is None:
        return [flat("\n".join(_since(lines, asked)))]
    left = [line[:at] if line[at : at + 1] == "│" else line for line in lines]
    pane = [line[at + 1 :] for line in lines if line[at : at + 1] == "│"]
    inner = _edge(pane, 0)
    words = [line[:inner] if line[inner : inner + 1] == "│" else line for line in pane] if inner else pane
    column = [line[inner + 1 :] for line in pane if line[inner : inner + 1] == "│"] if inner else []
    return [flat("\n".join(_unmarked(words))), flat("\n".join(column)), flat("\n".join(_since(left, asked)))]


def _since(lines: list, asked: str) -> list:
    """The lines from the one the person last sent on: its first words, as a long one wraps."""
    sent = [n for n, line in enumerate(lines) if asked and line.startswith(f"❯ {asked[:20]}")]
    return lines[sent[-1] :] if sent else lines


def _edge(lines: list, share=0.6):
    """The column a line stands in from top to bottom, or None: the edge of a pane, or of its own column."""
    counts = {}
    for line in lines:
        for at in (n for n, char in enumerate(line) if char == "│"):
            counts[at] = counts.get(at, 0) + 1
    found = [at for at, n in counts.items() if n >= share * len(lines)]
    return min(found) if found else None


def _unmarked(lines: list) -> list:
    """The pane's lines less the host's own bar beside the row its ring is on."""
    return [re.sub(r"^┃", "", line) for line in lines]


def missing(desk: Desk, case: dict) -> list:
    """What a case expects and its screen lacks, or shows against it."""
    said = parts(desk.screen(), desk.asked)
    lacks = [f"not there: {want}" for want in case.get("see", ()) if not any(flat(want) in each for each in said)]
    for words, times in case.get("times", {}).items():  # as often as the case says, no more and no less
        shown = max(part.count(flat(words)) for part in said)
        lacks += [f"there {shown} times: {words}"] if shown != times else []
    if case.get("told"):  # what no screen shows, as it stands in what the session was sent
        sent = flat("\n".join(told_claude(desk.api.sent)))
        lacks += [f"not told to Claude: {want}" for want in case["told"] if flat(want) not in sent]
    if case.get("untold"):  # and what it was never sent
        sent = flat("\n".join(told_claude(desk.api.sent)))
        lacks += [f"told to Claude: {each}" for each in case["untold"] if flat(each) in sent]
    return lacks + [f"there: {each}" for each in case.get("not", ()) if any(flat(each) in part for part in said)]


# A walk.


def steps_of(desk: Desk, said: list) -> list:
    """What the session does, as the stand-in's steps: a text, or one tool's call each."""
    found = []
    for step in said:
        if isinstance(step, str):
            found.append(step)
        elif "propose" in step:
            sent = plan_of(step["propose"]) if isinstance(step["propose"], str) else step["propose"]
            found += _sorted_first(sent, step.get("first", True))
        elif "each" in step:  # every plan of a file, one after another in one turn; a path in full names this project
            plans = json.loads(json.dumps(plan_of(step["each"])).replace("{project}", str(desk.project)))
            found += [call for each in plans.values() for call in _sorted_first(each)]
        elif "agent" in step:
            asked = {"description": "Work on it", "prompt": step["agent"], "subagent_type": "general-purpose"}
            found.append(("Agent", asked))
        elif "call" in step:  # any other tool, by its name
            found.append((step["call"], step["with"]))
        elif "amend" in step:
            found.append(partial(_amended, step["amend"]))
        elif "needs" in step:
            found.append(partial(_needed, desk.handle(step["needs"]), step["at"]))
        elif "write" in step:
            path = desk.project / step["write"]
            if path.exists():  # a file is overwritten only once it was read
                found.append(("Read", {"file_path": str(path)}))
            found.append(("Write", {"file_path": str(path), "content": keyed(step["text"])}))
        else:
            marker = [f": frame-loop {verb} {desk.handle(step[verb])}" for verb in ("carries", "done") if verb in step]
            called = {"command": "\n".join(marker) or step["run"], "description": "Work on it"}
            found.append(("Bash", {**called, **({"run_in_background": True} if step.get("behind") else {})}))
    return found


def _sorted_first(plan: dict, first: bool = True) -> list:
    """The calls that send a plan: with a title alone before one that lays rows out, as a request is sorted by the sieve
    first, and with a task of the plan beside it where the rows change an approved one, but where a walk says it goes
    out at once."""
    call = "mcp__frame-loop__propose"
    about = (plan.get("reason") or {}).get("about")
    named = {"change": about[0] if isinstance(about, list) else about} if about else {}
    return [(call, {"title": plan["title"], **named})] * (first and "items" in plan) + [(call, plan)]


def keyed(text: str) -> str:
    """A file's text with each made-up secret it names put in."""
    for name, secret in KEYS.items():
        text = text.replace(name, secret)
    return text


def _amended(asked: dict, sent: list) -> tuple:
    """An amend whose checks are named by the words of their rows, each by its handle where the session was last told
    one, and else by those words, as a session may."""
    last = json.dumps(sent[-1], ensure_ascii=False)

    def by_handle(change: dict) -> dict:
        told = re.search(rf"«{re.escape(change['target'])}» · to change its check, amend target (\w+)", last)
        return {**change, "target": told[1] if told else change["target"]}

    return "mcp__frame-loop__amend", {"changes": [by_handle(each) for each in asked["changes"]]}


def _needed(step: str, at: str, sent: list) -> tuple:
    """The marker that says a step needs the addition whose handle the session was last told."""
    told = re.findall(r"· addition ([0-9a-f]{6,}) ·", json.dumps(sent[-1], ensure_ascii=False))
    return "Bash", {"command": f": frame-loop needs {told[-1]} {step} {at}", "description": "Work on it"}


def act(desk: Desk, verb: str, *given) -> None:
    """One thing done at the desk, as a case names it."""
    if verb == "other":  # done in a second terminal at the same project, opened as it is first named
        desk.other = desk.other or desk.beside()
        act(desk.other, *given)
    elif verb == "press":
        desk.press(*given)
    elif verb == "type":  # a line sent
        desk.type(given[0])
    elif verb == "write":  # words left in a line
        desk.type(given[0], enter=False)
    elif verb == "paste":  # words put in a line at once
        desk.paste(given[0])
    elif verb == "start":  # the session taken up again, or a new one
        desk.anew(given[0])
    elif verb == "session":
        desk.api.say(steps_of(desk, given[0]))
    elif verb == "reviews":
        desk.reviews(*given[0], **(given[1] if len(given) > 1 else {}))
    elif verb == "routed":  # what the router's models answer from the next review on
        desk.router.say(given[0])
    elif verb == "unpriced":  # the router tells no price from here on
        desk.router.priced = False
    elif verb == "file":  # changed by a hand outside the session
        desk.write(*given)
    elif verb == "updated":  # the plugin's own code changed, as an update of it does, so a reload loads it anew
        desk.updated()
    elif verb == "hand":  # a command run outside the session
        desk.hand(given[0])
    elif verb == "terminal":  # one typed at a shell of the person's own beside it, whose screen a case then reads
        desk.other = desk.other or desk.shell()
        desk.other.type(given[0])
    elif verb == "frame":  # the frame file as approved, with one thing of it changed, or a shared case in its place
        desk.frame(*given)
    elif verb == "size":
        desk.resize(*given)
    elif verb == "until":
        desk.until(*given)
    elif verb == "hold":  # the session's next answer is kept back, so its turn runs on
        desk.api.held.clear()
    elif verb == "go":
        desk.api.held.set()
    elif verb == "pause":
        time.sleep(given[0])
    else:
        raise ValueError(verb)


def tried(desk: Desk, case: dict) -> list:
    """A case done at the desk: what its screen lacks once everything expected had its time to come."""
    for each in case.get("do", ()):
        act(desk, *each)
    desk = desk.other if case.get("other") else desk  # what stands in the second terminal
    end = time.monotonic() + case.get("seconds", SECONDS)
    while missing(desk, case) and time.monotonic() < end:
        time.sleep(0.15)
    if case.get("brief"):  # what stands for a moment alone, as the line of an approval
        return missing(desk, case)
    desk.still(seconds=3, quiet=0.4)
    return missing(desk, case)


def _file(text: str) -> str:
    """A file's text, or that of the one `@<name>` names among the plans, as a frame file is."""
    return (PLANS / text[1:]).read_text("utf-8") if text.startswith("@") else text


def begun(walk: dict) -> Desk:
    start = walk.get("start", {})
    width, height = start.get("size", (165, 50))
    more = {
        key: start[key]
        for key in ("theme", "mode", "env", "git", "router", "lacks", "inside", "folders", "beside")
        if key in start
    }
    files = {path: _file(text) for path, text in {**FILES, **start.get("files", {})}.items()}
    desk = Desk(files=files, width=width, height=height, code=TRIED["code"], **more)
    for each in start.get("before", ()):
        act(desk, *each)
    desk.start()
    if "approved" in start:
        _approved(desk, start["approved"], start.get("asked", ASKED), start.get("check", "on"), start.get("keys", ()))
    return desk


# The project of a walk that names no files: a list that goes against its plan, and the file its command looks for.
FILES = {
    "README.md": "A list of notes.\n",
    "notes.py": "notes = []\n\n\ndef add(text):\n    notes.insert(0, text)\n",
    "pass": "",
}
ASKED = "Notes are listed in the order they came. Notes can be exported."  # the tasks of `two-tasks`, as they stand


def _approved(desk: Desk, plan: str, asked: str, check: str, keys=()) -> None:
    """The check as the walk wants it, and a plan proposed and approved: its tasks stand whole in the request, so
    nothing of them is asked, and `keys` are pressed before OK. Then a turn that does no work yet."""
    act(desk, "type", f"/frame-loop {check}")
    desk.until(f"check {check}")
    act(desk, "session", [{"propose": plan}, "The plan is in the picker."])
    act(desk, "type", asked)
    desk.until("OK, build it")
    act(desk, "session", ["I will begin."])
    desk.still(quiet=1.2)  # an OK right after a plan is drawn is not taken
    if keys:
        desk.press(*keys)
        time.sleep(0.6)  # an OK straight after another key is not taken either
    desk.press("o")
    desk.until("I approved the plan", "I will begin.")
    desk.still(quiet=1)


def walked(name: str) -> dict:
    """A walk run whole: by case, what it lacks, none where it passed, and the screens kept. A case that failed ends the
    walk only where the walk cannot go on."""
    walk, folder, found = walk_of(name), SCREENS / name, {}
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.ansi"):  # a case taken out leaves no screen behind
        old.unlink()
    desk = None
    try:
        desk = begun(walk)
        for n, case in enumerate(walk["cases"], 1):
            try:
                found[case["case"]] = tried(desk, case)
            except Late as late:
                found[case["case"]] = [str(late).split("\n")[0]]
            shown = desk.other if case.get("other") and desk.other else desk
            (folder / f"{n:02}.ansi").write_text(shown.screen(colours=True), "utf-8")
    except Late as late:
        found["the session starts"] = [str(late)]
    finally:
        if desk is not None:
            sent = [*desk.api.sent, *(desk.other.api.sent if desk.other else ())]
            asked = [
                json.loads(each["stdin"] or "null") if each["stdin"][:1] in "{[" else each["stdin"]
                for each in desk.calls()
            ]
            told_too = [
                desk.status(),
                *(each["argv"] for each in desk.calls()),
                asked,
                desk.router.asked if desk.router else [],
            ]
            (folder / "told.txt").write_text("\n".join(told_claude([*sent, *told_too])), "utf-8")
            for each in filter(None, (desk.other, desk)):
                each.close()
    return found


def told_claude(sent: list) -> list:
    """Every text of what was sent to a model, the session's or the reviewer's, and of the status, each once."""
    found, left = {}, list(reversed(sent))
    while left:
        each = left.pop()
        if isinstance(each, str):
            found[each] = None
        elif isinstance(each, (list, dict)):
            left.extend(reversed(list(each.values()) if isinstance(each, dict) else each))
    return list(found)


# The record.


def recorded() -> dict:
    return json.loads(RECORD.read_text("utf-8")) if RECORD.exists() else {"code": "", "walks": {}}


def names() -> list:
    return sorted(each.stem for each in WALKS.glob("*.json"))


def told(name: str, found: dict) -> None:
    failed = {case: lacks for case, lacks in found.items() if lacks}
    print(f"{'FAILED' if failed else 'passed'}  {name}  {len(found) - len(failed)} of {len(found)}", flush=True)
    for case, lacks in failed.items():
        print(f"    {case}", *(f"\n        {each}" for each in lacks), flush=True)


def ran(chosen: list) -> int:
    now, held, as_run = code(), recorded(), {name: cases_of(name) for name in chosen}
    kept = held["walks"] if held["code"] == now else {}
    with concurrent.futures.ThreadPoolExecutor(AT_ONCE) as pool:
        going = {pool.submit(walked, name): name for name in chosen}
        for done in concurrent.futures.as_completed(going):
            name = going[done]
            told(name, done.result())
            kept[name] = {"as": as_run[name], "cases": {case: not lacks for case, lacks in done.result().items()}}
    went = [good for walk in chosen for good in kept[walk]["cases"].values()]
    failed = went.count(False)
    print(f"live: {len(went) - failed} passed, {failed} failed")
    if TRIED["code"] != ROOT:
        return 1 if failed else 0
    record = {"code": now, "walks": {name: kept[name] for name in sorted(kept) if name in names()}}
    RECORD.parent.mkdir(exist_ok=True)
    RECORD.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", "utf-8")
    return 1 if failed else 0


def covered() -> int:
    """Whether the last run holds for the code as it stands: every case of every walk as it stands, and each passed."""
    held = recorded()
    if held["code"] != code():
        print("live: the code changed since the last run")
        return 1
    want = {name: [case["case"] for case in walk_of(name)["cases"]] for name in names()}
    ran_so = {
        name: each["cases"] for name, each in held["walks"].items() if name in want and each["as"] == cases_of(name)
    }
    wrong = [f"{name}: {case}" for name, cases in want.items() for case in cases if not ran_so.get(name, {}).get(case)]
    print("\n".join(wrong) if wrong else f"live: all {sum(map(len, want.values()))} cases passed")
    return 1 if wrong or not want else 0


def listed() -> int:
    """Every case, with what a client of any kind needs to try it."""
    found = []
    for name in names():
        walk = walk_of(name)
        (width, height), before = walk.get("start", {}).get("size", (165, 50)), "the session starts"
        for case in walk["cases"]:
            for verb, *given in case.get("do", ()):
                width, height = given if verb == "size" else (width, height)
            row = {
                "walk": name,
                "case": case["case"],
                "before": before,
                "do": case.get("do", []),
                "see": case.get("see", []),
            }
            found.append(
                {
                    **row,
                    "not": case.get("not", []),
                    "times": case.get("times", {}),
                    "size": [width, height],
                    "theme": walk.get("start", {}).get("theme", "dark"),
                }
            )
            before = case["case"]
    print(json.dumps(found, indent=1, ensure_ascii=False))
    return 0


def opened(name: str, last: int) -> int:
    walk = walk_of(name)
    desk = begun(walk)
    for case in walk["cases"][:last]:
        lacks = tried(desk, case)
        print(f"{'FAILED' if lacks else 'passed'}  {case['case']}", *lacks, sep="\n    " if lacks else " ")
    print(f"open: tmux -L {desk.socket} attach -t p · its screen: tmux -L {desk.socket} capture-pane -t p -p -e -N")
    print(f"desk: {desk.folder} · enter ends it")
    sys.stdin.readline()
    desk.close()
    return 0


def main(argv: list) -> int:
    if argv[:1] == ["--code"]:
        TRIED["code"], argv = Path(argv[1]).resolve(), argv[2:]
    if argv[:1] == ["--covered"]:
        return covered()
    if argv[:1] == ["--cases"]:
        return listed()
    lacking = [name for name in ("claude", "tmux", "git") if shutil.which(name) is None]
    if lacking:
        print(f"live: not run, {' and '.join(lacking)} not found")
        return 1
    if argv[:1] == ["--open"]:
        return opened(argv[1], int(argv[2]) if argv[2:] else len(walk_of(argv[1])["cases"]))
    return ran(argv or names())


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
