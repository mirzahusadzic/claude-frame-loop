"""The records' format and its root: a change to the shape of the watch or of a session's file raises
`machine.FORMAT`, and a later format keeps its records under a root of its own, so no two formats share a machine
folder. The shape of a released format, pinned here, is never edited: a new format pins its own beside it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, entry, lay

from frameloop import machine, watch

# Keys that are data, not form, each value of one shape: entry numbers, file names, call ids and places.
MAPS = (".chain", ".files", ".content", ".calls", ".kept.sets", ".chain.*.sets", ".chain.*.wrote")
# A place's set holds the frame's own rows, which keep the frame's form and not the watch's.
OPAQUE = (".kept.sets.*", ".chain.*.sets.*")
KINDS = {dict: "object", list: "list", str: "str", bool: "bool", int: "int", float: "float", type(None): "null"}


def shape(value, path: str = "") -> set:
    """Each path of a record, with the kind of what stands there."""
    found = {f"{path}:{KINDS[type(value)]}"}
    if isinstance(value, dict) and path not in OPAQUE:
        for key, each in value.items():
            found |= shape(each, f"{path}.*" if path in MAPS else f"{path}.{key}")
    if isinstance(value, list):
        for each in value:
            found |= shape(each, f"{path}[]")
    return found


def kept(test) -> dict:
    """The shapes of the watch and of a session's file through a session's events: its start, the person's approval,
    switch and filter trust, a call out with the band's look during it, a prompt that takes the look, a turn's end."""
    scene = Scene(test)
    scene.write("README.md", "Notes.\n")
    scene.commit()
    scene.hook("SessionStart")
    scene.picked(lay([entry("A1", "The list is shown.")], [("The list works.", ["A1"])]), "--ticked", "0")
    scene.by_hand("switch", "on")
    scene.by_hand("filters", "on")
    seen = {"watch": set(), "session": set()}

    def read() -> None:
        seen["watch"] |= shape(json.loads((scene.where / watch.WATCH).read_text("utf-8")))
        seen["session"] |= shape(json.loads(machine._session_file(scene.session).read_text("utf-8")))

    call = {"tool_name": "Bash", "tool_use_id": "call-1", "tool_input": {"command": "true"}}
    scene.hook("PreToolUse", **call)
    read()
    word = json.dumps(machine.copies(scene.where))
    scene.by_hand("look", "--session", scene.session, "--waiting", "1", given=word)
    read()
    scene.hook("PostToolUse", tool_response={}, **call)
    scene.hook("UserPromptSubmit", prompt="Go on.")
    scene.hook("Stop", stop_hook_active=False)
    read()
    return {name: sorted(found) for name, found in seen.items()}


# Each released format's shapes, never edited: a later format pins its own beside them.
SHAPES = {
    1: {
        "watch": [
            ".boundary:int",
            ".calls.*.at:float",
            ".calls.*.found:list",
            ".calls.*.found[]:list",
            ".calls.*.found[][]:str",
            ".calls.*.session:str",
            ".calls.*.tool:str",
            ".calls.*:object",
            ".calls:object",
            ".chain.*.at:float",
            ".chain.*.by:str",
            ".chain.*.call:str",
            ".chain.*.during:list",
            ".chain.*.during[]:str",
            ".chain.*.event:str",
            ".chain.*.filters:str",
            ".chain.*.journal-digest:str",
            ".chain.*.journal:str",
            ".chain.*.look:bool",
            ".chain.*.n:int",
            ".chain.*.prev:str",
            ".chain.*.row:str",
            ".chain.*.rows:list",
            ".chain.*.rows[]:str",
            ".chain.*.session:str",
            ".chain.*.sets.*:object",
            ".chain.*.sets:object",
            ".chain.*.state:str",
            ".chain.*.switch:null",
            ".chain.*.switch:str",
            ".chain.*.ticked:list",
            ".chain.*.ticked[]:str",
            ".chain.*.took:list",
            ".chain.*.took[]:int",
            ".chain.*.waiting.ids:list",
            ".chain.*.waiting.ids[]:str",
            ".chain.*.waiting.session:str",
            ".chain.*.waiting:object",
            ".chain.*.word:str",
            ".chain.*.wrote.*:str",
            ".chain.*.wrote:object",
            ".chain.*:object",
            ".chain:object",
            ".content.*:str",
            ".content:object",
            ".files.*:str",
            ".files:object",
            ".kept.filters:str",
            ".kept.sets.*:object",
            ".kept.sets:object",
            ".kept.switch:str",
            ".kept.ticks:list",
            ".kept.ticks[]:str",
            ".kept.upto:int",
            ".kept:object",
            ".rows:list",
            ".rows[]:str",
            ":object",
        ],
        "session": [
            ".projects:list",
            ".projects[]:str",
            ".started:str",
            ":object",
        ],
    },
}


class FormatTests(unittest.TestCase):
    def test_format_one_keeps_the_root_it_was_released_under_and_a_later_one_its_own(self):
        self.assertEqual(machine.root_of(1), (".frame", "loop", "claude"))
        self.assertEqual(machine.root_of(2), (".frame", "loop", "claude-2"))
        self.assertEqual(machine.MACHINE, machine.root_of(machine.FORMAT))

    def test_the_watch_and_a_sessions_file_keep_the_shape_their_format_pins(self):
        self.assertIn(machine.FORMAT, SHAPES, "a new format pins its shapes in SHAPES")
        found = kept(self)
        for name, pinned in SHAPES[machine.FORMAT].items():
            with self.subTest(record=name):
                self.assertEqual(found[name], pinned, "a shape changed with the format: raise machine.FORMAT")


if __name__ == "__main__":
    unittest.main()
