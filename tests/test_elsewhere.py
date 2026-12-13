"""A plan approved elsewhere: one whose rows no approval in this machine folder holds, as another harness's writer
leaves it in the same project's frame. It waits apart from the plans approved here, told once, until it is taken on."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, by_command, claim, declared, entry, frame, lay, on_item
from test_plans import PA, PB, F, approve, command_plan, finished_frame

from frameloop import __main__ as command
from frameloop import approval, claims, hooks, proposal, recoil, words
from frameloop import piece as pieces

ELSEWHERE = "Notes can be exported."  # the task of the plan another harness approved
THEIRS = "B"  # its plan, as that harness's writer named it


def elsewhere_task(said=ELSEWHERE, state="open"):
    """A task as another harness's writer leaves it: open, or closed by the person there."""
    if state == "open":
        return claim(said, owner="parts", step=None, plan=THEIRS)
    return claim(said, owner="parts", state="rest", step=None, plan=THEIRS, ground=words.RISK_TAKEN, whose="person")


def approved_elsewhere(scene, *rows):
    """Rows another harness approved through its own machine folder, written into this project's frame as its
    writer would: no approval here holds them."""
    path = scene.project / claims.file_of("")
    held = json.loads(path.read_text("utf-8")) if path.exists() else frame("", [])
    held["claims"] = [*held["claims"], *rows]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")


def ordered(scene):
    """A scene with a plan approved here: one command-only piece, open."""
    scene = Scene(scene) if isinstance(scene, unittest.TestCase) else scene
    approve(scene, command_plan("Order", PA, "Y1", "The order command passes."))
    return scene


class WaitingTests(unittest.TestCase):
    def test_tasks_of_a_plan_approved_elsewhere_are_left_out_of_the_count(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task())
        numbered, _ = pieces.numbered(hooks.see(scene.project).tree)
        said = [each for _, _, each in numbered]
        self.assertIn(PA, said)
        self.assertNotIn(ELSEWHERE, said)
        self.assertIn(ELSEWHERE, [each["words"] for each in scene.framed()["claims"]])  # still in the file

    def test_a_plan_approved_here_later_leaves_a_plan_approved_elsewhere_waiting(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task())
        approve(scene, command_plan("Export", PB, "B1", F))  # its set names this plan's rows, never the other's
        seen = hooks.see(scene.project)
        self.assertEqual(seen.apart, (THEIRS,))
        self.assertNotIn(ELSEWHERE, [each for _, _, each in pieces.numbered(seen.tree)[0]])

    def test_a_plan_approved_elsewhere_no_longer_keeps_the_frame_from_ready(self):
        scene = Scene(self)
        scene.frame(finished_frame("Notes are listed in the order they came.", plan="A"))
        scene.approve("")
        seen = hooks.see(scene.project)
        self.assertTrue(recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets, seen.failing))
        approved_elsewhere(scene, elsewhere_task())
        seen = hooks.see(scene.project)
        self.assertTrue(recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets, seen.failing))

    def test_approving_a_plan_here_leaves_a_finished_plan_approved_elsewhere_in_place(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task(state="rest"))  # finished there, by the person's close
        _, answer = approve(scene, command_plan("Export", PB, "B1", F))
        self.assertIsNone(answer.get("retired"), answer)
        self.assertIn(ELSEWHERE, [each["words"] for each in scene.framed()["claims"]])


class ToldOnceTests(unittest.TestCase):
    def test_a_plan_approved_elsewhere_is_told_once_and_never_as_not_approved(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task())
        told = words.approved_apart(claims.file_of(""), 1).removeprefix("frame-loop: ")  # under the head, unnamed
        first = scene.person(lambda: None)
        self.assertIn(told, first)
        self.assertNotIn("not as approved", first)
        self.assertNotIn(told, scene.person(lambda: None))  # it stands on the band, and is told no more

    def test_two_plans_approved_elsewhere_are_counted_in_one_line(self):
        scene = ordered(self)
        approved_elsewhere(scene, elsewhere_task(), claim("Notes can be shared.", owner="parts", step=None, plan="C"))
        told = words.approved_apart(claims.file_of(""), 2).removeprefix("frame-loop: ")
        self.assertIn(told, scene.person(lambda: None))


TAKE_REASON = {"words": "It was approved in another harness, and the work goes on here.", "about": [ELSEWHERE]}
EXPORTED = "Notes leave as files here."  # the other plan's piece


def export_draft():
    """The plan the other harness approves: a declared task, and a piece whose command shows it."""
    command = entry("B1", "The export command passes.", by_command("Run it.", "true"), rests=[on_item("B0")])
    return lay([declared("B0", ELSEWHERE), command], [(EXPORTED, ["B1"])], title="Export", asked=ELSEWHERE)


def approve_all(scene, draft):
    """A plan proposed and approved whole, every row ticked: what approve answered."""
    kept = scene.propose(draft, current=True)
    assert kept["id"] is not None, kept
    _, shown = scene.by_hand("show", kept["id"])
    ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
    code, answer = scene.approving(kept["id"], "--ticked", ticked)
    assert code == 0, answer
    return answer


def approved_there(test, scene, draft=None) -> str:
    """A plan approved through another machine folder, as another harness approves it, its rows and holds written
    into this project's frame as that harness's writer left them: its plan."""
    there = Scene(test, name=scene.project.name)
    approve_all(there, draft or export_draft())
    theirs = there.framed()
    path = scene.project / claims.file_of("")
    held = json.loads(path.read_text("utf-8"))
    for key in ("claims", "holds", claims.FOUND):
        if theirs.get(key):
            held[key] = [*held.get(key, []), *theirs[key]]
    path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return claims.plan_of(theirs["claims"][0])


def taken(scene, about=(ELSEWHERE,)):
    """The session's take-on, a reason alone naming a waiting plan's task: what propose kept, and show gave."""
    kept = scene.propose(lay([], [], title="Take it on", reason={**TAKE_REASON, "about": list(about)}))
    assert kept["id"] is not None, kept
    code, shown = scene.by_hand("show", kept["id"])
    assert code == 0, shown
    return kept, shown


class TakeOnTests(unittest.TestCase):
    def test_a_reason_naming_a_waiting_plans_task_offers_its_whole_plan_as_it_stands(self):
        scene = ordered(self)
        plan = approved_there(self, scene)
        self.assertEqual(hooks.see(scene.project).apart, (plan,))
        _, shown = taken(scene)
        held = shown["proposal"]
        self.assertEqual((held["kind"], held["plan"]), (proposal.TAKE, plan))
        theirs = [each["words"] for each in scene.framed()["claims"] if claims.plan_of(each) == plan]
        self.assertEqual([item["words"] for item in held["items"]], theirs)
        self.assertEqual([item.get("ask") for item in held["items"]], [None] * len(theirs))  # one press: none asked

    def test_one_press_takes_it_on_and_leaves_the_frame_file_as_it_was(self):
        scene = ordered(self)
        approved_there(self, scene)
        before = scene.framed()
        kept, shown = taken(scene)
        ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
        code, answer = scene.approving(kept["id"], "--ticked", ticked)
        self.assertEqual(code, 0, answer)
        self.assertEqual(scene.framed(), before)
        self.assertIsNone(answer.get("retired"), answer)
        self.assertEqual(hooks.see(scene.project).apart, ())

    def test_a_plan_taken_on_is_counted_and_checked_like_one_made_here(self):
        scene = ordered(self)
        approved_there(self, scene)
        kept, shown = taken(scene)
        ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
        scene.approving(kept["id"], "--ticked", ticked)
        seen = hooks.see(scene.project)
        self.assertIn(ELSEWHERE, [each for _, _, each in pieces.numbered(seen.tree)[0]])
        for row in seen.tree.frames[""]["claims"]:
            with self.subTest(row=row["words"]):
                self.assertNotEqual(seen.shown[("", claims.row_id("", row))].tension, "project")  # the person's
        self.assertNotIn("not as approved", scene.person(lambda: None))

    def test_no_take_on_is_built_while_the_approval_record_here_cannot_be_read(self):
        scene = ordered(self)
        approved_there(self, scene)
        draft = lay([], [], title="Take it on", reason=TAKE_REASON)
        root = claims.load(scene.project).frames[""]
        self.assertIsNotNone(command._waiting_plan(scene.project, draft, root))  # read whole: taken on
        (scene.where / "approved.json").write_text("not json\n", "utf-8")  # unread: no plan can be told apart
        self.assertIsNone(command._waiting_plan(scene.project, draft, root))

    def test_a_reason_naming_a_task_approved_here_still_closes_it(self):
        scene = Scene(self)
        approve_all(scene, export_draft())
        _, shown = taken(scene)
        self.assertEqual(shown["proposal"]["kind"], proposal.CLOSE)


def retired_elsewhere(scene, plan):
    """The other tool's retirement of a plan this one approved too: its rows and holds moved out of the frame into
    .frame/retired/, as that tool's writer leaves them."""
    path = scene.project / claims.file_of("")
    held = json.loads(path.read_text("utf-8"))
    mine = {key: [each for each in held.get(key, []) if claims.plan_of(each) == plan] for key in ("claims", "holds")}
    gone = {"version": held["version"], "place": "", "plan": plan, **mine, "found": []}
    folder = scene.project / claims.FRAME / claims.RETIRED
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "retired-elsewhere.json").write_text(json.dumps(gone, indent=1) + "\n", "utf-8")
    for key in ("claims", "holds"):
        held[key] = [each for each in held.get(key, []) if claims.plan_of(each) != plan]
    path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")


class HandOverTests(unittest.TestCase):
    def test_a_plan_the_other_tool_retired_is_retired_here_too_never_drift(self):
        scene = ordered(self)
        approve(scene, command_plan("Export", PB, "B1", F))
        plan = next(claims.plan_of(each) for each in scene.framed()["claims"] if each["words"] == PB)
        retired_elsewhere(scene, plan)
        told = scene.person(lambda: None)
        self.assertNotIn("not as approved", told)
        self.assertNotIn(PB, [each for _, _, each in pieces.numbered(hooks.see(scene.project).tree)[0]])

    def test_no_file_is_outside_the_plan_while_every_plan_waits_apart(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        scene.commit()
        approved_elsewhere(scene, elsewhere_task())
        told = scene.turn(lambda: scene.write("list.py", "notes = sorted(notes)\n"))
        self.assertFalse(any(line in told for line in (words.outside_plan(1), words.not_linked(1))))
        scene.hook("UserPromptSubmit", prompt="Go on.")
        out = scene.call(lambda: scene.write("list.py", "notes = sorted(notes, key=len)\n"), tool="Edit", call="e-1")
        self.assertNotIn("no piece carried", str(out))  # nor in the call's own notice

    def test_the_band_and_the_status_count_no_file_outside_while_every_plan_waits_apart(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        scene.write("list.py", "notes = []\n")
        scene.commit()
        approved_elsewhere(scene, elsewhere_task())
        seen = hooks.see(scene.project)
        self.assertEqual(hooks._flags(seen)["outside"], 0)  # once every tracked file, as the band's count
        self.assertNotIn(words.uncovered_here(["README.md", "list.py"]), hooks.told(seen, whole=True))

    def test_taking_on_a_plan_after_the_other_tool_retired_one_tells_no_drift(self):
        scene = ordered(self)
        mine = next(claims.plan_of(each) for each in scene.framed()["claims"] if each["words"] == PA)
        retired_elsewhere(scene, mine)  # the other tool's approval retired the plan approved here
        approved_there(self, scene)  # and left its own plan, which waits apart here
        kept, shown = taken(scene)
        ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
        code, answer = scene.approving(kept["id"], "--ticked", ticked)
        self.assertEqual(code, 0, answer)
        self.assertNotIn("not as approved", str(answer.get("said")))  # as the turn's end after it tells none
        self.assertNotIn("not as approved", scene.person(lambda: None))

    def test_a_block_with_no_task_here_counts_none(self):
        # every plan waiting apart leaves no task here, and the head once read «none of 0 tasks passed»
        self.assertEqual(words.pieces_block(None, []).split("\n")[0], words.BLOCK_NAME)
        scene = ordered(self)
        mine = next(claims.plan_of(each) for each in scene.framed()["claims"] if each["words"] == PA)
        retired_elsewhere(scene, mine)
        approved_there(self, scene)
        told = scene.person(lambda: scene.write("list.py", "notes = sorted(notes)\n"))
        self.assertNotIn(words.BLOCK_NONE_PASSED.format(total=0, tasks=words.TASKS), told)


class RetiredReadTests(unittest.TestCase):
    """What a retired plan beside the frame gives, by either tool, where its file is out of its form or absent."""

    def test_a_retired_file_out_of_its_form_is_passed_by_and_the_others_still_count(self):
        scene = Scene(self)
        self.assertEqual(claims.retired_rows(scene.project), (set(), []))  # no folder: nothing retired
        folder = scene.project / claims.FRAME / claims.RETIRED
        folder.mkdir(parents=True)
        hold = {"words": "Nothing else moves.", "untouched": ["src/"]}
        good = {"claims": [{"words": PB}, "a stray", {"words": "two\nlines"}], "holds": [hold, 7]}
        (folder / "a-good.json").write_text(json.dumps(good), "utf-8")
        (folder / "b-broken.json").write_text("{not json", "utf-8")
        (folder / "c-list.json").write_text("[]", "utf-8")
        (folder / "d-no-lists.json").write_text(json.dumps({"claims": {}, "holds": []}), "utf-8")
        (folder / "e-large.json").write_text(" " * (claims.FRAME_BYTES + 1), "utf-8")
        (folder / "f-bytes.json").write_bytes(b"\xff\xfe")
        (folder / "notes.txt").write_text(json.dumps({"claims": [{"words": PA}], "holds": []}), "utf-8")
        self.assertEqual(claims.retired_rows(scene.project), ({PB}, [hold]))

    def test_the_sets_stand_as_filed_where_nothing_retired_holds_a_row_gone(self):
        scene = Scene(self)
        sets = {"": {"claims": [PB], "holds": []}}
        self.assertIs(approval.less_retired(scene.project, claims.Tree(), sets), sets)  # no root frame, none retired
        folder = scene.project / claims.FRAME / claims.RETIRED
        folder.mkdir(parents=True)
        (folder / "gone.json").write_text(json.dumps({"claims": [{"words": PB}], "holds": []}), "utf-8")
        self.assertEqual(approval.less_retired(scene.project, claims.Tree(), sets), {"": {"claims": [], "holds": []}})

    def test_an_edit_is_told_outside_the_plan_while_the_approval_here_cannot_be_read(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        scene.commit()
        approved_elsewhere(scene, elsewhere_task())
        scene.hook("UserPromptSubmit", prompt="Go on.")
        (scene.where / "approved.json").write_text("not json\n", "utf-8")  # unread: the plan may stand here
        out = scene.call(lambda: scene.write("list.py", "notes = sorted(notes)\n"), tool="Edit", call="e-1")
        self.assertIn(words.strayed(["list.py"]), str(out))


class NamesTests(unittest.TestCase):
    def test_the_new_sentences_name_no_harness(self):
        said = [words.APPROVED_APART, *(f"{state} {act}" for state, act in words.NEXT_ACTS if "elsewhere" in state)]
        self.assertEqual(len(said), 2)  # the waiting plans told once, and the next act that takes one on
        for each in said:
            with self.subTest(sentence=each):
                self.assertNotRegex(each.lower(), r"claude|codex|harness|agent")


if __name__ == "__main__":
    unittest.main()
