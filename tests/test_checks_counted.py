"""The block counts all that held as checks, by one word: the commands of the steps, the path rules and the contracts
between steps, as the picker sets them out under Checks. One that did not hold keeps its own row, and the count says of
how many."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import FINDS, KEEPS, RULE, ends, planned, work
from scene import Scene, entry, lay

from frameloop import machine


def held(shown) -> list:
    """The block's rows of what held, each as its words after the state."""
    return [line.split("held", 1)[1].strip() for line in shown.splitlines() if line.strip().startswith("✓ held")]


class CountTests(unittest.TestCase):
    def test_a_path_rule_and_a_command_that_held_are_checks_in_one_count(self):
        scene = planned(self, rule=["README.md"])
        work(scene, KEEPS, "a = 1\n")
        self.assertEqual(held(ends(scene)[1]), ["checks 2 of 2"])

    def test_a_path_rule_alone_is_no_command(self):
        scene = planned(self, rule=["README.md"], command=None)
        work(scene, KEEPS, "a = 1\n")
        self.assertEqual(held(ends(scene)[1]), ["checks 1 of 1"])

    def test_commands_alone_are_checks_too(self):
        scene = planned(self)
        work(scene, KEEPS, "a = 1\n")
        work(scene, FINDS, "b = 1\n")
        self.assertEqual(held(ends(scene)[1]), ["checks 2 of 2"])

    def test_one_that_did_not_hold_is_told_by_itself_and_counted_among_them(self):
        scene = planned(self, rule=["README.md"])
        work(scene, KEEPS, "a = 1\n")
        scene.write("README.md", "Changed.\n")
        shown = ends(scene)[1]
        self.assertEqual(held(shown), ["checks 1 of 2"])
        self.assertIn(RULE, shown)

    def test_a_contract_between_two_steps_is_a_check_too(self):
        pact = {"how": "contract", "words": "Run it.", "command": "true", "provider": KEEPS, "dependents": [FINDS]}
        items = [entry("R", "A note is kept."), entry("S", "A note is found."), entry("K", "The two fit.", pact)]
        scene = Scene(self)
        ident = scene.propose(lay(items, [(KEEPS, ["R"]), (FINDS, ["S"])]))["id"]
        self.assertEqual(scene.approving(ident, "--ticked", "0,1")[0], 0)
        machine.set_switch(scene.where, True)
        scene.fakes(claude={"reviews": ["yes"]})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        work(scene, KEEPS, "a = 1\n")
        self.assertEqual(held(ends(scene)[1]), ["checks 1 of 1"])


if __name__ == "__main__":
    unittest.main()
