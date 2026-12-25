"""Each open session is told the handles of the steps a plan brought and of those still to do beside it, whichever
session approved it: once, at its next prompt, and never where its own start told them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from desk import FIRST, SECOND, Desk
from reviewed import KEEPS
from scene import by_command, declared, entry, lay, on_item, texts

from frameloop import ledger, proposal, words

THIRD = "s1-third"
WANTED, PRINTS = "Notes can be printed.", "A page of notes goes to the printer."


class HandlesToldTests(unittest.TestCase):
    def setUp(self):
        self.desk = Desk(self)

    def approved(self, session):
        """A plan of one more step approved in the session's picker."""
        scene = self.desk.by(session)
        items = [
            declared("P1", WANTED),
            entry("P2", "One page prints.", by_command("Run it.", "true"), [on_item("P1")]),
        ]
        plan = ledger.proposal_of(lay(items, [(PRINTS, ["P2"])]))
        ident, path = proposal.keep(scene.where, plan)
        scene.ticked(ident, range(len(plan["items"])), proposal.shown(path.read_bytes()))

    def told(self, session) -> bool:
        """Whether the session's next prompt tells it the new step's handle, with a step's still to do, or none."""
        said = "\n".join(texts(self.desk.prompt(session)))
        self.assertEqual([PRINTS in said, KEEPS in said], [words.HANDLES_PIECES in said] * 2)
        return PRINTS in said

    def test_each_open_session_is_told_a_new_step_once_whoever_approved_its_plan(self):
        self.approved(FIRST)
        self.assertEqual([self.told(FIRST), self.told(SECOND)], [True, True])
        self.assertEqual([self.told(FIRST), self.told(SECOND)], [False, False])

    def test_a_session_open_with_no_prompt_yet_is_told_at_its_first(self):
        self.desk.by(THIRD).hook("SessionStart", source="startup")
        self.approved(FIRST)
        self.assertTrue(self.told(FIRST))
        self.assertEqual([self.told(THIRD), self.told(THIRD)], [True, False])

    def test_a_session_begun_after_the_approval_is_told_by_its_start_alone(self):
        self.approved(FIRST)
        self.assertTrue(self.told(FIRST))
        begun = "\n".join(texts(self.desk.by(THIRD).hook("SessionStart", source="startup")))
        self.assertIn(PRINTS, begun)
        self.assertFalse(self.told(THIRD))

    def test_a_session_started_again_after_the_approval_is_told_by_that_start_alone(self):
        self.approved(FIRST)
        self.assertTrue(self.told(FIRST))
        begun = "\n".join(texts(self.desk.by(SECOND).hook("SessionStart", source="compact")))
        self.assertIn(PRINTS, begun)
        self.assertFalse(self.told(SECOND))


if __name__ == "__main__":
    unittest.main()
