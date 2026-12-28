"""A plan opens in the picker however long its rows are: no task, row, step or question goes back for its length, and
each is kept, approved, reviewed and told in the very words it came in, with nothing cut. How the picker draws one,
and how its pages are turned, is in tests/node/ok-alone.spec.ts."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import asked, ends, states, told
from scene import Scene, by_command, declared, entry, lay, on_item
from test_elsewhere import approve_all

from frameloop import claims, ledger, machine, proposal

LENGTHS = (101, 700, 5000)


def long(head: str, length: int, end: str = ".") -> str:
    """Words that begin with `head`, of that many characters, no two of them alike."""
    said = head
    n = 0
    while len(said) < length:
        n += 1
        said += f" and part {n} of it"
    return said[: length - len(end)].rstrip() + end


def plan(length: int) -> tuple:
    """A plan of one task, one step and three rows, each of them that long: a row reviewed, one asked of the person and
    a command's. Its draft, and the words of each by its id."""
    said = {
        "T1": long("Notes keep their order", length),
        "R1": long("A new note goes after the last one", length),
        "Q1": long("The newest note stands last", length),
        "ASK": long("Do you want the newest note last", length, "?"),
        "C1": long("The order holds as it is checked", length),
        "STEP": long("The list keeps the order notes came in", length),
    }
    rests = [on_item("T1")]
    items = [
        declared("T1", said["T1"]),
        entry("R1", said["R1"], rests=rests),
        entry("Q1", said["Q1"], {"how": "person", "words": said["ASK"]}, rests, role="interpretation"),
        entry("C1", said["C1"], by_command("Run it.", "true"), rests),
    ]
    return lay(items, [(said["STEP"], ["R1", "Q1", "C1"])]), said


class RowsOfAnyLengthTests(unittest.TestCase):
    def test_a_plan_is_kept_at_its_first_send_with_every_word_of_it(self):
        for length in LENGTHS:
            with self.subTest(length=length):
                scene = Scene(self)
                held, said = plan(length)
                kept = scene.propose(held)
                self.assertEqual((kept["faults"], kept["id"] is not None), ([], True), kept)
                _, shown = scene.by_hand("show", kept["id"])
                drawn = json.dumps(shown["proposal"], ensure_ascii=False)
                for name, words in said.items():
                    self.assertIn(words, drawn, name)

    def test_approved_it_is_reviewed_by_its_own_words_and_told_whole(self):
        for length in LENGTHS:
            with self.subTest(length=length):
                scene = Scene(self)
                scene.write("list.py", "notes = []\n")
                held, said = plan(length)
                answer = approve_all(scene, held)
                self.assertIn(said["T1"], answer["said"])
                text = (scene.project / ".frame" / "frame.json").read_text("utf-8")
                self.assertIsNone(claims.contract_fault(text.encode("utf-8")))  # sound for every client that reads it
                machine.set_switch(scene.where, True)
                scene.hook("UserPromptSubmit", prompt="On.")
                scene.fakes(claude={"reviews": [told(("no", "It goes first."), ("yes", "It stands last."))]})
                scene.declare("", said["STEP"])
                scene.write("list.py", "notes = []\nnotes.insert(0, 'new')\n")
                scene.done(said["STEP"])
                _, person = ends(scene)
                self.assertEqual(asked(scene), [[said["R1"], said["Q1"]]])
                for words in (said["T1"], said["R1"]):
                    self.assertIn(words, person)  # the row that did not pass, and its task, with nothing cut
                self.assertEqual(states(scene)[said["T1"]], "open")

    def test_the_words_of_a_draft_with_no_steps_are_its_title_whole(self):
        scene = Scene(self)
        held, said = plan(700)
        title = long("Everything the notes need", 700)
        kept = scene.propose({**held, "title": title, "order": None})
        self.assertEqual(kept["faults"], [])
        order = proposal.read(scene.where, kept["id"])[0]["ledger"]["order"]
        self.assertEqual([step["words"] for step in order], [ledger.title_step(title)])

    def test_what_bounds_a_plan_is_the_size_of_the_whole(self):
        scene = Scene(self)
        held, _ = plan(proposal.PROPOSAL_BYTES)
        kept = scene.propose(held)
        self.assertEqual((kept["id"], len(kept["faults"])), (None, 1))


if __name__ == "__main__":
    unittest.main()
