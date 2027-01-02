"""What a plan's work added beyond what the person approved keeps the plan from passing, and goes back to the agent in
the report that finds it. The reader goes by a rule and is no model (`test_added.by_rule`), so these tests hold what
is done with a finding, never how often a reviewer is right."""

import unittest
from unittest import mock

import pinned_home  # noqa: F401
from reviewed import added_asked, answers, ends, states, told
from scene import by_command, declared, entry
from test_added import CLEAN, HALF, KEEPS, SAVING, STEP, TASK, R, T, by_rule, laid, pressed
from test_additions_told import SAVED, approve, asked_for, beyond
from test_checked import handle_for
from test_settled_by_you import answered, asks
from test_whole_task import made

from frameloop import added, hooks, words


def seen_now(scene):
    return hooks.see_anyway(scene.project)


def sent(scene):
    """What the newest turn's end sent the agent back for."""
    return [row for row in hooks._recorded(scene.where) if row.get("event") == "turn"][-1].get("sent", [])


def asked_rows(scene):
    """What a person who types /frame-loop reads of each task and addition."""
    return "\n".join(scene.by_hand("line", scene.session)[1]["tasks"])


def ready(scene):
    """Whether the person's status, or the agent's next message, says that nothing is left to do."""
    said = scene.hook("UserPromptSubmit", prompt="Next.")["hookSpecificOutput"]["additionalContext"]
    return words.READY in scene.by_hand("status")[1] + said


def closes(scene):
    """Whether nothing of the plan holds it open any more."""
    return bool(hooks.finished(seen_now(scene)))


def back(scene, *work, **event):
    """What a turn's end does once this work is done: whether the agent goes back, and what the person reads."""
    if work:
        made(scene, *work)
    out, block = ends(scene, **event)
    return out.get("decision") == "block", block


class BackTests(unittest.TestCase):
    """A command of the plan this was built by, run at a turn's end, so it is one scene alone."""

    def setUp(self):
        by_rule(self)

    def test_an_addition_goes_back_at_once_and_the_plan_passes_once_it_is_out(self):  # case 1
        scene = laid(self, [R], [(STEP, ["R1"])])
        held, block = back(scene, (STEP, "search.js", SAVING))
        self.assertTrue(held)
        self.assertRegex(block, r"^frame-loop · 1 of 1 task passed · 1 addition · ")
        self.assertEqual((beyond(block), block.split("\n")[-1]), ([SAVED], words.BLOCK_GOES_ON))
        self.assertEqual((states(scene)[TASK], closes(scene)), ("fulfilled", False))  # the task passed, the plan waits
        held, block = back(scene, (STEP, "search.js", CLEAN), stop_hook_active=True)
        self.assertEqual((held, beyond(block), closes(scene)), (False, ["none found"], True))


class TaskFirstTests(unittest.TestCase):
    def setUp(self):
        by_rule(self)

    def test_beside_a_task_with_a_no_the_task_goes_back_first_and_then_the_addition(self):  # case 12
        scene = laid(self, [R], [(STEP, ["R1"])])
        answers(scene, "yes", tasks=(told(("no", "It looks in the title alone.")), "yes"))
        held, block = back(scene, (STEP, "search.js", HALF))
        self.assertEqual((held, block.count("addition"), sent(scene)), (True, 0, [["whole", TASK]]))
        held, block = back(scene, (STEP, "search.js", SAVING), stop_hook_active=True)
        self.assertEqual((held, beyond(block), [kind for kind, _ in sent(scene)]), (True, [SAVED], ["addition"]))


class Case(unittest.TestCase):
    def setUp(self):
        by_rule(self)

    def saving(self, items=(R,), rows=("R1",)):
        """A plan whose one step also saves each query, its turn not ended yet."""
        scene = laid(self, list(items), [(STEP, list(rows))])
        made(scene, (STEP, "search.js", SAVING))
        return scene


class LeftTests(Case):
    """What becomes of an addition nobody takes out, and which one goes back at all."""

    def test_a_turn_that_takes_nothing_out_is_the_last_and_the_plan_stays_open(self):
        scene = self.saving()
        self.assertTrue(back(scene)[0])
        for event in ({"stop_hook_active": True}, {}):
            held, block = back(scene, **event)
            self.assertEqual((held, block, closes(scene), len(added_asked(scene))), (False, "", False, 1))
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        ends(scene)
        self.assertEqual((seen_now(scene).tree.over, asked_for(scene)), ({}, (["1 addition"], [SAVED])))

    def test_a_second_turn_comes_only_after_a_change_and_then_no_third(self):  # case 10
        scene = self.saving()
        second = CLEAN.replace("  return", "  const all = notes;\n  localStorage.setItem('last', word);\n  return")
        self.assertTrue(back(scene)[0])
        for text, goes in ((second, True), (SAVING + "// 3\n", False)):
            self.assertEqual(back(scene, (STEP, "search.js", text), stop_hook_active=True)[0], goes)
            self.assertEqual((closes(scene), len(added.left(seen_now(scene)))), (False, 1))

    def test_a_possible_one_and_code_nobody_was_shown_are_told_and_hold_nothing(self):  # case 13
        command = entry("C1", "Its tests pass.", by_command("Run them.", "true"), T)
        scene = laid(self, [R, command], [(STEP, ["R1", "C1"])], tasks=(("T1", f"{TASK} true"),))
        made(scene, (STEP, "search.js", SAVING))
        held, block = back(scene)
        self.assertEqual((held, beyond(block), closes(scene)), (False, [f"{SAVED} · not certain"], True))
        self.assertNotIn("left", scene.by_hand("line", scene.session)[1])  # nor does it end a plan they turned down
        self.assertTrue(ready(scene))

    def test_with_scope_off_or_the_check_off_nothing_is_held(self):  # case 15
        scene = self.saving()
        with mock.patch.object(added.lens, "ticked", return_value=("security",)):
            self.assertEqual((back(scene)[0], closes(scene)), (False, True))
        scene = self.saving()
        self.assertEqual((back(scene)[0], closes(scene)), (True, False))
        scene.by_hand("switch", "off")
        scene.hook("UserPromptSubmit", prompt="Leave it.")
        self.assertEqual((back(scene)[0], closes(scene)), (False, True))


class WaitsTests(Case):
    """What a plan whose tasks passed waits for, beside an addition that is left."""

    def test_a_look_cut_short_keeps_the_plan_waiting_for_it(self):  # a part of case 16
        scene = self.saving()
        with mock.patch.object(added, "_ask", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            added.ask(seen_now(self.reviewed(scene)), set(), frozenset(), {}, hooks.time.monotonic() + 300)
        self.assertEqual((closes(scene), beyond(asked_rows(scene))), (False, [f"not reviewed · {words.ADDED['due']}"]))

    def test_it_is_told_ready_only_once_what_it_added_is_settled(self):
        scene = self.reviewed(self.saving())
        self.assertFalse(ready(scene))  # its one task passed, and nobody has looked for additions yet
        self.assertEqual((back(scene)[0], ready(scene)), (True, False))
        self.assertEqual((back(scene, (STEP, "search.js", CLEAN))[0], ready(scene)), (False, True))

    def test_a_plan_whose_steps_changed_documents_alone_waits_for_no_look(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        held, _ = back(scene, (STEP, "NOTES.md", "The search looks in each page.\n"))
        self.assertEqual((held, added_asked(scene), closes(scene)), (False, [], True))

    def reviewed(self, scene):
        """The turn ended with its step and its task reviewed, and what its work added asked of nobody."""
        with mock.patch.object(hooks, "_ask_added", return_value=([], set())):
            self.assertFalse(back(scene)[0])
        return scene

    def test_a_plan_the_agents_turn_ended_waits_and_one_the_person_closed_does_not(self):
        scene = self.reviewed(self.saving())
        self.assertFalse(closes(scene))
        later = entry("R2", "It lists the newest first.", rests=T)
        scene = laid(self, [R, later], [(STEP, ["R1"]), (KEEPS, ["R2"])])
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        pressed(scene, [], [], {"words": "Leave it.", "about": [TASK]})
        self.assertTrue(closes(scene))

    def test_a_plan_with_a_step_that_passed_waits_for_it_though_the_person_closed_the_rest(self):  # case 18b
        newest, prints = "The list shows the newest notes first.", "Notes can be printed."
        one, two = (("T1", TASK), ("T2", newest)), (("T1", TASK),)
        later = entry("R2", "It lists the newest first.", rests=[{"kind": "item", "id": "T2"}])
        beside = entry("R2", "It lists the newest first.", rests=T)
        printing = [declared("T3", prints), entry("R3", "A key prints them.", rests=[{"kind": "item", "id": "T3"}])]
        for tasks, row, reviews, whole, closed, waits in (
            (one, later, ["yes"], ("yes", "no"), [newest], True),  # a task that passed, and one they closed
            (two, beside, ["no", "yes", "no"], ("yes",), [KEEPS], True),  # a step that passed, and one they closed
            (one, later, ["yes"], ("no", "no"), [TASK, newest], False),  # nothing left but what they closed
        ):
            scene = laid(self, [R, row], [(STEP, ["R1"]), (KEEPS, ["R2"])], tasks)
            scene.fakes(claude={"reviews": reviews, "tasks": [told(*((said,) for said in whole)), "yes"]})
            held, block = back(scene, (STEP, "search.js", SAVING), (KEEPS, "list.js", "export const newest = 1;\n"))
            self.assertEqual((held, beyond(block), added_asked(scene)), (True, [], []))  # the other goes back alone
            pressed(scene, [], [], {"words": "Leave it.", "about": closed})
            self.assertEqual((closes(scene), words.READY in scene.by_hand("status")[1]), (not waits, not waits))
            approve(scene, printing, [("Printing is there.", ["R3"])])  # takes out the plans that are finished alone
            self.assertEqual(TASK in states(scene), waits)
            if waits:
                self.assertEqual((back(scene)[0], [kind for kind, _ in sent(scene)]), (True, ["addition"]))

    def test_a_look_that_gave_no_answer_keeps_it_open_and_code_too_large_does_not(self):  # case 14
        for patch, open_ in (
            (mock.patch.object(added.review, "_asked", self.no_answer), True),
            (mock.patch.object(added.whole, "_shown", return_value=("", 0, "300 KB of code", {})), False),
        ):
            scene = self.reviewed(self.saving())
            with patch:
                held, block = back(scene)
            self.assertEqual((held, closes(scene), "none found" in block), (False, not open_, False))

    @staticmethod
    def no_answer(where, asked, *rest):
        return {"why": "no answer"}, None


class WhoseTests(Case):
    def test_it_goes_to_nobody_while_the_picker_holds_a_plan_or_another_session_has_the_plan(self):
        scene = self.saving()
        with mock.patch.object(hooks.watch, "waiting", return_value=["2"]):
            held, block = back(scene)
        self.assertEqual((held, beyond(block), closes(scene)), (False, [SAVED], False))
        first, scene.session = scene.session, "a-made-up-session-beside-it"
        scene.hook("SessionStart", source="startup")
        scene.hook("UserPromptSubmit", prompt="What is the time?")
        self.assertFalse(back(scene)[0])
        scene.session = first
        self.assertEqual((back(scene)[0], [kind for kind, _ in sent(scene)]), (True, ["addition"]))

    def test_the_agent_reads_which_step_made_it_and_what_it_may_do(self):
        scene = self.saving()
        back(scene)
        (one,) = added.left(seen_now(scene))
        heard = scene.hook("UserPromptSubmit", prompt=scene.notice(), **{hooks.ROOT: str(scene.project)})
        said = heard["hookSpecificOutput"]["additionalContext"].split("\n")
        step = f"step {handle_for(scene, STEP)}"
        told_ = f"frame-loop · addition {one.id[:6]} · «{one.one['sentence']}» · search.js:2 · {step}"
        self.assertEqual([line for line in said if "addition" in line][0], told_)
        act = next(act for state, act in words.NEXT_ACTS if state.startswith("an addition"))
        self.assertEqual(
            [line for line in said if act in line], [f"  an addition, by its handle and the step that made it → {act}"]
        )
        self.assertFalse([line for line in said if "one more question the person has" in line])  # no finding of a lens

    def test_beside_work_that_stays_failed_it_is_told_alone_until_that_is_settled(self):  # case 18
        scene = laid(self, [R], [(STEP, ["R1"])])
        scene.fakes(claude={"reviews": ["no"]})
        for n in (1, 2, 3):
            held, block = back(scene, (STEP, "search.js", f"{SAVING}// {n}\n"), stop_hook_active=n > 1)
        self.assertEqual((held, beyond(block), added.left(seen_now(scene))), (False, [SAVED], []))
        answered(scene, 0)  # closed as it stands
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual((back(scene)[0], closes(scene)), (True, False))

    def test_closed_work_is_taken_up_for_it_and_leaves_only_after_a_look_finds_it_gone(self):  # case 18a
        for close in (self.the_step, self.the_task):
            scene = laid(self, [R], [(STEP, ["R1"])])
            scene.fakes(claude={"reviews": ["no"]})
            for n in (1, 2, 3):
                back(scene, (STEP, "search.js", f"{SAVING}// {n}\n"), stop_hook_active=n > 1)
            close(scene)
            self.assertEqual(asks(scene), [])  # the step that failed is settled by either
            self.assertTrue(back(scene)[0])
            with mock.patch.object(hooks, "_ask_added", return_value=([], set())):  # no look could be made at the edit
                held, _ = back(scene, (STEP, "search.js", f"{SAVING}// 4\n"), stop_hook_active=True)
            self.assertEqual((held, closes(scene)), (False, False))
            self.assertEqual((back(scene)[0], [ask for _, ask, _ in asks(scene)]), (False, [words.ADDED_KEEP]))
            scene.hook("UserPromptSubmit", prompt="Take it out.")
            self.assertEqual((back(scene, (STEP, "search.js", CLEAN))[0], closes(scene)), (False, True))

    def test_a_look_that_gave_no_answer_is_still_owed_after_a_close_and_an_edit(self):
        mock.patch.stopall()
        for next_, asked in (([], []), ({"exit": 1}, [words.ACCEPT_ASK])):
            scene = laid(self, [R], [(STEP, ["R1"])])
            scene.fakes(claude={"reviews": ["no"], "added": [{"exit": 1}]})
            for n in (1, 2, 3):
                _, block = back(scene, (STEP, "search.js", f"{SAVING}// {n}\n"), stop_hook_active=n > 1)
            self.assertIn("not reviewed", "".join(beyond(block)))
            self.the_step(scene)
            self.assertFalse(closes(scene))
            with mock.patch.object(hooks, "_ask_added", return_value=([], set())):
                held, _ = back(scene, (STEP, "search.js", f"{SAVING}// 4\n"))
            self.assertEqual((held, closes(scene)), (False, False))
            scene.fakes(claude={"reviews": ["no"], "added": [next_]})
            self.assertFalse(back(scene)[0])
            self.assertEqual(([ask for _, ask, _ in asks(scene)], closes(scene)), (asked, not asked))
            if asked:  # only their own word does without it
                answered(scene, 0)
                self.assertTrue(closes(scene))

    @staticmethod
    def the_step(scene):
        scene.hook("UserPromptSubmit", prompt=answered(scene, 0))

    @staticmethod
    def the_task(scene):
        pressed(scene, [], [], {"words": "Leave it.", "about": [TASK]})
        scene.hook("UserPromptSubmit", prompt="Go on.")


if __name__ == "__main__":
    unittest.main()
