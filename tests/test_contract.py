"""The shared frame contract, as this client keeps it: every frame written in one canonical text, the bound measured on
that text, and a frame written so keeps every tick it had."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene
from test_plans import PA, approve, command_plan

from frameloop import approval, claims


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


if __name__ == "__main__":
    unittest.main()
