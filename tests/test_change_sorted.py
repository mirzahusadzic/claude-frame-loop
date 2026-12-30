"""A change the person makes to a plan that waits is sorted as their request was: the picker is given the plan's own
request with the sieve under it, word for word as the first call for it was answered, to send beside their words. A
proposal no sieve sorted, as a close or a changed check, is given none."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene, declared, entry, lay, on_item
from test_amend import amending
from test_judged import tasked
from test_plans import PA, PB, approve
from test_settled_by_you import silent

from frameloop import words

SORTS, SORTED = "The list sorts notes by date.", "Notes are sorted."


class ChangeSortedTests(unittest.TestCase):
    def sieve(self, scene, said) -> str:
        self.assertIsNotNone(said["id"], said)
        return scene.by_hand("show", said["id"])[1]["sieve"]

    def plan(self, asked, reason=None) -> dict:
        rows = [declared("T1", PA), entry("S1", SORTS, rests=[on_item("T1")])]
        return lay(rows, [(SORTED, ["S1"])], reason=reason, asked=asked)

    def test_a_plan_is_shown_with_its_request_and_the_sieve_as_its_first_call_gave_them(self):
        scene = Scene(self)
        asked = f"{PA}\n{PB}"
        scene.sent(asked)
        first = scene.by_hand("propose", str(scene.drafted({"title": "Notes", "asked": asked})))[1]
        self.assertEqual(first["lay"], words.lay_out(asked))
        self.assertEqual(self.sieve(scene, scene.propose(self.plan(asked))), first["lay"])

    def test_one_brought_back_is_sorted_on_what_was_approved_and_on_what_was_sent_since(self):
        scene, asks = Scene(self), "What does the list show?"
        approve(scene, self.plan(PA), "0,1")
        again = self.plan(PA, {"words": "Sort by name.", "about": PA})
        self.assertEqual(self.sieve(scene, scene.propose(again)), words.lay_out(words.brought_back(PA, [PA], "", "")))
        scene.sent(asks, again=True)
        sent = {"n": 1, "sent": [{"said": asks, "on": "", "n": 1}], "approved": {}}
        first = scene.propose({**again, "since": sent, "laid": []})
        self.assertEqual(first["lay"], words.lay_out(words.brought_back(PA, [PA], "", asks)))
        kept = scene.propose({**again, "since": sent, "laid": [first["laid"]]})
        self.assertEqual(self.sieve(scene, kept), first["lay"])

    def test_a_close_and_a_changed_check_have_none(self):
        scene = Scene(self)
        approve(scene, self.plan(PA), "0,1")
        close = scene.propose({"title": "Close", "reason": {"words": "No longer wanted.", "about": PA}})
        self.assertEqual(self.sieve(scene, close), "")
        scene, _ = tasked(self)
        code, said = amending(scene)
        self.assertEqual(code, 0, said)
        self.assertEqual(self.sieve(scene, said), "")

    def test_a_question_about_a_step_has_none(self):
        scene, *_ = silent(self)
        ident = scene.by_hand("line", scene.session)[1]["asks"]
        self.assertEqual(self.sieve(scene, {"id": ident}), "")

    def test_a_plan_no_message_asked_for_comes_with_the_sieve_alone(self):
        scene = Scene(self)
        given = self.sieve(scene, scene.propose(self.plan("")))
        self.assertEqual(f"{words.NO_REQUEST}\n\n{given}", words.lay_out(""))  # less the line that none asks for it


if __name__ == "__main__":
    unittest.main()
