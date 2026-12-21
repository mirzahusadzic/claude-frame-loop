"""Laying out keeps an item checked seen beside the commands of every task that says what the software does: a
command shows only what it tests, so a behaviour task never stands on one command alone, and no such item is dropped to
make a task pass. A task no code change shows, as a test, a heading or a document, still takes a command alone."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from pathlib import Path

from scene import Scene, by_command, entry, lay
from test_short_answers import described

from frameloop import words

ASKED = "The list keeps notes in the order they came, and the README tells how."
RULES = Path(__file__).resolve().parent / "propose-rules.txt"  # the rules as the propose tool registers them, whole


def laid(test) -> str:
    """What `propose` answers a title alone, as the band sends it first: the lay prompt and its rules, as the session
    reads them, each run of spaces one."""
    scene = Scene(test)
    scene.hook("UserPromptSubmit", prompt=ASKED)
    said = scene.propose({"title": "Notes", "asked": ASKED, "laid": None})
    test.assertIsNone(said["id"], said)
    return " ".join(f"{said['lay']}\n{said['said']}".split())


class LayReadingTests(unittest.TestCase):
    def test_laying_out_asks_a_seen_item_beside_commands(self):
        told = laid(self)
        self.assertIn("A command shows only what it tests", told)
        self.assertIn(
            "Every task that says what the software does keeps an item checked seen for that behaviour beside its "
            "commands",
            told,
        )

    def test_laying_out_never_drops_a_seen_item_to_pass(self):
        self.assertIn("none is ever dropped to make a task pass", laid(self))

    def test_one_command_no_longer_stands_for_a_task(self):
        told = laid(self)
        self.assertNotIn("the task then passes by the command", told)  # one command no longer settles a behaviour
        self.assertIn("One that no code change shows takes a command as its own check", told)
        self.assertIn("«It has a heading of its own.»", told)  # a heading still takes a command alone
        self.assertIn("Give a document the person asks for a step of its own, checked by a command", told)  # a README
        self.assertIn("Work on documents alone finishes with no review", told)  # section is never read

    def test_an_exact_fact_task_takes_its_command_as_its_own_check(self):
        told = laid(self)
        self.assertIn(  # an exact fact alone takes its command
            "so does a task that is an exact fact alone, as a file's digest or a version string",
            told,
        )

    def test_a_seen_check_needs_no_words_of_its_own(self):
        self.assertIn("none needed for seen", described("words", after="how: {"))
        self.assertIn("A check that is seen needs no words of its own.", laid(self))
        scene = Scene(self)
        item = entry("A1", "The list keeps notes in the order they came.", {"how": "seen"})
        kept = scene.propose(lay([item], [("Notes are kept in order.", ["A1"])], asked=ASKED))
        self.assertEqual(kept["faults"], [])
        [row] = scene.by_hand("show", kept["id"])[1]["proposal"]["items"]
        self.assertEqual(row["ledger"]["parts"][0]["check"], {"how": "seen", "words": item["words"]})  # the row's own

    def test_where_answers_the_rules_for_laying_out(self):
        scene = Scene(self)
        code, said = scene.by_hand("where")
        self.assertEqual(code, 0, said)
        rules = " ".join(said["rules"].split())
        self.assertIn("keeps an item checked seen for that behaviour beside its commands", rules)
        for gone in ("Nothing of this call is kept", "the prompt above", "the next propose call"):
            self.assertNotIn(gone, rules)  # the title-alone answer's own paragraph stays with that answer

    def test_a_title_alone_and_a_fault_still_bring_the_rules(self):
        scene = Scene(self)
        scene.hook("UserPromptSubmit", prompt=ASKED)
        alone = scene.propose({"title": "Notes", "asked": ASKED, "laid": None})
        self.assertEqual((alone["id"], alone["said"]), (None, words.LAY_ANSWER))  # a title alone, as before
        long = "The list keeps every note in the order it came, the oldest first, with the time it was added to it."
        draft = dict(lay([entry("A1", long, by_command("Run it.", "true"))], [("Notes are kept.", ["A1"])]), laid=None)
        faulted = scene.propose(draft)
        self.assertIsNone(faulted["id"])
        self.assertIn(words.LAY_ANSWER, faulted["rules"])  # a fault, as before

    def test_the_registered_rules_stand_whole_in_their_file(self):
        scene = Scene(self)
        said = scene.by_hand("where")[1]
        self.assertEqual(RULES.read_text("utf-8"), said["rules"])  # make it again from `where` after a change of them


if __name__ == "__main__":
    unittest.main()
