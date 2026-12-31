"""Shows each review kept for a project, for a maintainer.

    python3 scripts/reviews.py <project folder>

Each review, the oldest first, starts with its step's words, who answered it and what it took, or why there is none.
Each of its rows then follows with the review's answer, the row's words and the one sentence the review gives, and
each lens it asked with what that found. The rows its own change did not show follow, as the plan's other steps show
them. What was asked once as a plan ended, what its work added beyond what its person approved, stands among them with
each addition and what was not reviewed. The attempts of the reviewers asked once per step come last, each with the
version it saw. It calls no model and writes nothing.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from frameloop import host, machine, once, review, words, work  # noqa: E402  (after the source root is on the path)


def main(argv: list) -> int:
    if len(argv) != 1 or not argv[0].strip():
        print(words.REVIEWS_USAGE)
        return 2
    try:
        project = work.root(argv[0])
    except work.GitMissing:
        print(words.NO_GIT)
        return 1
    if project is None:
        print(words.NOT_GIT)
        return 1
    where = machine.folder(project)
    paths = [] if machine.held_by(project) else sorted((where / machine.REVIEWS).rglob("*.json"), key=_when)
    found = [held for held in (machine.read_json(where, path) for path in paths) if held]
    asked = [] if machine.held_by(project) else (machine.read_json(where, where / once.FILE) or {}).get("attempts", [])
    if not (found or asked):
        print(words.REVIEWS_NONE.format(project=project))
        return 0
    for held in found:
        print(words.reviews_head(held))
        for row in held["rows"]:
            print(words.reviews_row(row)) if "verdict" in row else None
        looked = review.lenses(held), review.held_back(held)
        for line in words.reviews_added(held) if "added" in held else words.reviews_lenses(*looked):
            print(line)
        wider = held.get("wider") or {}
        if wider.get("tries"):  # what its own change did not show, looked for in the plan's other steps
            print(words.reviews_head({**wider, "step": held["step"]}, words.REVIEWERS["beside"]))
        for row in wider.get("rows", ()):
            print(words.reviews_row(row)) if "verdict" in row else None
    for attempt in (each for each in asked if each["once"]):
        print(words.once_head(attempt))
        for line in words.reviews_lenses([(name, once.said(attempt, name)) for name in attempt["lenses"]]):
            print(line)
    return 0


def _when(path: Path) -> tuple:
    return path.stat().st_mtime_ns, path.name


if __name__ == "__main__":
    host.utf8(sys.stdout)
    sys.exit(main(sys.argv[1:]))
