"""A piece is checked once: its commands run at the turn's end that declares it done, and at no other, and a pass is
kept with that turn in the chain by the piece's address, so the same command at the same content is not run again. A
path rule is still held against every change."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import concurrent.futures
import json
import shlex
import unittest
from pathlib import Path
from unittest import mock

import launch
from reviewed import KEEPS, ONE, PLAN, ends, planned
from scene import Scene, by_command, by_paths, entry, lay, never_finished, told_pieces
from test_footprint import Q, chain, work_on
from test_pieces import UNTOUCHED, P, R, S

from frameloop import claims, machine, steps, words, work
from frameloop import piece as pieces


def row_id(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.row_id(place, row)


def handle_for(scene, said, place=""):
    return steps.handles(claims.load(scene.project))[(place, row_id(scene, said, place))]


def plan_of(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.plan_of(row)


RUN = Path(__file__).resolve().parent.parent / "hooks" / "run.sh"  # a hook as the host starts it, its own process


def counted(scene, on=False):
    """A piece P laid out and approved with a command that keeps a line outside the project for each run of it, and
    holds while a file `pass` lies beside that line; with `on`, approved with the check on as the person switched it.
    P's handle and the command as the frame holds it."""
    log, ok = shlex.quote(str(scene.outside / "runs.log")), shlex.quote(str(scene.outside / "pass"))
    items = [
        entry("R", R),
        entry("S", S),
        entry("C", "The list tests pass.", check=by_command("Run them.", f"echo run >> {log}; test -f {ok}")),
        entry("U", UNTOUCHED["words"], check=by_paths("Nothing under vendor.", UNTOUCHED["untouched"])),
    ]
    ident = scene.propose(lay(items, [(P, ["R", "S", "C"])]))["id"]
    if on:
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")  # the switch as the person set it, taken by the watch
    code, said = scene.approving(ident, "--ticked", "0")
    assert code == 0, said
    tree = claims.load(scene.project)
    return handle_for(scene, P), tree.frames[""]["holds"][0]


def runs(scene):
    path = scene.outside / "runs.log"
    return len(path.read_text("utf-8").splitlines()) if path.exists() else 0


def passing(scene, yes=True):
    path = scene.outside / "pass"
    if yes:
        path.write_text("yes\n", "utf-8")
    elif path.exists():
        path.unlink()


def writing(test, command, files, *more, on=False):
    """A plan whose piece P carries the seen row R and a command that writes over the work, and each step of `more`,
    approved, and the piece done with `files` written as its own: the scene, the piece's handle, and what its done
    turn's end told."""
    scene = Scene(test)
    items = [entry("R", R), entry("C", "The list tests pass.", check=by_command("Run it.", command))]
    items += [entry("S", S)] if more else []
    ident = scene.propose(lay(items, [(P, ["R", "C"]), *more]))["id"]
    test.assertEqual(scene.approving(ident, "--ticked", ",".join(map(str, range(1 + len(more)))))[0], 0)
    if on:
        machine.set_switch(scene.where, True)
        scene.fakes()
    handle = handle_for(scene, P)
    return scene, handle, "\n".join(work_on(scene, files, f"carries {handle}", f"done {handle}"))


def moved(scene) -> bool:
    """Whether a piece stands moved since its last done, at the chain's newest snapshot."""
    tree, held = claims.load(scene.project), chain(scene)
    found = steps.pieces_now(scene.project, scene.where, tree, held.snaps[-1].tree, [], set(), False)
    return any(each.moved for each in found.values())


class CheckedOnceTests(unittest.TestCase):
    def test_a_pieces_command_runs_once_as_it_is_done_and_at_no_other_turn(self):
        scene = Scene(self)
        handle, command = counted(scene)
        passing(scene)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}")
        self.assertEqual(runs(scene), 0)  # a turn of its work runs none of its commands
        said = work_on(scene, {"list.py": "notes = sorted(notes, key=added)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(runs(scene), 1)
        self.assertIn(words.HELD_CHECKS.format(n=2, m=2), said[0].split(words.SEP))  # its command, and the path rule
        work_on(scene, {"other.py": "unrelated\n"}, f"carries {handle}")
        self.assertEqual(runs(scene), 1)

    def test_a_pass_kept_at_an_address_is_not_run_again_and_new_content_is(self):
        never_finished(self)
        scene = Scene(self)
        handle, command = counted(scene)
        passing(scene)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(runs(scene), 1)
        key = claims.digest(
            "checked", claims.hold_tick("", command), dict(chain(scene).snaps[-1].addresses)[row_id(scene, P)]
        )
        self.assertEqual(dict(chain(scene).snaps[-1].checked), {key: "held"})
        self.assertEqual(pieces.kept(chain(scene)), {key})
        work_on(scene, {"list.py": "notes = reversed(notes)\n"})  # open again
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")  # as done
        self.assertEqual(runs(scene), 1)  # the same command at the same content: checked once
        self.assertIn(words.HELD_CHECKS.format(n=2, m=2), said[0].split(words.SEP))  # held as kept, and the path rule
        work_on(scene, {"list.py": "notes = list(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(runs(scene), 2)

    def test_a_command_that_fails_at_done_is_kept_failing_and_runs_at_the_next_done(self):
        scene = Scene(self)
        handle, command = counted(scene)
        said = work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertIn(
            words.check_lines("command", command["words"], "failed", [])[0], told_pieces("\n".join(said))
        )  # a line of its own
        key = claims.hold_tick("", command)
        self.assertEqual(machine.lasts(scene.where)[key]["result"], "failed")
        self.assertEqual(pieces.kept(chain(scene)), set())  # no pass is kept
        passing(scene)
        work_on(scene, {}, f"done {handle}")  # done again, nothing changed: it runs again, and holds
        self.assertEqual(runs(scene), 2)
        self.assertNotIn(key, machine.lasts(scene.where))

    def test_a_command_the_shell_cannot_find_or_execute_is_not_started_never_failed_work(self):
        for command, code in (("no-such-program-of-frame-loop --check", 127), ("exit 126", 126)):
            with self.subTest(code=code):
                scene = Scene(self)
                items = [entry("R", R), entry("C", "The list tests pass.", check=by_command("Run them.", command))]
                ident = scene.propose(lay(items, [(P, ["R", "C"])]))["id"]
                self.assertEqual(scene.approving(ident, "--ticked", "0")[0], 0)
                handle = handle_for(scene, P)
                said = "\n".join(work_on(scene, {"list.py": "x\n"}, f"carries {handle}", f"done {handle}"))
                self.assertIn("frame-loop: check «The list tests pass.» · not run · not started", said)  # never failed
                self.assertNotIn(words.check_lines("command", "The list tests pass.", "failed", [])[0], said)

    def test_what_a_check_writes_is_told_once_as_the_commands_never_as_work_no_piece_carried(self):
        scene = Scene(self)
        writes = by_command("Run it.", "echo made > stamp.txt")  # a fair check that leaves a file behind
        items = [entry("R", R), entry("C", "The list tests pass.", check=writes)]
        ident = scene.propose(lay(items, [(P, ["R", "C"])]))["id"]
        self.assertEqual(scene.approving(ident, "--ticked", "0")[0], 0)
        handle = handle_for(scene, P)
        said = "\n".join(work_on(scene, {"list.py": "x\n"}, f"carries {handle}", f"done {handle}"))
        self.assertTrue((scene.project / "stamp.txt").exists())
        self.assertIn(words.commands_wrote(1), said)  # told once, as the commands' own
        self.assertFalse(any(line in said for line in (words.outside_plan(1), words.not_linked(1))))
        later = "\n".join(work_on(scene, {}))  # the next turn's end, nothing changed by anyone
        self.assertFalse(
            any(line in later for line in (words.outside_plan(1), words.not_linked(1)))
        )  # never the agent's change with no piece carried
        self.assertNotIn(words.commands_wrote(1), later)  # and told once only

    def test_a_step_whose_own_check_leaves_a_new_file_passes_in_the_same_turn(self):
        # the block once held the work from before the commands ran against the address they left, so the step read
        # open again right after its review passed
        scene = planned(self, command="echo built > built.txt", steps=PLAN[:1], tasks=(ONE,))
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = [1]\n")
        scene.done(KEEPS)
        _, shown = ends(scene)
        self.assertIn(words.commands_wrote(1).partition(" · ")[2], shown)
        self.assertNotIn(words.STATE_OPEN_AGAIN, shown)
        self.assertIn("1 of 1 task passed", shown)

    def test_a_command_that_rewrites_what_the_piece_wrote_never_opens_it(self):
        # the agent ran the command itself while it carried the piece, so the file is the piece's own lines; the run at
        # done writes them again otherwise, as a command whose output holds a time or a process id does at every run
        scene, handle, said = writing(self, "echo run $$ > out.dat", {"list.py": "x\n", "out.dat": "run 1\n"})
        self.assertIn(words.commands_wrote(1), said)  # told once, as the commands' own
        self.assertNotIn(words.STATE_OPEN_AGAIN, said)  # never open again at that done
        self.assertFalse(moved(scene))
        later = "\n".join(work_on(scene, {"notes.md": "a page\n"}))  # the next turn's end
        self.assertNotIn(words.STATE_OPEN_AGAIN, later)
        self.assertFalse(moved(scene))  # nor at the next

    def test_a_change_the_agent_makes_to_what_a_command_wrote_still_opens_the_piece(self):
        never_finished(self)
        scene, handle, _ = writing(self, "echo run $$ > out.dat", {"list.py": "x\n", "out.dat": "run 1\n"})
        self.assertFalse(moved(scene))  # the commands' write alone
        later = "\n".join(work_on(scene, {"out.dat": "run by hand\n"}, f"carries {handle}"))
        self.assertIn(words.piece_reopened(P, ["out.dat"]), later)  # the agent's own change, as before
        self.assertTrue(moved(scene))

    def test_a_command_run_again_beside_a_change_never_opens_its_piece(self):
        never_finished(self)
        first = {"list.py": "x\n", "out.dat": "run 1\n"}
        scene, _, _ = writing(self, "echo run $$ > out.dat", first, (Q, ["S"]))
        last = handle_for(scene, Q)  # the plan's last step, done beside its lines: its command runs again
        for text in ("x\nbeside\n", "x\nbeside\nagain\n"):  # and once more, on what it left last time
            said = "\n".join(work_on(scene, {"list.py": text}, f"carries {last}", f"done {last}"))
            self.assertIn(words.commands_wrote(1), said)  # and writes again
            self.assertNotIn(words.STATE_OPEN_AGAIN, said)
            self.assertFalse(moved(scene))

    def test_a_command_of_another_piece_that_rewrites_what_a_done_piece_wrote_never_opens_it(self):
        never_finished(self)
        scene = Scene(self)
        items = [
            entry("R", R),
            entry("C", "The list tests pass.", check=by_command("Run it.", "echo list ok > list-run.txt")),
            entry("S", S),
            entry("D", "The out tests pass.", check=by_command("Run it.", "echo run $$ > out.dat")),
        ]
        ident = scene.propose(lay(items, [(P, ["R", "C"]), (Q, ["S", "D"])]))["id"]
        self.assertEqual(scene.approving(ident, "--ticked", "0,1")[0], 0)
        a, b = handle_for(scene, P), handle_for(scene, Q)
        said = "\n".join(work_on(scene, {"list.py": "x\n", "out.dat": "run 1\n"}, f"carries {a}", f"done {a}"))
        self.assertIn(words.commands_wrote(1), said)  # a file of its own command's, none of its lines
        said = "\n".join(work_on(scene, {"empty.py": "y\n"}, f"carries {b}", f"done {b}"))
        self.assertIn(words.commands_wrote(1), said)  # the other piece's command rewrote what the first one wrote
        self.assertNotIn(words.STATE_OPEN_AGAIN, said)
        self.assertFalse(moved(scene))
        said = "\n".join(work_on(scene, {"list.py": "x by hand\n"}, f"carries {a}"))  # the agent's own change
        self.assertIn(words.piece_reopened(P, ["list.py"]), said)
        said = "\n".join(work_on(scene, {"empty.py": "z\n"}, f"carries {b}", f"done {b}"))
        self.assertIn(words.commands_wrote(1), said)  # its command writes again, over a piece already open
        self.assertTrue(moved(scene))  # which stays open: what moved it first was the agent's

    def test_a_command_that_rewrites_a_line_of_the_pieces_source_never_opens_it(self):
        scene, _, said = writing(self, "printf 'a\\nB\\n' > list.py", {"list.py": "a\nb\n"})  # as a formatter
        self.assertEqual((scene.project / "list.py").read_text(), "a\nB\n")
        self.assertIn(words.commands_wrote(1), said)
        self.assertNotIn(words.STATE_OPEN_AGAIN, said)
        self.assertFalse(moved(scene))

    def test_a_piece_whose_every_line_a_command_rewrote_reads_as_no_work(self):
        scene, _, said = writing(self, "printf 'y\\n' > list.py", {"list.py": "x\n"}, on=True)
        self.assertEqual((scene.project / "list.py").read_text(), "y\n")
        self.assertIn(words.commands_wrote(1), said)
        self.assertNotIn(words.STATE_OPEN_AGAIN, said)
        self.assertFalse(moved(scene))
        self.assertIn(f"«{P}»: {words.STATE_NOT_REVIEWED} · {words.NO_WORK}", said)  # its work all the commands'

    def test_a_command_after_which_the_work_cannot_be_taken_keeps_the_turn_as_it_stood_before_it(self):
        # the command sets a clean filter the person never trusted, so no snapshot is taken after it
        command = "git config filter.wash.clean cat && echo '* filter=wash' > .gitattributes"
        scene, _, said = writing(self, command, {"list.py": "x\n"})
        self.assertTrue((scene.project / ".gitattributes").exists())
        self.assertNotIn(words.commands_wrote(1), said)  # nothing it wrote is taken, nor told
        self.assertIn("held checks 1 of 1", said)  # the turn's end went on, its command held
        last = chain(scene).snaps[-1]
        self.assertEqual(last.kind, "turn")  # and kept its turn, as the work stood before the command
        self.assertIsNone(work.trees(scene.project, scene.where, last.tree, [".gitattributes"])[".gitattributes"])

    def test_two_turn_ends_at_once_run_a_pieces_command_once(self):
        scene = Scene(self)
        log = shlex.quote(str(scene.outside / "runs.log"))
        slow = by_command("Run them.", f"sleep 2; echo run >> {log}")  # long enough for both turn ends to reach it
        ident = scene.propose(lay([entry("R", R), entry("C", "The list tests pass.", check=slow)], [(P, ["R", "C"])]))
        code, said = scene.approving(ident["id"], "--ticked", "0")
        self.assertEqual(code, 0, said)
        handle = handle_for(scene, P)
        sessions = (scene.session, "another-made-up-session")
        for session in sessions:  # both turns begin, the work is written, and each declares the piece done
            scene.session = session
            scene.hook("UserPromptSubmit", prompt="Go.")
        scene.write("list.py", "notes = sorted(notes)\n")
        for session in sessions:
            scene.session = session
            for verb in ("carries", "done"):
                scene.shell(f": frame-loop {verb} {handle}", call=f"{verb}-{session}")
        ends = [
            json.dumps(
                {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": each, "stop_hook_active": False}
            )
            for each in sessions
        ]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:  # each its own process, as a host starts it
            answers = list(pool.map(lambda event: launch.run(RUN, input=event, capture_output=True, text=True), ends))
        self.assertEqual([each.returncode for each in answers], [0, 0], [each.stderr for each in answers])
        self.assertEqual(runs(scene), 1)  # the second found it held at that content, and ran nothing
        turns = [snap for snap in chain(scene).snaps if snap.kind == "turn"]
        self.assertEqual(
            sorted(snap.session for snap in turns[-2:]), sorted(sessions)
        )  # each turn's end kept, none lost

    def test_a_turn_end_that_cannot_have_the_commands_lock_runs_none_and_owes_them(self):
        scene = Scene(self)
        handle, _ = counted(scene)
        passing(scene)
        waited = machine.waited

        def held_elsewhere(where, name, *rest):
            if name == machine.COMMANDS_LOCK:  # another turn's end holds it past the time
                raise machine.Locked()
            return waited(where, name, *rest)

        with mock.patch.object(machine, "waited", held_elsewhere):
            work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(runs(scene), 0)  # none ran
        work_on(scene, {}, f"done {handle}")
        self.assertEqual(runs(scene), 1)  # and the next done runs it

    def test_a_done_with_no_change_runs_its_commands_and_says_so(self):
        scene = Scene(self)
        handle, _ = counted(scene)
        passing(scene)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}")
        said = work_on(scene, {}, f"done {handle}")
        self.assertEqual(runs(scene), 1)
        self.assertEqual(said[0], words.still([words.HELD_CHECKS.format(n=1, m=1)]))

    def test_a_plans_contract_runs_at_a_done_of_a_piece_it_joins_and_at_no_other_turn(self):
        scene = Scene(self)
        log = shlex.quote(str(scene.outside / "runs.log"))
        pact = {"how": "contract", "words": "Run it.", "command": f"echo run >> {log}", "provider": P}
        items = [entry("R", R), entry("S", S), entry("K", "The viewer reads the list.", {**pact, "dependents": [Q]})]
        ident = scene.propose(lay(items, [(P, ["R"]), (Q, ["S"])]))["id"]
        code, said = scene.approving(ident, "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        named = steps.handles(claims.load(scene.project))
        first = named[("", row_id(scene, P))]
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {first}")
        self.assertEqual(runs(scene), 0)  # a turn of a piece's work, with none done, runs no contract
        work_on(scene, {"list.py": "notes = sorted(notes, key=added)\n"}, f"carries {first}", f"done {first}")
        self.assertEqual(runs(scene), 1)  # at the done of a piece it joins, once
        work_on(scene, {"other.py": "unrelated\n"})
        self.assertEqual(runs(scene), 1)

    def test_a_path_rule_of_a_root_of_pieces_is_still_held_against_every_change(self):
        scene = Scene(self)
        counted(scene)
        said = work_on(scene, {"vendor/lib.py": "patched\n"})
        self.assertIn(
            words.TOUCHED.format(words=UNTOUCHED["words"], paths="vendor/lib.py"), told_pieces("\n".join(said))
        )
        self.assertEqual(runs(scene), 0)


if __name__ == "__main__":
    unittest.main()
