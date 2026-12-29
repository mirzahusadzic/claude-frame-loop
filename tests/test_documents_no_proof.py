"""A command that holds on documents alone is no proof that a task passed, whatever settled work stands beside them: a
risk the person took, or a row they closed. Code that passed for the task is its proof as ever."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import ends, states
from scene import Scene, by_command, declared, entry, lay, on_item
from test_closed_row import closed
from test_elsewhere import approve_all

from frameloop import hooks, machine, words

ONE, TWO = "The guide tells how notes are sorted.", "The guide tells how notes are found."
PAGE, CODE = "The guide says how the list sorts.", "The list sorts its notes in code."
SORTED = "Each note stands by its day."
RISK = "An old browser may show the guide without its table."


def pages(test, *more, command="true", shows=("T1",), on=True, reviews="yes"):
    """A plan of two tasks and one step of a page that serves both, its command resting on the tasks of `shows`, with
    the items and steps of `more`; approved, its page and its code written and each step done. What the person read."""
    scene = Scene(test)
    scene.write("list.py", "notes = []\n")
    both, mine = [on_item("T1"), on_item("T2")], [on_item(each) for each in shows]
    items = [
        declared("T1", ONE),
        declared("T2", TWO),
        entry("R1", "The guide names both orders.", rests=both),
        entry("C1", "The guide has its heading.", by_command("Run it.", command), mine),
        *(item for item, _ in more),
    ]
    approve_all(scene, lay(items, [(PAGE, ["R1", "C1"]), *((said, [item["id"]]) for item, said in more)]))
    machine.set_switch(scene.where, on)
    scene.fakes(claude={"reviews": [reviews]})
    scene.hook("UserPromptSubmit", prompt="Made up.")
    for said, path, text in ((PAGE, "guide.md", "# Guide\n"), (CODE, "list.py", "notes = sorted([])\n")):
        if said == PAGE or any(said == each for _, each in more):
            scene.declare("", said)
            scene.write(path, text)
            scene.done(said)
    return scene, " ".join(ends(scene)[1].split())


def risk(*tasks):
    return entry("K1", RISK, None, [on_item(each) for each in tasks], "unknown"), "The risk is taken."


def tasks(scene):
    stands = states(scene)
    return stands[ONE], stands[TWO]


class SettledBesideTests(unittest.TestCase):
    """What the person settled beside documents gives their task no stronger word."""

    def test_a_risk_taken_does_not_have_documents_read_passed(self):
        for shows, risks in ((("T1",), ("T1",)), (("T1",), ("T2",)), (("T1", "T2"), ("T1", "T2"))):
            with self.subTest(shows=shows, risks=risks):
                scene, block = pages(self, risk(*risks), shows=shows)
                self.assertEqual(tasks(scene), ("documents", "documents"))
                self.assertIn("2 of 2 tasks of documents alone", block)
                self.assertNotIn(words.FULFILLED, block)
                self.assertEqual(len(hooks.finished(hooks.see(scene.project))), 1)  # its plan ends as it did

    def test_nor_does_a_row_of_code_they_closed(self):
        scene, _ = pages(self, (entry("R2", SORTED, rests=[on_item("T1")]), CODE), reviews="no")
        self.assertEqual(tasks(scene)[0], "open")
        closed(scene, {"words": "The order is fine as it is.", "about": [SORTED]})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertEqual(tasks(scene), ("documents", "documents"))

    def test_with_the_check_off_they_read_as_documents_too(self):
        scene, block = pages(self, risk("T1"), on=False)
        self.assertEqual(tasks(scene), ("documents", "documents"))
        self.assertNotIn(words.STATE_SKIPPED, block)  # no switch has a document read


class ProofTests(unittest.TestCase):
    """What stood before stands: a failed command keeps the task open, and code that passed is its proof."""

    def test_a_command_that_fails_on_documents_keeps_their_task_open(self):
        scene, _ = pages(self, risk("T1"), command="false")
        self.assertEqual(tasks(scene)[0], "open")

    def test_code_beside_them_that_passed_is_proof_of_its_own_task_alone(self):
        for check in (None, by_command("Run it.", "true")):
            with self.subTest(check=check):
                given = {} if check is None else {"check": check}
                scene, _ = pages(self, (entry("R2", SORTED, rests=[on_item("T1")], **given), CODE))
                self.assertEqual(tasks(scene), ("fulfilled", "documents"))


if __name__ == "__main__":
    unittest.main()
