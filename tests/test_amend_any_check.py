"""Any check of an approved plan can be changed to a command, and several in one picker: one a review reads, one the
person answered and a command at fault, each with a question of its own. A review ends only where the call says so, so a
command meant for another check ends none, whatever is answered in the picker."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import HITS, KEEPS, LISTED, ONE, SORTED, TWO, answers, approve_plan, asked, ends, planned, told, work
from scene import declared, entry, lay, on_item
from test_amend import approved, change, holds, kept, pressed, proposals, refused, sent
from test_judged import MEANT, TASK, done_turn, plan_of, tasked
from test_pieces import P

from frameloop import claims, hooks, ledger, words
from frameloop import proposal as writer

BROKEN, WORKS = "test -f nowhere", "test -f keep.py"
TESTED = "The tests of step 1 pass."
LOST = "The last note is dropped."  # what the review objected to


def marked(scene, ident: str) -> list:
    """What an amend keeps of each check it changes."""
    return kept(scene, ident)[writer.AMEND][writer.CHANGES]


def commands(scene) -> dict:
    """Each command of the frame, by its row's words."""
    return {hold["words"]: hold["command"] for hold in holds(scene)}


def refuted(test):
    """A plan of two steps, the first done and one row of it answered no by the review."""
    scene = planned(test)
    answers(scene, told(("yes", "It is sorted."), ("no", LOST)))
    work(scene, KEEPS, "notes = sorted(notes)\n")
    ends(scene)
    return scene


class AnyCheckTests(unittest.TestCase):
    def test_a_command_at_fault_gives_way_to_another(self):
        scene = planned(self, command=BROKEN)
        work(scene, KEEPS, "notes = sorted(notes)\n")
        ends(scene)
        self.assertEqual(asked(scene), [])  # its command failed, so nothing of the step was reviewed
        code, said = sent(scene, change(scene, TESTED, WORKS, "The path was wrong."))
        self.assertEqual(code, 0, said)
        (only,) = marked(scene, said["id"])
        self.assertEqual((only["how"], only["now"], only["ask"]), ("command", BROKEN, words.AMEND_SWAPS))
        self.assertEqual(only["was"], [f"now checked by {BROKEN} · failed"])
        self.assertEqual(commands(scene)[TESTED], BROKEN)  # nothing moves before the person's press
        self.assertEqual(approved(scene, said["id"])[0], 0)
        self.assertEqual(commands(scene)[TESTED], WORKS)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        ends(scene)
        self.assertEqual(asked(scene), [[SORTED, LISTED]])  # the step's done stood: it ran, held, and was reviewed
        self.assertIn(f"  before, checked by {BROKEN} · failed", scene.by_hand("status")[1])

    def test_a_row_the_person_answered_is_checked_by_a_command(self):
        scene, handle = tasked(self, meant=MEANT)
        done_turn(scene, handle)
        reviews = len(scene.calls())
        code, said = sent(scene, change(scene, MEANT, "true"))
        self.assertEqual(code, 0, said)
        (only,) = marked(scene, said["id"])
        self.assertEqual((only["how"], only["now"], only["ask"]), ("person", None, words.AMEND_ENDS))
        self.assertEqual(only["was"], ["now answered at the approval and read by the review · passed"])
        self.assertEqual(approved(scene, said["id"])[0], 0)
        self.assertEqual(commands(scene)[MEANT], "true")
        root = claims.load(scene.project).frames[""]
        self.assertEqual(ledger.settled(root)["R"], [MEANT])  # what they answered is still what the row rests on
        scene.hook("UserPromptSubmit", prompt="Go on.")
        ends(scene)
        self.assertEqual(len(scene.calls()), reviews)  # the answers of the other rows stay
        self.assertEqual({each.tension for each in hooks.see(scene.project).shown.values()}, {"fulfilled"})

    def test_several_changes_are_one_picker_with_a_question_each(self):
        scene = refuted(self)
        given = [change(scene, LISTED, "true", "A test shows it."), change(scene, TESTED, WORKS, "It tested nothing.")]
        code, said = sent(scene, {"changes": given})
        self.assertEqual((code, len(proposals(scene))), (0, 2), said)
        first, second = marked(scene, said["id"])
        self.assertEqual([first["ask"], second["ask"]], [words.AMEND_ENDS, words.AMEND_SWAPS])
        self.assertEqual([first["reason"], second["reason"]], ["A test shows it.", "It tested nothing."])
        self.assertEqual(first["was"], [f"now read by the review · failed · «{LOST}»"])  # what is lost, in sight
        self.assertEqual(second["was"], ["now checked by true · passed"])
        self.assertEqual(approved(scene, said["id"])[0], 0)
        self.assertEqual((commands(scene)[LISTED], commands(scene)[TESTED]), ("true", WORKS))
        self.assertIn(f"  before, read by the review · failed · «{LOST}»", scene.by_hand("status")[1])
        self.assertIn(HITS, _read(scene))  # and the reviews of the other rows stand
        self.assertIn(SORTED, _read(scene))
        self.assertNotIn(LISTED, _read(scene))
        code, said = sent(scene, change(scene, LISTED, "false", "Stricter."))  # changed again: the objection stays
        was = marked(scene, said["id"])[0]["was"]
        self.assertEqual(was[1:], [f"before, read by the review · failed · «{LOST}»"])

    def test_a_command_meant_for_another_check_ends_no_review(self):
        scene = refuted(self)
        before, had = proposals(scene), claims.load(scene.project).frames[""]
        row, test = change(scene, LISTED), change(scene, TESTED)["target"]
        for payload, faults in (
            ({"ends_review": None}, [("ends_review", "amend-ends", None)]),
            (
                {"ends_review": None, "now": "true"},
                [("ends_review", "amend-ends", None), ("now", "amend-no-now", "true")],
            ),
            ({"ends_review": False}, [("ends_review", "amend-ends", False)]),
            ({"ends_review": "true"}, [("ends_review", "amend-ends", "true")]),
            ({"now": "true"}, [("now", "amend-no-now", "true")]),
            (
                {"target": test, "ends_review": True},
                [("ends_review", "amend-no-ends", True), ("now", "amend-now", None)],
            ),
            ({"target": test, "ends_review": None}, [("now", "amend-now", None)]),
            ({"target": test, "ends_review": None, "now": "another"}, [("now", "amend-now", "another")]),
        ):
            held = {key: value for key, value in {**row, "command": WORKS, **payload}.items() if value is not None}
            for sending, at in ((held, ""), ({"changes": [held]}, "changes[0].")):
                with self.subTest(payload=payload, at=at):
                    code, said = sent(scene, sending)
                    self.assertEqual(said["faults"], [refused(f"{at}{name}", rule, got) for name, rule, got in faults])
                    self.assertEqual((code, said["id"]), (1, None))
        self.assertEqual(proposals(scene), before)  # so there is no picker, and nothing a yes could end
        self.assertEqual(claims.load(scene.project).frames[""], had)

    def test_an_amend_whose_check_is_another_now_goes_whole(self):
        scene = refuted(self)
        given = [change(scene, SORTED, "true", "One."), change(scene, TESTED, WORKS, "Two.")]
        first = sent(scene, {"changes": given})[1]["id"]
        shown = scene.by_hand("show", first)[1]["shown"]
        other = sent(scene, change(scene, LISTED, "true"))[1]["id"]
        self.assertEqual(approved(scene, other)[0], 0)  # its plan moved, both its checks as they were
        code, said = pressed(scene, first, shown)
        self.assertEqual((code, said["id"] in (None, first)), (1, False), said)  # so it is shown again before a yes
        again = marked(scene, said["id"])
        self.assertEqual([(each["piece"], each["now"]) for each in again], [(KEEPS, None), (KEEPS, "true")])
        shown = scene.by_hand("show", said["id"])[1]["shown"]
        swapped = sent(scene, change(scene, TESTED, "test -f README.md"))[1]["id"]
        self.assertEqual(approved(scene, swapped)[0], 0)  # and now one of its commands is another
        before = commands(scene)
        code, gone = pressed(scene, said["id"], shown)
        self.assertEqual((code, gone["gone"]), (1, words.APPROVE_WHY["amended"]))  # told, and no part of it is left
        self.assertIsNone(scene.by_hand("show", said["id"])[1]["proposal"])
        self.assertEqual(commands(scene), before)

    def test_an_amend_of_a_plan_gone_is_never_asked_of_another_in_its_words(self):
        for said, command in ((LISTED, "true"), (TESTED, WORKS)):  # a review, and a command
            with self.subTest(said=said):
                scene = planned(self)
                old = plan_of(scene, ONE)
                queued = sent(scene, change(scene, said, command))[1]["id"]
                shown = scene.by_hand("show", queued)[1]["shown"]
                close = scene.propose(lay([], [], title="Close", reason={"words": "Not now.", "about": [ONE, TWO]}))
                self.assertEqual(approved(scene, close["id"])[0], 0)
                approve_plan(scene, finished=[old])  # another plan, in the very same ids, words, steps and commands
                self.assertNotEqual(plan_of(scene, ONE), old)
                self.assertEqual(claims.plans(claims.load(scene.project).frames[""]), {plan_of(scene, ONE)})
                before = commands(scene)
                code, gone = pressed(scene, queued, shown)
                self.assertEqual((code, gone.get("gone")), (1, words.APPROVE_WHY["amended"]), gone)
                self.assertIsNone(scene.by_hand("show", queued)[1]["proposal"])
                self.assertEqual(commands(scene), before)

    def test_an_amend_is_never_asked_of_a_check_of_another_kind(self):
        scene, _ = tasked(self, meant=MEANT)
        queued = sent(scene, change(scene, MEANT, "true"))[1]["id"]
        shown = scene.by_hand("show", queued)[1]["shown"]
        self.assertEqual(marked(scene, queued)[0]["how"], "person")
        items = [declared("UP1", TASK), entry("IN1", MEANT, rests=[on_item("UP1")])]
        reason = {"words": "The work shows it.", "about": TASK}
        again = scene.propose(lay(items, [(P, ["IN1"])], reason=reason))
        self.assertEqual(approved(scene, again["id"])[0], 0, again)  # the same row and id, now read by the review alone
        row = next(row for row in claims.load(scene.project).frames[""]["claims"] if row["words"] == P)
        self.assertEqual([(part["id"], part["check"]["how"]) for part in row["ledger"]["parts"]], [("IN1", "seen")])
        code, gone = pressed(scene, queued, shown)
        self.assertEqual((code, gone.get("gone")), (1, words.APPROVE_WHY["amended"]), gone)
        self.assertIsNone(scene.by_hand("show", queued)[1]["proposal"])
        self.assertIn(MEANT, _read(scene))


def _read(scene) -> list:
    """The rows a review reads, by their words."""
    root = claims.load(scene.project).frames[""]
    return [part["words"] for row in root["claims"] for part in row["ledger"].get("parts") or []]


if __name__ == "__main__":
    unittest.main()
