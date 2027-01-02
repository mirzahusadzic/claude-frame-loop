"""What the picker asks of an addition the agent leaves, each by itself: a yes approves that one for its plan, and a no
has the agent take it out. So is a look for them that gave no answer, which the person may do without. The reviewer's
answers are written down here, so these tests hold what is asked and what an answer does, not how often one is right."""

import json
import unittest
from unittest import mock

import pinned_home  # noqa: F401
from reviewed import added_asked, answers, told
from scene import entry
from test_added import CLEAN, KEEPS, NEWLY, SAVES, SAVING, STEP, TASK, R, T, by_rule, laid, pressed
from test_addition_answered import COUNTS, LOGS, answer, needs, said
from test_addition_goes_back import asked_rows, back, closes, seen_now, sent
from test_additions_told import SAVED, approve, beyond
from test_settled_by_you import answered, asks

from frameloop import added, hooks, machine, proposal, settle, words

TWICE = SAVING.replace("  return", "  localStorage.setItem('again', word);\n  return")
MORE = TWICE.replace("  return", "  localStorage.setItem('n', 1);\n  return")
KEEP, ACCEPT, LOOK = words.ADDED_KEEP, words.ACCEPT_ASK, words.ADDED["look"]
ANSWERED, KEPT, OUT = words.ANSWERED, words.ANSWERS["agreed"], words.ANSWERS["out"]
BEFORE = {"id": "E1", "finding": NEWLY, "lines": [3]}  # as the reviewer gets it once a line stands above it
FAILED = {"exit": 1}  # a call that gives no answer
ADDITION = next(state for state, _ in words.NEXT_ACTS if "addition" in state)


def asked(*lines, what=NEWLY, step=STEP):
    """What the picker asks of additions in these words, each by the line of the file it stands on."""
    return [(what, KEEP, [f"addition · search.js:{line} · {step}"]) for line in lines]


def settled(scene, *yes):
    """The person's OK over what is asked, which the band sends the agent at once: what it reads of each."""
    came = answered(scene, *yes)
    scene.hook("UserPromptSubmit", prompt=came)
    return came


class Case(unittest.TestCase):
    def found(self, *looks, text=SAVING, tasks=("yes",)):
        """A plan whose work was sent back for what it added, as the reviewer names it, look after look."""
        mock.patch.stopall()
        scene = laid(self, [R], [(STEP, ["R1"])])
        scene.fakes(claude={"reviews": ["yes"], "added": [*looks]})
        self.assertTrue(back(scene, (STEP, "search.js", text))[0])
        self.assertEqual(asks(scene), [])
        return scene

    def left(self, *looks, text=SAVING):
        """The same, and a turn of the agent's that did nothing about it."""
        scene = self.found(*looks, text=text)
        self.assertFalse(back(scene, stop_hook_active=True)[0])
        return scene


class AskedTests(Case):
    """A command of the plan this was built by, run at a turn's end, so it is one scene alone."""

    def test_a_yes_to_one_of_two_that_read_the_same_is_none_to_the_other(self):  # cases 6 and 11
        scene = self.left([said(2), said(3)], text=TWICE)
        self.assertEqual(asks(scene), asked(2, 3))
        _, other = [each.id for each in added.left(seen_now(scene))]
        rows = [f"  {n}  {NEWLY} · addition · search.js:{n + 1} · {STEP} · " for n in (1, 2)]
        self.assertEqual(settled(scene, 0), "\n".join([ANSWERED, rows[0] + KEPT, rows[1] + OUT]))
        self.assertEqual(([each.id for each in added.left(seen_now(scene))], closes(scene)), ([other], False))


class YesTests(Case):
    def test_it_lets_the_plan_pass_and_goes_with_the_next_look_as_approved(self):  # case 16
        scene = self.left([said(2), said(3, COUNTS)], answer([]), text=TWICE)
        settled(scene, 0)
        self.assertEqual((asks(scene), beyond(asked_rows(scene))), ([], [f"«{COUNTS}» | search.js:3 · {OUT}"]))
        scene.hook("SessionEnd", reason="other")
        scene.session = "another"
        scene.hook("SessionStart", source="startup")
        scene.hook("UserPromptSubmit", prompt="Take the other out.")
        held, block = back(scene, (STEP, "search.js", f"// made up\n{SAVING}"))
        self.assertEqual((held, beyond(block), closes(scene)), (False, [f"{SAVED} · {KEPT}".replace(":2", ":3")], True))
        sent_ = added_asked(scene)[-1]
        self.assertEqual(sent_["approved"][-1], {"id": "A4", "item": NEWLY, "lines": [3]})
        self.assertNotIn("earlier", sent_)

    def test_one_the_reviewer_names_again_stays_approved(self):
        scene = self.left([said(2)], [said(3)])
        settled(scene, 0)
        held, block = back(scene, (STEP, "search.js", f"// made up\n{SAVING}"))
        self.assertEqual((held, block.count("1 addition"), closes(scene)), (False, 0, True))

    def test_it_is_for_its_plan_alone(self):
        scene = self.left([said(2)], [said(1)])
        settled(scene, 0)
        approve(scene, [entry("R2", "The list is sorted.", rests=T)], [(KEEPS, ["R2"])])
        self.assertTrue(back(scene, (KEEPS, "list.js", "localStorage.setItem('queries', 1);\n"))[0])

    def test_it_counts_with_the_check_off_by_then_and_for_no_other_work(self):
        for text, came in ((SAVING, KEPT), (CLEAN, None)):
            scene = self.left([said(2)])
            scene.by_hand("switch", "off")
            scene.write("search.js", text)
            self.assertIn(f"· {came}" if came else f"{NEWLY} · {words.ANSWERS['moved']}", settled(scene, 0))

    def test_an_ok_with_no_answer_is_found_kept(self):
        scene = self.left([said(2), said(3)], text=TWICE)
        ident = scene.by_hand("line", scene.session)[1]["asks"]
        held = scene.by_hand("show", ident)[1]["proposal"]
        settled(scene, 1)
        self.assertEqual(proposal.settled_now(scene.project, scene.where, held), {1})


class NoTests(Case):
    """What the person said no to is the agent's to take out for as long as its line stands."""

    def refused(self, *looks, text=SAVING):
        scene = self.left([said(2)], *looks, text=text)
        self.assertIn(f"{STEP} · {OUT}", settled(scene))
        self.assertEqual((beyond(asked_rows(scene)), asks(scene)), ([f"{SAVED} · {OUT}"], []))
        return scene

    def test_it_goes_back_once_more_to_be_taken_out_and_then_the_plan_passes(self):
        scene = self.refused([])
        self.assertIn(words.MARKER_WHY["refused"], needs(scene, "search.js:3", step=STEP))
        held, block = back(scene)  # a turn that did nothing about it
        self.assertEqual((held, beyond(block)), (True, [f"{SAVED} · {OUT}"]))
        self.assertEqual((back(scene, stop_hook_active=True)[0], asks(scene), closes(scene)), (False, [], False))
        held, block = back(scene, (STEP, "search.js", CLEAN))
        self.assertEqual((held, closes(scene)), (False, True), block)

    def test_no_other_change_and_no_verdict_undoes_it_while_its_line_stands(self):  # case 5a
        for verdict in ("yes", "no"):
            scene = self.refused(answer([], E1=verdict))
            held, block = back(scene, (STEP, "search.js", f"// made up\n{SAVING}"))
            row = f"{SAVED} · {OUT}".replace(":2", ":3")
            self.assertEqual((held, beyond(block), closes(scene)), (True, [row], False))
            self.assertEqual(added_asked(scene)[-1]["earlier"], [{**BEFORE, "refused": []}])
            self.assertEqual((back(scene, stop_hook_active=True)[0], asks(scene)), (False, []))
            self.assertEqual((beyond(asked_rows(scene)), closes(scene)), ([row], False))
            turns = [each for each in hooks._recorded(scene.where) if each.get("event") == "turn"]
            self.assertNotIn("asks", turns[-1])

    def test_back_beside_work_it_was_needed_in_it_stays_refused(self):
        other = f"// made up\n{TWICE}"
        scene = self.found(
            [said(2), said(3, COUNTS)], answer([], E1="no", E2="yes"), answer([], E1="yes", E2="yes"), text=TWICE
        )
        for text in (other, f"{TWICE}// 3\n"):
            back(scene, (STEP, "search.js", text), stop_hook_active=True)
        self.assertEqual([where for _, _, (where,) in asks(scene)], [asked(n)[0][2][0] for n in (2, 3)])
        settled(scene)
        back(scene, (STEP, "search.js", other))
        rows = [f"{SAVED} · {OUT}".replace(":2", ":3"), f"«{COUNTS}» | search.js:4 · {OUT}"]
        self.assertCountEqual(beyond(asked_rows(scene)), rows)
        self.assertEqual(len(added_asked(scene)), 3)  # the answer it had beside this work is taken, but for that

    def test_only_a_row_approved_since_that_the_reviewer_names_undoes_it(self):  # case 5b
        keeps, lists = "It saves each query.", "It lists the newest first."
        for row, named, passes in (
            (keeps, keeps, True),
            (lists, None, False),
            (lists, TASK, False),
            (lists, "", False),
        ):
            scene = self.refused()
            later = entry("R2", row, rests=T)
            pressed(scene, [R, later], [(STEP, ["R1", "R2"])], {"words": "More.", "about": TASK})
            scene.hook("UserPromptSubmit", prompt="Go on.")
            scene.done(STEP)
            ids = {said: f"A{n}" for n, said in enumerate((TASK, STEP, R["words"], row), 1)}
            reply = answer([], item=ids.get(named, named or ""), E1="no")
            scene.fakes(claude={"reviews": ["yes"], "added": [reply]})
            held, block = back(scene)
            sent_ = added_asked(scene)[-1]
            self.assertEqual({each["item"]: each["id"] for each in sent_["approved"]}, ids)
            self.assertEqual(sent_["earlier"], [{**BEFORE, "lines": [2], "refused": [ids[row]]}])
            self.assertEqual((held, closes(scene), asks(scene)), (not passes, passes, []), block)


class ProposedTests(Case):
    """An addition the agent brings to the person as a row of its plan."""

    def waits(self):
        """Sent back for one, the agent proposed it, and its turn ends while that waits in the picker."""
        by_rule(self)
        scene = laid(self, [R], [(STEP, ["R1"])])
        self.assertTrue(back(scene, (STEP, "search.js", SAVING))[0])
        with mock.patch.object(hooks.watch, "waiting", return_value=["2"]):
            self.assertEqual((back(scene, stop_hook_active=True)[0], asks(scene)), (False, []))
            heard = scene.hook("UserPromptSubmit", prompt="What is the time?")["hookSpecificOutput"]
            self.assertNotIn(f"{ADDITION} → {dict(words.NEXT_ACTS)[ADDITION]}", str(heard))
        return scene

    def test_a_yes_makes_it_approved_and_the_next_look_finds_none(self):  # case 4
        scene = self.waits()
        self.assertIn("propose it as an item checked `person`", dict(words.NEXT_ACTS)[ADDITION])  # so they are asked
        may, told_so = "May the search save each word too?", {"words": "It saves too.", "about": TASK}
        keeps = entry("R2", SAVES.replace("The search", "It"), {"how": "person", "words": may}, T)
        self.assertIn(may, str(pressed(scene, [R, keeps], [(STEP, ["R1", "R2"])], told_so)))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.done(STEP)
        held, block = back(scene)
        self.assertEqual((held, closes(scene), asks(scene)), (False, True, []), block)

    def test_a_no_has_it_taken_out(self):  # case 5
        scene = self.waits()
        scene.hook("UserPromptSubmit", prompt="No, it saves nothing.")
        held, block = back(scene, (STEP, "search.js", CLEAN))
        self.assertEqual((held, closes(scene), asks(scene)), (False, True, []), block)

    def looked(self, scene, refused="") -> dict:
        """The band's look while the picker holds a proposal, turned down whole or not, and what it then draws."""
        also = ("--refused", refused) if refused else ()
        look = ("look", "--session", scene.session, "--waiting", "7", *also)
        code, answer = scene.by_hand(*look, given=json.dumps(machine.copies(scene.where)))
        self.assertEqual(code, 0, answer)
        return scene.by_hand("line", scene.session)[1]

    def test_one_turned_down_whole_keeps_no_addition_back(self):  # case 5h
        by_rule(self)
        scene = laid(self, [R], [(STEP, ["R1"])])
        self.assertNotIn("left", self.looked(scene, "7"))
        held, block = back(scene, (STEP, "search.js", SAVING))  # the check that finds the first
        self.assertEqual((held, [kind for kind, _ in sent(scene)], asks(scene)), (True, ["addition"], []), block)
        self.assertIs(self.looked(scene, "7").get("left"), True)  # by this the picker lets go of it
        self.assertEqual((back(scene, stop_hook_active=True)[0], asks(scene)), (False, asked(2)))
        scene.hook("UserPromptSubmit", prompt="Take it out.")
        self.looked(scene, "7")
        self.assertEqual((back(scene, (STEP, "search.js", CLEAN))[0], closes(scene)), (False, True))
        self.assertNotIn("left", self.looked(scene, "7"))

    def test_one_that_still_waits_for_an_answer_keeps_it_back_as_ever(self):
        by_rule(self)
        scene = laid(self, [R], [(STEP, ["R1"])])
        self.looked(scene)
        self.assertEqual((back(scene, (STEP, "search.js", SAVING))[0], asks(scene)), (False, []))
        self.assertIs(self.looked(scene).get("left"), True)
        self.assertEqual((back(scene, stop_hook_active=True)[0], asks(scene)), (False, []))

    def test_beside_work_that_failed_alone_one_turned_down_waits_as_it_did(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        answers(scene, "no")
        self.looked(scene, "7")
        self.assertEqual((back(scene, (STEP, "search.js", CLEAN))[0], asks(scene)), (False, []))


class TriesTests(Case):
    def test_of_three_only_the_one_the_reviewer_refused_is_asked_about(self):  # case 8
        scene = self.found([said(2), said(3, LOGS), said(4, COUNTS)], answer([], E1="yes", E2="no"), text=MORE)
        for _ in range(2):  # of the two that are not taken out, one after the other
            needs(scene, "search.js:5", step=STEP)
        text = MORE.replace("  localStorage.setItem('n', 1);\n", "")
        held, block = back(scene, (STEP, "search.js", text), stop_hook_active=True)
        self.assertEqual((held, [kind for kind, _ in sent(scene)]), (True, ["addition"]), block)
        self.assertFalse(back(scene, stop_hook_active=True)[0])
        self.assertEqual((asks(scene), closes(scene)), (asked(2), False))

    def test_a_task_that_took_one_try_leaves_an_addition_the_other(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        answers(scene, "yes", tasks=(told(("no", "It looks in the title alone.")), "yes"))
        by_rule(self)
        for n, kinds in ((1, ["whole"]), (2, ["addition"]), (3, [])):
            held, _ = back(scene, (STEP, "search.js", f"{SAVING}// {n}\n"), stop_hook_active=n > 1)
            self.assertEqual((held, [kind for kind, _ in sent(scene)]), (n < 3, kinds))
        self.assertEqual((asks(scene), closes(scene)), (asked(2), False))

    def test_one_found_once_the_tries_went_to_a_task_is_asked_about_at_once(self):  # case 9
        scene = laid(self, [R], [(STEP, ["R1"])])
        no = told(("no", "It looks in the title alone."))
        answers(scene, "yes", tasks=(no, no, "yes"))
        by_rule(self)
        for n in (1, 2, 3):
            held, block = back(scene, (STEP, "search.js", f"{SAVING}// {n}\n"), stop_hook_active=n > 1)
            self.assertEqual((held, asks(scene)), (n < 3, asked(2) if n == 3 else []), block)
        self.assertEqual((beyond(block), closes(scene)), ([SAVED], False))


class LookTests(Case):
    """A look for additions that gave no answer, which the person may do without."""

    def test_the_plan_may_pass_without_it_at_the_person_s_word_alone(self):  # case 14
        for yes, came in (([0], words.ACCEPTED_WHY), ([], words.ANSWERS["open"])):
            mock.patch.stopall()
            scene = laid(self, [R], [(STEP, ["R1"])])
            scene.fakes(claude={"reviews": ["yes"], "added": [FAILED]})
            held, block = back(scene, (STEP, "search.js", SAVING))
            why = f"not reviewed · {words.REVIEW_SILENT}"
            self.assertEqual((held, beyond(block), asks(scene)), (False, [why], [(LOOK, ACCEPT, [why])]))
            self.assertEqual(settled(scene, *yes), f"{ANSWERED}\n  1  {LOOK} · {came}")
            self.assertEqual((closes(scene), asks(scene)), (bool(yes), []))
            self.assertEqual(beyond(asked_rows(scene)), [f"{why} · {came}"] if yes else [why])
            self.assertEqual((back(scene)[0], asks(scene), closes(scene)), (False, [], bool(yes)))

    def test_to_do_without_it_is_no_yes_to_one_found_before(self):  # case 14b
        scene = self.found([said(2)], FAILED)
        back(scene, (STEP, "search.js", f"// made up\n{SAVING}"), stop_hook_active=True)
        back(scene, stop_hook_active=True)
        why = f"not reviewed · {words.REVIEW_SILENT}"
        self.assertEqual(asks(scene), [*asked(3), (LOOK, ACCEPT, [why])])
        settled(scene, 1)
        self.assertEqual(
            ([each.one["sentence"] for each in added.left(seen_now(scene))], closes(scene)), ([NEWLY], False)
        )
        self.assertIn(f"{SAVED} · {OUT}".replace(":2", ":3"), beyond(asked_rows(scene)))

    def test_it_names_its_plan_beside_another(self):
        mock.patch.stopall()
        scene = laid(self, [R], [(STEP, ["R1"])])
        approve(scene, [entry("R2", "The list is sorted.", rests=T)], [(KEEPS, ["R2"])])
        scene.fakes(claude={"reviews": ["yes"], "added": [FAILED]})
        back(scene, (STEP, "search.js", SAVING))
        ((_, _, (line,)),) = asks(scene)
        self.assertEqual(line, f"not reviewed · {words.REVIEW_SILENT} · the plan of «{TASK}»")


class WhoseTests(Case):
    def test_it_waits_while_another_session_has_the_plan_or_the_picker_another(self):
        scene = self.left([said(2)])

        def asks_of(session):
            return settle.ask(seen_now(scene), session, [], set(), set())

        self.assertIsNone(asks_of("another"))
        with mock.patch.object(settle.watch, "waiting", return_value=["9"]):
            self.assertIsNone(asks_of(scene.session))
        self.assertIsNotNone(asks_of(scene.session))


if __name__ == "__main__":
    unittest.main()
