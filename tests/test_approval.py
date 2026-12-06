"""Whose word it is lives on this machine: a claim or a hold arriving in a file is the project's until the person
ticks it here, and a change by another hand makes it the project's again."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import io
import json
import unittest
from unittest import mock

import link
from scene import C, D, Scene, alert, claim, frame, passing, plan, shop, shown, told_pieces
from test_footprint import work_on
from test_judged import judging
from test_pieces import P, one

from frameloop import __main__ as command
from frameloop import approval, claims, hooks, machine, proposal, words

ROOT = ""


def pulled(scene, path, edit):
    """Another clone edits a frame file and commits; the project pulls it, as no call of a session does."""
    other = scene.outside / f"other-{path.replace('/', '-')}"
    if not other.exists():
        scene.git("clone", "-q", str(scene.project), str(other), cwd=scene.outside)
    file = other / path
    file.write_text(json.dumps(edit(json.loads(file.read_text("utf-8"))), indent=1) + "\n", "utf-8")
    scene.git("commit", "-q", "-am", "Upstream", cwd=other)
    scene.git("pull", "-q", "--ff-only", str(other), "main")


class ApprovalTests(unittest.TestCase):
    def test_a_finished_plan_changed_after_it_is_read_is_not_retired(self):
        scene = Scene(self)
        old = "The old task is closed."
        closed = claim(
            old,
            owner="parts",
            state="rest",
            step=None,
            ground="closed by the person",
            whose="person",
            plan="A",
        )
        scene.frame(frame("", [closed]))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        kept = scene.propose(plan())["id"]
        code, shown = scene.by_hand("show", kept)
        self.assertEqual(code, 0, shown)
        path = scene.project / claims.file_of("")
        real = hooks.finished

        def finished_then_changed(seen):
            found = real(seen)
            held = json.loads(path.read_text("utf-8"))
            held["claims"][0].pop("ground")
            held["claims"][0].pop("whose")
            held["claims"][0]["state"] = "open"
            path.write_text(json.dumps(held, indent=1) + "\n", "utf-8")
            return found

        out = io.StringIO()
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(hooks, "finished", side_effect=finished_then_changed),
            mock.patch.object(command.sys, "stdout", out),
        ):
            code = command.approve(kept, [0], shown["shown"])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out.getvalue())["said"], words.UNWRITTEN)
        self.assertIn(old, [row["words"] for row in claims.load(scene.project).frames[""]["claims"]])

    def test_a_claim_arriving_in_a_file_with_no_approval_here_is_never_read_as_the_persons(self):
        scene = shop(Scene(self), approve=False)
        self.assertEqual(scene.standing("", C).tension, "project")
        self.assertEqual({standing.tension for standing in hooks.see(scene.project).shown.values()}, {"project"})
        self.assertIn(words.projects_here(2, ".frame/frame.json"), hooks.frame_told(scene.project).splitlines())
        scene.approve("")
        self.assertEqual(scene.standing("", C).tension, "unread")

    def test_a_change_by_another_hand_makes_a_ticked_claim_the_projects_again(self):
        scene = shop(Scene(self))
        self.assertEqual(scene.standing("", D).tension, "unread")
        rested = claim(D, step=None, state="rest", ground="Done.", whose="person")
        scene.frame(frame("", [claim(C, step=None), rested]))  # closed by another hand in the person's name
        self.assertEqual(scene.standing("", D).tension, "project")
        self.assertEqual(scene.standing("", C).tension, "unread")

    def test_a_retirement_cut_short_leaves_the_frame_and_word_as_they_were(self):
        scene = Scene(self)
        old = claim(
            "The old task is closed.",
            owner="parts",
            state="rest",
            step=None,
            ground="closed by the person",
            whose="person",
            plan="A",
        )
        scene.frame(frame("", [old]))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        new = scene.propose(one("The export is shown.", "E1"))["id"]
        code, shown = scene.by_hand("show", new)
        self.assertEqual(code, 0, shown)
        path = scene.project / claims.file_of("")
        frame_before, word_before = path.read_bytes(), approval.read(scene.where)
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(proposal, "_retired_ticks", side_effect=OSError("cut short")),
            mock.patch.object(command.sys, "stdout", io.StringIO()),
        ):
            self.assertEqual(command.approve(new, [0], shown["shown"]), 1)
        self.assertEqual(path.read_bytes(), frame_before)
        self.assertEqual(approval.read(scene.where), word_before)

    def test_a_frame_write_that_fails_restores_the_word(self):
        scene = Scene(self)
        old = claim(
            "The old task is closed.",
            owner="parts",
            state="rest",
            step=None,
            ground="closed by the person",
            whose="person",
            plan="A",
        )
        scene.frame(frame("", [old]))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        new = scene.propose(one("The export is shown.", "E1"))["id"]
        code, shown = scene.by_hand("show", new)
        self.assertEqual(code, 0, shown)
        path = scene.project / claims.file_of("")
        frame_before, word_before = path.read_bytes(), approval.read(scene.where)
        real = machine.write_whole
        cut = []

        def write_then_fail(target, text, *args, **more):
            if target == path and not cut:
                cut.append(True)
                raise OSError("cut short")
            return real(target, text, *args, **more)

        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(machine, "write_whole", side_effect=write_then_fail),
            mock.patch.object(command.sys, "stdout", io.StringIO()),
        ):
            self.assertEqual(command.approve(new, [0], shown["shown"]), 1)
        self.assertEqual(path.read_bytes(), frame_before)
        self.assertEqual(approval.read(scene.where), word_before)

    def test_a_hold_or_a_contract_check_not_ticked_is_never_run(self):
        scene = Scene(self)
        ran = scene.outside / "ran"
        holds = [
            {"words": "The tests pass.", "command": f"touch '{ran.as_posix()}'", "piece": C},
            {
                "words": "The pages fit.",
                "command": f"touch '{ran.as_posix()}'",
                "contract": {"provider": C, "dependents": [D]},
            },
        ]
        shop(scene, holds=holds, approve=False)
        tree = claims.load(scene.project)
        machine.approve(
            scene.where, [claims.claim_tick("", tree.frames[""], each) for each in tree.frames[""]["claims"]]
        )
        line = scene.turn(lambda: (scene.write("limits/count.py", "changed\n"), scene.done(C)))
        self.assertFalse(ran.exists())
        self.assertIn(words.UNTICKED.format(n=2), line.splitlines())  # a fault line of its own, whole
        scene.approve("")
        line = scene.turn(lambda: (scene.write("limits/count.py", "changed again\n"), scene.done(C)))
        self.assertTrue(ran.exists())
        self.assertIn(words.HELD.format(n=2), line.split(words.SEP))

    def test_a_hold_gone_from_a_ticked_frame_opens_its_place_and_holds_all_the_same(self):
        guard = {"words": "The payment code stays untouched.", "untouched": ["pay/**"]}
        scene = shop(Scene(self), holds=[guard, *passing(C, D)])
        scene.turn(lambda: scene.done(C, D))
        self.assertIn(words.READY, hooks.frame_told(scene.project).splitlines())
        scene.hook("UserPromptSubmit", prompt="Made up.")
        pulled(
            scene,
            ".frame/frame.json",
            lambda held: {**held, "holds": [each for each in held["holds"] if each != guard]},
        )
        head, *more = shown(scene.hook("Stop", stop_hook_active=False)).split("\n")
        unlike = words.unlike(".frame/frame.json", [("went", guard["words"])])
        self.assertEqual(unlike.split("\n")[1], words.drift_row("went", guard["words"]))  # one under the other
        self.assertNotIn(unlike, told_pieces(head))  # never a piece of the head: a line under it
        self.assertEqual(more, alert(unlike).split("\n"))  # the person reads what is not as they ticked it
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertIn(words.watched_frame(ROOT, words.WHEN_SINCE), turn["said"])  # the pull, the session's alone
        told = hooks.frame_told(scene.project).splitlines()
        self.assertIn(unlike, "\n".join(told))  # the same lines in the status
        self.assertIn(words.hold_gone(".frame/frame.json", guard), told)
        self.assertNotIn(words.READY, told)
        self.assertIn(words.claim("open", C, "fulfilled", False, {}), told)
        said = told_pieces(scene.turn(lambda: scene.write("pay/bill.py", "changed\n")))
        self.assertIn(words.TOUCHED.format(words=guard["words"], paths="pay/bill.py"), said)

    def test_a_hold_that_came_by_another_hand_opens_its_place_and_is_never_run(self):
        scene = Scene(self)
        ran = scene.outside / "ran"
        shop(scene)
        came = {"words": "The tests pass.", "command": f"touch '{ran.as_posix()}'", "piece": C}
        pulled(scene, ".frame/frame.json", lambda held: {**held, "holds": [came]})
        told = hooks.frame_told(scene.project).splitlines()
        self.assertIn(words.unlike(".frame/frame.json", [("came", came["words"])]), "\n".join(told))
        self.assertIn(words.claim("open", C, "fulfilled", False, {}), told)
        scene.turn(lambda: (scene.write("limits/count.py", "changed\n"), scene.done(C)))
        self.assertFalse(ran.exists())

    def test_a_row_gone_from_the_root_opens_the_rows_left(self):
        scene = shop(Scene(self), holds=passing(C))
        scene.turn(lambda: scene.done(C))
        self.assertEqual(scene.standing("", C).tension, "fulfilled")
        pulled(scene, ".frame/frame.json", lambda held: {**held, "claims": held["claims"][:1]})
        self.assertEqual(scene.standing("", C).tension, "open")
        told = hooks.frame_told(scene.project).splitlines()
        self.assertIn(words.unlike(".frame/frame.json", [("went", D)]), "\n".join(told))

    def test_the_machine_files_count_only_as_plain_files_inside_the_machine_folder(self):
        def linked(scene, name):
            """The file made a link to a file of the project's with the same bytes, as one shell line would."""
            shipped = scene.project / "notes" / name
            shipped.parent.mkdir(parents=True, exist_ok=True)
            shipped.write_bytes((scene.where / name).read_bytes())
            (scene.where / name).unlink()
            link.make(self, scene.where / name, shipped)

        def moved(scene):
            """The machine folder itself moved elsewhere, and a link left in its place."""
            elsewhere = scene.outside / "machine-elsewhere"
            scene.where.rename(elsewhere)
            link.make(self, scene.where, elsewhere, directory=True)

        def readings_name(scene):
            """The plan's own readings file, as keep_reading wrote it."""
            for plan_name in sorted(claims.plans(scene.framed())):
                name = (
                    machine.READINGS
                    if plan_name == ""
                    else f"{machine.READINGS_DIR}/{machine.plan_folder(plan_name)}.jsonl"
                )
                if (scene.where / name).exists():
                    return name
            return machine.READINGS

        def linked_readings(scene):
            linked(scene, readings_name(scene))

        cases = {
            "the ticks a link": (lambda s: linked(s, machine.approval.FILE), [machine.approval.FILE], "project"),
            "the switch a link": (lambda s: linked(s, machine.SWITCH), [machine.SWITCH], "unread"),
            "the readings a link": (linked_readings, None, "unread"),
            "the machine folder a link": (moved, [machine.approval.FILE, machine.SWITCH, machine.READINGS], "project"),
        }
        for case, (spoil, names, tension) in cases.items():
            with self.subTest(case=case):
                scene, handle = judging(self)
                work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
                self.assertEqual(scene.standing("", P).tension, "fulfilled")
                if names is None:  # the plan's own readings file, as keep_reading wrote it
                    names = [readings_name(scene)]
                    self.assertTrue((scene.where / names[0]).exists())
                spoil(scene)
                self.assertEqual(scene.standing("", P).tension, tension)
                told = scene.hook("SessionStart")["hookSpecificOutput"]["additionalContext"].splitlines()
                for name in names:
                    if case == "the readings a link":
                        # A plan's own readings live under readings/<digest>.jsonl, which mine_faults
                        # does not list: a link there counts for nothing as a change by another hand.
                        self.assertIn(words.foreign(name, words.WHEN_SINCE), told)
                        continue
                    kind = "linked" if case == "the machine folder a link" else "link"
                    self.assertIn(words.mine_not_plain(name, kind), told)


class ApprovalFormTests(unittest.TestCase):
    def test_ticks_that_are_no_json_count_as_no_ticks_with_unformed(self):
        for case, gave in {
            "no json at all": "not json",
            "a key named twice": '{"ticked": [], "ticked": [], "sets": {}}',
        }.items():
            with self.subTest(case=case):
                found = approval.parse(gave)
                self.assertEqual((found.ticks, found.sets, found.fault), (set(), {}, "unformed"))

    def test_ticks_nested_past_reading_count_as_no_ticks_with_unformed(self):
        found = approval.parse("[" * 20000)
        self.assertEqual((found.ticks, found.sets, found.fault), (set(), {}, "unformed"))

    def test_ticks_with_sets_that_are_no_sets_count_as_no_ticks_with_unformed(self):
        for case, gave in {
            "sets no dict": '{"ticked": [], "sets": []}',
            "ticks no list": '{"ticked": "all", "sets": {}}',
            "ticks with no strings": '{"ticked": [1], "sets": {}}',
            "no dict at all": "[]",
        }.items():
            with self.subTest(case=case):
                found = approval.parse(gave)
                self.assertEqual((found.ticks, found.sets, found.fault), (set(), {}, "unformed"))

    def test_ticks_with_a_place_that_is_no_place_count_as_no_ticks_with_unformed(self):
        for case, sets in {
            "a place with a backslash": {"bad\\place": {"claims": [], "holds": []}},
            "a place kept as no dict": {"": []},
            "a place kept with no holds": {"": {"claims": []}},
        }.items():
            with self.subTest(case=case):
                gave = json.dumps({"ticked": [], "sets": sets})
                found = approval.parse(gave)
                self.assertEqual((found.ticks, found.sets, found.fault), (set(), {}, "unformed"))

    def test_ticks_with_claims_that_show_nothing_count_as_no_ticks_with_unformed(self):
        for case, claims_held in {
            "claims kept as no list": "all",
            "claims with no text": ["ok", 1],
            "claims with a hidden mark": ["ok", "bad\u0000"],
        }.items():
            with self.subTest(case=case):
                gave = json.dumps({"ticked": [], "sets": {"": {"claims": claims_held, "holds": []}}})
                found = approval.parse(gave)
                self.assertEqual((found.ticks, found.sets, found.fault), (set(), {}, "unformed"))

    def test_ticks_with_holds_that_are_not_in_form_count_as_no_ticks_with_unformed(self):
        for case, holds in {
            "holds kept as no list": "all",
            "a hold with no check": [{"words": "The tests pass."}],
            "a hold with no words": [{"command": "exit 0"}],
        }.items():
            with self.subTest(case=case):
                gave = json.dumps({"ticked": [], "sets": {"": {"claims": ["A claim here."], "holds": holds}}})
                found = approval.parse(gave)
                self.assertEqual((found.ticks, found.sets, found.fault), (set(), {}, "unformed"))

    def test_ticks_that_cannot_be_read_count_as_no_ticks_with_unreadable(self):
        scene = shop(Scene(self))
        self.assertNotEqual(approval.read(scene.where).fault, "unreadable")
        (scene.where / approval.FILE).write_bytes(b"\xff\xfe\x00bad")
        found = approval.read(scene.where)
        self.assertEqual((found.ticks, found.sets, found.fault), (set(), {}, "unreadable"))
        self.assertEqual(approval.approved(scene.where), set())


if __name__ == "__main__":
    unittest.main()
