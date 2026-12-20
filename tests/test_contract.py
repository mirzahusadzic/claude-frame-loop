"""The shared frame contract, as this client keeps it: every frame written in one canonical text, the bound measured on
that text, a frame written so keeping every tick it had, and the two commands another client runs. An approval
writes no frame whose very bytes fail their check."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import launch
from scene import ROOT, Scene
from test_plans import PA, approve, command_plan

from frameloop import approval, claims, proposal, words

LAUNCHER = ROOT / "hooks" / "hand.sh"


def contract(verb: str, file: Path, cwd: Path):
    """`hooks/hand.sh contract <verb> <file>` as another client runs it, from a folder of its own: the exit, stdout's
    bytes and stderr."""
    done = launch.run(LAUNCHER, "contract", verb, file, cwd=cwd, capture_output=True)
    return done.returncode, done.stdout, done.stderr.decode("utf-8")


def written(scene: Scene) -> Path:
    """A frame of one plan the tool wrote, and its file."""
    approve(scene, command_plan("Count", PA, "A1", "The command passes."))
    return scene.project / claims.file_of("")


class ContractTests(unittest.TestCase):
    def test_a_frame_is_written_in_its_canonical_text(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        text = (scene.project / claims.file_of("")).read_text("utf-8")
        self.assertEqual(text, claims.canonical(json.loads(text)))  # keys sorted, one space of indent, a newline
        self.assertTrue(text.startswith('{\n "claims": [\n  {\n'), text[:40])
        self.assertTrue(text.endswith("}\n"))

    def test_rewriting_a_frame_in_the_canonical_text_keeps_its_ticks(self):
        scene = Scene(self)
        approve(scene, command_plan("Count", PA, "A1", "The command passes."))
        path = scene.project / claims.file_of("")
        frame = json.loads(path.read_text("utf-8"))
        ticks = claims.ticks("", frame)
        self.assertTrue(set(ticks) <= approval.approved(scene.where))
        reversed_keys = json.loads(json.dumps(frame), object_pairs_hook=lambda pairs: dict(reversed(pairs)))
        older_text = json.dumps(reversed_keys, ensure_ascii=False, indent=1) + "\n"
        path.write_text(older_text, "utf-8")  # as written before the contract
        older = claims.load(scene.project)
        self.assertEqual(older.faults, {})
        self.assertEqual(claims.ticks("", older.frames[""]), ticks)  # the same ticks in another key order
        path.write_text(claims.canonical(older.frames[""]), "utf-8")  # and in the canonical text again
        self.assertEqual(claims.ticks("", claims.load(scene.project).frames[""]), ticks)
        self.assertTrue(set(ticks) <= approval.approved(scene.where))

    def test_the_bound_is_measured_on_the_canonical_text(self):
        frame = {"version": claims.PIECES, "place": "", "claims": [], "holds": [], "found": [], "pad": ""}
        over = len(claims.canonical(frame).encode("utf-8"))
        frame["pad"] = "x" * (claims.FRAME_BYTES - over)
        self.assertEqual(len(claims.canonical(frame).encode("utf-8")), claims.FRAME_BYTES)  # at the bound exactly
        self.assertFalse(claims._past_bound(frame))
        frame["pad"] += "x"
        self.assertTrue(claims._past_bound(frame))  # one byte over
        compact = json.dumps(frame, ensure_ascii=False, separators=(",", ":"))
        self.assertLess(len(compact.encode("utf-8")), claims.FRAME_BYTES)  # shorter written compact, past all the same

    def test_the_check_command_answers_ok_or_the_fault(self):
        scene = Scene(self)
        path = written(scene)
        elsewhere = Path(tempfile.mkdtemp(dir=scene.outside))  # no project: the check needs none
        self.assertEqual(contract("check", path, elsewhere), (0, b'{"ok": true, "fault": null}\n', ""))
        frame = json.loads(path.read_text("utf-8"))
        frame["holds"][0]["ledger"]["rests"] = [{"kind": "item", "id": "gone"}]
        path.write_text(claims.canonical(frame), "utf-8")
        why = words.LEDGER_REF_NONE.format(words=frame["holds"][0]["words"], id="gone")
        said = json.dumps({"ok": False, "fault": why}, ensure_ascii=False) + "\n"
        self.assertEqual(contract("check", path, elsewhere), (1, said.encode("utf-8"), ""))
        path.write_text("{", "utf-8")
        self.assertEqual(contract("check", path, elsewhere), (1, b'{"ok": false, "fault": "not JSON"}\n', ""))
        code, out, _ = contract("check", path.with_name("none.json"), elsewhere)
        self.assertEqual((code, json.loads(out)), (1, {"ok": False, "fault": words.UNREADABLE}))

    def test_the_canon_command_prints_the_canonical_text(self):
        scene = Scene(self)
        path = written(scene)
        frame = json.loads(path.read_text("utf-8"))
        frame["claims"][0]["words"] = 'Notes keep «Vis», é ß ☃ 📝, "quoted" \\ and a\ttab.'
        canonical = claims.canonical(frame).encode("utf-8")
        reversed_keys = json.loads(json.dumps(frame), object_pairs_hook=lambda pairs: dict(reversed(pairs)))
        path.write_text(json.dumps(reversed_keys, separators=(",", ":")), "utf-8")  # compact, escaped, keys reversed
        elsewhere = Path(tempfile.mkdtemp(dir=scene.outside))
        self.assertEqual(contract("canon", path, elsewhere), (0, canonical, ""))
        path.write_bytes(canonical)
        self.assertEqual(contract("canon", path, elsewhere), (0, canonical, ""))  # the canonical text is its own
        path.write_text("{", "utf-8")
        self.assertEqual(contract("canon", path, elsewhere), (1, b"", words.NOT_JSON + "\n"))
        self.assertEqual(contract("canon", path.with_name("none.json"), elsewhere), (1, b"", words.UNREADABLE + "\n"))

    def test_a_frame_written_in_a_test_meets_the_shared_check(self):
        # every approval of every test goes through the writer, so each test that writes a frame holds it to the check
        scene = Scene(self)
        kept = scene.propose(command_plan("Count", PA, "A1", "The command passes."), current=True)
        shown = scene.by_hand("show", kept["id"])[1]["shown"]
        with mock.patch.object(claims, "contract_fault", wraps=claims.contract_fault) as checked:
            scene.ticked(kept["id"], [0], shown)
        path = scene.project / claims.file_of("")
        text = path.read_bytes()
        self.assertIn(mock.call(text), checked.call_args_list)  # the very bytes written were checked
        self.assertIsNone(claims.contract_fault(text))
        kept = scene.propose(command_plan("Tags", "Every note keeps its tags.", "B1", "The tags pass."), current=True)
        shown = scene.by_hand("show", kept["id"])[1]["shown"]
        with mock.patch.object(claims, "contract_fault", return_value="a made-up fault"):
            with self.assertRaises(proposal.Refused) as refused:
                scene.ticked(kept["id"], [0], shown)
        self.assertEqual(str(refused.exception), words.plan_left_out(claims.file_of(""), "a made-up fault"))
        self.assertEqual(path.read_bytes(), text)  # nothing written


if __name__ == "__main__":
    unittest.main()
