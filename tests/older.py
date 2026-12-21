"""What a release before the one review left in the machine folder, written as its hooks wrote it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json

from frameloop import machine, watch


def reading(where, claim, step, tree=None, sides=None, outcome="rests", plan=""):
    """A reading kept by the check of before: a row's digest, its step's, the tree it read, the address it read it at
    and its outcome, with a name of its evidence, which nothing here opens any more. The joined plan's lie in the flat
    file, each other plan's in one of its own."""
    row = {
        "claim": claim,
        "step": step,
        "predicts": "fulfilled",
        "tree": tree,
        "sides": sides or {},
        "outcome": outcome,
        "trials": ["baseline yes"],
        "runs": f"runs/{'a' * 32}/runs",
        "records": "b" * 64,
    }
    name = f"{machine.READINGS_DIR}/{machine.plan_folder(plan)}.jsonl" if plan else machine.READINGS

    def write():
        path = where / name
        before = path.read_text("utf-8") if path.exists() else ""
        machine.write_whole(path, before + json.dumps(row, sort_keys=True) + "\n")

    watch.kept(where, (name,), write)
