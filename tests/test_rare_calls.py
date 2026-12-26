"""The rare ends of a review's calls and of work that moves meanwhile: the record of who was asked unreadable or not
written, a call that breaks, stops or cannot go out, and a file moved, undone or closed while a turn or an OK goes on.
Each is reached as it would come about, and says what it came to, never an error."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from desk import FIRST, SECOND, Desk
from reviewed import FILES, KEEPS, planned, states, work
from reviewed import ends as ended_turn
from routed import MODEL, Router, ended, message, priced, verdicts
from scene import Scene, entry, lay

from frameloop import claims, hooks, ledger, lens, machine, once, proposal, review, router, watch, words
from frameloop import work as git

LENS = lens.OFFERED[0]
NAMED = router.Named(MODEL, "high")
CODE = "notes = []\n"
OLD = "first\nsecond\nthird\n"


class Asked(unittest.TestCase):
    """A plan of which a lens alone is ticked, of a reviewer of its own that is asked once a step."""

    def scene(self, *more):
        scene = planned(self)
        machine.set_lenses(scene.where, scene.framed()["claims"][0]["plan"], (LENS, *more), ())
        machine.set_reviewer(scene.where, NAMED, name=LENS, terms=lens.Terms(once=True))
        return scene

    def line(self, scene):
        """What the turn's end says of the lens."""
        (said,) = [" ".join(each.split()) for each in ended_turn(scene)[1].split("\n") if f"◦ {LENS}" in each]
        return said

    def meanwhile(self, scene, happens):
        """The step done, with what is sent for it answered by the router only once this has happened."""

        def answer(given):
            happens()
            return ended("completed", output=[message(verdicts(given))])

        machine.set_reviewer(scene.where, router.Named(MODEL, "low"))
        stand_in = Router(self, answer)
        work(scene, KEEPS, CODE)
        return stand_in

    def tells(self, scene, why):
        self.assertIn(why, self.line(scene))


class RecordTests(Asked):
    """The record of who was asked, which another hand spoils or the disk will not take."""

    def test_a_folder_in_its_place_sends_nothing(self):
        scene, stand_in = self.scene(), Router(self)
        work(scene, KEEPS, CODE)
        (scene.where / machine.ATTEMPTS).mkdir()
        self.tells(scene, words.ONCE["unsure"])
        self.assertEqual(stand_in.asked, [])
        self.assertEqual(hooks.again_told(scene.project), words.again_unsure())

    def test_one_the_disk_does_not_take_sends_nothing(self):
        scene, stand_in = self.scene(), Router(self)
        work(scene, KEEPS, CODE)
        with mock.patch.object(once, "_keep", side_effect=OSError("no room left")):
            self.tells(scene, words.ONCE["unsure"])
        self.assertEqual(stand_in.asked, [])

    def test_one_changed_while_the_call_is_out_keeps_no_answer_and_the_answer_is_told(self):
        scene = self.scene()
        file = scene.where / machine.ATTEMPTS
        stand_in = self.meanwhile(scene, lambda: file.write_text('{"version": 1, "attempts": []}\n', "utf-8"))
        self.tells(scene, words.LENS_NONE)
        self.assertEqual(len(stand_in.asked), 1)
        self.assertEqual(json.loads(file.read_text("utf-8"))["attempts"], [])  # left as that hand wrote it
        with self.assertRaises(once.Unsure):
            once.kept(scene.where)


class CallTests(Asked):
    """A call that breaks, is stopped or cannot go out."""

    def test_documents_past_the_limit_beside_the_code_keep_the_call_from_going_out(self):
        scene, stand_in = self.scene(lens.DOCUMENTS), Router(self)
        scene.declare("", KEEPS)
        scene.write("keep.py", CODE * 60)
        scene.write("docs/keep.md", "Keep the key safe.\n" * 80)  # neither is past it alone
        scene.done(KEEPS)
        with mock.patch.object(review, "LIMIT_BYTES", 2048):
            self.tells(scene, "with its documents, limit 2 KB")
        self.assertEqual(stand_in.asked, [])

    def test_a_link_put_where_calls_are_made_while_the_rows_are_reviewed_sends_nothing_more(self):
        scene = self.scene(lens.SCOPE)
        folder = scene.where / review.RUNS_IN

        def links():
            folder.rename(folder.with_name("moved"))
            folder.symlink_to(scene.outside)

        stand_in = self.meanwhile(scene, links)
        self.tells(scene, words.MACHINE_LINKED)
        self.assertEqual((len(stand_in.asked), once.kept(scene.where)), (1, []))

    def test_a_call_that_breaks_says_what_broke_and_the_turn_ends(self):
        scene, stand_in = self.scene(), Router(self)
        work(scene, KEEPS, CODE)
        with mock.patch.object(review, "request", side_effect=KeyError("made up")):
            self.tells(scene, words.REVIEW_BROKEN.format(error="KeyError"))
        self.assertEqual((stand_in.asked, once.kept(scene.where)), ([], []))

    def test_a_check_stopped_once_the_rows_were_answered_spends_nothing(self):
        scene = self.scene(lens.SCOPE)
        kept = (scene.where / machine.REVIEWS).rglob
        off = {"halted": lambda: any(kept("*.json")), "stopped_why": lambda: words.STOPPED}
        stand_in = self.meanwhile(scene, lambda: None)
        with mock.patch.multiple(review.running, **off):
            self.tells(scene, words.STOPPED)
        self.assertEqual((len(stand_in.asked), once.kept(scene.where)), (1, []))

    def test_a_check_stopped_as_the_call_was_to_go_out_sends_nothing_to_the_router(self):
        stand_in, asked = Router(self), review.request(KEEPS, ["A row."], "")
        with mock.patch.object(review.running, "halted", return_value=True):
            self.assertEqual(review._route(self.scene().where, asked, NAMED, 5, True, lens.AS_EVER), (None, {}))
        self.assertEqual(stand_in.asked, [])

    def test_one_more_attempt_at_a_step_with_no_work_left_says_that_nothing_would_be_sent(self):
        scene, _ = self.scene(), Router(self)
        work(scene, KEEPS, CODE)
        self.tells(scene, words.LENS_NONE)
        (scene.project / FILES[KEEPS]).unlink()
        scene.hook("UserPromptSubmit", prompt="Made up.")
        ended_turn(scene)
        self.assertIn(words.NO_WORK, hooks.again_told(scene.project))

    def test_prices_out_of_their_form_are_no_prices(self):
        Router(self, prices=[priced(MODEL, {"input": 1, "output": 2})])
        self.assertEqual(list(router.prices(pinned_home.HOME)), [MODEL])
        Router(self, prices=5)
        self.assertEqual(router.prices(pinned_home.HOME), {})

    def test_a_router_that_hangs_up_is_asked_again_and_an_answer_given_whole_on_the_way_is_taken(self):
        def asks():
            return router.ask(
                json.loads(router.order(pinned_home.HOME, NAMED, review.request(KEEPS, ["A row."], ""), 5))
            )

        def hangs_up(_):
            raise ConnectionAbortedError

        Router(self, hangs_up)
        said = asks()
        self.assertEqual((said["why"], said["again"]), ("cut", True))
        whole = {"type": "response.output_item.done", "item": message('{"items": {}}')}
        Router(self, ended("completed", whole, output=[]))
        self.assertEqual(asks()["structured_output"], {"items": {}})


class WorkTests(Asked):
    """Work that is moved, undone or closed while a turn or an OK goes on."""

    def test_a_file_closed_while_the_rows_are_reviewed_is_not_sent_to_the_lens_after_them(self):
        scene = self.scene(lens.SCOPE)
        file = scene.project / FILES[KEEPS]
        stand_in = self.meanwhile(scene, lambda: file.chmod(0))
        self.addCleanup(file.chmod, 0o644)
        self.tells(scene, words.SHUT_WHY)
        self.assertEqual((len(stand_in.asked), once.kept(scene.where)), (1, []))

    def test_a_step_that_brought_a_line_back_stays_passed_as_a_turn_begun_before_it_ends(self):
        desk = Desk(self, sessions=(SECOND,), files={"old.py": OLD})
        desk.scene.write("old.py", OLD.replace("second", "other"))  # by hand, once the second's turn had begun
        desk.prompt(FIRST)
        desk.carry(FIRST, KEEPS)
        desk.scene.write("old.py", OLD)  # by what a call of the first's started and left running, so no call tells it
        desk.done(FIRST, KEEPS)
        self.assertIn("passed 1", desk.ends(FIRST))
        desk.ends(SECOND)  # to that turn the file stands as it began, and the line is the step's all the same
        self.assertEqual(states(desk.scene)[KEEPS], "fulfilled")

    def test_a_file_written_outside_the_project_is_no_change_of_the_sessions_own(self):
        desk = Desk(self)
        begun = desk.begins(FIRST, "../outside.py")
        desk.write(SECOND, "find.py", "found = []\n")
        self.assertEqual(desk.ended(begun), "")
        self.assertEqual([row for row in desk.strays(FIRST) if row.get("before")], [])

    def test_a_snapshot_passed_by_anothers_each_time_leaves_the_newest_to_them(self):
        scene, real, others = self.scene(), git.mark, []

        def mark(project, where, tree, kind, session, *rest, **more):
            made = real(project, where, tree, kind, session, *rest, **more)
            if session == scene.session:
                others.append(real(project, where, tree, "prompt", "another-session"))
                watch.kept(where, (machine.SNAPSHOTS,), lambda: passed(where, others[-1]))
            return made

        def passed(where, commit):
            machine.write_whole(where / machine.SNAPSHOTS, commit + "\n")

        with mock.patch.object(git, "mark", side_effect=mark):
            scene.hook("UserPromptSubmit", prompt="And find them.")
        self.assertEqual(len(others), hooks.MARK_TRIES)
        self.assertEqual(git.head(scene.where), others[-1])

    def test_a_repository_inside_whose_own_file_cannot_be_read_is_no_worktree_of_the_projects(self):
        scene = Scene(self)
        scene.write("notes.py", OLD)
        scene.commit()
        scene.git("worktree", "add", "-q", "inside")
        inside = scene.project / "inside"
        self.assertTrue(git._own_worktree(scene.project, inside))
        self.addCleanup((inside / ".git").chmod, 0o644)
        (inside / ".git").chmod(0)
        self.assertFalse(git._own_worktree(scene.project, inside))

    def test_an_ok_whose_finished_plan_was_changed_as_it_was_read_and_put_back_writes_nothing(self):
        scene = self.scene()
        frame = scene.project / claims.file_of("")
        stood = frame.read_text("utf-8")
        plan = ledger.proposal_of(lay([entry("Y1", "Notes can be exported.")], [("Notes go out.", ["Y1"])]))
        ident, path = proposal.keep(scene.where, plan)

        def finished_now():  # as it read the frame while another hand's change stood there
            read = claims.load(scene.project).frames[""]
            read["claims"][0]["of"] = "Changed for a moment."
            return claims.plans(read), read, set()

        with self.assertRaises(proposal.Refused) as refused:
            shown = proposal.shown(path.read_bytes())
            proposal.tick(scene.project, scene.where, ident, [0], shown, finished_now=finished_now)
        self.assertEqual((refused.exception.args[0], frame.read_text("utf-8")), (words.FRAME_MOVED, stood))

    def test_a_switch_the_watch_could_not_record_is_an_error_and_counts_for_nothing(self):
        scene = self.scene()
        with mock.patch.object(watch, "_write", side_effect=OSError("no room left")), self.assertRaises(OSError):
            machine.set_switch(scene.where, False)
        self.assertTrue(watch.trust(scene.where, take=False).switch)


if __name__ == "__main__":
    unittest.main()
