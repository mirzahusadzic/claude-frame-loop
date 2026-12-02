"""Every frame the tool sends Gadfly, gathered for the schema test and for scripts/with_gadfly.py.

The frames are the ones the stand-in Gadfly was given: a plan's parts and its task, each read in one turn with the
claim reversed.
This module imports the pin first, so both its test and its child process call only the stand-ins.
"""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import sys
import unittest
from pathlib import Path

import test_judged


def sent(scene):
    return [(call["argv"][0], call["frame"]) for call in scene.calls("gadfly") if call["frame"]]


def every_frame(test):
    """Every command and frame the tool sends the stand-in, as a plan's done makes them."""
    scene, handle = test_judged.tasked(test)
    test_judged.done_turn(scene, handle)
    return sent(scene)


def write(folder):
    """Write every frame as JSON in `folder`, and return the paths, one frame a file."""
    test = unittest.TestCase()
    try:
        frames = every_frame(test)
    finally:
        test.doCleanups()
    found = []
    for number, (_, frame) in enumerate(frames, 1):
        path = Path(folder) / f"{number:02d}.json"
        path.write_text(json.dumps(frame, indent=2) + "\n", "utf-8")
        found.append(path)
    return found


def main(argv):
    if len(argv) != 1:
        print("usage: python3 tests/frames.py <folder>")
        return 2
    print(len(write(argv[0])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
