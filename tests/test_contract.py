"""The shared frame contract, as this client keeps it: every frame written in one canonical text, the bound measured on
that text, a frame written so keeping every tick it had, the two commands another client runs, and the shared cases of
`contract/`, which every client must answer alike. `python3 tests/test_contract.py --write` writes their manifest."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import concurrent.futures
import hashlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import launch
from scene import ROOT, Scene
from test_plans import PA, approve, command_plan

from frameloop import approval, claims, proposal, words

LAUNCHER = ROOT / "hooks" / "hand.sh"
SHARED = ROOT / "contract"
MANIFEST = SHARED / "MANIFEST"
# the faults every client says word for word, as the cases' README lists them; any other is compared as refused alone
NAMED = (words.TOO_LARGE, words.PUT_WITH_NONE, words.CHECK_WITH_NONE, words.LEDGER_ID_TWICE, words.LEDGER_REF_NONE)


def shared_cases():
    """Each case by name: the file's bytes, what it expects, and the canonical text a frame taken is written back as."""
    for folder in sorted(path for path in (SHARED / "cases").iterdir() if path.is_dir()):
        data = (folder / "frame.json").read_bytes()
        expect = json.loads((folder / "expect.json").read_text("utf-8"))
        written_back = folder / "canonical.json"
        yield folder.name, data, expect, written_back.read_bytes() if written_back.exists() else data


def manifest() -> str:
    """The SHA-256 of every file of the shared cases but the manifest itself, by its path there, in order."""
    files = sorted(path for path in SHARED.rglob("*") if path.is_file() and path != MANIFEST)
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(SHARED).as_posix()}" for path in files
    ]
    return "\n".join(lines) + "\n"


def said_as(template: str) -> "re.Pattern":
    """A fault's template as a pattern its words, its slots filled, match whole."""
    return re.compile(re.sub(r"\\\{\w+\\\}", ".+", re.escape(template)))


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

    def test_every_shared_case_gives_its_result(self):
        elsewhere = Path(tempfile.mkdtemp(dir=Scene(self).outside))
        cases = list(shared_cases())
        with concurrent.futures.ThreadPoolExecutor(8) as several:  # each command a process of its own, some at once
            ran = {
                (verb, name): several.submit(contract, verb, SHARED / "cases" / name / "frame.json", elsewhere)
                for name, _, _, _ in cases
                for verb in ("check", "canon")
            }
        for name, data, expect, written_back in cases:
            with self.subTest(case=name):
                self.assertLessEqual({"about", "fault", "ok"}, set(expect))
                self.assertLessEqual(set(expect), {"about", "fault", "ok", "canon"})
                fault = claims.contract_fault(data)
                self.assertEqual(fault is None, expect["ok"], fault)
                if expect["fault"] is not None:
                    self.assertEqual(fault, expect["fault"])
                line = json.dumps({"ok": fault is None, "fault": fault}, ensure_ascii=False) + "\n"
                code = 0 if expect["ok"] else 1
                self.assertEqual(ran["check", name].result()[:2], (code, line.encode()))
                if "canon" in expect:  # a file canon writes no text back of
                    self.assertIs(expect["canon"], False)
                    self.assertEqual(ran["canon", name].result()[:2], (1, b""))
                if expect["ok"]:
                    self.assertEqual(
                        claims.rewritten(claims.strict(data.decode("utf-8"))).encode("utf-8"), written_back
                    )
                    self.assertEqual(ran["canon", name].result(), (0, written_back, ""))
                    self.assertIsNone(claims.contract_fault(written_back))

    def test_every_named_fault_has_a_case(self):
        said = {name: expect["fault"] for name, _, expect, _ in shared_cases() if expect["fault"] is not None}
        for template in NAMED:
            with self.subTest(fault=template):
                self.assertTrue(any(said_as(template).fullmatch(each) for each in said.values()), said)
        for name, each in said.items():
            with self.subTest(case=name):  # a case compares words only where every client says them alike
                self.assertEqual(sum(bool(said_as(template).fullmatch(each)) for template in NAMED), 1, each)

    def test_a_case_holds_the_bound_on_the_canonical_text(self):
        bound, too_large = claims.FRAME_BYTES, words.TOO_LARGE.format(n=claims.FRAME_BYTES)
        cases = list(shared_cases())
        self.assertTrue(any(expect["ok"] and len(back) == bound for _, _, expect, back in cases))  # at the bound
        canonical_past = [
            name
            for name, data, expect, _ in cases
            if expect["fault"] == too_large
            and len(data) <= bound < len(claims.canonical(claims.strict(data.decode("utf-8"))).encode("utf-8"))
        ]
        self.assertTrue(canonical_past)  # shorter than the bound as written, past it in its canonical text
        own_past = [name for name, data, expect, _ in cases if expect["fault"] == too_large and len(data) > bound]
        self.assertTrue(own_past)  # past it in its own bytes, read no further

    def test_the_manifest_holds_every_case_file(self):
        self.assertEqual(MANIFEST.read_text("utf-8"), manifest(), "python3 tests/test_contract.py --write")
        self.assertRegex((SHARED / "VERSION").read_text("utf-8"), r"\A[1-9][0-9]*\n\Z")


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        MANIFEST.write_text(manifest(), "utf-8")
    else:
        unittest.main()
