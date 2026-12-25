"""More of a file changed while no step was carried and put back: when it still holds a change, when a step took it in
between, one taken away, the call that puts it back, and a row that keeps no first state."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import FINDS, KEEPS, ends, planned, work
from scene import Scene
from test_put_back import NAME, NOTES, FileCase, kept

from frameloop import hooks, words

TWO_TOLD = words.not_linked(2).replace(NAME, "")


class MoreTests(FileCase):
    def test_changed_twice_it_is_told_until_it_stands_as_before_the_first_change(self):
        self.changed()
        self.prompt()
        self.scene.write("README.md", "Changed again.\n")
        self.tells(ends(self.scene)[1])
        self.prompt()
        self.scene.write("README.md", "Changed.\n")  # as the first change left it: still a change
        self.tells(ends(self.scene)[1])
        self.prompt()
        self.scene.write("README.md", NOTES)
        self.tells_nothing(ends(self.scene)[1])

    def test_a_file_taken_away_and_put_back_is_told_once_as_it_goes(self):
        (self.scene.project / "README.md").unlink()
        self.tells(ends(self.scene)[1])
        self.assertEqual(self.counted(), 0)  # a file gone is no work left
        self.prompt()
        work(self.scene, KEEPS, "a = 1\n")
        self.tells_nothing(ends(self.scene)[1])
        self.prompt()
        self.scene.write("README.md", NOTES)
        self.tells_nothing(ends(self.scene)[1])
        self.assertEqual(kept(self.scene), {})

    def test_another_file_still_changed_is_told_alone(self):
        self.scene.write("README.md", "Changed.\n")
        self.scene.write("extra.py", "b = 2\n")
        self.assertIn(TWO_TOLD, ends(self.scene)[1])
        self.prompt()
        self.scene.write("README.md", NOTES)
        self.assertNotIn(TWO_TOLD, ends(self.scene)[1])
        self.assertEqual(kept(self.scene)["paths"], ["extra.py"])

    def test_a_steps_own_file_changed_for_none_and_put_back_as_the_step_left_it_is_told_no_more(self):
        work(self.scene, KEEPS, "a = 1\n")
        self.scene.write("keep.py", "a = 1\nb = 2\n")  # after the step's done, in the same turn
        self.tells(ends(self.scene)[1])
        self.prompt()
        self.scene.write("keep.py", "a = 1\n")  # as the step left it, not as the turn began
        self.tells_nothing(ends(self.scene)[1])

    def test_a_steps_file_changed_back_to_before_the_step_is_still_told(self):
        work(self.scene, KEEPS, "a = 1\n")
        self.tells_nothing(ends(self.scene)[1])
        self.prompt()
        self.scene.write("keep.py", "c = 3\n")  # the step's own line taken out while none is carried
        self.tells(ends(self.scene)[1])

    def test_a_steps_line_taken_out_for_none_is_told_and_put_back_it_is_not(self):
        work(self.scene, KEEPS, "a = 1\nb = 2\n")
        ends(self.scene)
        for turn in range(2):  # told anew each time it goes, and never as it comes back
            with self.subTest(turn=turn):
                self.prompt()
                self.scene.write("keep.py", "a = 1\n")  # every line left is the step's
                self.tells(ends(self.scene)[1])
                self.prompt()
                self.scene.write("keep.py", "a = 1\nb = 2\n")
                self.tells_nothing(ends(self.scene)[1])

    def test_a_file_a_step_took_since_counts_from_its_next_change_for_none(self):
        self.changed()
        self.prompt()
        work(self.scene, FINDS, "a = 1\n")
        self.scene.declare("", FINDS)
        self.scene.write("README.md", "The step's.\n")
        self.scene.done(FINDS)
        ends(self.scene)
        self.assertNotIn("README.md", kept(self.scene).get("before", {}))  # its first state is spent
        self.prompt()
        self.scene.write("README.md", "Changed for none.\n")
        self.tells(ends(self.scene)[1])
        self.prompt()
        self.scene.write("README.md", "The step's.\n")
        self.tells_nothing(ends(self.scene)[1])


class CallTests(unittest.TestCase):
    """The call that puts a file back is told nothing of it, as no step has anything of it to take."""

    def told(self, scene, text, call) -> str:
        out = scene.call(lambda: scene.write("README.md", text), tool="Edit", call=call)
        return json.dumps(out, ensure_ascii=False)

    def test_a_file_put_back_in_its_turn_is_no_change_for_the_next_step(self):
        scene = planned(self)
        self.assertIn(words.strayed(["README.md"]), self.told(scene, "Changed.\n", "one"))
        self.assertNotIn(words.strayed(["README.md"]), self.told(scene, NOTES, "two"))

    def test_a_file_put_back_in_a_later_turn_is_no_change_for_the_next_step(self):
        scene = planned(self)
        scene.write("README.md", "Changed.\n")
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertNotIn(words.strayed(["README.md"]), self.told(scene, NOTES, "one"))
        self.assertIn(words.strayed(["README.md"]), self.told(scene, "Changed anew.\n", "two"))


class RowTests(unittest.TestCase):
    """A row an earlier build kept holds no such state, and one another hand wrote out of form gives none."""

    def test_a_row_with_no_first_state_is_told_as_it_was(self):
        for before in (None, 7, {"README.md": 7}):
            with self.subTest(before=before):
                self.assertEqual(hooks._outside_before({"before": before}), {})
        self.assertEqual(hooks._outside_before({}), {})

    def test_no_state_is_kept_past_a_plan_approved_after_it(self):
        scene = planned(self)
        tree = hooks.see(scene.project).tree
        told = {"pieces": hooks._pieces_now(hooks.see(scene.project)), "paths": ["README.md"]}
        turn = [{"event": "turn", "outside": told}]
        self.assertEqual(hooks._outside_last(tree, turn), told)
        self.assertEqual(hooks._outside_last(tree, [{"event": "turn", "outside": {**told, "pieces": []}}]), {})
        self.assertEqual(hooks._outside_last(tree, [{"event": "turn", "outside": {"pieces": 7}}]), {})
        self.assertEqual(hooks._outside_last(hooks.see(Scene(self).project).tree, turn), {})


if __name__ == "__main__":
    unittest.main()
