"""What a frame file and a refusal say is so. An item found under a task's id hides none of the work under it, a frame
no file can carry is left out with its reason, the text a frame is written back in is one its own check takes, and a
refusal names the verb, the cause and the values that are so."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import unittest

from scene import SEEN, Scene, declared, entry, lay, on_item
from test_contract import SHARED, contract
from test_kept_pairs import SAVED

from frameloop import claims, hooks, ledger, words

TASK = "Notes keep the order they came in."


def approved(test) -> Scene:
    """A scene with one task and the work under it, approved."""
    scene = Scene(test)
    items = [declared("T1", TASK), entry("W1", "The list is sorted.", SEEN, [on_item("T1")])]
    kept = scene.propose(lay(items, [("The list keeps order.", ["W1"])]))
    shown = scene.by_hand("show", kept["id"])[1]["shown"]
    code, answer = scene.by_hand("approve", kept["id"], "--ticked", "0,1", "--shown", shown)
    test.assertEqual(code, 0, answer)
    return scene


def written(scene, held) -> None:
    """The frame file as another hand leaves it, whatever it holds."""
    path = scene.project / claims.file_of("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(held, indent=1, sort_keys=True) + "\n", "utf-8")


class TrueRefusalsTests(unittest.TestCase):
    def test_an_item_found_under_a_tasks_id_hides_none_of_the_work_under_it(self):
        scene = approved(self)
        held, told = scene.framed(), hooks.frame_told(scene.project)
        plan = claims.plan_of(held["claims"][0])
        labels = {"layer": "evidence", "role": "evidence", "provenance": "source_supported", "status": "observed"}
        written(scene, {**held, "found": [{"id": "T1", "words": TASK, "rests": [], "plan": plan, **labels}]})
        tree = claims.load(scene.project)
        self.assertEqual(tree.faults, {})
        self.assertEqual(ledger.reach(tree.frames[""]), {"T1": {"T1"}, "W1": {"T1"}})
        self.assertEqual(hooks.frame_told(scene.project), told)

    def test_a_frame_with_a_character_no_file_can_carry_is_left_out_with_its_reason(self):
        scene, held = Scene(self), json.loads((SAVED / "frame.json").read_text("utf-8"))
        parts = [part for claim in held["claims"] for part in (claim.get("ledger") or {}).get("parts") or []]
        facts = next(part[ledger.PAIR_SET]["labels"] for part in parts if ledger.PAIR_SET in part)
        facts[next(iter(facts))] = "\ud800 fact"
        written(scene, held)
        fault = claims.load(scene.project).faults[""]
        self.assertIn(words.LEFT_OUT_UNTIL.format(reason=""), fault)
        self.assertIn(fault, scene.by_hand("status")[1])

    def test_the_text_a_taken_frame_is_written_back_in_is_taken_too(self):
        scene = Scene(self)
        held = json.loads((SHARED / "cases" / "two-plans" / "frame.json").read_text("utf-8"))
        room = claims.FRAME_BYTES - len(claims.canonical(held).encode("utf-8"))
        held["claims"][0]["words"] += "x" * room  # at the bound, but for what a build before the release kept
        path = scene.outside / "frame.json"
        path.write_text(json.dumps({**held, "split": None, "open": []}, ensure_ascii=False), "utf-8")
        self.assertEqual(contract("check", path, scene.outside)[0], 0)
        code, text, _ = contract("canon", path, scene.outside)
        self.assertEqual((code, text), (0, claims.canonical(held).encode("utf-8")))
        self.assertIsNone(claims.contract_fault(text))

    def test_a_file_past_the_bound_has_no_text_to_be_written_back_in(self):
        path = SHARED / "cases" / "file-past-the-bound" / "frame.json"
        too_large = words.TOO_LARGE.format(n=claims.FRAME_BYTES)
        self.assertEqual(contract("canon", path, Scene(self).outside), (1, b"", too_large + "\n"))

    def test_a_close_over_a_task_that_changed_is_built_again_on_it_as_it_stands(self):
        for change in ("another", "gone"):
            with self.subTest(change=change):
                scene = approved(self)
                kept = scene.propose(lay([], [], title="Close", reason={"words": "Done as it is.", "about": TASK}))
                shown, held = scene.by_hand("show", kept["id"])[1], scene.framed()
                if change == "another":
                    held["claims"][0]["of"] += " Changed since."
                else:  # the work under it, which the picker showed
                    held["claims"] = [each for each in held["claims"] if each["owner"] == "parts"]
                written(scene, held)
                ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
                code, answer = scene.by_hand("approve", kept["id"], "--ticked", ticked, "--shown", shown["shown"])
                self.assertEqual((code, answer["said"]), (1, words.proposed(answer["id"])))
                self.assertEqual(scene.framed(), held)
                again = scene.by_hand("show", answer["id"])[1]["proposal"]["items"]
                self.assertEqual([each["of"] for each in again if each["owner"] == "parts"], [held["claims"][0]["of"]])

    def test_a_proposal_that_is_not_there_is_refused_by_the_verb_that_asked_for_it(self):
        code, answer = Scene(self).by_hand("show", "999")
        self.assertEqual((code, answer["proposal"]), (1, None))
        self.assertRegex(answer["said"], r"^frame-loop: show · .*no proposal 999$")

    def test_a_check_of_a_kind_there_is_not_is_told_every_kind_there_is(self):
        self.assertEqual(set(re.findall(r'"([a-z]+)"', words.EXPECTED["how"])), set(ledger.CHECKS))


if __name__ == "__main__":
    unittest.main()
