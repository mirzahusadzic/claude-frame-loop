"""What Claude cannot clear is asked of the person by itself: a secret in the code goes back to Claude with its file,
line and kind first, and what is left once the repairs end, or what no review could answer for, is asked in the picker.
A yes settles the step and it is never told as passed; a no leaves it open until it changed."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import unittest

from reviewed import FINDS, KEEPS, ONE, answers, ends, planned, states, told, work
from scene import lay

from frameloop import claims, hooks, machine, proposal, settle, watch, words

KEY = "AKIA" + "ABCDEFGHIJKLMNOP"  # made up, and never whole in this file
SILENT = {"structured_output": {}}  # an answer with no yes or no for any row
NO = told(("no", "The order is lost."), ("yes",))


def held(out: dict) -> bool:
    return out.get("decision") == "block"


def asks(scene) -> list:
    """What the picker would open by itself: each step asked about, as (its words, its question, the lines under it)."""
    ident = scene.by_hand("line", scene.session)[1]["asks"]
    if ident is None:
        return []
    shown = scene.by_hand("show", ident)[1]["proposal"]
    return [(item["words"], item["ask"], ask["told"]) for item, ask in zip(shown["items"], shown[proposal.ASKS])]


def asks_now(scene) -> list:
    """The steps the next turn's end asks about, by their words."""
    scene.turn(lambda: None)
    return [said for said, *_ in asks(scene)]


def answered(scene, *yes) -> str:
    """The person's OK over what is asked, yes to the steps numbered: what is sent of it in their voice."""
    ident = scene.by_hand("line", scene.session)[1]["asks"]
    code, said = scene.approving(ident, "--ticked", ",".join(map(str, yes)))
    assert code == 0, said
    return said["said"]


def silent(test):
    """A plan whose first step was reviewed with no answer."""
    scene = planned(test)
    answers(scene, SILENT)
    work(scene, KEEPS, "notes = []\n")
    return scene, *ends(scene)


class SecretTests(unittest.TestCase):
    def test_a_secret_goes_back_with_its_file_line_and_kind_and_never_itself(self):
        scene = planned(self)
        work(scene, KEEPS, f'KEY = "{KEY}"\n')
        out, block = ends(scene)
        self.assertTrue(held(out), block)
        self.assertIn("line held back (an AWS key) · keep.py:1", block)
        self.assertTrue(block.endswith(words.BLOCK_GOES_ON), block)
        self.assertNotIn(KEY, json.dumps(out))
        self.assertEqual(scene.calls(), [])  # nothing left this computer
        self.assertEqual(asks(scene), [])  # Claude mends it first
        work(scene, KEEPS, "notes = []\n")
        self.assertFalse(held(ends(scene, stop_hook_active=True)[0]))
        self.assertEqual(states(scene)[KEEPS], "fulfilled")

    def test_each_place_is_named_by_its_kind(self):
        scene = planned(self)
        work(scene, KEEPS, f'KEY = "{KEY}"\n\nOTHER = "{KEY[:-1]}Q"\n')
        self.assertIn("line held back (an AWS key) · keep.py:1, 3", ends(scene)[1])

    def test_one_that_stays_is_asked_about_once_the_repairs_end(self):
        scene = planned(self)
        for n in (1, 2):
            work(scene, KEEPS, f'KEY{n} = "{KEY}"\n')
            self.assertTrue(held(ends(scene, stop_hook_active=n > 1)[0]))
        work(scene, KEEPS, f'KEY3 = "{KEY}"\n')
        self.assertFalse(held(ends(scene, stop_hook_active=True)[0]))
        found = [(KEEPS, words.ACCEPT_ASK, ["not reviewed · line held back (an AWS key) · keep.py:1"])]
        self.assertEqual(asks(scene), found)

    def test_one_in_a_line_only_taken_out_is_nothing_to_mend_and_is_asked_about(self):
        scene = planned(self, files={"keep.py": f'KEY = "{KEY}"\n'})
        work(scene, KEEPS, "")
        out, block = ends(scene)
        self.assertFalse(held(out), block)
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS])


class AskedTests(unittest.TestCase):
    def test_a_step_no_review_could_answer_for_is_asked_about_at_once(self):
        scene, out, block = silent(self)
        self.assertFalse(held(out), block)
        ((said, question, lines),) = asks(scene)
        self.assertEqual((said, question), (KEEPS, words.ACCEPT_ASK))
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("not reviewed · "), lines)

    def test_one_declared_done_with_nothing_changed_goes_back_and_is_then_asked_about(self):
        scene = planned(self)
        scene.declare("", KEEPS)
        scene.done(KEEPS)
        out, block = ends(scene)
        self.assertTrue(held(out), block)
        self.assertIn(words.NO_WORK, block)
        self.assertEqual(asks(scene), [])
        self.assertFalse(held(ends(scene, stop_hook_active=True)[0]))  # Claude left it so
        self.assertEqual(asks(scene), [(KEEPS, words.ACCEPT_ASK, [f"not reviewed · {words.NO_WORK}"])])

    def test_a_step_that_still_fails_is_asked_about_once_the_repairs_end(self):
        scene = planned(self)
        answers(scene, NO)
        for n in (1, 2):
            work(scene, KEEPS, f"notes = []  # {n}\n")
            self.assertTrue(held(ends(scene, stop_hook_active=n > 1)[0]))
            self.assertEqual(asks(scene), [])
        work(scene, KEEPS, "notes = []  # 3\n")
        self.assertFalse(held(ends(scene, stop_hook_active=True)[0]))
        ((said, question, lines),) = asks(scene)
        self.assertEqual((said, question), (KEEPS, words.CLOSE_ASK))
        self.assertEqual(lines, ["failed · A new note goes after the last one.", "«The order is lost.»"])

    def test_a_command_that_still_fails_is_named(self):
        scene = planned(self, command="false")
        for n in (1, 2, 3):
            work(scene, KEEPS, f"notes = []  # {n}\n")
            ends(scene, stop_hook_active=n > 1)
        self.assertEqual(asks(scene), [(KEEPS, words.CLOSE_ASK, ["failed · The tests of step 1 pass."])])

    def test_what_passed_is_not_asked_about(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.assertEqual(asks(scene), [])

    def test_a_step_not_begun_is_not_asked_about(self):
        scene, *_ = silent(self)
        self.assertNotIn(FINDS, [said for said, *_ in asks(scene)])

    def test_it_stays_asked_until_it_is_answered(self):
        scene, *_ = silent(self)
        first = scene.by_hand("line", scene.session)[1]["asks"]
        scene.turn(lambda: None)
        self.assertEqual(scene.by_hand("line", scene.session)[1]["asks"], first)  # the same ask, not another

    def test_one_that_failed_stays_asked_after_a_turn_that_did_nothing(self):
        scene = planned(self)
        answers(scene, NO)
        for n in (1, 2, 3):
            work(scene, KEEPS, f"notes = []  # {n}\n")
            ends(scene, stop_hook_active=n > 1)
        first = scene.by_hand("line", scene.session)[1]["asks"]
        scene.turn(lambda: None)
        self.assertEqual(scene.by_hand("line", scene.session)[1]["asks"], first)

    def test_two_steps_are_asked_about_together(self):
        scene, *_ = silent(self)
        work(scene, FINDS, "found = []\n")
        ends(scene)
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS, FINDS])

    def test_one_with_the_check_off_is_not_asked_about(self):
        scene = planned(self, on=False)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.assertEqual(asks(scene), [])

    def test_while_the_picker_holds_a_plan_nothing_new_is_asked(self):
        scene = planned(self)
        word = json.dumps(machine.copies(scene.where))
        look = ("look", "--session", scene.session, "--waiting")
        scene.by_hand(*look, "9", given=word)
        answers(scene, SILENT)
        work(scene, KEEPS, "notes = []\n")
        ends(scene)
        self.assertEqual(asks(scene), [])
        scene.by_hand(*look, "", given=word)
        scene.turn(lambda: None)
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS])


class AnsweredTests(unittest.TestCase):
    def test_a_yes_settles_the_step_and_it_is_never_told_as_passed(self):
        scene, *_ = silent(self)
        self.assertEqual(answered(scene, 0), f"I answered in the picker:\n  1  {KEEPS} · accepted without a review")
        self.assertEqual(states(scene)[KEEPS], "unreviewed")
        row = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == KEEPS)
        self.assertEqual((row["state"], row["whose"]), ("rest", "person"))
        self.assertEqual(asks(scene), [])
        answers(scene, "yes")
        work(scene, FINDS, "found = []\n")
        block = ends(scene)[1]
        self.assertIn("1 of 2 tasks passed", block)  # in the very turn they answered in, before any other message
        self.assertNotIn("passed  1", block)
        self.assertEqual(asks(scene), [])

    def test_a_yes_to_one_that_failed_closes_it(self):
        scene = planned(self)
        answers(scene, NO)
        for n in (1, 2, 3):
            work(scene, KEEPS, f"notes = []  # {n}\n")
            ends(scene, stop_hook_active=n > 1)
        self.assertEqual(answered(scene, 0), f"I answered in the picker:\n  1  {KEEPS} · closed")
        self.assertEqual(states(scene)[KEEPS], "rest")

    def test_a_yes_is_no_change_of_the_plan(self):
        scene, *_ = silent(self)
        answered(scene, 0)
        seen = hooks.see(scene.project)
        self.assertEqual(claims.drift(seen.tree.frames[""], seen.sets[""], seen.ticks, ""), [])

    def test_a_no_leaves_it_open_and_it_is_asked_about_only_once_it_changed(self):
        scene, *_ = silent(self)
        self.assertEqual(answered(scene), f"I answered in the picker:\n  1  {KEEPS} · left open")
        self.assertEqual(states(scene)[KEEPS], "unreviewed")
        self.assertEqual(asks(scene), [])
        scene.turn(lambda: None)
        self.assertEqual(asks(scene), [])
        scene.turn(lambda: work(scene, KEEPS, "notes = list()\n"))
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS])

    def test_one_left_open_is_not_sent_back_either(self):
        scene = planned(self)
        answers(scene, NO, NO, NO, "yes")
        for n in (1, 2, 3):
            work(scene, KEEPS, f"notes = []  # {n}\n")
            ends(scene, stop_hook_active=n > 1)
        answered(scene)
        scene.hook("UserPromptSubmit", prompt="Now the search.")
        work(scene, FINDS, "found = []\n")
        self.assertFalse(held(ends(scene)[0]))
        self.assertEqual(asks(scene), [])

    def test_a_yes_and_a_no_are_kept_together(self):
        scene, *_ = silent(self)
        work(scene, FINDS, "found = []\n")
        ends(scene)
        self.assertEqual(
            answered(scene, 1),
            f"I answered in the picker:\n  1  {KEEPS} · left open\n  2  {FINDS} · accepted without a review",
        )
        self.assertEqual(asks(scene), [])

    def test_a_step_that_changed_after_it_was_shown_is_left_as_it_is(self):
        scene, *_ = silent(self)
        scene.write("keep.py", "notes = list()\n")
        self.assertEqual(answered(scene, 0), f"I answered in the picker:\n  1  {KEEPS} · {words.ANSWERS['moved']}")
        row = next(each for each in claims.load(scene.project).frames[""]["claims"] if each["words"] == KEEPS)
        self.assertEqual(row["state"], "open")

    def test_an_ok_over_another_question_than_the_one_shown_answers_nothing(self):
        scene, *_ = silent(self)
        ident = scene.by_hand("line", scene.session)[1]["asks"]
        code, said = scene.by_hand("approve", ident, "--ticked", "0", "--shown", "another:question")
        self.assertEqual((code, said["approved"]), (1, 0))
        self.assertIn(words.changed_since_shown(ident), said["said"])
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS])

    def test_a_step_changed_as_the_yes_is_written_is_closed_by_nobody(self):
        scene, *_ = silent(self)
        ident = scene.by_hand("line", scene.session)[1]["asks"]
        shown = scene.by_hand("show", ident)[1]["shown"]
        frame = scene.framed()
        next(each for each in frame["claims"] if each["words"] == KEEPS)["predicts"] = "open"
        (scene.project / ".frame" / "frame.json").write_text(claims.canonical(frame), "utf-8")
        with self.assertRaisesRegex(proposal.Refused, words.CLOSE_STALE):
            proposal.tick(scene.project, scene.where, ident, [0], shown, strict=True)
        self.assertEqual(scene.framed(), frame)

    def test_a_no_given_in_two_windows_is_written_once(self):
        scene, *_ = silent(self)
        ident = scene.by_hand("line", scene.session)[1]["asks"]
        kept = scene.where / machine.LEFT_OPEN
        first = scene.approving(ident, "--ticked", "")[1]["said"]
        written = kept.stat()
        self.assertEqual(scene.approving(ident, "--ticked", "")[1]["said"], first)
        self.assertEqual((kept.stat().st_ino, kept.stat().st_mtime_ns), (written.st_ino, written.st_mtime_ns))

    def test_no_other_hand_leaves_a_step_open(self):
        scene, *_ = silent(self)
        seen = hooks.see(scene.project)
        ((_, how),) = settle.steps(seen).values()
        forged = {how["plan"]: {how["step"]: settle.mark(how)}}
        (scene.where / machine.LEFT_OPEN).write_text(json.dumps(forged) + "\n", "utf-8")
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS])
        out = scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertIn(words.OWN_THINGS[machine.LEFT_OPEN], json.dumps(out))

    def test_no_hook_answers_it(self):
        scene, *_ = silent(self)
        ident = scene.by_hand("line", scene.session)[1]["asks"]
        code, _ = scene.approving(ident, "--ticked", "0", marked=True)
        self.assertEqual(code, 1)
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS])


class LeftOutTests(unittest.TestCase):
    def test_a_step_an_older_release_left_without_a_review_is_not_asked_about(self):
        scene, *_ = silent(self)
        (path,) = (scene.where / machine.REVIEWS).rglob("*.json")
        old = {key: said for key, said in json.loads(path.read_text("utf-8")).items() if key != "cause"}
        name = path.relative_to(scene.where).as_posix()
        watch.kept(scene.where, (name,), lambda: machine.keep_json(path, old))  # as its own hook wrote it
        self.assertIsNone(settle.ask(hooks.see(scene.project), "another session", [], set(), set()))
        self.assertIsNotNone(settle.ask(hooks.see(scene.project), "another session", [], {KEEPS}, set()))

    def test_one_whose_task_the_person_closed_is_not_asked_about(self):
        scene, *_ = silent(self)
        close = lay([], [], title="Close it", reason={"words": "It is not needed.", "about": ONE}, asked="Close it.")
        ident = scene.propose(close)["id"]
        shown = scene.by_hand("show", ident)[1]["proposal"]
        self.assertEqual(scene.approving(ident, "--ticked", ",".join(map(str, range(len(shown["items"])))))[0], 0)
        self.assertEqual(asks_now(scene), [])

    def test_a_session_sends_no_ask_of_its_own(self):
        scene, *_ = silent(self)
        ident = scene.by_hand("line", scene.session)[1]["asks"]
        kept = json.loads((scene.where / "proposals" / f"{ident}.json").read_text("utf-8"))
        draft = scene.outside / "sent.json"
        draft.write_text(json.dumps({key: said for key, said in kept.items() if key != "id"}), "utf-8")
        code, said = scene.by_hand("propose", str(draft))
        self.assertEqual((code, said["id"]), (1, None))

    def test_one_another_open_session_works_on_is_not_asked_about_here(self):
        scene, *_ = silent(self)
        other = settle.ask(hooks.see(scene.project), "another session", [], set(), {KEEPS})
        self.assertIsNone(other)

    @unittest.skipIf(os.name == "nt", "chmod does not refuse a read on Windows")
    def test_one_with_a_file_nobody_can_read_goes_back_and_is_then_asked_about(self):
        scene = planned(self)
        work(scene, KEEPS, "notes = []\n")
        path = scene.project / "keep.py"
        self.addCleanup(path.chmod, 0o644)
        path.chmod(0)
        self.assertTrue(held(ends(scene)[0]))
        self.assertEqual(asks(scene), [])
        self.assertFalse(held(ends(scene, stop_hook_active=True)[0]))  # nothing was done about it
        ((said, question, lines),) = asks(scene)
        self.assertEqual((said, question), (KEEPS, words.ACCEPT_ASK))
        self.assertIn(words.SHUT_WHY, lines[0])
        self.assertEqual(scene.calls(), [])

    def test_what_a_session_left_asked_as_it_ended_is_asked_by_the_next(self):
        scene, *_ = silent(self)
        scene.hook("SessionEnd", reason="exit")
        scene.session = "the-next"
        scene.hook("SessionStart", source="startup")
        scene.turn(lambda: None)
        self.assertEqual([said for said, *_ in asks(scene)], [KEEPS])


if __name__ == "__main__":
    unittest.main()
