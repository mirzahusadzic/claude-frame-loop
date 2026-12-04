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

from scene import ROOT, Scene, by_command, claim, declared, entry, frame, lay, on_item
from test_footprint import work_on
from test_judged import TASK, relaid, tasked
from test_pieces import P, S

from frameloop import __main__ as command
from frameloop import approval, claims, hooks, machine, proposal, reading, watch, words

E = "Counts are kept for a year."
F = "Each client sees its own count."
A = "Notes are listed in the order they came."
B = "Notes can be exported."
D = "Each client is shown its count."
PA = "The list keeps the order notes came in."
PB = "Notes leave as files."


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
    return reading.handles(claims.load(scene.project))[("", old_id(scene, said))]


def command_plan(title, step, ident="Y", item="The command passes."):
    """A proposal of one command-only piece, which passes when its command does and needs no reader."""
    return lay([entry(ident, item, by_command("Run it.", "true"))], [(step, [ident])], title=title)


def closed_task(said, plan="A"):
    return claim(said, owner="parts", state="rest", step=None, plan=plan, ground=words.RISK_TAKEN, whose="person")


def finished_frame(*said, plan="A"):
    return frame("", [closed_task(each, plan) for each in said])


def approve(scene, draft, ticked="0"):
    kept = scene.propose(draft)
    assert kept["id"] is not None, kept
    code, answer = scene.approving(kept["id"], "--ticked", ticked)
    assert code == 0, answer
    return kept["id"], answer


def lefted(scene):
    """Each file under .frame/retired by name and its JSON."""
    folder = scene.project / claims.FRAME / claims.RETIRED
    return {path.name: json.loads(path.read_text("utf-8")) for path in sorted(folder.glob("*.json"))}


class FinishedPlanTests(unittest.TestCase):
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
        approve(scene, command_plan("Export", PB, "B1", F))
        size = len((scene.project / claims.file_of("")).read_bytes())
        kept = scene.propose(command_plan("Search", "Notes can be found by a word.", "C1", D))
        _, shown = scene.by_hand("show", kept["id"])
        with mock.patch.object(claims, "FRAME_BYTES", size + 8):  # the two open plans fit, the third does not
            with self.assertRaises(proposal.Refused) as refused:
                proposal.tick(scene.project, scene.where, kept["id"], [0], shown["shown"], strict=True, finished=set())
        self.assertEqual(refused.exception.args[0], words.frame_full(2))

    def test_a_piece_of_a_finished_plan_opens_again_until_the_next_approval(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        named = handle(scene, PA)
        work_on(scene, {"count.py": "count = 1\n"}, f"carries {named}", f"done {named}")
        self.assertEqual(hooks.see(scene.project).shown[("", old_id(scene, PA))].tension, "fulfilled")
        work_on(scene, {"count.py": "count = 2\n"}, f"carries {named}")
        self.assertEqual(hooks.see(scene.project).shown[("", old_id(scene, PA))].tension, "opened")
        approve(scene, command_plan("Export", PB, "B1", F))
        self.assertIn(PA, [each["words"] for each in scene.framed()["claims"]])
        self.assertFalse((scene.project / ".frame" / "retired").exists())

    def test_a_finished_plan_is_retired_whole_in_frame_retired(self):
        scene = Scene(self)
        held = finished_frame(A, B)
        scene.frame(held)
        scene.write("README.md")
        scene.commit()
        scene.approve("")
        machine.keep_reading(
            scene.where, "claim", "step", "fulfilled", "tree", {}, "rests", [], "runs/x/runs", "a" * 64, plan="A"
        )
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
        machine.keep_reading(
            scene.where,
            row_id(scene, A),
            "step-a",
            "fulfilled",
            "tree",
            {},
            "rests",
            [],
            "runs/a/runs",
            "b" * 64,
            plan="A",
        )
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
                account = scene.where / machine.ACCOUNTS / folded / "made-up.json"
                account.parent.mkdir(parents=True, exist_ok=True)
                account.write_text("{}\n", "utf-8")
                readings = scene.where / machine.READINGS_DIR / f"{folded}.jsonl"
                readings.parent.mkdir(parents=True, exist_ok=True)
                readings.write_text("{}\n", "utf-8")
                run = scene.where / "runs" / f"{n:032x}" / "frame.json"
                run.parent.mkdir(parents=True, exist_ok=True)
                run.write_text("{}\n", "utf-8")
                projects.append(str(left))
                plans += [str(account), str(readings)]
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
        self.assertIn(words.claim("rest", A, "fulfilled", False, held["claims"][0]), start)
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

    def test_a_joined_frame_laid_out_again_offers_nothing_as_left_out(self):
        scene, _ = tasked(self, second="Every note keeps its tags.")
        path = scene.project / claims.file_of("")
        held = json.loads(path.read_text("utf-8"))
        for key in ("claims", "holds", "found"):
            held[key] = [{k: v for k, v in each.items() if k != "plan"} for each in held.get(key, [])]
        path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")
        scene.approve("")
        self.assertEqual(proposal.leaving(scene.project, self.only_the_tags(scene)), [])  # it names, and loses no more

    def test_a_plan_laid_out_again_offers_only_what_it_drops_under_a_task_it_lays_out(self):
        scene, _ = tasked(self, second="Every note keeps its tags.")
        held = self.only_the_tags(scene)
        left = proposal.leaving(scene.project, held)
        self.assertNotIn(TASK, left)  # a task it does not lay out stays as it is
        self.assertIn("The list tests pass.", left)  # the check of the piece it lays out, dropped
        parts = {part["words"] for item in held["items"] for part in (item.get("ledger") or {}).get("parts") or []}
        self.assertFalse(set(left) & ({item["words"] for item in held["items"]} | parts))  # never in it and out

    def test_a_plan_laid_out_again_as_it_stands_reads_nothing_anew(self):
        other = "Every note keeps its tags."
        scene, _ = tasked(self, second=other)
        kept = scene.propose(relaid(scene, other, {"words": "Keep it as it is.", "about": other}))
        self.assertEqual(scene.by_hand("show", kept["id"])[1]["reads"], {"parts": 0, "tasks": 0, "calls": 0})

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
        machine.folders(scene.where / machine.ACCOUNTS)
        self.assertFalse(watch._records(scene.where))
        folder = machine.folders(scene.where / machine.ACCOUNTS / machine.plan_folder("A"))
        machine.write_whole(folder / "made-up.json", "{}\n")
        self.assertTrue(watch._records(scene.where))


if __name__ == "__main__":
    unittest.main()
