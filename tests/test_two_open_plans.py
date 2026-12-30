"""At most two plans are open at any time: a third is neither kept as a proposal nor approved, whatever road it comes
by, and the answer names the two that are open. What changes, closes or ends a plan already open is never held up."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import contextlib
import io
import json
import os
import unittest

from reviewed import KEEPS, ONE, PLAN, answers, ends, planned, work
from scene import Scene, by_command, declared, entry, lay, on_item
from test_elsewhere import ELSEWHERE, approved_there
from test_plans import PA, PB, A, B, D, F, approve, command_plan, finished_frame

from frameloop import __main__ as command
from frameloop import approval, claims, hooks, machine, proposal, words

THIRD = "Notes can be found by a word."
NO_ANSWER = {"structured_output": {}}  # of a review, with no yes or no for any row


class Desk(Scene):
    """A scene whose every verb is run in this process, as so many are run here."""

    def by_hand(self, *argv, **more):
        was, out = os.getcwd(), io.StringIO()
        os.chdir(self.project)
        try:
            with contextlib.redirect_stdout(out):
                code = command.main(list(argv))
        finally:
            os.chdir(was)
        return code, json.loads(out.getvalue())


TWO: list = []  # the plan file with the two plans in it, as the writer left it the first time


def two_open(test) -> Scene:
    scene = Desk(test)
    if TWO:
        scene.frame(TWO[0])
        scene.approve("")
        return scene
    approve(scene, command_plan("Count", PA, "A1", "The command passes."))
    approve(scene, command_plan("Export", PB, "B1", F))
    TWO.append(scene.framed())
    return scene


def kept(scene) -> list:
    """The ids of every proposal kept."""
    return sorted(path.stem for path in (scene.where / machine.PROPOSALS).glob("*.json"))


def pressed(scene, ident) -> tuple:
    """The person's OK over the whole of a proposal: the exit code, and what it says."""
    every = range(len(scene.by_hand("show", ident)[1]["proposal"]["items"]))
    code, answer = scene.approving(ident, "--ticked", ",".join(map(str, every)))
    return code, answer["said"]


def close(scene, said):
    held = scene.propose({"title": "Close", "reason": {"words": "No longer wanted.", "about": said}})
    code, answer = pressed(scene, held["id"])
    assert code == 0, answer


class TwoOpenPlansTests(unittest.TestCase):
    def refused(self, scene, held, *names):
        """The plan sent is not kept, and the answer names the plans that are open."""
        before = kept(scene)
        code, said = scene.by_hand("propose", str(scene.drafted(held)))
        why = words.third_plan(list(names), "propose")
        self.assertEqual((code, said), (1, {"id": None, "path": None, "faults": [], "said": why}))
        self.assertEqual(kept(scene), before)

    def held_back(self, scene, ident, *names):
        """The person's OK writes nothing, and says which plans are open, as the picker already did."""
        shown = scene.by_hand("show", ident)[1]
        self.assertEqual(shown["full"], words.third_plan(list(names)))
        files = (scene.project / claims.file_of(""), scene.where / approval.FILE)
        before = [path.read_bytes() for path in files]
        self.assertEqual(pressed(scene, ident), (1, words.third_plan(list(names), "approve")))
        self.assertEqual([path.read_bytes() for path in files], before)

    def test_a_third_plan_is_refused_before_it_is_laid_out_or_kept(self):
        scene = two_open(self)
        scene.hook("UserPromptSubmit", prompt="I want to search.")
        self.refused(scene, {"title": "Search"}, PA, PB)  # a title alone: no sieve for what nobody could approve
        self.refused(scene, command_plan("Search", THIRD, "C1", D), PA, PB)

    def test_the_answer_says_how_many_are_open_which_and_what_to_do(self):
        said = words.third_plan([PA, PB], "propose")
        self.assertEqual(
            said,
            f"frame-loop: propose · not kept · 2 plans are open, «{PA}», «{PB}» · finish or close one of them first · "
            "to change one of them, name a task of it in `change` beside a title alone",
        )

    def test_an_ok_adds_no_third_plan_that_was_kept_while_there_was_room(self):
        scene = Desk(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        third = scene.propose(command_plan("Search", THIRD, "C1", D), current=True)
        self.assertEqual(scene.by_hand("show", third["id"])[1]["full"], "")  # one is open: there is room
        second = scene.propose(command_plan("Export", PB, "B1", F))
        self.assertEqual(pressed(scene, second["id"])[0], 0)
        self.held_back(scene, third["id"], PA, PB)
        close(scene, PA)  # one of the two ends, so the same plan can be approved
        self.assertEqual(scene.by_hand("show", third["id"])[1]["full"], "")
        self.assertEqual(pressed(scene, third["id"])[0], 0)
        self.assertEqual(len(claims.plans(scene.framed())), 2)

    def test_a_finished_plan_makes_room_before_it_leaves_the_file(self):
        scene = Desk(self)
        scene.frame(finished_frame(A))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        approve(scene, command_plan("Export", PB, "B1", F))
        approve(scene, command_plan("Search", THIRD, "C1", D))
        self.refused(scene, {"title": "Print"}, PB, THIRD)

    def test_a_plan_brought_back_after_it_left_is_one_more(self):
        scene = two_open(self)
        reason = {"words": "Count them twice.", "about": PA}
        again = scene.propose({**command_plan("Count", PA, "A2", "The count passes twice."), "reason": reason})
        close(scene, PA)
        approve(scene, command_plan("Search", THIRD, "C1", D))  # and the closed one leaves the file
        self.held_back(scene, again["id"], PB, THIRD)

    def test_a_plan_that_finished_is_not_opened_again_beside_two(self):
        scene = two_open(self)
        frame = scene.framed()
        for row in finished_frame(A, plan="F")["claims"]:  # finished in a session before, and still in the file
            frame["claims"].append(row)
        scene.frame(frame)
        scene.approve("")
        reason = {"words": "They come in another order.", "about": A}
        again = {**command_plan("Order", A, "O1", "The order passes."), "reason": reason}
        scene.propose({"title": "Order", "reason": reason})  # its request laid out, as the band sends it
        self.assertEqual(scene.propose(again)["said"], words.third_plan([PA, PB], "propose"))
        self.assertEqual(kept(scene), [])

    def test_a_plan_approved_elsewhere_is_none_of_the_two_until_it_is_taken_on(self):
        scene = Desk(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        theirs = approved_there(self, scene)
        take = lay([], [], title="Take it on", reason={"words": "The work goes on here.", "about": [ELSEWHERE]})
        early = scene.propose(take)
        self.assertEqual(scene.by_hand("show", early["id"])[1]["full"], "")
        approve(scene, command_plan("Export", PB, "B1", F))
        self.held_back(scene, early["id"], PA, PB)
        self.refused(scene, take, PA, PB)
        close(scene, PA)
        self.assertEqual(pressed(scene, early["id"])[0], 0)
        self.assertEqual(hooks.see(scene.project).apart, ())
        self.assertIn(theirs, claims.plans(scene.framed()))

    def test_a_plan_that_waits_for_the_persons_word_is_open_like_any_other(self):
        scene = planned(self, steps=PLAN[:1], tasks=(ONE,))
        scene.__class__ = Desk
        answers(scene, NO_ANSWER)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.assertIsNotNone(scene.by_hand("line", scene.session)[1]["asks"])  # its one step is theirs to settle
        approve(scene, command_plan("Export", PB, "B1", F))
        self.refused(scene, {"title": "Search"}, ONE, PB)
        ident = scene.by_hand("line", scene.session)[1]["asks"]
        self.assertEqual(scene.approving(ident, "--ticked", "0")[0], 0)  # settled, it is open no more
        approve(scene, command_plan("Search", THIRD, "C1", D))

    def test_a_plan_is_named_by_a_task_still_to_do(self):
        scene = Desk(self)
        first, second = "Every note keeps its tags.", "The list can be searched."
        items = [
            declared("T1", first),
            declared("T2", second),
            entry("W1", "Tags are kept.", by_command("Keep them.", "true"), [on_item("T1")]),
            entry("W2", "Words are found.", by_command("Find them.", "true"), [on_item("T2")]),
        ]
        plan = lay(items, [("The store keeps tags", ["W1"]), ("The list finds words", ["W2"])])
        held = scene.propose(plan, current=True)
        self.assertEqual(pressed(scene, held["id"])[0], 0)
        close(scene, first)
        approve(scene, command_plan("Export", PB, "B1", F))
        self.refused(scene, {"title": "Print"}, second, PB)

    def test_a_plan_open_already_is_changed_and_closed_beside_as_many(self):
        scene = two_open(self)
        reason = {"words": "Count them twice.", "about": PA}
        again = scene.propose({**command_plan("Count", PA, "A2", "The count passes twice."), "reason": reason})
        self.assertEqual(scene.by_hand("show", again["id"])[1]["full"], "")
        self.assertEqual(pressed(scene, again["id"])[0], 0)
        close(scene, PB)
        approve(scene, command_plan("Search", THIRD, "C1", D))

    def test_a_root_from_before_the_limit_ends_what_it_holds_and_adds_nothing(self):
        scene = two_open(self)
        third = scene.framed()
        third["claims"].append({**third["claims"][0], "words": THIRD, "of": THIRD, "plan": "E"})
        scene.frame(third)
        scene.approve("")
        self.refused(scene, {"title": "Print"}, PA, PB, THIRD)
        close(scene, THIRD)
        self.refused(scene, {"title": "Print"}, PA, PB)
        close(scene, PA)
        approve(scene, command_plan("Print", B, "E1", "The print passes."))

    def test_a_plan_of_rules_alone_takes_no_place(self):
        scene = two_open(self)
        frame = scene.framed()
        frame["holds"].append({"words": "The licence stays.", "untouched": ["LICENSE"], "plan": "R"})
        close(scene, PA)
        frame = {**scene.framed(), "holds": [*scene.framed()["holds"], frame["holds"][-1]]}
        scene.frame(frame)
        scene.approve("")
        self.assertEqual(len(claims.plans(scene.framed())), 3)
        approve(scene, command_plan("Search", THIRD, "C1", D))

    def test_a_project_with_no_plan_has_room(self):
        self.assertEqual(hooks.open_beside(hooks.see(Desk(self).project)), [])
        self.assertEqual(proposal.OPEN_PLANS, 2)


class BlockingRowsTests(unittest.TestCase):
    """A plan that waits for a place is shown with the rows a close may end the plans with that take both places up."""

    def blocking(self, scene, ident):
        code, shown = scene.by_hand("show", ident)
        self.assertEqual(code, 0, shown)
        return shown["blocking"]

    def test_only_a_plan_that_waits_for_a_place_is_shown_with_them(self):
        scene = Desk(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        third = scene.propose(command_plan("Search", THIRD, "C1", D), current=True)["id"]
        self.assertEqual(self.blocking(scene, third), [])  # one is open: there is room
        approve(scene, command_plan("Export", PB, "B1", F))
        self.assertEqual(self.blocking(scene, third), [PA, PB])
        reason = {"words": "Count them twice.", "about": PA}
        again = scene.propose({**command_plan("Count", PA, "A2", "The count passes twice."), "reason": reason})["id"]
        closed = scene.propose({"title": "Close", "reason": {"words": "No longer wanted.", "about": PA}})["id"]
        self.assertEqual([self.blocking(scene, each) for each in (again, closed)], [[], []])  # neither is one more

    def test_a_row_done_with_is_none_of_them_nor_is_one_of_a_plan_that_takes_no_place(self):
        scene = Desk(self)
        first, second = "Every note keeps its tags.", "The list can be searched."
        kept_, found, said = "A tag stays on its note.", "A word finds each note.", "Each note is found once."
        items = [  # no id the plan approved elsewhere has
            declared("N1", first),
            declared("N2", second),
            entry("S1", kept_, rests=[on_item("N1")]),
            entry("S2", found, rests=[on_item("N2")]),
            entry("S3", said, rests=[on_item("N2")]),
        ]
        plan = lay(items, [("The store keeps tags", ["S1"]), ("The list finds words", ["S2", "S3"])])
        third = scene.propose(command_plan("Search", THIRD, "C1", D))["id"]
        self.assertEqual(pressed(scene, scene.propose(plan, current=True)["id"])[0], 0)
        approve(scene, command_plan("Export", PB, "E1", F))
        rows = [second, "The list finds words", found, said, PB]
        self.assertEqual(self.blocking(scene, third), [first, *rows[:1], "The store keeps tags", kept_, *rows[1:]])
        close(scene, first)  # with its one step, which serves nothing else
        self.assertEqual(self.blocking(scene, third), rows)
        close(scene, found)  # a row of a step, by itself
        frame = scene.framed()
        frame["claims"] += finished_frame(A, plan="F")["claims"]  # finished before, and still in the file
        scene.frame(frame)
        scene.approve("")
        approved_there(self, scene)
        self.assertEqual(self.blocking(scene, third), [each for each in rows if each != found])

    def test_a_finished_plan_gives_none_though_its_task_never_passed(self):
        other, scene = Desk(self), Desk(self)
        task, seen = "Every note keeps its tags.", "A tag stays on its note."
        items = [declared("N1", task), entry("S1", seen, rests=[on_item("N1")])]
        plan = lay(items, [("The store keeps tags", ["S1"])])
        self.assertEqual(pressed(other, other.propose(plan, current=True)["id"])[0], 0)
        ended = other.framed()["claims"]
        for claim in ended:
            if claim["owner"] != "parts":  # its step, which the person accepted without a review
                claim.update(state="rest", whose="person", ground=words.ACCEPTED.format(words="as it is"))
        third = scene.propose(command_plan("Search", THIRD, "C1", D))["id"]
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        approve(scene, command_plan("Export", PB, "B1", F))
        frame = scene.framed()
        frame["claims"] += ended
        scene.frame(frame)
        scene.approve("")
        seen = hooks.see_anyway(scene.project)
        standing = {claim["words"]: seen.shown[("", claims.row_id("", claim))].tension for claim in frame["claims"]}
        self.assertNotIn(standing[task], hooks.OVER)
        self.assertIn(claims.plan_of(ended[0]), hooks.finished(seen))
        self.assertEqual(self.blocking(scene, third), [PA, PB])


if __name__ == "__main__":
    unittest.main()
