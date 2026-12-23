"""Whose change a deletion is: the step's that was carried when the lines went, in what its review is sent, in what
counts as its work, and in what opens it again."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import functools
import json
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, ends, planned
from scene import Scene

from frameloop import machine

OLD = "".join(f"def f{n}():\n    return {n}\n\n\n" for n in range(9))  # a file that stood before the plan
LESS = OLD.replace("def f7():\n    return 7\n\n\n", "")  # and the same without one of its functions


def begun(test):
    """A plan of two steps over a project whose `app.py` and `old.py` no step wrote."""
    was = Scene.__init__

    def made(scene, *args, **more):
        was(scene, *args, **more)
        scene.write("app.py", OLD)
        scene.write("old.py", "def old():\n    return 1\n")

    with mock.patch.object(Scene, "__init__", made):
        return planned(test)


def turn(scene, *steps):
    """One turn that carries each step, does its work and declares it done: what the person read at its end."""
    for said, act in steps:
        scene.declare("", said)
        act()
        scene.done(said)
    told = ends(scene)[1]
    scene.hook("UserPromptSubmit", prompt="Made up.")
    return told


def sent(scene, said):
    """The change each review of a step was sent, as one text."""
    asked = [json.loads(call["stdin"]) for call in scene.calls()]
    return "".join(each["patch"] for each in asked if each["task"] == said)


class ShownTests(unittest.TestCase):
    def test_code_one_step_deletes_is_shown_in_its_own_review_alone(self):
        scene = begun(self)

        def second():
            (scene.project / "old.py").unlink()
            scene.write("app.py", LESS.replace("return 6", "return 66").replace("return 1", "return 11"))
            scene.write("find.py", "found = 1\n")

        first = OLD.replace("return 6", "return 66")  # in the same file, right beside what the second step deletes
        turn(scene, (KEEPS, lambda: scene.write("app.py", first)), (FINDS, second))
        self.assertIn("+    return 66", sent(scene, KEEPS))
        for line in ("def old", "return 7"):
            self.assertNotIn(line, "".join(row for row in sent(scene, KEEPS).splitlines() if "] -" in row))
            self.assertIn(line, "".join(row for row in sent(scene, FINDS).splitlines() if "] -" in row))
        self.assertNotIn("old.py", sent(scene, KEEPS))

    def test_a_file_one_step_emptied_and_the_next_takes_away_leaves_both_passed(self):
        scene = begun(self)
        turn(scene, (KEEPS, lambda: (scene.write("old.py", ""), scene.write("keep.py", "kept = 1\n"))))
        told = turn(
            scene, (FINDS, lambda: ((scene.project / "old.py").unlink(), scene.write("find.py", "found = 1\n")))
        )
        self.assertNotIn("failed", told)
        self.assertEqual([scene.standing("", said).tension for said in (KEEPS, FINDS)], ["fulfilled", "fulfilled"])
        self.assertNotIn("def old", sent(scene, FINDS))

    def test_a_review_a_turn_late_is_sent_what_the_step_took_out_too(self):
        for again in ((), (KEEPS, FINDS)):  # done said again, with nothing changed since, or not
            scene = begun(self)
            first = "".join(f"n{n} = {n}\n" for n in range(6)).replace("n3", "theirs = 4\nn3")
            both = first.replace("theirs = 4\n", "theirs = 4\nmine = 5\n").replace("n5 = 5\n", "")
            scene.write("app.py", first.replace("theirs = 4\n", ""))
            scene.hook("UserPromptSubmit", prompt="Made up.")
            write = functools.partial(scene.write, "app.py")
            machine.set_switch(scene.where, False)
            turn(scene, (FINDS, functools.partial(write, first)), (KEEPS, functools.partial(write, both)))
            machine.set_switch(scene.where, True)
            scene.hook("UserPromptSubmit", prompt="It is on now.")
            turn(scene, *((said, lambda: None) for said in again))
            with self.subTest(again=again):
                changed = [row for row in sent(scene, KEEPS).splitlines() if "] -" in row or "] +" in row]
                self.assertEqual([row.split("] ")[1] for row in changed], ["+mine = 5", "-n5 = 5"])

    def test_code_put_back_as_it_was_is_in_no_review(self):
        scene = begun(self)

        def first():  # out in this step's window
            scene.write("app.py", LESS)
            scene.write("keep.py", "kept = 1\n")

        def second():  # and back in the next one's
            scene.write("app.py", OLD)
            scene.write("find.py", "found = 1\n")

        turn(scene, (KEEPS, first), (FINDS, second))
        self.assertNotIn("app.py", sent(scene, KEEPS) + sent(scene, FINDS))

    def test_a_deletion_the_next_step_undid_is_in_no_review(self):
        scene = begun(self)
        less, whole = LESS.replace("return 1", "return 11"), OLD.replace("return 1", "return 11")

        def second():  # the function the first step took out, back as it was
            scene.write("app.py", whole)
            scene.write("find.py", "found = 1\n")

        turn(scene, (KEEPS, lambda: scene.write("app.py", less)), (FINDS, second))
        self.assertIn("+    return 11", sent(scene, KEEPS))  # its own line alone
        self.assertNotIn("] -def f7", sent(scene, KEEPS))
        self.assertNotIn("app.py", sent(scene, FINDS))


if __name__ == "__main__":
    unittest.main()
