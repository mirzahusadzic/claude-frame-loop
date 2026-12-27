"""The work a step's review is given, end to end through the hooks: rebuilt from the hooks' own snapshots alone, so no
row of a log adds work or takes it away, asked once however many turns end at once, never written through a link, and
owed to the next turn's end where it could not be asked."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import subprocess
import time
import unittest
from unittest import mock

import launch
import link
from reviewed import asked, locked_out
from scene import ROOT, Scene, claim, never_finished, plan, told_pieces
from test_footprint import work_on
from test_judged import judging, row_id
from test_pieces import P, R, S

from frameloop import claims, machine, piece, review, steps, watch, words, work


def turns(scene) -> list:
    return [row for row in machine.logged(scene.where) if row.get("event") == "turn"]


class PlaceTests(unittest.TestCase):
    """A step's work is git's, whatever a path of it is: a repository of its own is known by the commit it names."""

    def test_a_repository_of_its_own_in_a_pieces_work_is_known_by_the_commit_it_names(self):
        never_finished(self)
        scene, handle = judging(self)
        lib = scene.outside / "lib"
        lib.mkdir()
        scene.git("init", "-q", "-b", "main", cwd=lib)
        (lib / "lib.py").write_text("one\n", "utf-8")
        scene.git("add", "-A", cwd=lib)
        scene.git("commit", "-q", "-m", "One", cwd=lib)
        scene.git("-c", "protocol.file.allow=always", "submodule", "-q", "add", str(lib), "vendor")
        scene.commit("A library of its own")
        scene.ended()  # the setup's turn ends, as a real one does: the library lies before the turn under test

        def bumped():
            scene.shell(f": frame-loop carries {handle}", call="carries")
            (scene.project / "vendor" / "lib.py").write_text("two\n", "utf-8")
            scene.git("commit", "-q", "-am", "Two", cwd=scene.project / "vendor")
            scene.shell(f": frame-loop done {handle}", call="done")

        lines = scene.turn(bumped).splitlines()
        self.assertTrue(lines[0].startswith(words.TURN), lines)
        held = work.chain(scene.project, scene.where)
        # the library added after the plan's approval, while no piece was carried, is no piece's; its bump is
        self.assertEqual(piece.footprint(scene.project, scene.where, held, row_id(scene, P)), ["vendor"])
        self.assertEqual(scene.standing("", P).tension, "fulfilled")
        (scene.project / "vendor" / "lib.py").write_text("three\n", "utf-8")
        scene.git("commit", "-q", "-am", "Three", cwd=scene.project / "vendor")
        self.assertEqual(scene.standing("", P).tension, "opened")  # another commit named: it moved


class TurnEndTests(unittest.TestCase):
    """The turn's end with the check on, from the hook's start inside STOP_SECONDS and from rows the watch recorded."""

    def test_a_change_row_another_hand_appends_adds_no_work(self):
        scene, handle = judging(self)
        empty = work.git(scene.project, "mktree", more=work.store(scene.project, scene.where), given="").strip()
        forged = [
            {"event": "ticked", "claim": row_id(scene, P), "place": ""},
            {
                "event": "change",
                "place": "",
                "before": empty,
                "after": empty,
                "carries": [row_id(scene, P)],
                "session": "x",
            },
        ]
        with (scene.where / machine.LOG).open("a", encoding="utf-8") as log:
            log.write("".join(json.dumps(row) + "\n" for row in forged))
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        (call,) = scene.calls()  # its own change alone: no row adds work
        self.assertEqual(json.loads(call["stdin"])["patch"].count("diff --git"), 1)

    def test_a_file_git_hides_counts_as_work_and_never_reaches_the_review(self):
        never_finished(self)
        scene, handle = judging(self)
        exclude = scene.project / ".git" / "info" / "exclude"
        exclude.write_text("private.py\nlimits/\n", "utf-8")
        hidden = {"private.py": "kept = 'made-up-one'\n", "limits/daily.py": "kept = 'made-up-two'\n"}
        work_on(scene, {"list.py": "notes = sorted(notes)\n", **hidden}, f"carries {handle}", f"done {handle}")
        (call,) = scene.calls()
        self.assertIn("sorted(notes)", call["stdin"])
        for gone in ("private.py", "limits/daily.py", "made-up-one", "made-up-two"):
            self.assertNotIn(gone, call["stdin"])
        self.assertEqual(scene.standing("", P).tension, "fulfilled")
        scene.write("private.py", "kept = 'made-up-three'\n")
        self.assertEqual(scene.standing("", P).tension, "opened")  # its own work all the same

    def test_the_turns_time_runs_from_the_hooks_start_so_a_slow_snapshot_leaves_the_review_none(self):
        scene, handle = judging(self)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.write("list.py", "notes = sorted(notes)\n")
        for marker in (f"carries {handle}", f"done {handle}"):
            scene.shell(f": frame-loop {marker}", call=marker)
        late, real, snapshot = [0.0], time.monotonic, work.snapshot

        def slow(*args):
            made = snapshot(*args)
            late[0] += 600  # the snapshot took the hook's whole time
            return made

        with mock.patch("time.monotonic", lambda: real() + late[0]), mock.patch.object(work, "snapshot", slow):
            lines = scene.ended().splitlines()
        self.assertEqual(scene.calls(), [])
        self.assertTrue(any(words.NO_TIME in line for line in lines), lines)


class ChainTests(unittest.TestCase):
    """The work is taken from git, not from a log: a step's work is rebuilt from the snapshots the hooks committed
    into the tool's own store; no row, and no bound of the watch's entries, adds work or takes it away."""

    def made_up_tree(self, scene):
        """A tree of code no working tree holds, made by a shell into the project's own store."""

        def git(*args, given=None):
            return subprocess.run(
                ["git", *args],
                cwd=scene.project,
                input=given,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            ).stdout.strip()

        blob = git("hash-object", "-w", "--stdin", given="def count_per_client(requests):\n    return totals\n")
        return git("mktree", given=f"100644 blob {blob}\tcount_per_client.py\n")

    def test_a_steps_work_is_rebuilt_from_the_hooks_own_snapshots_and_no_row_adds_any(self):
        scene, handle = judging(self)
        work_on(scene, {"README.md": "a first change\n"})
        fake = self.made_up_tree(scene)
        rows = (
            {
                "event": "change",
                "place": "",
                "before": fake,
                "after": fake,
                "carries": [row_id(scene, P)],
                "session": scene.session,
            },
            {"event": "turn", "session": scene.session, "tree": fake, "said": ""},
        )
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.call(lambda: watch.kept(scene.where, (), rows=rows), call="forge")  # through the hooks' own writer
        scene.shell(f": frame-loop carries {handle}", call=f"carries {handle}")
        scene.write("list.py", "one small real change\n")
        scene.shell(f": frame-loop done {handle}", call=f"done {handle}")
        scene.hook("Stop")
        handed = " ".join(call["stdin"] for call in scene.calls())
        self.assertNotIn("count_per_client", handed)
        self.assertIn("one small real change", handed)

    def test_a_turn_of_many_calls_runs_what_holds_and_keeps_its_work(self):
        scene, handle = judging(self, passes=False)
        scene.hook("UserPromptSubmit", prompt="A long task.")
        scene.shell(f": frame-loop carries {handle}", call="carries")  # declared at the start of a long turn
        scene.write("list.py", "broken\n")
        for n in range(watch.KEEP):  # twice as many entries as the watch keeps
            scene.hook("PreToolUse", tool_name="Read", tool_use_id=f"c{n}", tool_input={})
            scene.hook("PostToolUse", tool_name="Read", tool_use_id=f"c{n}", tool_input={}, tool_response={})
        scene.shell(f": frame-loop done {handle}", call="done")
        said = scene.ended()
        self.assertIn(
            words.check_lines("command", "The list tests pass.", "failed", [])[0], told_pieces(said)
        )  # a fault line, after the turn's
        self.assertEqual(work.chain(scene.project, scene.where).snaps[-1].carries, (row_id(scene, P),))  # its work kept

    def test_where_the_chain_cannot_be_followed_the_turn_says_the_work_before_could_not_be_found(self):
        scene, handle = judging(self)
        work_on(scene, {"README.md": "a first change\n"})
        (scene.where / machine.SNAPSHOTS).write_text("0" * 40 + "\n", "utf-8")  # a head that names no commit
        lines = work_on(scene, {"list.py": "changed\n"}, f"carries {handle}", f"done {handle}")
        self.assertIn(words.BASE_GONE.format(base=words.BASE_PROMPT), lines[1:])  # a fault line after the turn's


class LinkTests(unittest.TestCase):
    """No write follows a link planted in the machine folder or under the frame: the check says why the step was not
    reviewed, and the writer of the frame writes nothing."""

    def test_no_write_follows_a_link_planted_in_the_machine_folder_and_the_line_says_why(self):
        for folder in (machine.REVIEWS, review.RUNS_IN):
            with self.subTest(folder=folder):
                scene, handle = judging(self)
                elsewhere = scene.outside / f"elsewhere-{folder}"
                elsewhere.mkdir()
                link.make(self, scene.where / folder, elsewhere, directory=True)
                lines = work_on(scene, {"list.py": "changed\n"}, f"carries {handle}", f"done {handle}")
                self.assertEqual((list(elsewhere.iterdir()), scene.calls()), ([], []))  # and no call is paid for
                scene.told_unread(lines, P, words.MACHINE_LINKED)
                self.assertNotEqual(scene.standing("", P).tension, "fulfilled")

    def test_the_writer_writes_no_frame_file_through_a_link_under_the_frame(self):
        scene = Scene(self)
        ident = scene.propose(plan())["id"]
        elsewhere = scene.outside / "elsewhere"
        elsewhere.mkdir()
        link.make(self, scene.project / ".frame", elsewhere, directory=True)
        said = scene.approving(ident, "--ticked", "0")
        self.assertEqual((said[0], said[1]["written"], list(elsewhere.iterdir())), (1, [], []))  # refused, in JSON


class OnceTests(unittest.TestCase):
    def test_two_turn_ends_at_once_make_one_review(self):
        scene, handle = judging(self)
        scene.fakes(claude={"sleep": 2})
        other = "a-second-session"
        for session in (scene.session, other):
            scene.session, mine = session, scene.session
            scene.hook("UserPromptSubmit", prompt="Work.")
            scene.shell(f": frame-loop carries {handle}", call=f"{session}-carries")
            if session != other:  # the work, in the first session's window
                scene.write("list.py", "notes = sorted(notes)\n")
            scene.shell(f": frame-loop done {handle}", call=f"{session}-done")
            scene.session = mine
        running = []
        for session in (scene.session, other):
            event = {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": session}
            running.append(
                subprocess.Popen(
                    launch.argv(ROOT / "hooks" / "run.sh"),
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    env=dict(os.environ),
                )
            )
            running[-1].stdin.write(json.dumps(event))
            running[-1].stdin.close()
        answers = []
        for each in running:
            answers.append(each.stdout.read())  # to its end, as the hook's process ends
            each.stdout.close()
            each.wait(timeout=120)
        said = [row.get("said") for row in turns(scene)]
        self.assertEqual(asked(scene), [[R, S]], {"answers": answers, "turns": said})  # where not, what each told


class OwedTests(unittest.TestCase):
    """With the check on, a review that could not be asked at a turn's end is a failure: told with its reason in the
    turn's line and the band's alert, never as a bare "not read", owed, and asked at the next turn's end."""

    def unasked(self):
        scene, handle = judging(self)
        with locked_out():
            lines = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        return scene, lines

    def test_a_check_that_could_not_run_is_a_failure_stays_owed_and_runs_at_the_next_turns_end(self):
        scene, lines = self.unasked()
        said = words.check_failed(1, words.READING_LOCKED)
        self.assertIn(said, lines[1:])  # a fault line of its own, after the turn's
        self.assertFalse(any("not read" in each for each in lines[0].split(words.SEP)))
        self.assertEqual(machine.live(scene.where, scene.session)["alert"], said)  # the same
        self.assertEqual(turns(scene)[-1]["owed"], [["", row_id(scene, P)]])
        scene.turn(lambda: None)  # no work changed in this turn: what is owed is checked all the same
        self.assertEqual((scene.standing("", P).tension, asked(scene)), ("fulfilled", [[R, S]]))
        self.assertNotIn("owed", turns(scene)[-1])

    def test_what_is_owed_stays_owed_while_the_check_is_off(self):
        scene, _ = self.unasked()
        machine.set_switch(scene.where, False)
        scene.turn(lambda: None)
        self.assertEqual(turns(scene)[-1]["owed"], [["", row_id(scene, P)]])  # carried over: their switch is off
        self.assertEqual(scene.calls(), [])


class NamedTests(unittest.TestCase):
    def test_handles_grow_past_a_shared_prefix_so_each_claim_has_one_name(self):
        ids = {"A first row.": "abcdef0a" + "1" * 56, "A second row.": "abcdef0b" + "2" * 56}
        tree = claims.Tree(
            frames={
                "limits": {
                    "claims": [
                        {"words": "A first row.", "owner": "work", "narrows": None},
                        {"words": "A second row.", "owner": "work", "narrows": None},
                    ]
                }
            }
        )
        with mock.patch.object(claims, "claim_id", side_effect=lambda place, said: ids[said]):
            found = steps.handles(tree)
        self.assertEqual(
            found,
            {
                ("limits", ids["A first row."]): "abcdef0a",
                ("limits", ids["A second row."]): "abcdef0b",
            },
        )

    def test_a_row_is_reviewed_only_where_it_is_an_open_row_of_the_persons(self):
        rows = [
            claim("A row.", step=None),
            claim("A row put to rest.", step=None, state="rest", ground="Done.", whose="person"),
        ]
        held = {**claims.empty_pieces(""), "claims": rows}
        tree = claims.Tree(frames={"": held})
        ticks = set(claims.ticks("", held))
        named = {
            ("", claims.claim_id("", said)) for said in ("A row.", "A row put to rest.", "No row has these words.")
        }
        self.assertEqual([each["words"] for _, _, each in steps.persons(tree, ticks, named)], ["A row."])
        self.assertEqual(steps.persons(tree, set(), named), [])
        self.assertEqual(steps.persons(tree, ticks, {("gone", "a-claim-id")}), [])


if __name__ == "__main__":
    unittest.main()
