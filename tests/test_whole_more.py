"""What becomes of a task by the review of its own words: sent back, asked of the person and closed alone, left as
it was where no such review is made, and asked again only where no answer came or the work moved."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import added_asked, answers, approve_laid, asked, ends, locked_out, planned, states, tasks_asked, told
from scene import Scene, by_command, declared, entry, lay, never_finished, on_item
from test_review_record import run
from test_settled_by_you import SILENT, answered, asks
from test_whole_task import AROUND, BOTH, CUT, CUTS, NO, SEARCH, SHORT, TASK, TITLE, TITLES, changed, made

from frameloop import claims, finish, hooks, machine, piece, review, whole, words, work

FIVE = tuple(f"Kind {n} of note is found." for n in range(1, 6))
ROWS = {f"Notes of kind {n} are searched.": f"T{n}" for n in range(1, 6)}


def one(test, **more):
    """A plan of one step whose row asks for less than its task."""
    return planned(test, [(SEARCH, {TITLES: "T1"})], (TASK,), **{"command": None, **more})


def two(test, **more):
    return planned(test, [(SEARCH, {TITLES: "T1"}), (SHORT, {CUT: "T2"})], (TASK, CUTS), **{"command": None, **more})


class TurnedDownTests(unittest.TestCase):
    def test_after_two_tries_the_person_is_asked_and_a_yes_closes_that_task_alone(self):
        scene = two(self)
        turned = told(("no", NO), ("yes", "It cuts."))
        answers(scene, tasks=(turned,))
        made(scene, (SEARCH, "s.py", TITLE), (SHORT, "c.py", AROUND))
        self.assertEqual(ends(scene)[0].get("decision"), "block")
        self.assertEqual(asks(scene), [])
        made(scene, (SEARCH, "s.py", TITLE + "\n\nONE = 1\n"))
        self.assertEqual(ends(scene, stop_hook_active=True)[0].get("decision"), "block")
        made(scene, (SEARCH, "s.py", TITLE + "\n\nTWO = 2\n"))
        out, block = ends(scene, stop_hook_active=True)
        self.assertIsNone(out.get("decision"), block)
        self.assertEqual(asks(scene), [(TASK, words.CLOSE_ASK, [f"failed · «{NO}»"])])
        self.assertIn(TASK, answered(scene, 0))
        stands = states(scene)
        # the step that serves the closed task alone rests with it, as after any task a person closes
        self.assertEqual((stands[TASK], stands[SEARCH], stands[CUTS]), ("rest", "rest", "fulfilled"))
        calls = len(scene.calls())
        scene.turn(lambda: None)
        self.assertEqual(len(scene.calls()), calls)

    def test_one_left_open_is_neither_sent_back_nor_asked_again_until_the_work_moved(self):
        scene = one(self)
        answers(scene, tasks=(told(("no", NO)),))
        made(scene, (SEARCH, "s.py", TITLE))
        ends(scene)
        scene.turn(lambda: None)
        made(scene, (SEARCH, "s.py", TITLE + "\n\nONE = 1\n"))
        ends(scene, stop_hook_active=True)
        made(scene, (SEARCH, "s.py", TITLE + "\n\nTWO = 2\n"))
        ends(scene, stop_hook_active=True)
        self.assertEqual([said for said, *_ in asks(scene)], [TASK])
        self.assertIn("left open", answered(scene))
        calls = len(scene.calls())
        out, _ = ends(scene, stop_hook_active=False)
        self.assertEqual((out.get("decision"), asks(scene), len(scene.calls())), (None, [], calls))

    def test_the_agent_is_told_what_to_do_with_it_and_the_status_says_why(self):
        scene = one(self)
        answers(scene, tasks=(told(("no", NO)),))
        made(scene, (SEARCH, "s.py", TITLE))
        ends(scene)
        out = scene.hook("UserPromptSubmit", prompt="Made up.", **{hooks.ROOT: str(scene.project)})
        self.assertIn(words.NEXT_ACTS[0][1], out["hookSpecificOutput"]["additionalContext"])
        told_ = hooks.told(hooks.see(scene.project), whole=True)
        self.assertRegex(told_, f"{TASK}.*«{NO}»")

    def test_one_step_that_serves_five_tasks_takes_one_call_with_an_answer_each(self):
        scene = planned(self, [(SEARCH, ROWS)], FIVE, command=None)
        given = [("yes", "It does.")] * 5
        answers(scene, tasks=(told(*given[:2], ("no", NO), *given[3:]),))
        made(scene, (SEARCH, "s.py", BOTH))
        _, block = ends(scene)
        self.assertEqual((tasks_asked(scene), len(scene.calls())), ([list(FIVE)], 2))
        stands = states(scene)
        self.assertEqual([stands[said] for said in FIVE], ["fulfilled"] * 2 + ["open"] + ["fulfilled"] * 2)
        self.assertEqual(block.count("✗"), 1)


class AgainTests(unittest.TestCase):
    def test_the_same_work_done_again_takes_no_second_call(self):
        scene = one(self)
        answers(scene, tasks=(told(("no", NO)),))
        made(scene, (SEARCH, "s.py", TITLE))
        ends(scene)
        made(scene, (SEARCH, "s.py", TITLE))
        ends(scene, stop_hook_active=True)
        self.assertEqual((asked(scene), tasks_asked(scene), states(scene)[TASK]), ([[TITLES]], [[TASK]], "open"))

    def test_with_no_answer_it_stays_open_and_the_next_turns_end_asks(self):
        scene = one(self)
        answers(scene, tasks=(SILENT, SILENT, "yes"))
        made(scene, (SEARCH, "s.py", BOTH))
        _, block = ends(scene)
        self.assertEqual(states(scene)[TASK], "open")
        self.assertIn(f"{TASK} · review", block)
        scene.turn(lambda: None)
        self.assertEqual((states(scene)[TASK], tasks_asked(scene)), ("fulfilled", [[TASK]] * 3))

    def test_a_crash_or_a_lock_not_had_leaves_it_to_the_next_turns_end(self):
        for broke in (mock.patch.object(whole, "_ask", side_effect=machine.Locked), None):
            with self.subTest(broke=broke is not None):
                scene = one(self)
                made(scene, (SEARCH, "s.py", BOTH))
                if broke is not None:
                    with broke:
                        _, block = ends(scene)
                    self.assertIn(words.BLOCK_TO_RUN, block)
                    self.assertEqual((asked(scene), tasks_asked(scene)), ([[TITLES]], []))
                else:
                    with locked_out():
                        ends(scene)
                    self.assertEqual(scene.calls(), [])
                self.assertNotEqual(states(scene)[TASK], "fulfilled")
                scene.turn(lambda: None)
                self.assertEqual((states(scene)[TASK], tasks_asked(scene)), ("fulfilled", [[TASK]]))

    def test_an_off_while_it_is_asked_keeps_nothing(self):
        scene = one(self)
        made(scene, (SEARCH, "s.py", BOTH))
        once = review._once

        def stopped(where, step, *rest):
            if step.rows != (TASK,):
                return once(where, step, *rest)
            return review._spent(None, None), words.STOPPED

        with mock.patch.object(review, "_once", stopped):
            ends(scene)
        self.assertEqual(states(scene)[TASK], "open")
        scene.turn(lambda: None)
        self.assertEqual(states(scene)[TASK], "fulfilled")


class AsBeforeTests(unittest.TestCase):
    def test_a_task_its_commands_alone_show_passes_by_them_with_no_call_about_it(self):
        scene = Scene(self)
        items = [
            declared("T1", TASK),
            declared("T2", CUTS),
            entry("R1", TITLES, rests=[on_item("T1")]),
            entry("C2", "The tests of the cut pass.", by_command("Run them.", "true"), [on_item("T2")]),
        ]
        approve_laid(scene, lay(items, [(SEARCH, ["R1"]), (SHORT, ["C2"])]))
        machine.set_switch(scene.where, True)
        scene.fakes(claude={"reviews": ["yes"]})
        scene.hook("UserPromptSubmit", prompt="Made up.")
        made(scene, (SEARCH, "s.py", BOTH), (SHORT, "c.py", AROUND))
        ends(scene)
        self.assertEqual((tasks_asked(scene), {states(scene)[TASK], states(scene)[CUTS]}), ([[TASK]], {"fulfilled"}))

    def test_with_the_check_off_or_scope_off_nothing_is_asked(self):
        scene = one(self, on=False)
        made(scene, (SEARCH, "s.py", BOTH))
        ends(scene)
        self.assertEqual((scene.calls(), states(scene)[TASK]), ([], "open"))
        scene = one(self)
        with mock.patch.object(machine, "lenses", lambda where: mock.Mock(plans={}, start=())):
            with mock.patch("frameloop.lens.ticked", lambda ticks, plan: ("Security",)):
                self.assertEqual(whole.looks(hooks.see(scene.project)), [])

    def test_a_plan_an_older_release_finished_stays_as_it_was_with_no_call(self):
        scene = one(self)
        asks_nothing = mock.patch.object(hooks, "_ask_whole", lambda *_: None)
        with asks_nothing, mock.patch.object(whole, "laid", lambda seen: seen):
            with mock.patch.object(finish, "note", lambda *_: {}):
                made(scene, (SEARCH, "s.py", BOTH))
                ends(scene)
        chain = work.chain

        def older(*of):
            held = chain(*of)
            return held._replace(snaps=tuple(snap._replace(whole=False) for snap in held.snaps))

        with mock.patch.object(work, "chain", older):
            self.assertEqual(states(scene)[TASK], "fulfilled")
            scene.turn(lambda: None)
        self.assertEqual((asked(scene), tasks_asked(scene), added_asked(scene)), ([[TITLES]], [], []))

    def test_one_with_a_row_the_person_closed_stands_by_the_rest(self):
        never_finished(self)
        scene = two(self)
        made(scene, (SEARCH, "s.py", BOTH), (SHORT, "c.py", AROUND))
        ends(scene)
        seen = hooks.see(scene.project)
        key = ("", claims.claim_id("", SEARCH, claims.plan_of(seen.tree.frames[""]["claims"][0])))
        pieces = {**seen.pieces, key: seen.pieces[key]._replace(closed=(TITLES,))}
        self.assertEqual([list(look.tasks.values()) for look in whole.looks(seen._replace(pieces=pieces))], [[CUTS]])


class ShownTests(unittest.TestCase):
    def test_past_what_a_review_reads_no_task_passes_and_the_person_is_asked(self):
        scene = two(self)
        made(scene, (SEARCH, "s.py", BOTH), (SHORT, "c.py", AROUND))
        with mock.patch.object(whole.wider, "_changes", self.large):
            _, block = ends(scene)
        self.assertIn("review held back (300 KB of code, limit 256 KB)", block)
        self.assertNotIn("split", block)
        self.assertEqual({states(scene)[TASK], states(scene)[CUTS]}, {"unreviewed"})
        self.assertEqual([said for said, *_ in asks(scene)], [TASK, CUTS])
        self.assertIn(TASK, answered(scene, 0, 1))
        self.assertEqual({states(scene)[TASK], states(scene)[CUTS]}, {"unreviewed"})

    @staticmethod
    def large(project, where, held, order, first, before, out):
        out.update({cid: (words.review_too_large(300 * 1024, review.LIMIT_BYTES), {}) for cid in order})
        return "", {}

    def test_a_yes_that_only_says_something_stayed_as_it_was_reads_not_reviewed_and_says_why(self):
        scene = one(self)
        stayed = told(("yes", "Nothing here changes how a note is saved."))
        stayed["structured_output"]["items"]["I1"]["lines"] = []
        answers(scene, tasks=(stayed,))
        made(scene, (SEARCH, "s.py", TITLE))
        out, block = ends(scene)
        self.assertEqual((states(scene)[TASK], out.get("decision")), ("unreviewed", None))
        self.assertIn(words.WHOLE_UNNAMED, block)
        self.assertEqual([(said, ask) for said, ask, _ in asks(scene)], [(TASK, words.ACCEPT_ASK)])

    def large_file(self, before="", between=""):
        """A plan's step that changes a file held whole in two turns, with what a hand puts in it before the plan's
        first turn and between the two."""
        scene = one(self, files={"s.py": "import os\n"})
        ends(scene)  # what a hand changes after a turn's end is in no turn
        scene.write("s.py", "import os\n" + before)
        scene.hook("UserPromptSubmit", prompt="Go.")
        with mock.patch.object(work, "TEXT_BYTES", 5):
            scene.declare("", SEARCH)
            scene.write("s.py", before + TITLE)
            ends(scene)
            scene.write("s.py", between + before + TITLE)
            scene.hook("UserPromptSubmit", prompt="Go on.")
            made(scene, (SEARCH, "s.py", between + before + BOTH))
            return scene, ends(scene)[1]

    def test_a_large_file_only_the_plans_steps_changed_counts_for_its_task(self):
        scene, block = self.large_file(before="HAND = 1\n")
        self.assertEqual(states(scene)[TASK], "fulfilled", block)

    def test_a_large_file_another_hand_changed_too_earns_no_yes(self):
        scene, block = self.large_file(between="HAND = 1\n")
        self.assertEqual((tasks_asked(scene), states(scene)[TASK]), ([], "unreviewed"), block)
        self.assertIn(words.whole_mixed("s.py"), block)

    def test_one_whose_changes_nobody_can_tell_apart_earns_none_either(self):
        with mock.patch.object(piece, "_walks", return_value=None):
            scene, block = self.large_file()
        self.assertEqual(states(scene)[TASK], "unreviewed", block)
        self.assertIn(words.GIT_UNSHOWN, block)

    def test_keys_tests_and_documents_stay_out_and_a_held_back_file_is_named(self):
        scene = one(self)
        scene.declare("", SEARCH)
        for path, text in (
            ("s.py", BOTH),
            (".env", "NAME=hidden\n"),
            ("test_s.py", "TESTED = 1\n"),
            ("a.md", "Page.\n"),
        ):
            scene.write(path, text)
        scene.done(SEARCH)
        _, block = ends(scene)
        self.assertEqual(tasks_asked(scene), [[TASK]])
        self.assertNotRegex(json.loads(scene.calls()[-1]["stdin"])["patch"], "hidden|TESTED|Page")
        self.assertIn(".env", block)
        code, listed = run(str(scene.project), cwd=scene.outside)  # the script that lists what is kept tells it too
        said = f"  yes · {TASK} · The line changes the work."
        at = listed.index(said)
        self.assertEqual((code, listed[at : at + 2]), (0, [said, "  held back · .env"]))
        self.assertIn("note.body", changed(scene))


if __name__ == "__main__":
    unittest.main()
