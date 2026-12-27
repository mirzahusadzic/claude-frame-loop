"""Whether a plan opens with the lenses' documents ticked, and with which lenses: a new plan as the person set it, one
laid out again as it was approved, and one taken on without the documents; and who may write that setting."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import time
import unittest

from scene import Scene
from test_elsewhere import approved_there, ordered, taken
from test_lens_ticks import draft

from frameloop import lens, machine, proposal, words

SCOPE, PAPERS = lens.SCOPE, lens.DOCUMENTS
SECURITY = lens.OFFERED[0]
FIRST, SECOND = ("Notes can be printed.", "P1"), ("Notes can be sent.", "P2")


class DocumentsTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        self.scene.write("README.md", "Notes.\n")

    def set(self, on, *more):
        return self.scene.by_hand("reviewer", PAPERS, on, *more)

    def opens(self, ident):
        """What is ticked as the picker opens a proposal: the lenses, and whether the documents are."""
        _, said = self.scene.by_hand("show", str(ident))
        on = [each["name"] for each in said["lenses"] if each["on"]]
        return [name for name in on if name != PAPERS], PAPERS in on

    def new(self, said, ident):
        return self.scene.propose(draft(said, f"{said[:-1]} by one press.", ident), current=True)["id"]

    def again(self, said, ident):
        """The plan of that task laid out again, for a row of other words."""
        reason = {"words": "One press is not enough.", "about": said}
        return self.scene.propose(draft(said, f"{said[:-1]} by two presses.", ident, reason), current=True)["id"]

    def approve(self, ident, *names):
        plan, _ = proposal.read(self.scene.where, ident)
        whole = ",".join(map(str, range(len(plan["items"]))))
        code, said = self.scene.approving(ident, "--ticked", whole, "--lenses", ",".join(names))
        self.assertEqual(code, 0, said)

    def closed(self, said):
        """That task closed as it stands, so its plan makes room for a new one."""
        reason = {"words": "Not needed now.", "about": said}
        ident = self.scene.propose({"title": "Close a task", "reason": reason}, current=True)["id"]
        rows = range(len(proposal.read(self.scene.where, ident)[0]["items"]))
        code, answer = self.scene.approving(ident, "--ticked", ",".join(map(str, rows)))
        self.assertEqual(code, 0, answer)

    def as_opened(self, ident):
        """Approved with what the picker opened with, nothing changed."""
        lenses, papers = self.opens(ident)
        self.approve(ident, *lenses, *([PAPERS] if papers else []))

    def test_a_new_plan_starts_without_them_until_the_person_sets_it(self):
        self.assertEqual(self.opens(self.new(*FIRST)), ([SCOPE], False))
        self.assertEqual(self.set("on"), (0, {PAPERS: "on", "said": words.documents_set(True)}))
        self.assertEqual(self.opens(self.new(*FIRST)), ([SCOPE], True))

    def test_every_new_plan_starts_with_them_while_it_is_on_whatever_the_last_one_had(self):
        self.set("on")
        first = self.new(*FIRST)
        self.approve(first, SCOPE)  # the tick taken out, for this plan alone
        self.assertEqual(self.opens(self.new(*SECOND)), ([SCOPE], True))
        self.assertEqual(self.opens(self.again(*FIRST)), ([SCOPE], False))

    def test_a_plan_keeps_what_it_was_approved_with_whatever_is_set_since(self):
        self.approve(self.new(*FIRST), SCOPE)
        self.set("on")
        self.assertEqual(self.opens(self.again(*FIRST)), ([SCOPE], False))  # approved before it was set
        self.as_opened(self.new(*SECOND))
        self.assertEqual(self.opens(self.again(*SECOND)), ([SCOPE], True))
        self.set("off")
        self.assertEqual(self.opens(self.again(*SECOND)), ([SCOPE], True))
        self.closed(FIRST[0])
        self.assertEqual(self.opens(self.new("Notes can be found.", "P3")), ([SCOPE], False))

    def test_a_plan_approved_with_scope_alone_opens_so_again_after_another_had_more(self):
        self.approve(self.new(*FIRST), SCOPE)
        self.approve(self.new(*SECOND), SCOPE, SECURITY)
        self.assertEqual(self.opens(self.again(*FIRST)), ([SCOPE], False))
        self.set("on")
        self.assertEqual(self.opens(self.again(*FIRST)), ([SCOPE], False))
        self.assertEqual(self.opens(self.again(*SECOND)), ([SCOPE, SECURITY], False))
        self.closed(FIRST[0])
        self.assertEqual(self.opens(self.new("Notes can be found.", "P3")), ([SCOPE, SECURITY], True))

    def test_a_plan_taken_on_starts_without_them_though_it_is_on(self):
        ordered(self.scene)
        approved_there(self, self.scene)
        self.set("on")
        kept, _ = taken(self.scene)
        self.assertEqual(self.opens(kept["id"]), ([SCOPE], False))

    def test_off_is_not_written_down_and_on_moves_no_plan(self):
        self.approve(self.new(*FIRST), SCOPE, SECURITY)
        path = self.scene.where / machine.LENSES
        before = path.read_text("utf-8")
        self.set("on")
        self.assertEqual(json.loads(path.read_text("utf-8")), {**json.loads(before), PAPERS: True})
        self.approve(self.new(*SECOND), SCOPE, PAPERS)
        self.assertIs(json.loads(path.read_text("utf-8"))[PAPERS], True)  # an approval leaves it as it is
        self.set("off")
        self.assertNotIn(PAPERS, json.loads(path.read_text("utf-8")))
        self.assertEqual(self.set("maybe")[0], 2)  # no answer to it

    def test_one_another_hand_wrote_starts_no_plan_with_them(self):
        path = self.scene.where / machine.LENSES
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({PAPERS: True, "last": [SCOPE], "plans": {}}), "utf-8")
        self.assertEqual(self.opens(self.new(*FIRST)), ([SCOPE], False))

    def test_the_settings_are_told_how_it_stands_and_an_older_answer_never_undoes_it(self):
        def stands():
            _, said = self.scene.by_hand("reviewer")
            return said[PAPERS]

        self.assertEqual(
            stands(),
            {
                "name": PAPERS,
                "asks": words.LENS_ASKS[PAPERS],
                "on": False,
                "said": {"on": words.PAPERS["on"], "off": words.PAPERS["off"]},
            },
        )
        asked = time.time()
        self.set("on")
        code, said = self.set("off", "--given", str(asked - 60))
        self.assertEqual((code, said), (0, {PAPERS: "on", "said": words.documents_set(True)}))
        self.assertIs(stands()["on"], True)

    def test_while_a_call_is_out_it_waits_and_nothing_is_written(self):
        self.scene.hook("PreToolUse", tool_name="Bash", tool_use_id="one", tool_input={"command": "sleep 60"})
        code, said = self.set("on")
        self.assertEqual((code, said["busy"], said[PAPERS]), (1, True, "off"))
        self.assertEqual(said["waits"], words.hand_waits(PAPERS, words.PAPERS["on"], "Bash"))
        self.assertFalse((self.scene.where / machine.LENSES).exists())


if __name__ == "__main__":
    unittest.main()
