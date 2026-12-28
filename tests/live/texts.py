"""Which of the tool's own texts the live run showed on a screen, and which it told Claude, by their names in
docs/told.md.

    python3 tests/live/texts.py            each text the last run neither showed nor told, under its heading
    python3 tests/live/texts.py told       each one it told Claude and showed on no screen
    python3 tests/live/texts.py --write    texts.txt made again from the last run: each text with the walk that shows
                                           or tells it, or the reason none does, kept as a hand wrote it

A text is one of frameloop/words.py, by its constant's name, or a fixed word of the band, by itself. One with hardly a
letter of its own, as «k», counts only where a case names it under `shows` and that walk's run holds it.
"""

import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import journey  # noqa: E402
import pinned_home  # noqa: E402, F401  (before the tool's own modules: the pin)

from frameloop import words  # noqa: E402

_named = importlib.util.spec_from_file_location("live_run", HERE / "run.py")  # the suite has a run.py of its own
run = importlib.util.module_from_spec(_named)
_named.loader.exec_module(run)

LONG = 900  # a slot of a text holds no more than this of a screen
LEAD = re.compile(r"^frame-loop(?::| ·) ")  # left out where a line stands under a block whose head has the name
LIST = HERE / "texts.txt"
SEP = " · "  # between the fields of a line of the list, a text's name last, as it may hold one itself
OWED = "owed"  # a text no walk showed and no hand gave a reason: the tests refuse a list that holds one
REASONS = {  # why no walk shows a text, each beside the test that holds its words
    "guard": "a slip the call mends first, or one that only a file changed by a hand can hold",
    "race": "two programs that write in the same moment",
    "time": "a wait longer than a walk may take",
    "older": "a frame or a record of an older release",
    "host": "an answer the host does not give in a terminal",
    "root": "a file only the computer's administrator can make",
    "kept": "written in a file of the tool's or the project's, and drawn nowhere",
    "unoffered": "a lens the picker does not offer",
    "large": "a frame file at its size limit, which no plan of a walk comes near",
}


def texts() -> list:
    """Each text as (its heading, its name, its pattern in a screen's flat text, whether it must be named)."""
    names = {template: name for name, template, *_, band in journey.sentences() if not band}
    under = {names.get(said): heading for heading, all_said in words.TOLD for said in all_said}
    return [
        (words.PAGE[2] if band else under[name], name, _pattern(run.flat(template)), only_named)
        for name, template, _, only_named, band in journey.sentences()
    ]


def _pattern(text: str) -> "re.Pattern":
    """A text as it stands on a screen, whole words alone, each slot inside it holding whatever no dot divides. One at
    either end says nothing of the text, and is left out, as is the tool's name before it. A digit may stand right
    before it, as in «1.3k»."""
    fixed = journey.SLOT.split(LEAD.sub("", text))
    while len(fixed) > 1 and not fixed[0].strip():
        fixed.pop(0)
    while len(fixed) > 1 and not fixed[-1].strip():
        fixed.pop()
    first, last = fixed[0][:1], fixed[-1][-1:]
    held = rf"(?:(?! · ).){{0,{LONG}}}?".join(map(re.escape, fixed)).replace("`", "`?")  # a code span is drawn bare
    return re.compile((r"(?<![^\W\d])" if first.isalnum() else "") + held + (r"(?!\w)" if last.isalnum() else ""), re.I)


def seen(name: str) -> tuple:
    """The names of the texts one walk showed on a screen, and of those it told Claude, one its cases name among them
    only where it stands there."""
    kept = run.SCREENS / name
    named = {each for case in run.walk_of(name)["cases"] for each in case.get("shows", ())}
    screens = {part for file in sorted(kept.glob("*.ansi")) for part in run.parts(file.read_text("utf-8"))}
    told = {run.flat((kept / "told.txt").read_text("utf-8"))} if (kept / "told.txt").exists() else set()
    held = [(name, pattern) for _, name, pattern, only_named in texts() if not only_named or name in named]
    return tuple({name for name, pattern in held if any(map(pattern.search, part))} for part in (screens, told))


def listed() -> dict:
    """The list as it is kept: by a text's name, how it is seen, `screen`, `claude` or `none`, and where or why."""
    rows = [line for line in LIST.read_text("utf-8").splitlines() if line and not line.startswith("#")]
    return {name: (how, where) for how, where, name in (row.split(SEP, 2) for row in rows)}


def written(found: dict) -> str:
    """The list from what each walk showed and told: the walk it named before where that still holds, else the first,
    and the reason a hand gave where none does."""
    kept, rows = listed() if LIST.exists() else {}, []
    for name in dict.fromkeys(name for _, name, *_ in texts()):
        before = kept.get(name, ("none", OWED))
        for n, how in enumerate(("screen", "claude")):
            walks = [walk for walk in sorted(found) if name in found[walk][n]]
            if walks:
                rows.append((how, before[1] if before[1] in walks else walks[0], name))
                break
        else:
            rows.append(("none", before[1] if before[0] == "none" else OWED, name))
    head = [
        "# Each text of docs/told.md with the live walk that shows it on a screen or tells it to Claude, or why none",
        "# does and the test that holds its words. Made by `python3 tests/live/texts.py --write` after a whole run.",
        *(f"# {key}: {said}" for key, said in REASONS.items()),
    ]
    return "\n".join([*head, *map(SEP.join, rows)]) + "\n"


def main(argv: list) -> int:
    found = {name: seen(name) for name in run.names()}
    if argv == ["--write"]:
        LIST.write_text(written(found), "utf-8")
        owed = [name for name, (_, where) in listed().items() if where == OWED]
        print("\n".join([f"owed: {len(owed)}", *owed]))
        return 1 if owed else 0
    screen, claude = (set().union(*(each[n] for each in found.values())) for n in (0, 1))
    heading = None
    for under, name, _, only_named in texts():
        if name not in screen and (name in claude) == (argv == ["told"]):
            if under != heading:
                print(f"\n# {under}")
                heading = under
            print(f"{name}{' (to be named)' if only_named else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
