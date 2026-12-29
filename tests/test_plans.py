"""Finished plans: they leave only at the next approval, whole, beside the frame, and no longer checked."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import json
import os
import subprocess
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

import older
from reviewed import asked
from scene import ROOT, Scene, by_command, claim, declared, entry, frame, lay, on_item, shown
from test_footprint import work_on
from test_judged import TASK, handle_for, judging, missing, relaid, tasked
from test_pieces import P, R, S, piece

from frameloop import __main__ as command
from frameloop import approval, claims, hold, hooks, ledger, machine, proposal, steps, watch, words, work
from frameloop import piece as pieces

E = "Counts are kept for a year."
F = "Each client sees its own count."
A = "Notes are listed in the order they came."
B = "Notes can be exported."
D = "Each client is shown its count."
PA = "The list keeps the order notes came in."
PB = "Notes leave as files."
SECOND_TASK = "Every note keeps its tags."
THIRD_TASK = "The list can be searched."
ASK = ledger.EXTRA  # what the picker asks of work no task needs
# all the picker is given of a plan
SHOWN = (
    "proposal",
    "shown",
    "check",
    "settled",
    "leaves",
    "revision",
    "full",
    "blocking",
    "filters",
    "lenses",
    "ticked",
    "sieve",
)


def row(scene, said, place=""):
    """The frame's row of these words."""
    return next(each for each in scene.framed(place)["claims"] if each["words"] == said)


def row_id(scene, said, place=""):
    """The row's id, plan-scoped where the frame names it so."""
    return claims.row_id(place, row(scene, said, place))


def old_id(scene, said, place=""):
    """The row's key through either side of this mend, for a guard that passes both."""
    held = row(scene, said, place)
    return claims.row_id(place, held) if hasattr(claims, "row_id") else claims.claim_id(place, held["words"])


def handle(scene, said):
    return steps.handles(claims.load(scene.project))[("", old_id(scene, said))]


def command_plan(title, step, ident="Y", item="The command passes."):
    """A proposal of one command-only piece, which passes when its command does and needs no review."""
    return lay([entry(ident, item, by_command("Run it.", "true"))], [(step, [ident])], title=title)


def closed_task(said, plan="A"):
    return claim(said, owner="parts", state="rest", step=None, plan=plan, ground=words.RISK_TAKEN, whose="person")


def finished_frame(*said, plan="A"):
    return frame("", [closed_task(each, plan) for each in said])


def approve(scene, draft, ticked="0"):
    kept = scene.propose(draft, current=True)
    assert kept["id"] is not None, kept
    code, answer = scene.approving(kept["id"], "--ticked", ticked)
    assert code == 0, answer
    return kept["id"], answer


def lefted(scene):
    """Each file under .frame/retired by name and its JSON."""
    folder = scene.project / claims.FRAME / claims.RETIRED
    return {path.name: json.loads(path.read_text("utf-8")) for path in sorted(folder.glob("*.json"))}


class FinishedPlanTests(unittest.TestCase):
    def test_a_retired_plan_with_no_tick_of_its_own_keeps_no_retired_word(self):
        scene = Scene(self)
        held = frame("", [closed_task(A)])
        own = proposal._retired_ticks(scene.where, {"A": held}, [("A", "A.json", "text")], set())
        self.assertTrue(own)
        self.assertFalse((scene.where / machine.RETIRED / "A.json").exists())

    def test_a_finished_plan_with_a_failed_check_is_not_retired(self):
        scene = Scene(self)
        guard = {"words": "The payment files are not changed.", "untouched": ["pay/*"], "plan": "A"}
        scene.frame(frame("", [closed_task(A)], holds=[guard]))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        scene.turn(lambda: scene.write("pay/bill.py", "changed\n"))
        approve(scene, command_plan("Export", PB, "B1", F))
        held = scene.framed()
        self.assertIn(A, [claim["words"] for claim in held["claims"]])
        self.assertIn(guard, held["holds"])

    def test_with_the_check_off_a_plan_done_with_its_commands_held_leaves_at_the_next_approval(self):
        from test_checked import handle_for

        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        approve(scene, command_plan("Order", P, "Y1", "The order command passes."))
        self.assertFalse(machine.reading_on(scene.where))  # the check as it starts: off
        self.assertEqual(hooks.finished(hooks.see(scene.project)), set())  # not done yet: nothing to retire
        handle = handle_for(scene, P)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        first = claims.plan_of(row(scene, P))
        self.assertEqual(hooks.finished(hooks.see(scene.project)), {first})  # done, its command held: finished
        self.assertNotEqual(hooks.see(scene.project).shown[("", row_id(scene, P))].tension, "fulfilled")  # not passed

        _, answer = approve(scene, command_plan("Export", PB, "B1", F))
        self.assertEqual(claims.plans(scene.framed()), {claims.plan_of(row(scene, PB))})
        self.assertEqual(answer["retired"], words.retired(1))
        ((_, held),) = lefted(scene).items()
        self.assertEqual((held["plan"], [each["words"] for each in held["claims"]]), (first, [P]))

    def test_with_the_check_off_a_plan_done_is_not_found_done_where_its_work_cannot_be_snapshot(self):
        """The helper is called directly, with the snapshot each event may lack: Git filters untrusted, or git gone."""
        from test_checked import handle_for

        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        approve(scene, command_plan("Order", P, "Y1", "The order command passes."))
        handle = handle_for(scene, P)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        seen = hooks.see(scene.project)._replace(snap=None)
        self.assertEqual(hooks._done_off(seen), {claims.plan_of(row(scene, P))})  # done, as the snapshot shows it
        for failure in (work.Filters, work.GitFailed, work.GitMissing):
            with self.subTest(failure=failure.__name__), mock.patch.object(work, "snapshot", side_effect=failure()):
                self.assertEqual(hooks._done_off(seen), set())

    def test_files_told_outside_the_plan_are_kept_as_told_where_no_project_is_known(self):
        """The helper is called directly: with no project, neither the chain nor the work can be read for them."""
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        approve(scene, command_plan("Order", P, "Y1", "The order command passes."))
        seen = hooks.see(scene.project)
        told = {"event": "turn", "outside": {"pieces": hooks._pieces_now(seen), "paths": ["notes.txt"]}}
        self.assertEqual(hooks._outside_kept(seen._replace(project=None), [told]), ["notes.txt"])
        self.assertEqual(hooks._outside_kept(seen, [{**told, "outside": {**told["outside"], "paths": []}}]), [])

    def test_a_finished_plan_leaves_at_the_next_approval_and_not_before(self):
        scene = Scene(self)
        scene.frame(finished_frame(A))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        self.assertEqual(hooks.finished(hooks.see(scene.project)), {"A"})
        before = (scene.project / claims.file_of("")).read_text("utf-8")
        scene.hook("UserPromptSubmit", prompt="A prompt changes nothing by itself.")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual((scene.project / claims.file_of("")).read_text("utf-8"), before)
        self.assertEqual(scene.lefted(), [])

        ident, answer = approve(scene, command_plan("Export", PB, "B1", F))
        kept = proposal.read(scene.where, ident)
        self.assertIsNotNone(kept)
        self.assertEqual(claims.plan_of(row(scene, PB)), proposal.shown(kept[1])[:16])
        self.assertEqual(claims.plans(scene.framed()), {claims.plan_of(row(scene, PB))})
        self.assertEqual(answer["retired"], words.retired(1))  # the band's closing line says it
        ((name, held),) = lefted(scene).items()
        self.assertEqual((held["plan"], [each["words"] for each in held["claims"]]), ("A", [A]))
        kept = json.loads((scene.where / machine.RETIRED / name).read_text("utf-8"))
        self.assertEqual(kept["plan"], "A")
        self.assertTrue(kept["ticks"])  # the person's ticks of it, out of approved.json and kept on the machine
        self.assertFalse(set(kept["ticks"]) & approval.read(scene.where).ticks)
        scene.hook("UserPromptSubmit", prompt="Next.")  # the watch takes the approval's write
        self.assertEqual(watch.witness(scene.where, machine.copies(scene.where)), [])  # and gave up A's ticks too

    def test_a_retired_copy_already_there_never_blocks_the_approval(self):
        copies = []
        for _ in range(2):  # the second as an approval cut short before it wrote the frame left it
            scene = Scene(self)
            scene.frame(finished_frame(A))
            scene.write("README.md")
            scene.commit()
            scene.approve("")
            folder = scene.project / claims.FRAME / claims.RETIRED
            for name, text in copies:
                folder.mkdir(parents=True, exist_ok=True)
                (folder / name).write_text(text, "utf-8")
            approve(scene, command_plan("Export", PB, "B1", F))
            copies = [(path.name, path.read_text("utf-8")) for path in sorted(folder.glob("*.json"))]
        self.assertEqual(len(copies), 1)
        self.assertEqual(claims.plans(scene.framed()), {claims.plan_of(row(scene, PB))})

    def test_propose_makes_room_as_the_approval_would(self):
        scene = Scene(self)
        scene.frame(finished_frame(A))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        held, _ = proposal.read(scene.where, scene.propose(command_plan("Export", PB, "B1", F))["id"])
        plan = "0" * 16
        tree = claims.load(scene.project)
        room, _ = proposal._composed(tree, held, list(held["items"]), plan, {"A"})
        size = len((json.dumps(room[""], ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
        with mock.patch.object(claims, "FRAME_BYTES", size):  # B fits once A is retired, and not beside it
            self.assertNotEqual(proposal.left_out(scene.project, held), [])
            self.assertEqual(proposal.left_out(scene.project, held, {"A"}), [])

    def test_an_approval_past_the_frames_bound_counts_the_open_plans(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        size = len((scene.project / claims.file_of("")).read_bytes())
        kept = scene.propose(command_plan("Export", PB, "B1", F))
        _, shown = scene.by_hand("show", kept["id"])
        with mock.patch.object(claims, "FRAME_BYTES", size + 8):  # the open plan fits, the second does not
            with self.assertRaises(proposal.Refused) as refused:
                proposal.tick(scene.project, scene.where, kept["id"], [0], shown["shown"], strict=True, finished=set())
        self.assertEqual(refused.exception.args[0], words.frame_full(1))

    def test_a_finished_plan_whose_work_changed_since_leaves_at_the_next_approval_all_the_same(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        named = handle(scene, PA)
        work_on(scene, {"count.py": "count = 1\n"}, f"carries {named}", f"done {named}")
        self.assertEqual(hooks.see(scene.project).shown[("", old_id(scene, PA))].tension, "fulfilled")
        work_on(scene, {"count.py": "count = 2\n"}, f"carries {named}")
        self.assertEqual(hooks.see(scene.project).shown[("", old_id(scene, PA))].tension, "fulfilled")
        approve(scene, command_plan("Export", PB, "B1", F))
        self.assertNotIn(PA, [each["words"] for each in scene.framed()["claims"]])
        self.assertEqual(len(lefted(scene)), 1)

    def test_a_retired_plans_command_leaves_with_its_ticks_and_never_runs(self):
        scene = Scene(self)
        held = finished_frame(A)
        held["claims"][0]["ledger"] = ledger.kept_labels(declared("UP1", A))
        under = {"step": 1, "rests": [on_item("UP1")], "parts": []}
        held["claims"].append({**claim(PB, plan="A"), "of": A, "ledger": under})  # its piece, under the closed task
        held["holds"] = [{"words": "The old list check.", "command": "true", "piece": PB, "plan": "A"}]
        scene.frame(held)
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        old = claims.hold_tick("", held["holds"][0])
        self.assertIn(old, approval.approved(scene.where))
        self.assertIn("A", hooks.finished(hooks.see(scene.project)))
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        self.assertEqual(len(lefted(scene)), 1)  # plan A retired beside the frame
        self.assertNotIn(old, approval.approved(scene.where))  # its tick left with it
        seen = hooks.see(scene.project)
        runs = [each for _, _, each, _ in hold.applying(seen.tree, seen.sets)]
        runs += [each for one in pieces.of(seen.tree, seen.sets).values() for each in one["holds"]]
        self.assertNotIn("The old list check.", [each["words"] for each in runs])  # not as one taken out by a hand

    def test_a_new_plan_may_take_the_ids_of_a_finished_plan_its_approval_retires(self):
        scene = Scene(self)
        labels = {"layer": "user_posture", "role": "commitment", "provenance": "declared", "status": "established"}
        done = closed_task(A)
        scene.frame(frame("", [{**done, "ledger": {"id": "A1", **labels, "rests": []}}]))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        kept = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        self.assertIsNotNone(kept["id"], kept)  # A1 is free once the finished plan that holds it is retired
        live = frame("", [{**claim(A, owner="parts", plan="A"), "ledger": {"id": "A1", **labels, "rests": []}}])
        scene.frame(live)  # an open plan stays at the approval: its ids are still its own
        scene.approve("")
        renamed = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        self.assertIsNotNone(renamed["id"], renamed)  # kept, A1 given another id while the open plan holds it
        held = json.loads((scene.where / machine.PROPOSALS / f"{renamed['id']}.json").read_text("utf-8"))["ledger"]
        self.assertEqual([item["id"] for item in held["items"]], ["A1.2"])

    def test_a_finished_plan_is_retired_whole_in_frame_retired(self):
        scene = Scene(self)
        held = finished_frame(A, B)
        scene.frame(held)
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        older.reading(scene.where, "claim", "step", "tree", plan="A")
        before = set(scene.where.rglob("*"))
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        names = lefted(scene)
        self.assertEqual(len(names), 1)
        ((name, left),) = names.items()
        text = (scene.project / claims.FRAME / claims.RETIRED / name).read_text("utf-8")
        self.assertEqual(name, f"{hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]}.json")
        self.assertEqual(
            left,
            {
                "version": claims.PIECES,
                "place": "",
                "plan": "A",
                "claims": claims.only(held, "A")["claims"],
                "holds": [],
                "found": [],
            },
        )
        self.assertTrue(before <= set(scene.where.rglob("*")))  # no machine file was deleted


class SameWordsTests(unittest.TestCase):
    def test_a_new_plan_in_the_words_of_a_finished_plan_is_reviewed_afresh(self):
        scene, handle = judging(self)
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(asked(scene), [[R, S]])
        draft = piece(rule=False)
        draft["items"][2]["check"]["command"] = "true"
        kept = scene.propose(draft, current=True)  # a new plan answers a request sent since the approval
        self.assertIsNotNone(kept["id"], kept)
        code, said = scene.approving(kept["id"], "--ticked", "0")
        self.assertEqual(code, 0, said)
        work_on(scene, {"list.py": "notes = sorted(notes, key=added)\n"}, f"carries {handle_for(scene, P)}")
        work_on(scene, {}, f"done {handle_for(scene, P)}")
        self.assertEqual(asked(scene), [[R, S]] * 2)  # the finished plan's pass is not this one's

    def test_a_new_task_in_the_words_of_a_closed_task_is_new(self):
        scene = Scene(self)
        scene.frame(finished_frame(A))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        approved_id = row_id(scene, A)
        approve(scene, command_plan("Export", PB, "C1", F))
        self.assertEqual(claims.plans(scene.framed()), {claims.plan_of(row(scene, PB))})
        draft = lay(
            [
                declared("UP9", A),
                entry("IM9", "A new note can be listed.", by_command("Run it.", "true"), [on_item("UP9")]),
            ],
            [("The new list works.", ["IM9"])],
            title="The list again",
        )
        approve(scene, draft, "0,1")
        now = row(scene, A)
        self.assertNotEqual(claims.row_id("", now), approved_id)
        self.assertEqual(
            (now["state"], claims.plan_of(now)), ("open", claims.plan_of(row(scene, "The new list works.")))
        )
        (left,) = lefted(scene).values()
        self.assertEqual(left["claims"][0]["state"], "rest")

    def test_a_new_task_in_the_words_of_a_passed_task_takes_no_pass(self):
        scene = Scene(self)
        scene.frame(finished_frame(A))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        older.reading(scene.where, row_id(scene, A), "step-a", "tree", plan="A")
        approve(scene, command_plan("Export", PB, "C1", F))
        draft = lay(
            [
                declared("UP9", A),
                entry("IM9", "A new note can be listed.", by_command("Run it.", "true"), [on_item("UP9")]),
            ],
            [("The new list works.", ["IM9"])],
            title="The list again",
        )
        approve(scene, draft, "0,1")
        now = row(scene, A)
        plan = claims.plan_of(now)
        self.assertEqual(machine.readings(scene.where, plans={plan}), [])
        self.assertNotEqual(hooks.see(scene.project).shown[("", claims.row_id("", now))].tension, "fulfilled")

    def test_a_row_in_the_words_of_a_row_of_a_plan_still_open_is_sent_back(self):
        scene = Scene(self)
        scene.frame(frame("", [claim(A, owner="parts", plan="A")]))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        draft = command_plan("Same words", A, "B1", F)
        said = scene.propose(draft)
        self.assertIsNone(said["id"])
        self.assertTrue(any("words" in fault and A in fault for fault in said["faults"]), said)
        self.assertFalse((scene.where / machine.PROPOSALS).exists())


class LaidOutAgainTests(unittest.TestCase):
    def both(self):
        scene = Scene(self)
        held = {
            "version": claims.PIECES,
            "place": "",
            "claims": [
                claim(A, owner="parts", plan="A"),
                claim(PA, plan="A"),
                closed_task(B, "B"),
                claim("A later task stays open.", owner="parts", plan="B"),
            ],
            "holds": [{"words": "The old check.", "command": "true", "piece": PA, "plan": "A"}],
            "found": [],
        }
        scene.frame(held)
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        return scene, held

    def relaid(self):
        return lay(
            [declared("UP9", A), entry("IM9", "A new check passes.", by_command("Run it.", "true"), [on_item("UP9")])],
            [("The list is checked again.", ["IM9"])],
            title="The list again",
            reason={"words": "The old check was wrong.", "about": A},
        )

    def test_laid_out_again_its_omitted_rows_leave_and_another_plans_passed_task_stays(self):
        scene, _ = self.both()
        before = [row(scene, each) for each in (A, PA, B, "A later task stays open.")]
        approve(scene, self.relaid(), "0,1")
        now = {each["words"]: each for each in scene.framed()["claims"]}
        self.assertIn(A, now)
        self.assertNotIn(PA, now)
        self.assertEqual([now[each] for each in (B, "A later task stays open.")], before[2:])
        self.assertNotIn("The old check.", [each["words"] for each in scene.framed()["holds"]])
        self.assertIn("A new check passes.", [each["words"] for each in scene.framed()["holds"]])
        (left,) = lefted(scene).values()
        self.assertEqual((left["plan"], [each["words"] for each in left["claims"]]), ("A", [PA]))
        self.assertEqual([each["words"] for each in left["holds"]], ["The old check."])

    def test_show_names_each_row_that_would_leave(self):
        scene, _ = self.both()
        kept = scene.propose(self.relaid())
        self.assertIsNotNone(kept["id"], kept)
        code, shown = scene.by_hand("show", kept["id"])
        self.assertEqual(code, 0)
        self.assertEqual(shown["leaves"], [PA, "The old check."])
        self.assertNotIn(B, shown["leaves"])


class EventsReadFrameOnlyTests(unittest.TestCase):
    def test_events_open_no_file_of_a_plan_that_left(self):
        def opens(count):
            scene = Scene(self)
            scene.frame(frame("", [claim(A, step=None)]))
            scene.write("README.md")
            scene.commit()
            scene.approve("")
            projects, plans, runs = [str(scene.project / claims.FRAME / claims.RETIRED)], [], []
            for n in range(count):
                plan = f"left-{count}-{n}"
                folded = machine.plan_folder(plan)
                left = scene.project / claims.FRAME / claims.RETIRED / f"{n:016x}.json"
                left.parent.mkdir(parents=True, exist_ok=True)
                left.write_text(
                    json.dumps({"version": 2, "place": "", "plan": plan, "claims": [], "holds": [], "found": []}),
                    "utf-8",
                )
                kept = scene.where / machine.REVIEWS / folded / "made-up.json"
                kept.parent.mkdir(parents=True, exist_ok=True)
                kept.write_text("{}\n", "utf-8")
                readings = scene.where / machine.READINGS_DIR / f"{folded}.jsonl"
                readings.parent.mkdir(parents=True, exist_ok=True)
                readings.write_text("{}\n", "utf-8")
                run = scene.where / "runs" / f"{n:032x}" / "frame.json"
                run.parent.mkdir(parents=True, exist_ok=True)
                run.write_text("{}\n", "utf-8")
                projects.append(str(left))
                plans += [str(kept), str(readings)]
                runs.append(str(run.parent))
            script = scene.outside / "opens.py"
            script.write_text(
                "import json, os, sys\n"
                "sys.path.insert(0, sys.argv[1])\n"
                "from frameloop import hooks\n"
                "heard = []\n"
                "def audit(event, args):\n"
                "    if event == 'open' and isinstance(args[0], (str, bytes, os.PathLike)):\n"
                "        path = os.path.abspath(os.fsdecode(args[0]))\n"
                "        if os.path.isfile(path):\n"  # a file, never a folder opened to hold the way
                "            heard.append(path)\n"
                "sys.addaudithook(audit)\n"
                "base = {'cwd': sys.argv[2], 'session_id': 'audit'}\n"
                "events = [\n"
                " {'hook_event_name': 'SessionStart'},\n"
                " {'hook_event_name': 'UserPromptSubmit', 'prompt': 'A prompt.'},\n"
                " {'hook_event_name': 'PreToolUse', 'tool_name': 'Bash', 'tool_use_id': 'c1', 'tool_input': {}},\n"
                " {'hook_event_name': 'PostToolUse', 'tool_name': 'Bash', 'tool_use_id': 'c1',\n"
                "  'tool_input': {}, 'tool_response': {}},\n"
                " {'hook_event_name': 'Stop', 'stop_hook_active': False},\n"
                "]\n"
                "counts = []\n"
                "for event in events:\n"
                "    before = len(heard)\n"
                "    hooks.respond(json.dumps({**base, **event}))\n"
                "    counts.append(len(heard) - before)\n"
                "print(json.dumps({'opens': heard, 'counts': counts}))\n",
                "utf-8",
            )
            done = subprocess.run(
                [sys.executable, str(script), str(ROOT), str(scene.project)],
                cwd=scene.project,
                capture_output=True,
                text=True,
                encoding="utf-8",
                env={**os.environ, "PYTHONPATH": str(ROOT)},
                check=True,
            )
            answer = json.loads(done.stdout)
            return answer, projects, plans, runs

        small_answer, projects, plans, runs = opens(2)
        large_answer, projects_large, plans_large, runs_large = opens(40)
        small, small_counts = small_answer["opens"], small_answer["counts"]
        large, large_counts = large_answer["opens"], large_answer["counts"]
        left = [*projects, *plans, *runs]
        self.assertEqual([path for path in small if any(path.startswith(each) for each in left)], [])
        left_large = [*projects_large, *plans_large, *runs_large]
        self.assertEqual([path for path in large if any(path.startswith(each) for each in left_large)], [])
        self.assertEqual(small_counts, large_counts, (small_counts, large_counts))
        self.assertEqual(len(small), len(large))

    def test_status_lists_only_what_is_in_the_frame(self):
        scene = Scene(self)
        scene.frame(finished_frame(A))
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        approve(scene, command_plan("Export", PB, "B1", F))
        told = scene.by_hand("status")[1]
        self.assertIn(PB, told)
        self.assertNotIn(A, told)
        self.assertNotIn(".frame/retired/", told)


class JoinedPlanTests(unittest.TestCase):
    def test_a_joined_frame_of_this_main_says_nothing_new_at_first_load(self):
        scene = Scene(self)
        held = frame(
            "",
            [
                claim(A, owner="parts", state="rest", step=None, ground=words.RISK_TAKEN, whose="person"),
                claim(D, step=None),
            ],
        )
        scene.frame(held)
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        start = scene.hook("SessionStart")["hookSpecificOutput"]["additionalContext"]
        status = scene.by_hand("status")[1]
        self.assertIn(words.at(""), start)
        self.assertIn(words.to_session(words.claim("rest", A, "fulfilled", False, held["claims"][0])), start)
        self.assertIn(D, status)
        self.assertNotIn(".frame/retired/", start + status)
        self.assertTrue(all("plan" not in each for each in claims.load(scene.project).frames[""]["claims"]))

    def test_a_joined_frame_laid_out_again_with_a_reason_is_kept_and_written(self):
        other = "Every note keeps its tags."
        scene, _ = tasked(self, second=other)
        path = scene.project / claims.file_of("")
        held = json.loads(path.read_text("utf-8"))
        for key in ("claims", "holds", "found"):  # the frame as the release before wrote it: one plan, unnamed
            held[key] = [{k: v for k, v in each.items() if k != "plan"} for each in held.get(key, [])]
        path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")
        scene.approve("")
        kept = scene.propose(relaid(scene, other, {"words": "Not sure of it.", "about": other}))
        self.assertIsNotNone(kept["id"], kept)  # kept at propose, as before the upgrade
        code, said = scene.approving(kept["id"], "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        self.assertEqual(scene.standing("", other).tension, "rest")  # the task it names, closed by the person
        self.assertTrue(all("plan" not in each for each in claims.load(scene.project).frames[""]["claims"]))

    def only_the_tags(self, scene):
        """A plan laid out again with one of its two tasks alone, the tags, and the part resting on it."""
        items = [declared("UP9", "Every note keeps its tags."), entry("S", S, rests=[on_item("UP9")])]
        reason = {"words": "Only the tags matter now.", "about": "Every note keeps its tags."}
        kept = scene.propose(lay(items, [(P, ["S"])], reason=reason))
        self.assertIsNotNone(kept["id"], kept)
        return proposal.read(scene.where, kept["id"])[0]

    def test_a_joined_frame_laid_out_again_offers_the_row_and_the_check_it_drops(self):
        scene, _ = tasked(self, second="Every note keeps its tags.")
        path = scene.project / claims.file_of("")
        held = json.loads(path.read_text("utf-8"))
        for key in ("claims", "holds", "found"):
            held[key] = [{k: v for k, v in each.items() if k != "plan"} for each in held.get(key, [])]
        path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")
        scene.approve("")
        left = proposal.leaving(scene.project, self.only_the_tags(scene))
        self.assertEqual(left, [R, "The list tests pass."])  # both approved, and in no step it lays out

    def test_a_plan_laid_out_again_leaves_a_shared_step_what_serves_a_task_it_does_not_lay_out(self):
        scene, _ = tasked(self, second="Every note keeps its tags.")
        held = self.only_the_tags(scene)
        self.assertEqual(proposal.leaving(scene.project, held), [])  # its row and its command serve the other task
        every = ",".join(str(n) for n in range(len(held["items"])))
        self.assertEqual(scene.approving(held["id"], "--ticked", every)[0], 0)
        frame = claims.load(scene.project).frames[""]
        step = next(each for each in frame["claims"] if each["words"] == P)
        self.assertEqual(sorted(part["words"] for part in step["ledger"]["parts"]), sorted([R, S]))
        self.assertEqual([each["words"] for each in frame["holds"]], ["The list tests pass."])
        self.assertIn(TASK, [each["words"] for each in frame["claims"]])

    def test_a_check_laid_out_again_under_another_step_is_none_the_plan_leaves(self):
        scene, _ = tasked(self)
        (hold,) = claims.load(scene.project).frames[""]["holds"]
        same = by_command("Run them.", hold["command"])
        items = [declared("UP9", TASK), entry("S", S, rests=[on_item("UP9")])]
        items.append(entry("C9", hold["words"], same, [on_item("UP9")]))
        reason = {"words": "Another way was asked for.", "about": TASK}
        kept = scene.propose(lay(items, [("Another way.", ["S", "C9"])], reason=reason))
        self.assertIsNotNone(kept["id"], kept)
        held = proposal.read(scene.where, kept["id"])[0]
        self.assertNotIn(hold["words"], " ".join(proposal.leaving(scene.project, held)))
        self.assertNotIn(hold["words"], kept["said"])
        every = ",".join(str(n) for n in range(len(held["items"])))
        code, said = scene.approving(kept["id"], "--ticked", every)
        self.assertEqual(code, 0, said)
        self.assertEqual([each["words"] for each in claims.load(scene.project).frames[""]["holds"]], [hold["words"]])

    def test_what_the_picker_is_given_counts_no_call_to_a_model(self):
        other = "Every note keeps its tags."
        scene, _ = tasked(self, second=other)
        kept = scene.propose(relaid(scene, other, {"words": "Keep it as it is.", "about": other}))
        code, shown = scene.by_hand("show", kept["id"])
        self.assertEqual((code, sorted(shown)), (0, sorted(SHOWN)), shown)

    def closed_under_other_ids(self, scene):
        """The plan laid out again as it stands, its reason about the tags, under ids of the session's own making."""
        other = "Every note keeps its tags."
        names = {"UP1": "T1", "UP9": "T9", "R": "Y1", "S": "Y2", "C": "Y3"}
        draft = relaid(scene, other, {"words": "You take this task as it stands.", "about": other})
        for item in draft["items"]:
            item["id"] = names[item["id"]]
            item["rests"] = [{**ref, "id": names.get(ref["id"], ref["id"])} for ref in item.get("rests") or []]
        for step in draft["order"]:
            step["carries"] = [names[each] for each in step["carries"]]
        kept = scene.propose(draft)
        self.assertIsNotNone(kept["id"], kept)
        held = proposal.read(scene.where, kept["id"])[0]
        task = next(item for item in held["items"] if item["words"] == other)
        self.assertEqual(task.get("ask"), words.RECOIL_DISMISS.format(words="You take this task as it stands"))
        code, said = scene.approving(kept["id"], "--ticked", "0,1,2")
        self.assertEqual(code, 0, said)
        row = next(each for each in scene.framed()["claims"] if each["words"] == other)
        self.assertEqual((row["state"], row.get("whose")), ("rest", "person"))  # closed by them, never passed

    def test_a_task_laid_out_as_it_stands_under_other_ids_is_asked_and_closed(self):
        scene, _ = tasked(self, second="Every note keeps its tags.")
        self.closed_under_other_ids(scene)

    def test_a_task_of_a_joined_frame_laid_out_as_it_stands_under_other_ids_is_asked_and_closed(self):
        scene, _ = tasked(self, second="Every note keeps its tags.")
        path = scene.project / claims.file_of("")
        held = json.loads(path.read_text("utf-8"))
        for key in ("claims", "holds", "found"):
            held[key] = [{k: v for k, v in each.items() if k != "plan"} for each in held.get(key, [])]
        path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")
        scene.approve("")
        self.closed_under_other_ids(scene)

    def test_a_task_that_holds_a_command_is_asked_and_closed_as_it_stands(self):
        scene = Scene(self)
        checked = by_command("Run them.", "true")
        items = [declared("U1", TASK), entry("S", S, rests=[on_item("U1")])]
        items += [entry("C", "The list tests pass.", checked, [on_item("U1")])]
        approve(scene, lay(items, [("The list is there.", ["S", "C"])]), "0,1")
        reason = {"words": "You take this task as it stands.", "about": TASK}
        kept = scene.propose(lay(items, [("The list is there.", ["S", "C"])], reason=reason))
        self.assertIsNotNone(kept["id"], kept)
        task = next(item for item in proposal.read(scene.where, kept["id"])[0]["items"] if item["words"] == TASK)
        self.assertEqual(task.get("ask"), words.RECOIL_DISMISS.format(words="You take this task as it stands"))
        code, said = scene.approving(kept["id"], "--ticked", "0,1")
        self.assertEqual(code, 0, said)
        row = next(each for each in scene.framed()["claims"] if each["words"] == TASK)
        self.assertEqual((row["state"], row.get("whose")), ("rest", "person"))

    def test_a_joined_frame_leaves_whole_once_finished(self):
        scene = Scene(self)
        held = frame("", [claim(A, owner="parts", state="rest", step=None, ground=words.RISK_TAKEN, whose="person")])
        scene.frame(held)
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        self.assertEqual(hooks.finished(hooks.see(scene.project)), {""})
        approve(scene, command_plan("Export", PB, "B1", F))
        (left,) = lefted(scene).values()
        self.assertEqual(left["plan"], "")
        self.assertEqual(left["claims"], held["claims"])


class ClosingReasonOnlyTests(unittest.TestCase):
    """A reason alone closes the tasks it names from the frame, without laying their rows out again."""

    reason_words = "You take the named tasks as they stand."

    def reason(self, about):
        return {"words": self.reason_words, "about": about}

    def draft(self, about, items=None, order=None):
        held = {
            "title": "Close tasks",
            "reason": self.reason(about),
            "asked": TASK,
            "laid": ledger.laid_of(TASK),
        }
        if items is not None:
            held["items"] = items
        if order is not None:
            held["order"] = order
        return held

    def scene_for(self, tasks):
        scene, _ = tasked(self, second=tasks[1] if len(tasks) > 1 else None, also=tuple(tasks[2:]))
        return scene

    def joined(self, scene):
        path = scene.project / claims.file_of("")
        held = json.loads(path.read_text("utf-8"))
        for key in ("claims", "holds", "found"):
            held[key] = [{k: value for k, value in each.items() if k != "plan"} for each in held.get(key, [])]
        path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")
        scene.approve("")
        return scene

    def approve(self, scene, about, retired=None):
        kept = scene.propose(self.draft(about))
        self.assertIsNotNone(kept["id"], kept)
        code, shown = scene.by_hand("show", kept["id"])
        self.assertEqual(code, 0, shown)
        tasks = [item for item in shown["proposal"]["items"] if item["owner"] == "parts"]
        named = [about] if isinstance(about, str) else about
        self.assertEqual([item["words"] for item in tasks], named)
        self.assertEqual([item.get("ask") for item in tasks], [words.CLOSE_ASK] * len(named))  # the reason stands above
        code, said = scene.approving(kept["id"], "--ticked", ",".join(map(str, range(len(shown["proposal"]["items"])))))
        self.assertEqual(code, 0, said)
        counted = f"{len(named)} tasks" if len(named) > 1 else "1 task"
        told = [f"  {words.task_row(n, each)} · closed" for n, each in enumerate(named, 1)]
        told += [retired] if retired else []
        self.assertEqual(said["said"].splitlines(), [words.ANSWERED, *told])  # an answer, as nothing was planned
        self.assertEqual((said["counted"], said["retired"]), (counted, retired))
        self.assertEqual(scene.calls(), [])
        return shown

    def unchanged(self, before, after, named):
        held = {each["words"]: each for each in before["claims"]}
        now = {each["words"]: each for each in after["claims"]}
        self.assertEqual(set(now), set(held))
        ground = words.RECOIL_DISMISSED.format(words=self.reason_words)
        for said, before_row in held.items():
            expected = (
                {**before_row, "state": "rest", "ground": ground, "whose": "person"} if said in named else before_row
            )
            self.assertEqual(now[said], expected)
        self.assertEqual(after["holds"], before["holds"])
        self.assertEqual(after.get(claims.FOUND, []), before.get(claims.FOUND, []))

    def closes(self, scene, about):
        before = json.loads((scene.project / claims.file_of("")).read_text("utf-8"))
        named = [about] if isinstance(about, str) else about
        self.approve(scene, about)
        self.unchanged(before, scene.framed(), named)

    def test_a_close_approved_while_a_turns_check_runs_is_the_persons_in_that_turns_block(self):
        scene, handle = tasked(self, second=SECOND_TASK)
        missing(scene, S)  # and so the second task fails
        approved = []
        real = steps.turn

        def turn(*given, **more):  # the person answers in the picker while the turn's end checks
            said = real(*given, **more)
            if not approved:  # the close the person approves in the picker, as the band sends it
                kept = scene.propose(self.draft(SECOND_TASK))
                shown_ = scene.by_hand("show", kept["id"])[1]
                ticked = ",".join(map(str, range(len(shown_["proposal"]["items"]))))
                approved.append(scene.approving(kept["id"], "--ticked", ticked))
            return said

        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="c")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="d")
        with mock.patch.object(steps, "turn", turn):
            block = shown(scene.hook("Stop", stop_hook_active=False))
        self.assertEqual([code for code, _ in approved], [0], approved)  # approved while the check ran
        self.assertTrue(block)
        self.assertNotIn(words.UNLIKE.split("{file}")[1], block)  # the person's own approval, never not as approved
        closed = next(line for line in block.splitlines() if SECOND_TASK in line)
        self.assertIn(words.REST, closed)  # closed by them, as the band beside it says
        self.assertEqual(scene.standing("", SECOND_TASK).tension, "rest")

    def test_the_reason_alone_closes_one_task_on_a_plan(self):
        self.closes(self.scene_for([TASK]), TASK)

    def test_the_reason_alone_closes_one_task_on_a_joined_frame(self):
        self.closes(self.joined(self.scene_for([TASK])), TASK)

    def test_the_reason_alone_closes_three_tasks_on_a_plan(self):
        self.closes(self.scene_for([TASK, SECOND_TASK, THIRD_TASK]), [TASK, SECOND_TASK, THIRD_TASK])

    def test_the_reason_alone_closes_three_tasks_on_a_joined_frame(self):
        scene = self.joined(self.scene_for([TASK, SECOND_TASK, THIRD_TASK]))
        self.closes(scene, [TASK, SECOND_TASK, THIRD_TASK])

    def test_a_close_asks_its_tasks_alone_and_carries_no_extra_of_their_plan(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        extra = "The list prints in colour."
        items = [
            declared("UP1", TASK),
            entry("R", S, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", "true"), [on_item("R")]),
            entry("X", extra),  # work the person kept as extra, resting on no task
        ]
        approve(scene, lay(items, [(P, ["R", "C"]), ("The list shows notes in colour.", ["X"])]), "0,1,2")
        kept = scene.propose(self.draft(TASK))
        self.assertIsNotNone(kept["id"], kept)
        shown = scene.by_hand("show", kept["id"])[1]["proposal"]
        self.assertEqual([item["words"] for item in shown["items"]], [TASK, P])  # the task, and the piece on it
        self.assertEqual([item.get("ask") for item in shown["items"]], [words.CLOSE_ASK, None])  # one question

    def test_a_close_takes_an_extra_the_person_kept_as_it_does_a_task(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        extra = "The list prints in colour."
        items = [
            declared("UP1", TASK),
            entry("R", S, rests=[on_item("UP1")]),
            entry("C", "The list tests pass.", by_command("Run them.", "true"), [on_item("R")]),
            entry("X", extra),  # work the person kept as extra, resting on no task
        ]
        approve(scene, lay(items, [(P, ["R", "C"]), ("The list shows notes in colour.", ["X"])]), "0,1,2")
        step = "The list shows notes in colour."  # the extra's piece, as the build words it
        before = {each["words"]: each for each in scene.framed()["claims"]}
        kept = scene.propose(self.draft(step))
        self.assertIsNotNone(kept["id"], kept)
        shown = scene.by_hand("show", kept["id"])[1]
        self.assertEqual(
            [(item["words"], item.get("ask")) for item in shown["proposal"]["items"]], [(step, words.CLOSE_ASK)]
        )
        code, said = scene.approving(kept["id"], "--ticked", "0")
        self.assertEqual(code, 0, said)
        after = {each["words"]: each for each in scene.framed()["claims"]}
        self.assertEqual((after[step]["state"], after[step]["whose"]), ("rest", "person"))  # closed by the person
        self.assertEqual({k: v for k, v in after.items() if k != step}, {k: v for k, v in before.items() if k != step})

    def test_a_close_leaves_a_passed_task_as_it_is_and_says_it_passed(self):
        scene, handle = tasked(self, also=(THIRD_TASK,))
        work_on(scene, {"list.py": "notes = sorted(notes)\n"}, f"carries {handle}", f"done {handle}")
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")
        before = (scene.project / claims.file_of("")).read_bytes()
        alone = scene.propose(self.draft(TASK))  # only a task that passed: nothing to close
        self.assertEqual((alone["id"], alone["said"]), (None, words.close_passed(TASK)))
        kept = scene.propose(self.draft([TASK, THIRD_TASK]))  # the passed one left out, the other closed
        self.assertIsNotNone(kept["id"], kept)
        self.assertEqual(kept["said"].splitlines()[1:], [words.close_passed(TASK)])
        shown = scene.by_hand("show", kept["id"])[1]["proposal"]
        self.assertEqual([item["words"] for item in shown["items"] if item.get("ask")], [THIRD_TASK])
        self.assertEqual((scene.project / claims.file_of("")).read_bytes(), before)
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")  # still passed, never closed by the person

    def test_the_reason_alone_closes_a_task_nothing_rests_on(self):
        scene, _ = tasked(self, also=(THIRD_TASK,))  # set in by hand, as only an older frame holds one now
        rows = scene.framed()["claims"]
        lone = next(each for each in rows if each["words"] == THIRD_TASK)["ledger"]["id"]
        rests = [ref.get("id") for each in rows for ref in (each.get("ledger") or {}).get("rests", [])]
        self.assertNotIn(lone, rests)  # nothing of the work rests on it
        self.closes(scene, THIRD_TASK)

    def test_items_of_the_named_task_alone_close_it(self):
        for joined in (False, True):
            with self.subTest(joined=joined):
                scene = self.scene_for([TASK])
                task = row(scene, TASK)
                item = {**task["ledger"], "id": "ONLY", "words": TASK, "check": None, "opening": False}
                if joined:
                    scene = self.joined(scene)
                kept = scene.propose(self.draft(TASK, [item], []))
                self.assertIsNotNone(kept["id"], kept)
                code, shown = scene.by_hand("show", kept["id"])
                self.assertEqual(code, 0, shown)
                ticked = ",".join(map(str, range(len(shown["proposal"]["items"]))))
                code, said = scene.approving(kept["id"], "--ticked", ticked)
                self.assertEqual(code, 0, said)
                self.assertEqual((row(scene, TASK)["state"], row(scene, TASK)["whose"]), ("rest", "person"))

    def test_a_close_takes_a_finished_plan_out_and_leaves_an_open_one(self):
        scene = self.scene_for([TASK])
        path = scene.project / claims.file_of("")
        before = json.loads(path.read_text("utf-8"))
        old = closed_task("An older task is closed.", plan="OLD")
        other = claim("Another task is open.", owner="parts", step=None, plan="NEW")
        held = {**before, "claims": [*before["claims"], old, other]}
        path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")
        scene.approve("")
        self.approve(scene, TASK, retired="1 finished plan retired")
        self.assertNotIn(old, scene.framed()["claims"])
        self.assertIn(other, scene.framed()["claims"])
        self.assertEqual(len(scene.lefted()), 1)

    def test_a_reason_alone_names_only_tasks_the_frame_holds(self):
        scene = Scene(self)
        scene.frame(frame("", [claim(TASK, owner="parts", step=None)]))
        for about, faults in (("Missing.", [words.reason_unknown("Missing.", "")]), ([], [])):
            with self.subTest(about=about):
                said = scene.propose(self.draft(about))
                self.assertIsNone(said["id"])
                self.assertTrue(said["faults"])
                if faults:
                    self.assertEqual(said["faults"], faults)

    def test_a_close_is_built_from_a_reason_and_never_sent_whole(self):
        scene = self.scene_for([TASK])
        held = proposal.closing(scene.framed(), "Close tasks", self.reason(TASK))
        said = scene.propose(held)
        self.assertEqual((said["id"], said["faults"]), (None, [words.NOT_PROPOSED]))
        broken = proposal.faults({**held, "reason": None})
        self.assertTrue(broken and all(fault.startswith("frame-loop: propose · ") for fault in broken), broken)

    def test_a_close_writes_nothing_where_the_frame_moves_after_it_was_shown(self):
        for changed in ("work", "hold", "found"):
            with self.subTest(changed=changed):
                scene = self.scene_for([TASK])
                path = scene.project / claims.file_of("")
                before = json.loads(path.read_text("utf-8"))
                if changed == "found":
                    task = next(each for each in before["claims"] if each["words"] == TASK)
                    props = task["ledger"]["id"]
                    labels = ledger.kept_labels(
                        entry(
                            "FD1",
                            "A note is kept in a file.",
                            None,
                            [on_item(props)],
                            "evidence",
                            "source_supported",
                            "observed",
                        )
                    )
                    found = {"words": "A note is kept in a file.", **labels}
                    if claims.plan_of(task):
                        found["plan"] = claims.plan_of(task)
                    before["found"] = [found]
                    path.write_text(json.dumps(before, ensure_ascii=False, indent=1) + "\n", "utf-8")
                    scene.approve("")
                kept = scene.propose(self.draft(TASK))
                self.assertIsNotNone(kept["id"], kept)
                code, shown = scene.by_hand("show", kept["id"])
                self.assertEqual(code, 0, shown)
                held = json.loads(path.read_text("utf-8"))
                if changed == "work":
                    row = next(each for each in held["claims"] if each["words"] == P)
                    row["predicts"] = "open"
                elif changed == "hold":
                    held["holds"][0]["command"] = "false"
                else:
                    held["found"][0]["words"] = "A note is kept elsewhere."
                path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")
                ticked = ",".join(map(str, range(len(shown["proposal"]["items"]))))
                code, said = scene.by_hand("approve", kept["id"], "--ticked", ticked, "--shown", shown["shown"])
                self.assertEqual((code, said["said"]), (1, words.proposed(said["id"])))  # built on it as it is now
                self.assertNotEqual(said["id"], kept["id"])
                self.assertEqual(json.loads(path.read_text("utf-8")), held)

    def test_pieces_with_the_named_task_left_out_leave_it_as_approved(self):
        scene = self.scene_for([TASK])
        draft = lay(
            [entry("R2", S)],
            [("The list shows its notes.", ["R2"])],
            reason=self.reason(TASK),
        )
        said = scene.propose(draft)
        self.assertIn(words.mended(TASK, "stays"), said["said"].split("\n"))
        held = proposal.read(scene.where, said["id"])[0]
        self.assertEqual([(item["words"], item["ask"]) for item in held["items"]], [("The list shows its notes.", ASK)])


class FrameEdgeTests(unittest.TestCase):
    def test_a_reason_with_no_frame_has_no_plan_to_rejoin(self):
        self.assertIsNone(command._about_plan(None, "A row."))
        self.assertIsNone(command._about_plan(frame("", [claim(A, step=None)]), "Another row."))

    def test_a_frame_with_no_numbered_row_has_no_finished_plan(self):
        empty = {"claims": [], "holds": [], "found": []}
        self.assertEqual(hooks.finished(SimpleNamespace(tree=claims.Tree(), shown={})), set())
        seen = SimpleNamespace(tree=claims.Tree(frames={"": empty}), shown={})
        self.assertEqual(hooks.finished(seen), set())

    def test_a_laid_out_plan_with_no_frame_leaves_an_empty_file_out(self):
        scene = Scene(self)
        relaid = {"place": "", "plan": "A", "reason": {"words": "Again.", "about": "A row."}, "items": []}
        self.assertEqual(proposal.settled(scene.project, scene.where, relaid), [])
        self.assertEqual(proposal.leaving(scene.project, {**relaid, "place": "missing"}), [])
        self.assertEqual(proposal._left_texts({"A": {**claims.empty_pieces(""), "claims": []}}), [])
        empty = claims.empty_pieces("")
        self.assertEqual(proposal._joined(None, empty), empty)
        self.assertEqual(proposal._joined(empty, empty), empty)

    def test_a_record_with_a_name_no_plan_owns_is_not_watched(self):
        scene = Scene(self)
        readings = machine.folders(scene.where / machine.READINGS_DIR)
        (readings / "made-up.jsonl").write_text("{}\n", "utf-8")
        self.assertNotIn(f"{machine.READINGS_DIR}/made-up.jsonl", machine._hashes(scene.where, scene.project, None))
        named = f"{machine.plan_folder('A')}.jsonl"
        (readings / named).write_text("{}\n", "utf-8")
        self.assertIn(f"{machine.READINGS_DIR}/{named}", machine._hashes(scene.where, scene.project, {"A"}))

    def test_a_machine_folder_with_only_plan_records_is_no_first_look(self):
        scene = Scene(self)
        machine.folders(scene.where / machine.READINGS_DIR)
        self.assertFalse(watch._records(scene.where))
        machine.write_whole(scene.where / machine.READINGS_DIR / f"{machine.plan_folder('A')}.jsonl", "{}\n")
        self.assertTrue(watch._records(scene.where))


if __name__ == "__main__":
    unittest.main()
