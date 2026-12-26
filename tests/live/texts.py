"""Which of the tool's own texts the live run showed on a screen, and which it told Claude, by their names in
docs/told.md.

    python3 tests/live/texts.py         each text the last run neither showed nor told, under its heading
    python3 tests/live/texts.py told    each one it told Claude and showed on no screen

A text is one of frameloop/words.py, by its constant's name, or a fixed word of the band, by itself. One with hardly a
letter of its own, as «k», counts only where a case names it under `shows`.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import journey  # noqa: E402
import pinned_home  # noqa: E402, F401  (before the tool's own modules: the pin)

sys.path.insert(0, str(HERE))
import run  # noqa: E402  (tests/live/run.py, not the suite's)

from frameloop import words  # noqa: E402

LONG = 400  # a slot of a text holds no more than this of a screen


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
    either end says nothing of the text, and is left out."""
    fixed = journey.SLOT.split(text)
    while len(fixed) > 1 and not fixed[0].strip():
        fixed.pop(0)
    while len(fixed) > 1 and not fixed[-1].strip():
        fixed.pop()
    first, last = fixed[0][:1], fixed[-1][-1:]
    held = rf"(?:(?! · ).){{0,{LONG}}}?".join(map(re.escape, fixed))
    return re.compile((r"(?<!\w)" if first.isalnum() else "") + held + (r"(?!\w)" if last.isalnum() else ""), re.I)


def seen(name: str) -> tuple:
    """The names of the texts one walk showed on a screen, with those its cases name, and of those it told Claude."""
    kept = run.SCREENS / name
    shown = {each for case in run.walk_of(name)["cases"] for each in case.get("shows", ())}
    screens = {part for file in sorted(kept.glob("*.ansi")) for part in run.parts(file.read_text("utf-8"))}
    told = {run.flat((kept / "told.txt").read_text("utf-8"))} if (kept / "told.txt").exists() else set()
    named = [(name, pattern) for _, name, pattern, only_named in texts() if not only_named]
    return (
        shown | {name for name, pattern in named if any(map(pattern.search, screens))},
        {name for name, pattern in named if any(map(pattern.search, told))},
    )


def main(argv: list) -> int:
    if argv[:1] == ["--json"]:
        found = {name: dict(zip(("screen", "claude"), map(sorted, seen(name)))) for name in argv[1:]}
        print(json.dumps(found, ensure_ascii=False))
        return 0
    both = [seen(name) for name in run.names()]
    screen, claude = (set().union(*(each[n] for each in both)) for n in (0, 1))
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
