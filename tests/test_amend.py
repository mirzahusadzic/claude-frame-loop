"""Amend: one call changes a check of an approved plan, or several, each to a command checking the same row. The plan is
rebuilt by code from the ledger it was approved from, under its approved request, and kept as a proposal of that plan;
only the person's press approves it. Its plan's own rows are its base, so another plan's approval leaves it standing."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import LISTED, told
from scene import Scene, declared, entry, lay, on_item
from test_judged import TASK, done_turn, handle_for, missing, plan_of, tasked
from test_other_steps import ALONE, MISSED, Both
from test_pieces import P, R, S

from frameloop import claims, hooks, ledger, machine, steps, words
from frameloop import proposal as writer


def handle_of(scene, said: str) -> str:
    """The handle `amend` takes for the check of these words."""
    found = steps.check_handles(claims.load(scene.project)).items()
    return next(handle for handle, check in found if check.words == said)


def change(scene, said: str = R, command: str = "true", reason: str = "The page now states it.", **payload) -> dict:
    """One change of the check of words `said`, in its form: the command that stands there, or that its review ends."""
    handle = handle_of(scene, said)
    check = steps.check_handles(claims.load(scene.project))[handle]
    says = {"ends_review": True} if check.command is None else {"now": check.command}
    held = {"target": handle, "command": command, "reason": reason, **says, **payload}
    return {key: value for key, value in held.items() if value is not None}


def sent(scene, held):
    """`amend` as the band runs it, of what a session gave it: its exit code and answer."""
    file = scene.outside / "amend.json"
    file.write_text(json.dumps(held), "utf-8")
    return scene.by_hand("amend", str(file))


def amending(scene, *given, **payload):
    """`amend` of one check, sent as a change by itself."""
    return sent(scene, change(scene, *given, **payload))


def refused(field: str, rule: str, got: str) -> str:
    """The fault of one field of an amend."""
    return words.unformed(claims.Unformed(field, rule, got))


def kept(scene, ident: str) -> dict:
    return writer.read(scene.where, ident)[0]


def approved(scene, ident: str):
    """The person's press on a kept proposal, every row of it ticked: its exit code and answer."""
    count = len(kept(scene, ident)["items"])
    return scene.approving(ident, "--ticked", ",".join(str(n) for n in range(count)))


def pressed(scene, ident: str, shown: str):
    """The person's press on a proposal as they were shown it, whatever moved since: its exit code and answer."""
    count = ",".join(str(n) for n in range(len(kept(scene, ident)["items"])))
    return scene.by_hand("approve", ident, "--ticked", count, "--shown", shown)


def proposals(scene) -> list:
    folder = scene.where / machine.PROPOSALS
    return sorted(path.name for path in folder.glob("*.json")) if folder.is_dir() else []


def holds(scene) -> list:
    return claims.load(scene.project).frames[""]["holds"]


class ReasonTests(Both):
    def test_a_check_two_looks_turned_down_stands_in_the_picker_with_the_second_ones_reason(self):
        no = told(("yes", "So."), ("no", ALONE))
        scene, _ = self.both(no, "yes", told(("no", MISSED)))
        code, said = amending(scene, LISTED)
        self.assertEqual(code, 0, said)
        change_ = kept(scene, said["id"])[writer.AMEND]["changes"][0]
        self.assertEqual(change_["was"], [f"now read by the review · failed · «{MISSED}»"])


class AmendTests(unittest.TestCase):
    def test_one_amend_call_keeps_one_proposal_under_its_plan(self):
        scene, _ = tasked(self)
        scene.hook("UserPromptSubmit", prompt="Something else entirely.")  # a newer request: the plan's still holds
        before = proposals(scene)
        code, said = amending(scene)
        self.assertEqual(code, 0, said)
        self.assertEqual(len(proposals(scene)), len(before) + 1)
        held = kept(scene, said["id"])
        self.assertEqual(held["plan"], plan_of(scene, TASK))
        self.assertEqual([each["replaces"] for each in held[writer.AMEND][writer.CHANGES]], ["R"])
        piece = next(row for row in held["items"] if row["words"] == P)
        self.assertEqual([part["words"] for part in piece["ledger"]["parts"]], [S])  # the reading given way
        self.assertIn((R, "true"), [(hold["words"], hold.get("command")) for hold in held["holds"]])

    def test_no_command_runs_while_an_amend_waits(self):
        scene, _ = tasked(self)
        ran = scene.outside / "ran"
        code, said = amending(scene, command=f"touch {ran}")
        self.assertEqual(code, 0, said)
        scene.by_hand("show", said["id"])
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        scene.hook("Stop", stop_hook_active=False)
        self.assertFalse(ran.exists())
        self.assertNotIn(f"touch {ran}", [hold.get("command") for hold in holds(scene)])

    def test_the_same_amend_sent_again_returns_the_same_proposal(self):
        scene, _ = tasked(self)
        first = amending(scene)[1]
        count = len(proposals(scene))
        again = amending(scene)[1]
        self.assertEqual(again["id"], first["id"])
        self.assertEqual(len(proposals(scene)), count)
        other = amending(scene, command="false")[1]  # another command is another proposal
        self.assertNotEqual(other["id"], first["id"])

    def test_every_independent_fault_comes_back_in_one_answer(self):
        scene, _ = tasked(self)
        before = proposals(scene)
        file = scene.outside / "amend.json"
        file.write_text(json.dumps({"reason": "Why.", "check": {"how": "command", "command": ""}}), "utf-8")
        code, said = scene.by_hand("amend", str(file))
        self.assertEqual(code, 1, said)
        self.assertEqual(len(said["faults"]), 2, said)
        self.assertTrue(any("target" in fault for fault in said["faults"]), said)
        self.assertTrue(any("`command`" in fault for fault in said["faults"]), said)
        self.assertEqual(proposals(scene), before)
        code, said = amending(scene, reason="", command="")  # each field its own fault, the target found
        self.assertEqual((code, len(said["faults"])), (1, 2), said)
        code, said = amending(scene, reason="", command=None, check={"how": "seen", "command": "true\nfalse"})
        expected = [words.EXPECTED["reason-line"], words.EXPECTED["line"]]  # a command over two lines is never joined
        self.assertEqual((code, len(said["faults"])), (1, 2), said)
        self.assertTrue(all(any(rule in fault for fault in said["faults"]) for rule in expected), said)

    def test_an_amend_that_holds_a_command_is_read_as_a_command(self):
        scene, _ = tasked(self)
        told = [words.mended(R, "how", how="command"), words.mended(R, "unused", names="words")]
        told.append(words.mended(R, "line"))
        for _ in range(2):  # and told so again as the proposal it made is given back
            check = {"how": "seen", "words": "Run it.", "command": "true"}
            code, said = amending(scene, reason="Two\nlines.", command=None, check=check)
            self.assertEqual((code, said["said"].split("\n")), (0, [words.proposed(said["id"]), *told]), said)
        self.assertEqual(kept(scene, said["id"])["reason"]["words"], "Two lines.")
        code, said = amending(scene, command=None, check={"how": "seen", "words": "Run it."})  # with none it goes back
        self.assertEqual((code, said["id"]), (1, None), said)

    def test_an_amend_file_that_cannot_be_read_or_lies_outside_a_repository_is_refused(self):
        scene, _ = tasked(self)
        file = scene.outside / "amend.json"
        file.write_text("{}", "utf-8")
        self.assertEqual(scene.by_hand("amend", str(file), cwd=scene.outside)[1]["said"], words.NOT_GIT)
        file.write_text("not json", "utf-8")
        self.assertEqual(scene.by_hand("amend", str(file))[1]["faults"], [words.proposal_not_json(str(file))])
        file.write_text('{"target": "a", "target": "b"}', "utf-8")
        self.assertEqual(scene.by_hand("amend", str(file))[1]["faults"], [words.proposal_twice("target")])

    def test_each_field_an_amend_lacks_or_holds_out_of_form_is_one_fault(self):
        scene, _ = tasked(self)
        file = scene.outside / "amend.json"
        lists = (
            ({"changes": []}, 1),
            ({"changes": "x"}, 1),
            ({"changes": ["x"]}, 1),
            ({"changes": [{}], "target": "x"}, 1),
        )
        for held, count in (([], 1), ({}, 1), ({"check": "x"}, 1), ({"check": {}}, 1), *lists):
            with self.subTest(held=held):
                file.write_text(json.dumps(held), "utf-8")
                code, said = scene.by_hand("amend", str(file))
                self.assertEqual((code, len(said["faults"])), (1, count), said)

    def test_a_check_closed_by_the_person_is_no_target(self):
        scene, _ = tasked(self)
        handle = handle_of(scene, R)
        close = {"title": "Close", "items": [], "order": [], "reason": {"words": "Kept as it is.", "about": R}}
        ident = scene.propose(lay([], [], title="Close", reason=close["reason"]))["id"]
        self.assertEqual(approved(scene, ident)[0], 0)
        code, said = sent(scene, {"target": handle, "reason": "Why.", "command": "true", "ends_review": True})
        self.assertEqual((code, said["faults"]), (1, [refused("target", "amend-target", handle)]))

    def test_a_check_whose_id_cannot_take_the_mark_is_refused_uncut(self):
        scene = Scene(self)
        long = "A" * 30  # an id near the longest a ledger takes: with the mark it would pass it
        task = declared("UP1", TASK)
        ident = scene.propose(lay([task, entry(long, R, rests=[on_item("UP1")])], [(P, [long])]))["id"]
        self.assertEqual(approved(scene, ident)[0], 0)
        code, said = amending(scene)
        self.assertEqual(code, 1, said)
        self.assertEqual(len(said["faults"]), 1, said)
        self.assertIn("target", said["faults"][0])

    def test_another_plans_newer_proposal_is_passed_over(self):
        scene, _ = tasked(self)
        task = declared("UPH", "The tool prints help.")
        verb = entry("H1", "Help lists every verb.", rests=[on_item("UPH")])
        unrelated = scene.propose(lay([task, verb], [("The help shows each verb.", ["H1"])], title="Help"))
        self.assertEqual(approved(scene, unrelated["id"])[0], 0)
        code, said = amending(scene)  # its plan's proposal lies behind the newer one of another plan
        self.assertEqual(code, 0, said)
        self.assertEqual(kept(scene, said["id"])["plan"], plan_of(scene, TASK))

    def test_a_plan_whose_approved_proposal_is_gone_is_refused_unbound(self):
        scene, _ = tasked(self)
        root = claims.load(scene.project).frames[""]
        ident = writer.approved_of(scene.where, root, plan_of(scene, TASK), "R")["id"]
        (scene.where / machine.PROPOSALS / f"{ident}.json").write_text("{}\n", "utf-8")  # another hand's, unreadable
        code, said = amending(scene)
        self.assertEqual(code, 1, said)
        why = words.AMEND_UNBOUND.format(field="target")
        self.assertEqual(said["faults"], [words.PROPOSAL_FAULT.format(reason=why)])

    def test_a_handle_from_another_project_is_refused_unnamed(self):
        scene, _ = tasked(self)
        other = Scene(self)
        other.write("README.md", "Another project.\n")
        held = change(scene)
        code, said = sent(other, held)
        self.assertEqual(code, 1, said)
        self.assertEqual(said["faults"], [refused("target", "amend-target", held["target"])])
        self.assertNotIn(R, json.dumps(said, ensure_ascii=False))

    def test_a_reason_may_hold_the_line_separator(self):
        scene, _ = tasked(self)
        reason = "The guide now states the rule · a line check can verify it directly."
        code, said = amending(scene, reason=reason)
        self.assertEqual(code, 0, said)
        self.assertEqual(kept(scene, said["id"])["reason"]["words"], reason)  # kept as sent, drawn safe where shown
        self.assertEqual(words.unseparated(reason), reason.replace(" · ", " - "))

    def test_the_command_is_kept_byte_for_byte(self):
        scene, _ = tasked(self)
        command = "grep -Fxq 'A «failed» command returns to the builder.' docs/guide.md"
        code, said = amending(scene, command=command)
        self.assertEqual(code, 0, said)
        self.assertIn(command, [hold.get("command") for hold in kept(scene, said["id"])["holds"]])
        self.assertEqual(approved(scene, said["id"])[0], 0)
        self.assertIn(command, [hold.get("command") for hold in holds(scene)])

    def test_the_agent_is_given_the_handle_of_each_check_that_missed(self):
        scene, handle = tasked(self)
        missing(scene, R)
        done_turn(scene, handle)
        turn = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        aside = turn.get("aside") or []
        self.assertIn(words.amend_way(R, handle_of(scene, R)), aside)
        self.assertNotIn(words.amend_way(S, handle_of(scene, S)), aside)  # a check that passed is none to amend

    def test_the_new_command_keeps_what_it_replaces(self):
        scene, _ = tasked(self)
        code, said = amending(scene)
        items = kept(scene, said["id"])[writer.LEDGER]["items"]
        self.assertEqual([each.get(ledger.REPLACES) for each in items if each["id"] == "R.amend1"], ["R"])
        self.assertEqual(approved(scene, said["id"])[0], 0)
        ours = next(hold for hold in holds(scene) if hold["words"] == R)
        self.assertEqual(ours["ledger"]["id"], "R.amend1")
        self.assertNotIn(ledger.REPLACES, ours["ledger"])  # the frame keeps the shape every release reads

    def test_approving_an_unrelated_plan_leaves_a_pending_amendment_valid(self):
        scene, _ = tasked(self)
        code, said = amending(scene)
        self.assertEqual(code, 0, said)
        task = declared("UPH", "The tool prints help.")
        verb = entry("H1", "Help lists every verb.", rests=[on_item("UPH")])

        unrelated = scene.propose(lay([task, verb], [("The help shows each verb.", ["H1"])], title="Help"))
        self.assertEqual(approved(scene, unrelated["id"])[0], 0)
        code, done = approved(scene, said["id"])
        self.assertEqual(code, 0, done)
        self.assertIn(R, [hold["words"] for hold in holds(scene)])

    def test_an_amend_whose_plan_changed_writes_nothing_until_shown_again(self):
        scene, _ = tasked(self)
        first = amending(scene)[1]
        shown = scene.by_hand("show", first["id"])[1]["shown"]
        self.assertEqual(approved(scene, amending(scene, S)[1]["id"])[0], 0)  # its plan changed by another amend of it
        code, said = pressed(scene, first["id"], shown)
        self.assertEqual((code, said["id"] not in (None, first["id"])), (1, True), said)
        self.assertNotIn(R, [hold["words"] for hold in holds(scene)])
        again = scene.by_hand("show", first["id"])[1]["proposal"]  # and opened from the queue, it comes as it is now
        self.assertEqual(again["id"], said["id"])
        self.assertIn((S, "true"), [(hold["words"], hold["command"]) for hold in again["holds"]])

    def test_an_amend_approved_once_writes_nothing_again(self):
        scene, _ = tasked(self)
        said = amending(scene)[1]
        shown = scene.by_hand("show", said["id"])[1]["shown"]
        self.assertEqual(approved(scene, said["id"])[0], 0)
        before = claims.load(scene.project).frames[""]
        code, again = pressed(scene, said["id"], shown)
        self.assertEqual((code, again["said"]), (1, words.AMEND_STALE))
        self.assertEqual(again["gone"], words.APPROVE_WHY["amended"])  # so the picker lets it go
        self.assertEqual(claims.load(scene.project).frames[""], before)

    def test_the_new_command_runs_at_the_next_turns_end_with_nothing_declared_again(self):
        scene, handle = tasked(self)
        self.assertNotIn("decision", done_turn(scene, handle))  # P done, every check passing
        key = (
            "",
            claims.row_id("", next(r for r in claims.load(scene.project).frames[""]["claims"] if r["words"] == P)),
        )
        self.assertFalse(hooks.see(scene.project).pieces[key].moved)
        ran = scene.outside / "ran"
        calls = len(scene.calls())
        said = amending(scene, command=f"touch {ran}")[1]
        self.assertEqual(approved(scene, said["id"])[0], 0)
        now = hooks.see(scene.project).pieces[key]
        self.assertTrue(now.done and not now.moved)  # its work is as it was, so its done stands
        self.assertFalse(ran.exists())
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.hook("Stop", stop_hook_active=False)
        self.assertTrue(ran.exists())
        self.assertEqual(len(scene.calls()), calls)  # the answers of its other rows stay, with none asked again
        self.assertEqual(hooks.see(scene.project).shown[key].tension, "fulfilled")

    def test_where_no_review_was_kept_the_agent_is_told_to_declare_the_work_done_again(self):
        scene, handle = tasked(self, passes=False)
        done_turn(scene, handle)  # its command failed, so nothing of it was reviewed
        (scene.outside / "pass").write_text("yes\n", "utf-8")
        said = amending(scene)[1]
        self.assertEqual(approved(scene, said["id"])[0], 0)
        told = scene.hook("UserPromptSubmit", prompt="I approved the plan.")
        context = told.get("hookSpecificOutput", {}).get("additionalContext", "")
        self.assertIn(words.amend_done_again(P, handle_for(scene, P)), context)
        scene.shell(f": frame-loop done {handle_for(scene, P)}", call="again")
        scene.hook("Stop", stop_hook_active=False)
        later = scene.hook("UserPromptSubmit", prompt="Next.")
        self.assertNotIn(words.amend_done_again(P, handle_for(scene, P)), json.dumps(later, ensure_ascii=False))

    def test_the_answers_given_before_stay(self):
        scene, handle = tasked(self)
        done_turn(scene, handle)
        files = {path: path.read_bytes() for path in (scene.where / machine.REVIEWS).rglob("*.json")}
        # the review of the step, and as its plan ended that of the task and what the plan's work added
        self.assertEqual(len(files), 3)
        said = amending(scene)[1]
        self.assertEqual(approved(scene, said["id"])[0], 0)
        self.assertEqual({path: path.read_bytes() for path in files}, files)


if __name__ == "__main__":
    unittest.main()
