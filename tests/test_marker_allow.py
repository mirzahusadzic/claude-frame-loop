"""The host's permission prompt for a shell call: frame-loop answers it for its own marker line, exactly one and nothing
else, and gives no answer to any other call, so the host asks as it always did."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import itertools
import unittest

from scene import Scene

COUNTER = itertools.count()


def decision(scene, command, tool="Bash"):
    """What the hook before a call answers of the host's permission prompt: "allow", or None for no answer."""
    out = scene.hook("PreToolUse", tool_name=tool, tool_use_id=f"call-{next(COUNTER)}", tool_input={"command": command})
    return (out.get("hookSpecificOutput") or {}).get("permissionDecision")


PLAIN = (
    ": frame-loop carries d0fe23",
    ": frame-loop done d0fe23",
    ": frame-loop carries The clock tells UTC time on request.",
    ": frame-loop done The suite proves the UTC flag works.",
    ": frame-loop carries d0fe23\n",  # the one line, ended
    ": frame-loop needs 0aa128 d0fe23 src/notes.js:3-5, 9 a.py:2",
    ": frame-loop needs 0aa128 d0fe23 notes.js:3\n: frame-loop carries d0fe23",
)
HOSTILE_TAILS = (
    "; rm notes.txt",
    " && touch x",
    " || touch x",
    " | tee x",
    "\ntouch x",
    "$(touch x)",
    " $(touch x)",
    "`touch x`",
    " > x",
    " < x",
    " >> x",
    " <<EOF\nx\nEOF",
    "\\",
    " \\\ntouch x",
    "\x00",
    "\x1b[2J",
    "\r",
    "\t",
    " $HOME",
    " ${PATH}",
    " 'quoted'",
    ' "quoted"',
    " # a comment",
    " *",
    " ~",
    " (x)",
    " &",
    " !x",
)


class AllowTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        self.scene.hook("SessionStart", source="startup")

    def test_the_markers_the_tool_asks_for_are_allowed(self):
        for command in PLAIN:
            with self.subTest(command=command):
                self.assertEqual(decision(self.scene, command), "allow")

    def test_a_marker_with_anything_more_gets_no_answer(self):
        for base, tail in itertools.product(
            (": frame-loop carries d0fe23", ": frame-loop done The clock", ": frame-loop needs 0aa128 d0fe23 a/b.js:3"),
            HOSTILE_TAILS,
        ):
            with self.subTest(command=base + tail):
                self.assertIsNone(decision(self.scene, base + tail))
        for inside in (";", "&&", "|", "$(x)", "`x`", ">", "<", "$X", "'", '"', "\\", "\x00", "\n"):
            command = f": frame-loop carries d0fe{inside}23"  # in the handle or the words themselves
            with self.subTest(command=command):
                self.assertIsNone(decision(self.scene, command))

    def test_every_other_call_gets_no_answer(self):
        short = ": frame-loop needs 0aa128 d0fe23", ": frame-loop needs it d0fe23 a.js:3"  # no line named, no addition
        for command in ("ls", ": frame-loop", ": frame-loop carries", "  : frame-loop carries d0fe23", "true", *short):
            with self.subTest(command=command):
                self.assertIsNone(decision(self.scene, command))
        self.assertIsNone(decision(self.scene, ": frame-loop carries d0fe23", tool="Write"))


if __name__ == "__main__":
    unittest.main()
