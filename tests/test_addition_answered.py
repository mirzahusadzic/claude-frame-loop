"""What the agent says of an addition it is sent back for, by the approved step that needs it and the lines that show
it: the reviewer alone decides on it, and each addition found before gets a verdict of its own once the code changed.
The reader goes by a rule and is no model (`test_added.by_rule`): it takes one for needed where a line named for it
reads what the addition saves. So these tests hold what is asked and what an answer does, not how often it is right."""

import contextlib
import unittest
from unittest import mock

import pinned_home  # noqa: F401
from reviewed import added_asked
from scene import declared, entry
from test_added import KEEPS, NEWLY, SAVING, STEP, TASK, R, T, by_rule, kept, laid, pressed
from test_addition_goes_back import asked_rows, back, closes, seen_now, sent
from test_additions_told import SAVED, approve, beyond
from test_checked import handle_for
from test_whole_task import made

from frameloop import added, earlier, hooks, words

COMES = entry("R2", "The last word typed is there when the page opens.", rests=T)
NEEDY = SAVING + "export const last = () => localStorage.getItem('queries');\n"
COUNTS = "The search now counts the queries."
LOGS = "The search now tells another tab of each query."
NEEDED = f"{SAVED} · {words.ADDED['needed']}"


def needs(scene, *at, step=KEEPS, which=0):
    """What the agent is told of its word that a step needs the addition it was sent back for."""
    one = added.left(seen_now(scene))[which]
    out = scene.shell(f": frame-loop needs {one.id[:6]} {handle_for(scene, step)} {' '.join(at)}")
    return out["hookSpecificOutput"]["additionalContext"]


def said(line, sentence=NEWLY):
    """One addition as the reviewer names it."""
    return {"lines": [line], "sentence": sentence}


def answer(found, item="", **verdicts):
    """A whole answer: what it names newly, and its yes or no on each found before, which line 1 shows, as `item` is
    the approved one that asks for it."""
    made_up = {"lines": [1], "sentence": "Made up.", "item": item}
    earlier = [{"id": key, **made_up, "verdict": each} for key, each in verdicts.items()]
    return {"structured_output": {"lenses": {"added": found, "earlier": earlier}}}


class Case(unittest.TestCase):
    def setUp(self):
        by_rule(self)

    def needy(self, text=NEEDY):
        """A plan of two steps, the second of which shows again what the first newly saves, sent back for that."""
        scene = laid(self, [R, COMES], [(STEP, ["R1"]), (KEEPS, ["R2"])])
        held, block = back(scene, (STEP, "search.js", SAVING), (KEEPS, "search.js", text))
        self.assertEqual((held, beyond(block)), (True, [SAVED]))
        return scene


class AnsweredTests(Case):
    """A command of the plan this was built by, run at a turn's end, so it is one scene alone."""

    def test_an_addition_the_reviewer_finds_needed_lets_the_plan_pass(self):  # case 2
        scene = self.needy()
        noted = needs(scene, "search.js:5")
        self.assertIn(f"needs «{NEWLY}»", noted)
        self.assertFalse(closes(scene))  # the agent's word alone lets nothing pass
        held, block = back(scene, stop_hook_active=True)
        self.assertEqual((held, beyond(block), closes(scene)), (False, [NEEDED], True))
        first, again = added_asked(scene)
        (one,) = again["earlier"]
        item = next(each["id"] for each in first["approved"] if each["item"] == KEEPS)
        self.assertEqual(one, {"id": "E1", "finding": NEWLY, "lines": [2], "needed_by": {"item": item, "lines": [5]}})
        self.assertEqual({key: again[key] for key in first}, first)  # beside the very same words and code


class RefusedTests(Case):
    def test_only_the_reviewer_s_answer_clears_what_the_agent_defends(self):  # cases 3 and 20, then 2
        scene = self.needy()
        needs(scene, "search.js:3")
        held, block = back(scene, stop_hook_active=True)
        self.assertEqual((held, closes(scene), len(added_asked(scene))), (False, False, 2))
        self.assertIn(words.ADDED["read"], needs(scene, "search.js:5"))
        back(scene)  # read once beside the same code
        self.assertEqual((closes(scene), len(added_asked(scene))), (False, 2))
        held, block = back(scene, (KEEPS, "search.js", f"{NEEDY}// made up\n"))
        self.assertEqual((held, beyond(block), closes(scene)), (False, [NEEDED], True))


class LaterTests(Case):
    """What becomes of an addition found before, once the code around it changed."""

    def found(self, *answers, text=SAVING):
        """A plan ended with this code, its additions as the reviewer names them, answer after answer."""
        mock.patch.stopall()
        scene = laid(self, [R], [(STEP, ["R1"])])
        scene.fakes(claude={"reviews": ["yes"], "added": [*answers]})
        self.assertTrue(back(scene, (STEP, "search.js", text))[0])
        return scene

    def test_one_left_stands_in_its_first_words_when_another_line_changed(self):  # case 19
        scene = self.needy()
        (one,) = added.left(seen_now(scene))  # the step that made its line is not done again
        held, block = back(scene, (KEEPS, "search.js", f"// made up\n{NEEDY}"), stop_hook_active=True)
        (still,) = added.left(seen_now(scene))
        self.assertEqual((held, beyond(block)), (True, [SAVED.replace(":2", ":3")]))
        self.assertEqual((still.id, still.one["sentence"]), (one.id, NEWLY))
        self.assertEqual(added_asked(scene)[-1]["earlier"], [{"id": "E1", "finding": NEWLY, "lines": [2]}])

    def test_two_that_read_the_same_keep_their_own_ids_when_one_moves_to_the_other_s_place(self):  # case 19a
        scene = self.found([said(2)], answer([said(2)], E1="yes"))
        (one,) = added.left(seen_now(scene))
        moved = SAVING.replace("  local", "  sessionStorage.setItem('newest', word);\n  local")
        back(scene, (STEP, "search.js", moved), stop_hook_active=True)
        old, new = added.left(seen_now(scene))
        self.assertEqual((old.id, old.one["at"]), (one.id, ["search.js:3"]))
        self.assertEqual((new.id == one.id, new.one["at"]), (False, ["search.js:2"]))

    def test_two_on_one_line_each_get_a_verdict_when_it_moves(self):  # case 11a
        scene = self.found([said(2), said(2, LOGS)], answer([], E1="yes", E2="no"))
        ids = [each.id for each in added.left(seen_now(scene))]
        back(scene, (STEP, "search.js", f"// made up\n{SAVING}"), stop_hook_active=True)
        asked = added_asked(scene)[-1]["earlier"]
        self.assertEqual([(each["finding"], each["lines"]) for each in asked], [(NEWLY, [3]), (LOGS, [3])])
        (still,) = added.left(seen_now(scene))
        self.assertEqual((still.id, len(set(ids))), (ids[0], 2))

    def test_a_no_that_names_no_line_or_none_of_the_change_clears_nothing(self):
        for lines in ([], [99], ["1"]):
            bare = {"id": "E1", "lines": lines, "sentence": "Made up.", "verdict": "no"}
            scene = self.found([said(2)], {"structured_output": {"lenses": {"added": [], "earlier": [bare]}}})
            back(scene, (STEP, "search.js", f"// made up\n{SAVING}"), stop_hook_active=True)
            self.assertEqual(len(added.left(seen_now(scene))), 1, lines)

    def test_a_reply_out_of_form_in_part_keeps_what_it_named_and_the_plan_waits_for_the_rest(self):  # case 14a
        scene = self.found([said(2), said(99, LOGS)], answer([], E1="no"))
        self.assertEqual([each.one["sentence"] for each in added.left(seen_now(scene))], [NEWLY])
        self.assertEqual(beyond(asked_rows(scene)), [SAVED, f"not reviewed · {words.ADDED_UNNAMED}"])
        needs(scene, "search.js:3", step=STEP)
        back(scene, stop_hook_active=True)
        self.assertEqual((added.left(seen_now(scene)), closes(scene)), ([], False))

    def test_one_named_twice_in_an_answer_is_one(self):
        scene = self.found(answer([said(2), said(2)]))
        self.assertEqual(len(added.left(seen_now(scene))), 1)

    def test_one_in_a_file_nobody_can_read_as_text_any_more_stands_where_it_was(self):
        scene = self.found([said(2)], answer([], E1="no"))
        (one,) = added.left(seen_now(scene))
        (scene.project / "search.js").write_bytes(b"\0\1\2")
        scene.done(STEP)
        self.assertEqual(earlier.moved(seen_now(scene), kept(scene)[-1]["tree"], one.one["at"]), ["search.js:2"])
        self.assertEqual((back(scene)[0], closes(scene)), (True, False))

    def test_one_found_before_stands_beside_a_look_that_failed(self):  # case 14b
        for more, why in (({"exit": 1}, words.REVIEW_SILENT), (None, "300 KB of code")):
            scene = self.found([said(2)], *([more] if more else ()))
            (one,) = added.left(seen_now(scene))
            large = mock.patch.object(added.whole, "_shown", return_value=("", 0, why, {}))
            with contextlib.nullcontext() if more else large:
                back(scene, (STEP, "search.js", f"// made up\n{SAVING}"), stop_hook_active=True)
            self.assertEqual([each.id for each in added.left(seen_now(scene))], [one.id])
            self.assertEqual(beyond(asked_rows(scene)), [SAVED.replace(":2", ":3"), f"not reviewed · {why}"])


class SeveralTests(Case):
    """Additions of one plan that each end in a way of their own, and what outlives a session."""

    def test_one_taken_out_one_needed_and_one_proposed_let_the_plan_pass(self):  # case 7
        mock.patch.stopall()
        scene = laid(self, [R, COMES], [(STEP, ["R1"]), (KEEPS, ["R2"])])
        ways = [said(2), said(3, LOGS), said(4, COUNTS)]
        scene.fakes(
            claude={"reviews": ["yes"], "added": [ways, answer([], E1="no", E2="yes"), answer([], E1="no", E2="no")]}
        )
        more = "  localStorage.setItem('tab', word);\n", "  localStorage.setItem('n', 1);\n"
        text = NEEDY.replace("  return", f"{''.join(more)}  return")
        self.assertTrue(back(scene, (STEP, "search.js", text), (KEEPS, "last.js", "export {};\n"))[0])
        needs(scene, "search.js:7")
        scene.write("search.js", text.replace(more[0], ""))
        scene.declare("", STEP)
        scene.done(STEP)
        with mock.patch.object(hooks.watch, "waiting", return_value=["2"]):  # its row waits in the picker
            held, block = back(scene, stop_hook_active=True)
        self.assertEqual((held, [each.one["sentence"] for each in added.left(seen_now(scene))]), (False, [COUNTS]))
        counts = entry("R3", "The search counts the queries.", rests=T)
        pressed(scene, [R, counts, COMES], [(STEP, ["R1", "R3"]), (KEEPS, ["R2"])], {"words": "More.", "about": TASK})
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.done(STEP)
        scene.done(KEEPS)
        held, block = back(scene)
        self.assertEqual((held, closes(scene)), (False, True), block)
        last = added_asked(scene)[-1]
        self.assertEqual([each["finding"] for each in last["earlier"]], [NEWLY, COUNTS])
        self.assertIn("needed_by", last["earlier"][0])  # what was accepted goes along

    def test_what_was_said_in_a_session_that_ended_is_read_in_the_next_one(self):  # case 16
        scene = self.needy()
        needs(scene, "search.js:5")
        scene.hook("SessionEnd", reason="other")
        scene.session = "another"
        scene.hook("SessionStart", source="startup")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        held, block = back(scene)
        self.assertEqual((held, closes(scene), len(added_asked(scene))), (False, True, 2), block)

    def test_what_was_said_and_got_no_answer_is_not_read_again_beside_the_same_code(self):
        mock.patch.stopall()
        scene = laid(self, [R], [(STEP, ["R1"])])
        scene.fakes(claude={"reviews": ["yes"], "added": [[said(2)], {"exit": 1}]})
        back(scene, (STEP, "search.js", SAVING))
        needs(scene, "search.js:3", step=STEP)
        for _ in "twice":
            back(scene, stop_hook_active=True)
        self.assertEqual((len(added.left(seen_now(scene))), closes(scene)), (1, False))
        (answered,) = kept(scene)[-1]["answered"].values()
        self.assertEqual((answered["at"], answered["why"]), (["search.js:3"], words.REVIEW_SILENT))

    def test_what_was_said_waits_where_no_time_is_left_to_read_it(self):
        scene = self.needy()
        needs(scene, "search.js:5")
        late = added.Called([], None, words.NO_TIME, {}, None)
        with mock.patch.object(added, "_call", return_value=late):
            self.assertFalse(back(scene, stop_hook_active=True)[0])
        self.assertEqual((kept(scene)[-1]["answered"], closes(scene)), ({}, False))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        back(scene)
        self.assertTrue(closes(scene))

    def test_the_records_list_what_the_plan_needs_apart(self):
        scene = self.needy()
        needs(scene, "search.js:5")
        back(scene, stop_hook_active=True)
        listed = words.reviews_added(kept(scene)[-1])
        self.assertEqual([line.strip() for line in listed], [f"addition · {NEEDED.replace(' | ', ' · ')}"])

    def test_a_new_one_on_the_line_of_one_kept_from_the_agent_goes_back_with_it(self):  # case 17
        mock.patch.stopall()
        scene = laid(self, [R], [(STEP, ["R1"])])
        scene.fakes(claude={"reviews": ["yes"], "added": [[said(2)], answer([said(2, LOGS)], E1="yes")]})
        made(scene, (STEP, "search.js", SAVING))
        with mock.patch.object(hooks.watch, "waiting", return_value=["2"]):
            self.assertFalse(back(scene)[0])
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertTrue(back(scene, (STEP, "search.js", f"{SAVING}// made up\n"))[0])
        self.assertEqual([each.one["sentence"] for each in added.left(seen_now(scene))], [NEWLY, LOGS])
        self.assertEqual(len(sent(scene)), 2)


class MarkerTests(Case):
    """The marker by which the agent names what needs an addition: what it takes, and what it answers of any other."""

    def test_one_that_names_no_addition_no_step_or_no_line_is_told_why(self):
        scene = self.needy()
        (one,) = added.left(seen_now(scene))
        step, other = handle_for(scene, KEEPS), "ffffff"
        for name, why in (
            (f"{other} {step} search.js:5", f"no addition {other} in a plan that is open"),
            (f"{one.id[:6]} {other} search.js:5", f"no step named {other}"),
            (f"{one.id[:6]} {step}", "no such line of code"),
            (f"{one.id[:6]} {step} search.js", "no such line of code"),
            (f"{one.id[:6]} {step} search.js:50", "no such line of code"),
            (f"{one.id[:6]} {step} gone.js:1", "no such line of code"),
        ):
            out = scene.shell(f": frame-loop needs {name}")
            self.assertIn(why, out["hookSpecificOutput"]["additionalContext"], name)
        self.assertEqual(earlier.claimed(scene.where), {})

    def test_its_lines_are_taken_as_named_where_git_cannot_show_the_work(self):
        scene = self.needy()
        (one,) = added.left(seen_now(scene))
        named = f"{one.id[:6]} {handle_for(scene, KEEPS)} search.js:50"
        for error in (earlier.work.GitFailed("gone"), OSError()):
            with mock.patch.object(earlier.work, "snapshot", side_effect=error):
                told_ = earlier.say(scene.project, scene.where, scene.session, named)
            self.assertEqual(told_, words.needs_noted(NEWLY, False))

    def test_a_step_of_another_plan_needs_nothing_of_this_one(self):
        scene = self.needy()
        (one,) = added.left(seen_now(scene))
        other = "A kept word lasts."
        approve(scene, [declared("T1", "Words are kept."), entry("R1", "A word is there.", rests=T)], [(other, ["R1"])])
        out = scene.shell(f": frame-loop needs {one.id[:6]} {handle_for(scene, other)} search.js:5")
        why = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn(f"no step named {handle_for(scene, other)}", why)
        self.assertEqual((handle_for(scene, KEEPS) in why, why.count(handle_for(scene, other))), (True, 1))
        self.assertEqual(earlier.claimed(scene.where), {})

    def test_its_places_are_lines_and_stretches_after_one_path(self):
        for said_, found in (
            ("a b.js:2, 4-5 c/d.js:1", ["a b.js:2", "a b.js:4", "a b.js:5", "c/d.js:1"]),
            ("a.js:3,3", ["a.js:3"]),
            ("a.js:3 because it must", []),
            ("", []),
        ):
            self.assertEqual(earlier._places(said_), found, said_)


if __name__ == "__main__":
    unittest.main()
