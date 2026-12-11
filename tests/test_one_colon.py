"""No line the tool prints holds more than one colon: every sentence of `words.py` and every word of the band, as
`docs/told.md` sets them out, line by line. A colon inside a code span, inside «quoted words» or in a slot's name is
the text's own, never the tool's. The prompts to the writer and the reader stand apart: they are for a model, and a
change to them asks every kept account and reading again."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import importlib.util
import re
import unittest
from pathlib import Path

from frameloop import claims, words

ROOT = Path(__file__).resolve().parent.parent
MODELS = "To the models the tool asks, never to a session or the person"  # the writer's and reader's prompts


def told():
    spec = importlib.util.spec_from_file_location("told", ROOT / "scripts" / "told.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def colons(line: str) -> int:
    """The tool's own colons in a line: none inside a code span, «quoted words» or a {slot}."""
    bare = re.sub(r"`[^`]*`", "", line)
    bare = re.sub(r"«[^»]*»", "", bare)
    bare = re.sub(r"\{[^{}]*\}", "", bare)
    return bare.count(":")


def lines():
    """Each line the tool can print, but the models' prompts, with where it is told."""
    for heading, said in words.TOLD:
        if heading == MODELS:
            continue
        for sentence in said:
            for line in str(sentence).splitlines():
                yield heading, line
    for text in told().band():
        for line in text.splitlines():
            yield "the band", line


class OneColonTests(unittest.TestCase):
    def test_no_line_the_tool_prints_holds_more_than_one_colon(self):
        many = [f"{where}: {line}" for where, line in lines() if colons(line) > 1]
        self.assertEqual(many, [], "\n".join(many))

    def test_a_fault_puts_its_one_colon_after_the_tools_name(self):
        self.assertEqual(words.FAULT.format(thing="look", reason="refused"), "frame-loop: look · refused")
        for fault in words.FAULTS:
            with self.subTest(fault=fault):
                self.assertTrue(fault.startswith("frame-loop: "), fault)
                self.assertEqual(colons(fault), 1, fault)

    def test_what_the_tool_writes_into_a_frame_takes_the_frames_own_form(self):
        for ground in (words.RISK_TAKEN, words.RECOIL_DISMISSED.format(words="The lines already say it.")):
            with self.subTest(ground=ground):
                self.assertTrue(claims.shows(ground), ground)  # no middle dot: it would forge a piece of a line

    def test_what_fills_a_why_holds_no_colon_of_its_own(self):
        for why in (words.SAID, words.DATA, *words.WHO.values(), *words.FOUND.values()):
            with self.subTest(why=why):
                self.assertEqual(colons(why), 0, why)


if __name__ == "__main__":
    unittest.main()
