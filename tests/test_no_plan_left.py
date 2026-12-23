"""A plan file with no task, step or command left in it, as another client leaves once its last plan is finished, is
read as no plan at all; one with no task that still holds a command, a rule or a note is refused as before."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, entry, lay

from frameloop import claims, hooks, words

FIRST, SECOND = "Notes are kept in order.", "Notes can be exported."
FILE = claims.file_of("")
EMPTY = {"version": claims.PIECES, "place": "", "claims": [], "holds": [], "found": []}
RULE = {"words": "Nothing under src changes.", "untouched": ["src/"]}
COMMAND = {"words": "The tests pass.", "command": "true", "piece": "Notes are kept in order."}
NOTE = {"id": "F1", "words": "The list is short.", "layer": "evidence", "role": "evidence"}
NOTE |= {"provenance": "source_supported", "status": "observed", "rests": []}


class NoPlanLeftTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)
        self.scene.write("shop.py")
        self.scene.commit()

    def left(self, **more) -> dict:
        """The plan file with nothing left in it, and what is given more, written as another client writes it."""
        held = {**EMPTY, **more}
        self.scene.write(FILE, claims.canonical(held))
        return held

    def drafted(self, said) -> dict:
        return lay([entry("Y1", f"{said[:-1]} at once.")], [(said, ["Y1"])])

    def built(self, said) -> dict:
        """A plan proposed and approved, as the person's OK writes it; what the OK answered."""
        kept = self.scene.propose(self.drafted(said))
        self.assertEqual(kept["faults"], [])
        code, answer = self.scene.approving(kept["id"], "--ticked", "0")
        self.assertEqual(code, 0, answer)
        return answer

    def start(self) -> str:
        return self.scene.hook("SessionStart", source="startup")["hookSpecificOutput"]["additionalContext"]

    def finished_elsewhere(self) -> None:
        """The last plan of the frame moved beside it by another client, which leaves the file with nothing in it."""
        held = json.loads((self.scene.project / FILE).read_text("utf-8"))
        gone = {**held, "plan": claims.plan_of(held["claims"][0])}
        self.scene.write(f"{claims.FRAME}/{claims.RETIRED}/made-up.json", claims.canonical(gone))
        self.left()

    def test_a_file_with_nothing_left_is_no_plan_in_each_form_it_is_kept_in(self):
        bare = {key: value for key, value in EMPTY.items() if key != "found"}
        for held in (EMPTY, bare, {**EMPTY, "split": None, "open": []}):
            with self.subTest(held=sorted(held)):
                self.scene.write(FILE, claims.canonical(held))
                self.assertEqual(claims.load(self.scene.project), claims.Tree())
                self.assertIsNone(claims.contract_fault(claims.canonical(held).encode()))

    def test_a_session_beside_it_is_told_what_one_with_no_file_is(self):
        def session() -> list:
            told = [self.start(), self.scene.turn(lambda: self.scene.write("shop.py", "changed\n"))]
            seen = hooks.see(self.scene.project)
            return [*told, hooks.told(seen, whole=True), hooks._flags(seen), self.scene.by_hand("status")]

        with_none = session()
        self.setUp()  # another project, as the first
        self.left()
        self.assertEqual(session(), with_none)

    def test_a_new_plan_is_kept_and_approved_over_it(self):
        self.left()
        self.assertNotIn("retired/", str(self.built(FIRST)["written"]))
        frame = self.scene.framed()
        self.assertEqual({claim["words"] for claim in frame["claims"]}, {FIRST})
        self.assertIsNone(claims.contract_fault((self.scene.project / FILE).read_bytes()))

    def test_one_with_no_task_that_still_holds_something_is_refused_as_before(self):
        for more in ({"holds": [COMMAND]}, {"holds": [RULE]}, {"found": [NOTE]}):
            with self.subTest(more=more):
                held = self.left(**more)
                tree = claims.load(self.scene.project)
                self.assertEqual(tree.frames, {})
                self.assertIn(FILE, tree.faults[""])
                self.assertIn("`claims`", tree.faults[""])
                self.assertIn("`claims`", claims.contract_fault(claims.canonical(held).encode()))
                kept = self.scene.propose(self.drafted(FIRST))
                self.assertIsNone(kept["id"])
                self.assertIn("`claims`", kept["faults"][0])
                self.assertEqual((self.scene.project / FILE).read_text("utf-8"), claims.canonical(held))

    def test_one_whose_lists_are_no_lists_is_still_named_by_the_one_at_fault(self):
        for more, named in (({"holds": None}, "`holds`"), ({"found": {}}, "`found`"), ({"claims": None}, "`claims`")):
            with self.subTest(more=more):
                self.left(**more)
                self.assertIn(named, claims.load(self.scene.project).faults[""])

    def test_rows_approved_here_of_a_plan_another_client_finished_are_not_told_as_gone(self):
        self.built(FIRST)
        self.finished_elsewhere()
        told = self.start()
        self.assertNotIn(FIRST, told)
        self.assertNotIn(words.at(""), told.split("\n"))  # nor a heading with nothing under it
        ended = self.scene.turn(lambda: self.scene.write("shop.py", "changed\n"))
        self.assertNotIn(FIRST, ended)
        self.assertNotIn(FILE, ended)
        seen = hooks.see(self.scene.project)
        self.assertEqual({name: n for name, n in hooks._flags(seen).items() if n}, {})
        self.assertNotIn("not as approved", str(self.built(SECOND)["said"]))
        self.assertNotIn("not as approved", self.scene.turn(lambda: None))
        self.assertEqual({claim["words"] for claim in self.scene.framed()["claims"]}, {SECOND})

    def test_rows_approved_here_that_no_finished_plan_holds_are_told_as_gone(self):
        self.built(FIRST)
        self.left()  # another hand emptied it, and kept the plan nowhere
        told = self.start()
        self.assertIn(words.at(""), told.split("\n"))
        self.assertIn(words.unlike(FILE, [("went", FIRST)]), told)


if __name__ == "__main__":
    unittest.main()
