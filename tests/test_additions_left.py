"""What a plan's work added beside work that stays failed: looked for once, as the agent is sent back for nothing of
that plan any more, and told from then on. Until then a report says nothing of additions."""

import json
import unittest
from unittest import mock

import pinned_home  # noqa: F401
from reviewed import added_asked, answers, approve_plan, ends, states, told
from scene import by_command, by_paths, entry
from test_added import CLEAN, HALF, KEEPS, SAVES, SAVING, STEP, TASK, R, T, by_rule, kept, laid, pressed
from test_additions_told import SAVED, asked_for, beyond
from test_checked import handle_for
from test_lens_told import FIRST, FOUND, NOTHING, SCOPE, answer, tick
from test_settled_by_you import KEY, answered, asks
from test_whole_task import made

from frameloop import added, hooks, review, words

TRIES = [f"{HALF}// {n}\n" for n in (1, 2, 3)]  # half a search that also saves each query, written anew each time
NO = "It looks in the title alone."


class Case(unittest.TestCase):
    def setUp(self):
        by_rule(self)

    def turned_down(self, items=(R,), order=((STEP, ["R1"]),)):
        """A plan whose step its own review turns down each time."""
        scene = laid(self, list(items), [(step, list(rows)) for step, rows in order])
        scene.fakes(claude={"reviews": ["no"]})
        return scene

    def tries(self, scene, *texts):
        """Each text written and declared done in a turn of its own, all but the first as the agent was sent back: for
        each whether it goes back again, how many calls asked about additions so far, and what its report says."""
        found = []
        for n, text in enumerate(texts):
            if text is not None:
                made(scene, (STEP, "search.js", text))
            out, block = ends(scene, stop_hook_active=n > 0)
            found.append((out.get("decision") == "block", len(added_asked(scene)), beyond(block)))
        return found


class StepTests(Case):
    def test_a_step_turned_down_three_times_has_its_addition_found_and_told_once(self):
        scene = self.turned_down()
        self.assertEqual(self.tries(scene, *TRIES), [(True, 0, []), (True, 0, []), (False, 1, [SAVED])])
        for _ in range(2):  # idle turns, in which nothing changes
            out, block = ends(scene, stop_hook_active=False)
            self.assertEqual((out.get("decision"), block, len(added_asked(scene))), (None, "", 1))
        self.assertEqual((len(kept(scene)), kept(scene)[0]["added"][0]["at"]), (1, ["search.js:2"]))
        self.assertEqual((states(scene)[TASK], asked_for(scene)), ("open", (["1 addition"], [SAVED])))


class TaskTests(Case):
    def test_a_task_turned_down_three_times_is_looked_at_after_its_last_try_alone(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        answers(scene, "yes", tasks=(told(("no", NO)),))
        found = self.tries(scene, *TRIES)
        self.assertEqual([each[:2] for each in found], [(True, 0), (True, 0), (False, 1)])
        self.assertEqual([len(each) for *_, each in found], [0, 0, 1])
        self.assertTrue(found[2][2][0].startswith(SAVED))
        self.assertEqual((states(scene)[TASK], asked_for(scene)), ("open", (["1 addition"], [SAVED])))


class LeftTests(Case):
    """What else counts as the agent being done with a plan, and what does not."""

    def test_a_step_whose_command_fails_three_times_is_looked_at_after_the_last(self):
        runs = entry("C1", "It runs.", by_command("Run it.", "false"), T)
        scene = self.turned_down([R, runs], [(STEP, ["R1", "C1"])])
        self.assertEqual(self.tries(scene, *TRIES), [(True, 0, []), (True, 0, []), (False, 1, [SAVED])])
        self.assertEqual(states(scene)[TASK], "open")

    def test_a_turn_that_mends_nothing_ends_the_tries_and_is_looked_at_alone(self):
        found = self.tries(self.turned_down(), HALF, None, None)
        self.assertEqual(found, [(True, 0, []), (False, 1, [SAVED]), (False, 1, [])])

    def test_a_turn_that_only_looks_for_additions_says_what_the_call_took_and_who_answered(self):
        scene = self.turned_down()
        self.tries(scene, HALF)
        head, *rows = ends(scene, stop_hook_active=True)[1].split("\n")
        self.assertRegex(head, r"^frame-loop · none of 1 task passed · 1 addition · \d+ s · 1 model call$")
        self.assertRegex(rows[-1], "^ +reviewer +Opus at medium$")
        scene = laid(self, [R], [(STEP, ["R1"])])
        made(scene, (STEP, "search.js", SAVING))  # beside the reviews of its step and its task, on a line of its own
        self.assertRegex(ends(scene)[1], r"(?m)^ +beyond what you approved · 1 model call$")

    def test_the_persons_answer_about_the_failed_step_brings_no_other_look(self):
        for yes, state in (([0], "rest"), ([], "open")):
            scene = self.turned_down()
            self.tries(scene, *TRIES)
            self.assertEqual([step for step, *_ in asks(scene)], [STEP])
            answered(scene, *yes)
            scene.hook("UserPromptSubmit", prompt="Go on.")
            ends(scene)
            self.assertEqual((len(added_asked(scene)), states(scene)[TASK]), (1, state))
            self.assertEqual(asked_for(scene), (["1 addition"], [SAVED]))

    def test_a_mend_after_the_last_try_ends_what_was_found_and_is_looked_at_again(self):
        scene = self.turned_down()
        self.tries(scene, *TRIES)
        scene.fakes(claude={"reviews": ["yes"]})
        scene.hook("UserPromptSubmit", prompt="Mend it.")
        made(scene, (STEP, "search.js", CLEAN))
        self.assertEqual(asked_for(scene), ([], []))
        self.assertEqual((beyond(ends(scene)[1]), len(added_asked(scene))), (["none found"], 2))
        self.assertEqual((states(scene)[TASK], asked_for(scene)), ("fulfilled", ([], [])))

    def test_while_one_plan_goes_back_the_other_is_looked_at_as_it_ends(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        approve_plan(scene, [(KEEPS, {SAVES: "T1"})], ("Queries are kept.",), None, lead="X")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        asks_ = review._call

        def reader(where, asked, *rest):  # no to the second plan's step, whichever step is reviewed first
            code, answer = asks_(where, asked, *rest)
            return code, told(("no", NO)) if json.loads(asked["prompt"]).get("task") == KEEPS else answer

        patch = mock.patch.object(review, "_call", reader)
        patch.start()
        self.addCleanup(patch.stop)
        made(scene, (STEP, "search.js", SAVING), (KEEPS, "keep.js", "one();\n"))
        out, block = ends(scene)
        named = f"{SAVED} · the plan of «{TASK}»"
        self.assertEqual((out.get("decision"), beyond(block)), ("block", [named]))
        heard = scene.hook("UserPromptSubmit", prompt=scene.notice(), **{hooks.ROOT: str(scene.project)})
        said = heard["hookSpecificOutput"]["additionalContext"].split("\n")
        (line,) = [line for line in said if line.startswith("frame-loop · addition")]
        self.assertTrue(line.endswith(f" · search.js:2 · the plan of «{TASK}» · step {handle_for(scene, STEP)}"), line)
        for n in (2, 3):
            made(scene, (KEEPS, "keep.js", f"one();\n// {n}\n"))
            out, block = ends(scene, stop_hook_active=True)
        self.assertEqual((out.get("decision"), beyond(block)), (None, ["none found · the plan of «Queries are kept.»"]))
        self.assertEqual((len(added_asked(scene)), asked_for(scene)), (2, (["1 addition"], [named])))

    def test_what_a_lens_found_or_a_secret_in_the_code_goes_back_before_a_done_plan_is_looked_at(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        tick(scene, SCOPE, FIRST)
        answers(scene, answer([("yes",)], **{FIRST: FOUND}), answer([("yes",)], **{FIRST: NOTHING}))
        self.assertEqual(self.tries(scene, SAVING, f"{SAVING}// 2\n"), [(True, 0, []), (True, 1, [SAVED])])
        scene = laid(self, [R], [(STEP, ["R1"])])
        self.assertEqual(self.tries(scene, f"{SAVING}// {KEY}\n", SAVING), [(True, 0, []), (True, 1, [SAVED])])

    def test_a_plan_the_person_closed_before_any_work_is_never_looked_at(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        pressed(scene, [], [], {"words": "Leave it.", "about": [TASK]})
        for _ in range(2):
            scene.hook("UserPromptSubmit", prompt="Thanks.")
            ends(scene)
        self.assertEqual((states(scene)[TASK], asked_for(scene), added_asked(scene)), ("rest", ([], []), []))

    def test_a_finished_plan_nobody_looked_at_says_nothing_once_its_history_is_lost(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        with mock.patch.object(added.lens, "ticked", return_value=("security",)):  # with Scope off nobody looks
            made(scene, (STEP, "search.js", SAVING))
            ends(scene)
        (scene.where / "snapshots").unlink()
        self.assertNotIn("failed", scene.hook("UserPromptSubmit", prompt="Thanks.").get("systemMessage", ""))
        self.assertEqual((asked_for(scene), added_asked(scene)), (([], []), []))

    def test_a_path_rule_broken_in_the_turn_goes_back_before_a_done_plan_is_looked_at(self):
        scene = laid(
            self, [R, entry("U1", "The notes stay.", by_paths("The notes stay.", ["note.md"]), T)], [(STEP, ["R1"])]
        )
        scene.write("note.md", "One.\n")
        self.assertEqual(self.tries(scene, SAVING), [(True, 0, [])])
        (scene.project / "note.md").unlink()
        self.assertEqual(self.tries(scene, None), [(True, 1, [SAVED])])  # now for the addition

    def test_a_path_rule_left_broken_or_an_extra_left_failing_is_no_way_out_of_the_look(self):
        rule = entry("U1", "The notes stay.", by_paths("The notes stay.", ["note.md"]), T)
        scene = laid(self, [R, rule], [(STEP, ["R1"])])
        scene.write("note.md", "One.\n")
        self.assertEqual(self.tries(scene, SAVING, None, None), [(True, 0, []), (False, 1, [SAVED]), (False, 1, [])])
        logs = entry("X1", "It logs.", by_command("Run it.", "false"))
        scene = laid(self, [R, logs], [(STEP, ["R1"]), (KEEPS, ["X1"])])
        made(scene, (KEEPS, "keep.js", "keep();\n"))
        self.assertEqual(self.tries(scene, SAVING)[0][:2], (True, 0))
        scene.hook("UserPromptSubmit", prompt="Log it.")
        scene.declare("", KEEPS)
        scene.write("keep.js", "keep();\nlog();\n")
        self.assertEqual(self.tries(scene, None), [(False, 0, [])])  # it is at work on it again, and not done
        scene.done(KEEPS)
        self.assertEqual(self.tries(scene, None), [(True, 0, [])])
        out, block = ends(scene, stop_hook_active=True)  # it changes nothing, so nothing goes back any more
        self.assertEqual((out.get("decision"), beyond(block)[0], len(added_asked(scene))), (None, SAVED, 1))

    def test_what_another_session_mends_is_looked_at_as_that_one_ends(self):
        logs = entry("X1", "It logs.", by_command("Run it.", "false"))
        scene = laid(self, [R, logs], [(STEP, ["R1"]), (KEEPS, ["X1"])])
        first, second = scene.session, "a-made-up-session-beside-it"
        made(scene, (KEEPS, "keep.js", "keep();\n"))
        self.assertEqual(self.tries(scene, SAVING)[0][:2], (True, 0))
        scene.session = second
        scene.hook("SessionStart", source="startup")
        scene.hook("UserPromptSubmit", prompt="Mend the logs.")
        scene.declare("", KEEPS)
        scene.session = first
        self.assertEqual(self.tries(scene, None), [(False, 0, [])])
        scene.session = second
        (back, asked, (said, *_)), *_ = self.tries(scene, None)  # it changed nothing either
        self.assertEqual((back, asked, said), (False, 1, SAVED))

    def test_while_the_picker_holds_a_plan_a_failed_step_waits_for_it(self):
        scene = self.turned_down()
        with mock.patch.object(hooks.watch, "waiting", return_value=["2"]):
            self.assertEqual(self.tries(scene, HALF), [(False, 0, [])])
        self.assertEqual(self.tries(scene, None), [(False, 1, [SAVED])])  # it was taken back, and nobody mends it


class SilentTests(Case):
    """While the agent still mends a plan, nothing says anything of its additions."""

    def test_a_task_that_goes_back_leaves_no_word_of_additions_anywhere(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        answers(scene, "yes", tasks=(told(("no", NO)),))
        made(scene, (STEP, "search.js", HALF))
        out, block = ends(scene)
        self.assertEqual((out["decision"], block.count("addition"), kept(scene)), ("block", 0, []))
        self.assertEqual(asked_for(scene), ([], []))
        self.assertNotIn("frame-loop · addition", scene.by_hand("status")[1])
        scene.hook("SessionEnd", reason="clear")  # nobody mends it any more: the next turn's end looks
        self.assertIn(f"frame-loop · addition · not reviewed · {words.ADDED['due']}", scene.by_hand("status")[1])
        scene.session = "a-made-up-session-after-it"
        scene.hook("SessionStart", source="startup")
        scene.hook("UserPromptSubmit", prompt="Leave it so.")
        self.assertTrue(beyond(ends(scene)[1])[0].startswith(SAVED))
        self.assertEqual((asked_for(scene), len(added_asked(scene))), ((["1 addition"], [SAVED]), 1))


if __name__ == "__main__":
    unittest.main()
