"""A proposal is a plan, checked for its form and kept under a new id; the writer writes the frame file and ticks for
what the person picked of it, only as the picker showed it, and writes nothing that would be left out."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import importlib.util
import json
import os
import re
import unittest
from pathlib import Path
from unittest import mock

import hold_lock
import link
from scene import ASKED, ROOT, C, D, Scene, by_command, declared, entry, lay, on_item, plan, planned, texts

from frameloop import approval, claims, hooks, host, ledger, machine, words
from frameloop import proposal as proposal_
from frameloop.proposal import ITEM_KEYS

LABELS = ROOT / "hooks" / "band" / "labels.ts"  # where the band's propose tool says what it takes

E = "Counts are kept for a year."
_SPEC = importlib.util.spec_from_file_location("told", ROOT / "scripts" / "told.py")  # by its path: no package
told = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(told)


def kept(scene):
    return sorted(path.name for path in (scene.where / machine.PROPOSALS).glob("*.json"))


def bare(held):
    """A proposal less what only a plan keeps, the items found and its ledger: as a session once wrote one itself."""
    return {key: held[key] for key in proposal_.KEYS}


LEDGER_LEAD = "A short ledger is `"


def _label(key):
    """A text of the band's LABELS, as scripts/told.py gathers it."""
    block = told.block(LABELS.read_text("utf-8"), "LABELS")
    found = re.search(rf"\n  {key}:\s*({told.JOINED})", block)
    return told.joined(found.group(1))


def _schema_description(field):
    block = told.block(LABELS.read_text("utf-8"), "SCHEMA")
    found = re.search(rf"\n\s*{field}: {{[^\n]*description:\s*({told.JOINED})", block)
    return told.joined(found.group(1))


class ProposeTests(unittest.TestCase):
    def test_a_part_word_is_a_row_word_across_plans_too(self):
        scene = Scene(self)
        part = "The same detail is shown."
        first = lay([entry("A1", part)], [("The first list works.", ["A1"])])
        second = lay([entry("B1", part)], [("The second list works.", ["B1"])])
        self.assertIsNotNone(scene.picked(first, "--ticked", "0")["written"])
        said = scene.propose(second)
        self.assertIsNone(said["id"], said)

    def test_propose_keeps_a_plan_in_its_form_under_a_new_id(self):
        scene = Scene(self)
        said = scene.propose(plan())
        path = scene.where / machine.PROPOSALS / "1.json"
        self.assertEqual(said, {"id": "1", "path": str(path), "faults": [], "said": words.proposed("1")})
        self.assertEqual(json.loads(path.read_text("utf-8")), {**planned(), "id": "1"})
        self.assertEqual(scene.propose(plan())["id"], "2")

    def test_a_plan_sent_whole_as_its_ledger_builds_it_is_kept_and_shown_by_its_path(self):
        scene = Scene(self)
        said = scene.propose(planned())  # as a script may send it, and no session writes one otherwise
        path = scene.where / machine.PROPOSALS / "1.json"
        self.assertEqual((said["id"], said["faults"]), ("1", []))
        code, shown = scene.by_hand("show", str(path))
        self.assertEqual((code, shown["proposal"]), (0, {**planned(), "id": "1"}))

    def test_a_plan_built_and_written_holds_no_key_of_the_old_form(self):
        built = planned()
        self.assertEqual({"split", "options"} & set(built), set())
        self.assertTrue(all("old" not in item for item in built["items"]))
        scene = Scene(self)
        ident = scene.propose(plan())["id"]
        self.assertEqual(scene.approving(ident, "--ticked", "0")[0], 0)
        written = json.loads((scene.project / claims.file_of("")).read_text("utf-8"))
        self.assertNotIn("split", written)
        self.assertTrue(all("old" not in row for row in written["claims"]))

    def test_propose_keeps_nothing_out_of_its_form(self):
        built = planned()
        row = built["items"][0]
        keys = ((*ITEM_KEYS, "ledger"), ("ask",))
        top = ((*proposal_.KEYS, *proposal_.PIECE_KEYS), ("id", "plan"))
        bare_row = {key: value for key, value in row.items() if key != "ledger"}
        cases = {
            "not JSON": ("{", ("proposal.json",)),
            "a kind the form has not": ({**bare(built), "kind": "plan"}, ("kind", "kind", "plan")),
            "a kind a session once wrote itself": ({**bare(built), "kind": "frame"}, ("kind", "kind", "frame")),
            "the check's own steps": ({**bare(built), "kind": "steps"}, ("kind", "kind", "steps")),
            "no items": ({**built, "items": []}, ("items", "claims", [])),
            "an item with a state of its own": (
                {**built, "items": [{**row, "state": "rest"}]},
                ("items[0]", "keys", {**row, "state": "rest"}, keys),
            ),
            "a row with no labels": ({**built, "items": [bare_row]}, ("items[0]", "keys", bare_row, keys)),
            "an item on two lines": (
                {**built, "items": [{**row, "words": "Counts\nreset."}]},
                ("items[0].words", "line", "Counts\nreset."),
            ),
            # the form of no release yet: old words, options and a split are no keys of a plan, refused by name
            "old words on a plan": (
                {**built, "items": [{**row, "old": C}]},
                ("items[0]", "keys", {**row, "old": C}, keys),
            ),
            "options on a plan": (
                {**built, "options": [{"words": "One", "cost": "None"}]},
                (words.PROPOSAL_ITSELF, "keys", {**built, "options": [{"words": "One", "cost": "None"}]}, top),
            ),
            "a split on a plan": (
                {**built, "split": {"parts": []}},
                (words.PROPOSAL_ITSELF, "keys", {**built, "split": {"parts": []}}, top),
            ),
            "a reason with no claim": (
                {**built, "reason": {"words": "It did not carry."}},
                ("reason", "keys", {"words": "It did not carry."}, (("words", "about"), ("kept",))),
            ),
            "the root's place as a dot": ({**built, "place": "."}, ("place", "place", ".")),
        }
        for case, (held, fault_) in cases.items():
            with self.subTest(case=case):
                scene = Scene(self)
                said = scene.propose(held)
                fault = (
                    words.proposal_not_json(str(scene.outside / "proposal.json"))
                    if fault_ == ("proposal.json",)
                    else words.unformed(claims.Unformed(*fault_))
                )
                self.assertEqual(said, {"id": None, "path": None, "faults": [fault], "said": words.NOT_PROPOSED})
                self.assertEqual(kept(scene), [])

    def test_a_proposal_that_names_a_key_twice_is_not_kept(self):
        text = json.dumps(planned(command="exit 0"))
        for case, twice in (
            ("a hold's command", text.replace('"command": "exit 0"', '"command": "exit 0", "command": "rm -i x"', 1)),
            ("the place", text.replace('"place": ""', '"place": "", "place": "web"', 1)),
        ):
            with self.subTest(case=case):
                scene = Scene(self)
                said = scene.propose(twice)
                key = "command" if "command" in case else "place"
                self.assertEqual(
                    said, {"id": None, "path": None, "faults": [words.proposal_twice(key)], "said": words.NOT_PROPOSED}
                )
                self.assertEqual(kept(scene), [])

    def test_a_reframes_reason_names_a_row_or_a_part_of_its_piece_by_its_words(self):
        scene = Scene(self)
        scene.picked(plan(), "--ticked", "0")
        for about, kept_ in ((claims.claim_id("", C), False), ("Nothing like it.", False), (C, True), (D, True)):
            with self.subTest(about=about):
                reason = {"words": "The count was read as one for all.", "about": about}
                said = scene.propose(plan(reason=reason))
                self.assertEqual(said["id"] is not None, kept_)
                if not kept_:
                    self.assertEqual(said["faults"], [words.reason_unknown(about, "")])

    def test_a_reframe_about_several_rows_is_told_what_each_road_of_a_reason_takes(self):
        """Items with a reason about a list: a reframe is about one row, and only a reason alone names several, so the
        answer says what each road takes, never that the words must be on one line."""
        scene = Scene(self)
        scene.picked(plan(), "--ticked", "0")
        reason = {"words": "The count was read as one for all.", "about": [C, D]}
        said = scene.propose(plan(reason=reason))
        self.assertEqual((said["id"], said["faults"]), (None, [words.reason_unknown(json.dumps([C, D]), "")]))
        self.assertIn("with items, the words of one row at the root", said["faults"][0])

    def test_a_close_that_names_no_task_or_extra_is_told_what_a_close_names(self):
        NOWHERE = "Nothing in the frame says this."  # no task, extra or row of a step
        scene = Scene(self)
        scene.picked(plan(), "--ticked", "0")
        said = scene.propose(lay([], [], title="Close", reason={"words": "Done as it stands.", "about": [NOWHERE]}))
        self.assertEqual(said["faults"], [words.reason_unknown(NOWHERE, "")])
        self.assertIn(
            "with none, the words of tasks, pieces, extras or a step's rows, closed as they stand", said["faults"][0]
        )

    def test_the_ledger_in_the_tools_description_builds_a_proposal_in_its_form(self):
        tool = _label("tool")
        example = json.JSONDecoder().raw_decode(tool.split(LEDGER_LEAD, 1)[1])[0]
        self.assertEqual(sorted(example), ["items", "title"])  # a short answer: the rest is filled in
        asked = f"{ASKED} Notes stay in order."  # the request the example answers, its task in the person's words
        short = {**example, "reason": None, "asked": asked, "laid": ledger.laid_of(asked)}
        draft = ledger.expanded(short, None)
        self.assertEqual(ledger.draft_faults(draft), [])
        built = ledger.proposal_of(draft)
        self.assertEqual(proposal_.faults(built), [])
        self.assertEqual([each["owner"] for each in built["items"]], ["parts", "work"])  # above, and a piece
        self.assertEqual([sorted(hold) for hold in built["holds"]], [["command", "ledger", "piece", "words"]])
        for field in ("id", "words", "rests", "check", "kind", "order"):
            with self.subTest(field=field):
                self.assertIn(field, tool.split(LEDGER_LEAD, 1)[0])  # each named before the example
        scene = Scene(self)
        said = scene.propose(short)
        self.assertEqual(said["faults"], [])
        self.assertEqual(scene.approving(said["id"], "--ticked", "0,1")[0], 0)

    def test_the_session_is_told_one_claim_a_row_and_the_two_roads_of_a_check(self):
        tool = _label("tool")  # the propose tool's own description: the rules a ledger is held to, told once
        self.assertIn("one claim a row", tool.lower())
        self.assertIn("using or running the software could see for themselves", tool)
        self.assertIn("only a run can show", tool)
        self.assertIn(
            "how the software is made, what it is built from, a number inside it, a published test vector", tool
        )
        self.assertIn("another operating system", tool)
        self.assertIn('the role "unknown", and the person takes it as a risk as they approve', tool)
        self.assertIn("failing while it is not so", _schema_description("check"))
        self.assertIn("seen in the work", _schema_description("check"))

    def test_an_items_status_is_the_sessions_own_word_and_the_tool_works_out_its_own(self):
        self.assertIn("`status` is what you say of it now; frame-loop works out its own", _label("tool"))

    def test_the_bands_tool_asks_for_the_ledger_and_its_lists_are_the_ledgers(self):
        schema = LABELS.read_text("utf-8").split("export const SCHEMA", 1)[1].split("} as const", 1)[0]
        asked = [re.findall(r"'(\w+)'", each) for each in re.findall(r"required: \[([^\]]*)\]", schema)]
        self.assertEqual(asked[-1], ["title"])  # a title alone asks for the prompt
        for form in (
            ["id", "words"],
            list(ledger.STEP_KEYS),
            ["how", "words"],
            ["kind"],
        ):  # a short item: the rest filled
            with self.subTest(form=form):
                self.assertIn(form, asked)
        kinds = re.search(r"\n\s*kind: \{ enum: \[([^\]]*)\]", schema).group(
            1
        )  # an item's kind comes before its rests'
        self.assertEqual(re.findall(r"'(\w+)'", kinds), list(ledger.KINDS))
        tops = re.findall(r"^    (\w+): ", schema, re.M)
        self.assertEqual(tops, [key for key in ledger.DRAFT_KEYS if key not in ("asked", "laid")])
        for field, allowed in (
            ("layer", ledger.LAYERS),
            ("role", ledger.ROLES),
            ("provenance", ledger.PROVENANCE),
            ("status", ledger.STATUSES),
            ("kind", ledger.REF_KINDS),
            ("how", ledger.CHECKS),
        ):
            with self.subTest(field=field):
                within = schema.split("rests: {", 1)[1] if field == "kind" else schema  # a rest's kind, not an item's
                listed = re.search(rf"\n\s*{field}: {{ enum: \[([^\]]*)\]", within).group(1)
                self.assertEqual(sorted(re.findall(r"'(\w+)'", listed)), sorted(allowed))

    def test_the_tools_description_fits_the_hosts_first_four_thousand_characters(self):
        self.assertLessEqual(len(_label("tool")), 3950)  # the host cuts at 4096; the rest is margin

    def test_the_tools_description_keeps_every_rule_in_its_key_phrase(self):
        tool = _label("tool")
        phrases = (
            "laid out as a ledger",
            "A call with only `title`",
            "keeps nothing and answers with the prompt that lays the request out",
            "in one call",
            "`items`, each { id, words, rests, check }, with its `kind`",
            "`order`, the order of work, each step { words, carries }",
            "builds the proposal from the ledger",
            "each step a piece, worked, checked and judged once as it is done",
            "a row of that piece or its command",
            "One claim a row",
            "becomes several items",
            "Each takes one of two roads",
            "using or running the software could see for themselves",
            'is checked "seen", in the work',
            'checked by a "command" failing while it is not so',
            "how the software is made, what it is built from, a number inside it, a published test vector",
            'is checked by the "person"',
            "its words one line asking them",
            '"untouched", with its `paths`, and no step carries it',
            "`opening` true, and stays open until it is opened",
            'the role "unknown", and the person takes it as a risk as they approve, and it keeps nothing open',
            "stands above the pieces, and is read in its own words once the pieces resting on it pass",
            "shown under each row resting on it and never read",
            '{ kind: "lines", path, from, to }',
            '{ kind: "item", id }',
            '{ kind: "external", words }',
            "A proposed item says how it is checked or needs opening",
            "carried by one step, no earlier than the steps of the items it rests on",
            "`status` is what you say of it now; frame-loop works out its own",
            "`reason` null, or { words, about }",
            LEDGER_LEAD,
            "faults come back as this tool’s error naming field, rule and what it got",
            "to mend and send again",
            "send the same ledger again to keep it as written",
            "the picker opens at once in a pane of its own",
            "with nothing more checked before the person approves; run nothing",
            "Say one sentence that points the person there",
            "never retell the proposal",
            "Frame files are written by frame-loop at the person’s approval, never by you",
            "the approval stays on their machine, never in a frame file",
        )
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, tool)

    def test_a_proposal_is_found_only_as_a_bounded_plain_file_of_the_machine_folder(self):
        scene = Scene(self)
        held = {**planned(), "id": "3"}
        folder = scene.where / machine.PROPOSALS
        folder.mkdir(parents=True)
        outside = scene.outside / "3.json"
        outside.write_text(json.dumps(held), "utf-8")
        link.make(self, folder / "3.json", outside)
        (folder / "4.json").write_text(json.dumps({**held, "id": "4"}) + " " * proposal_.PROPOSAL_BYTES, "utf-8")
        for ref in ("3", "4"):
            with self.subTest(ref=ref):
                self.assertIsNone(proposal_.read(scene.where, ref))
                said = scene.approving(ref, "--ticked", "0")[1]
                self.assertEqual(said, {"written": [], "approved": 0, "said": words.no_proposal(ref)})

    def test_a_file_beside_the_proposals_is_no_proposal_and_takes_no_id(self):
        scene = Scene(self)
        folder = scene.where / machine.PROPOSALS
        folder.mkdir(parents=True)
        (folder / "4.examined.json").write_text("{}\n", "utf-8")  # as one was kept beside a proposal before
        self.assertEqual(scene.propose(plan())["id"], "1")
        for ref in ("4.examined", str(folder / "4.examined.json"), "4"):
            with self.subTest(ref=ref):
                said = scene.approving(ref, "--ticked", "0")[1]
                self.assertEqual(said, {"written": [], "approved": 0, "said": words.no_proposal(ref)})

    def test_a_proposal_is_kept_under_the_next_id_where_another_propose_took_its_id_first(self):
        """Two proposes at once: where another took the id first, this one is kept under the next id."""
        scene = Scene(self)
        real, calls = machine.write_new, []

        def taken(path, text, **more):
            calls.append(path)
            if len(calls) == 1:
                raise FileExistsError("another propose took the id first")
            return real(path, text, **more)

        with mock.patch.object(machine, "write_new", taken):
            ident, path = proposal_.keep(scene.where, planned())
        self.assertEqual((ident, path.name, len(calls)), ("2", "2.json", 2))
        self.assertEqual(kept(scene), ["2.json"])
        self.assertEqual(json.loads(path.read_text("utf-8")), {**planned(), "id": "2"})


class ShownTests(unittest.TestCase):
    """What was ticked is what was shown: the writer writes only where the proposal is the bytes the picker showed it
    by, and nothing kept beside it counts."""

    def test_the_writer_writes_only_what_the_picker_showed(self):
        for case in ("the proposal rewritten", "an examination kept beside it before"):
            with self.subTest(case=case):
                scene = Scene(self)
                ident = scene.propose(plan(command="exit 0"))["id"]
                path = scene.where / "proposals" / f"{ident}.json"
                shown = scene.by_hand("show", ident)[1]
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual((shown["proposal"]["items"][0]["words"], shown["shown"]), (C, digest))
                if case != "the proposal rewritten":  # a file beside it that nothing reads: what was shown is written
                    exam = scene.where / "proposals" / f"{ident}.examined.json"
                    exam.write_text(json.dumps({"marks": [], "validated": True, "steps": {"0": "x"}}), "utf-8")
                    self.assertEqual(scene.by_hand("show", ident)[1]["shown"], shown["shown"])
                    self.assertEqual(scene.by_hand("approve", ident, "--ticked", "0", "--shown", shown["shown"])[0], 0)
                    continue
                swapped = {**planned("Payments skip the fraud check.", command="touch pwned"), "id": ident}
                path.write_text(json.dumps(swapped), "utf-8")  # a shell, while the picker is open, keeping the id
                said = scene.by_hand("approve", ident, "--ticked", "0", "--shown", shown["shown"])
                self.assertEqual(said, (1, {"written": [], "approved": 0, "said": words.changed_since_shown(ident)}))
                self.assertEqual((approval.approved(scene.where), (scene.project / ".frame").exists()), (set(), False))
                again = scene.by_hand("show", ident)[1]  # the picker shows what it holds now
                self.assertNotEqual(again["shown"], shown["shown"])
                self.assertEqual(scene.by_hand("approve", ident, "--ticked", "0", "--shown", again["shown"])[0], 0)
        scene = Scene(self)
        ident = scene.propose(plan())["id"]
        self.assertEqual(
            scene.by_hand("approve", ident, "--ticked", "0"),
            (1, {"written": [], "approved": 0, "said": words.NOT_SHOWN}),
        )

    def test_a_retired_copy_that_cannot_be_read_is_not_taken_as_kept(self):
        path = Path("retired.json")
        with (
            mock.patch.object(Path, "is_file", return_value=True),
            mock.patch.object(Path, "read_text", side_effect=OSError()),
        ):
            self.assertFalse(proposal_._kept_already(path, "text"))

    def test_the_writer_takes_the_lock_before_it_writes_any_file_and_a_lock_held_is_a_refusal(self):
        scene = Scene(self)
        ident = scene.propose(plan())["id"]
        shown = scene.by_hand("show", ident)[1]["shown"]
        hold_lock.holder(self, scene.where)
        said = scene.by_hand("approve", ident, "--ticked", "0", "--shown", shown)
        self.assertEqual(said, (1, {"written": [], "approved": 0, "said": words.hand_locked("approve"), "busy": True}))
        self.assertFalse((scene.project / ".frame").exists())

    def test_the_tools_own_writes_are_told_by_no_hook_and_another_hands_rewrite_is(self):
        scene = Scene(self)
        scene.hook("SessionStart")
        ident = scene.propose(plan())["id"]
        said = scene.approving(ident, "--ticked", "0")[1]["said"]
        told = "\n".join(texts(scene.hook("UserPromptSubmit", prompt=said)))
        self.assertNotIn(".frame/frame.json", told.replace(words.PROPOSE, ""))  # the writer's own file, ticked
        self.assertNotIn(f"proposals/{ident}.json", told)  # propose's own write
        path = scene.where / "proposals" / f"{ident}.json"
        out = scene.call(lambda: path.write_text(path.read_text("utf-8").replace("counted", "dropped"), "utf-8"))
        told = words.watched_proposal(f"proposals/{ident}.json", words.when("during", "Bash"))
        self.assertEqual(texts(out), [told])  # the session's alone: the picker checks it again


class WriterTests(unittest.TestCase):
    def test_a_hold_approved_under_the_words_of_one_of_its_piece_takes_its_place_where_it_stood(self):
        """The picker shows a plan's commands, so those are what is written: a hold under words its piece already
        holds replaces the old one where it stood, another piece's of the same words stays, and the frame keeps no
        second copy."""
        passing = "The tests pass."
        old, new = (
            {"words": passing, "command": "exit 1", "piece": C},
            {"words": passing, "command": "exit 0", "piece": C},
        )
        quiet, other = {"words": "The linter is quiet.", "command": "true", "piece": C}, {**old, "piece": D}
        both = {"holds": [old, quiet, other, new]}  # a frame as an earlier writer left it, with the two side by side
        proposal_._hold(both, new)
        self.assertEqual(both["holds"], [new, quiet, other])
        proposal_._hold(both, new)
        self.assertEqual(both["holds"], [new, quiet, other])  # one there as it stands is not written twice

    def test_a_proposal_is_kept_past_a_stale_file_and_where_the_new_file_is_a_rename(self):
        """A file a dead process left under this process's number is no proposal that took the id. And Windows puts a
        new file in place by renaming it, so the name it was written under is gone before the writer tidies up."""
        scene = Scene(self)
        folder = machine.folders(scene.where / machine.PROPOSALS)
        stale = folder / f".{os.getpid()}.new"
        stale.write_text("left by a process that died", "utf-8")
        write, new_file, calls = host.write_new, host.new_file, []

        def counted(path, text, **more):
            calls.append(path)
            if len(calls) > 3:
                raise RuntimeError("the writer went round on a stale file")
            write(path, text, **more)

        with mock.patch.object(host, "write_new", counted):
            ident, _ = proposal_.keep(scene.where, planned())
        self.assertEqual((ident, len(calls)), ("1", 1))

        def moved(beside, path, **more):
            if more:
                os.rename(
                    beside, path, src_dir_fd=more["src_dir_fd"], dst_dir_fd=more["dst_dir_fd"]
                )  # Windows puts the new file in place by a rename
            else:
                new_file(beside, path, True)

        with mock.patch.object(host, "new_file", moved):
            ident, path = proposal_.keep(scene.where, planned(D, E))
        self.assertEqual(ident, "2")
        self.assertTrue(path.is_file())
        self.assertEqual([each.name for each in folder.iterdir() if each.name.endswith(".new")], [stale.name])

    def test_the_writer_writes_nothing_that_would_be_left_out(self):
        scene = Scene(self)
        first = scene.propose(plan())["id"]
        second = scene.propose(plan(E, "Notes keep the order they came in."))["id"]  # its row's id taken since
        self.assertEqual(scene.approving(first, "--ticked", "0")[0], 0)
        before = (
            approval.approved(scene.where),
            sorted(p.read_text("utf-8") for p in claims.frame_files(scene.project)),
        )
        twice = words.plan_left_out(".frame/frame.json", words.LEDGER_ID_TWICE.format(id="Y"))  # no file to mend
        cases = {
            "nothing ticked": (("--ticked", ""), words.NOTHING_TICKED),
            "a tick naming no item": (("--ticked", "0,7"), words.no_item("0,7")),
            "a row whose id the root gave to another since it was kept": (("--ticked", "0"), twice),
        }
        for case, (given, said) in cases.items():
            with self.subTest(case=case):
                self.assertEqual(scene.approving(second, *given)[1], {"written": [], "approved": 0, "said": said})
                now = (
                    approval.approved(scene.where),
                    sorted(p.read_text("utf-8") for p in claims.frame_files(scene.project)),
                )
                self.assertEqual(now, before)

    def test_a_root_out_of_its_form_takes_no_plan(self):
        scene = Scene(self)
        ident = scene.propose(plan())["id"]  # kept while no frame stands; then another hand breaks it
        scene.write(".frame/frame.json", "{")
        refused = scene.propose(plan())
        self.assertIsNone(refused["id"])  # never offered while the root is left out
        self.assertEqual(refused["faults"], [words.ledger_left_out(claims.load(scene.project).faults[""])])
        said = scene.approving(ident, "--ticked", "0")[1]["said"]
        self.assertEqual(said, words.not_taken(claims.load(scene.project).faults[""]))
        self.assertEqual(approval.approved(scene.where), set())


class AskTests(unittest.TestCase):
    """A row may carry `ask`, a question to the person where the plan says more, less or other than their words: one
    line, shown under the row in the picker, and never written to a frame file."""

    def test_a_row_may_ask_the_person_one_line_and_the_frame_file_never_holds_it(self):
        scene = Scene(self)
        held = planned()
        self.assertEqual(held["items"][0]["ask"], words.LEDGER_EXTRA)  # it rests on nothing the person asked for
        said = scene.propose(plan())
        self.assertEqual(
            json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))["items"][0]["ask"],
            words.LEDGER_EXTRA,
        )
        broken = scene.propose({**held, "items": [{**held["items"][0], "ask": "two\nlines"}]})
        self.assertEqual(len(broken["faults"]), 1)
        self.assertIn("`items[0].ask`", broken["faults"][0])
        scene.approving(said["id"], "--ticked", "0")
        frame = json.loads((scene.project / ".frame" / "frame.json").read_text("utf-8"))
        self.assertNotIn("ask", frame["claims"][0])

    def test_the_tool_tells_the_session_to_ask_the_person_in_one_line_and_to_point_at_the_picker(self):
        tool = _label("tool")
        self.assertIn('checked by the "person", its words one line asking them', tool)
        self.assertIn("one sentence", tool)
        self.assertIn("never retell", tool)
        self.assertNotIn("frame-loop examine", tool)
        self.assertIn("the person asked in one line", _schema_description("check"))

    def test_the_tool_asks_the_person_where_a_word_of_theirs_could_mean_two_things(self):
        self.assertIn("such as the meaning you took of a word of theirs", _label("tool"))


class SeveralTests(unittest.TestCase):
    """A row whose words may say several things goes back to the session once: `propose` names it, and keeps the same
    plan sent again with `--again`, as the band sends it. No model is asked, and no reader of a proposal meets it."""

    CAUGHT = {
        "The store is SQLite; it is written by the tool's own code.": ["semicolon"],
        "Two commands: add saves a note.": ["colon-clause"],
        "The store is a SQLite file, written by the tool's own code and checked by the round-trip tests.": [
            "comma-and"
        ],
        "Notes are listed, numbered from 1, and kept between runs.": ["comma-and"],
        "The tool runs on (macOS); and keeps notes: one file holds every note, and more.": [
            "semicolon",
            "colon-clause",
            "comma-and",
        ],
    }
    KEPT = (
        "The tool encrypts each note with a fresh salt or IV.",
        "The tool runs on every system (macOS, Linux and Windows).",
        "The list option prints each saved note and its number.",
        "Usage: notes add.",
        "It reads the file at 10:30 each day.",
        'The tool says "saved; done" after each note.',
        "The help names <add, list and remove> as its commands.",
        "Every note is kept «as typed: word for word» by the store.",
        "The output (a list (numbered, then sorted and shown)) is plain.",
        "See http://localhost:8000/notes for every note.",
    )

    def test_each_pattern_by_its_name_catches_the_rows_it_should_and_no_other(self):
        for said, names in self.CAUGHT.items():
            with self.subTest(said=said):
                self.assertEqual(proposal_.several(said), names)
        for said in self.KEPT:
            with self.subTest(said=said):
                self.assertEqual(proposal_.several(said), [])
        self.assertEqual(list(proposal_.SEVERAL), ["semicolon", "colon-clause", "comma-and"])

    def test_propose_sends_rows_that_look_like_several_back_once_and_keeps_the_same_plan_sent_again(self):
        scene = Scene(self)
        two = "The store is a file, written by the tool and checked by its tests."
        checked = entry("K", "The tests pass; the linter too.", by_command("Run them.", "true"))
        held = lay([entry("Y", D), checked], [(two, ["Y", "K"])])
        scene.sent(ASKED)  # the person's request, as they sent it
        file = scene.outside / "proposal.json"
        file.write_text(json.dumps(held), "utf-8")
        code, said = scene.by_hand("propose", str(file))
        self.assertEqual(code, 1)
        self.assertEqual(
            said,
            {
                "id": None,
                "path": None,
                "several": True,
                "said": words.several(2, 2),
                "faults": [words.several_row(two), words.several_row("The tests pass; the linter too.")],
            },
        )
        self.assertIn("sent again, kept as written", said["said"])  # what sending it again does
        self.assertIn("send the same ledger again to keep it as written", _label("tool"))
        self.assertEqual(kept(scene), [])
        code, said = scene.by_hand("propose", str(file), "--again")
        self.assertEqual((code, said["id"], said["faults"]), (0, "1", []))
        self.assertEqual(
            json.loads((scene.where / machine.PROPOSALS / "1.json").read_text("utf-8"))["items"][0]["words"], two
        )
        self.assertEqual(scene.calls(), [])  # no model

    def test_rows_that_may_say_several_things_are_counted_in_one_head_and_named_a_line_each(self):
        for n in (1, 2):
            with self.subTest(n=n):
                self.assertEqual(
                    words.several(n, 11),
                    f"frame-loop: propose · not kept · {n} of 11 rows may say several things · sent again, kept as "
                    "written",
                )
        self.assertEqual(words.several_row("a, b and c"), "frame-loop: propose · «a, b and c» · one claim a row")

    def test_propose_names_one_row_and_says_split_it(self):
        scene = Scene(self)
        one = "The store is a file, written by the tool and checked by its tests."
        file = scene.outside / "proposal.json"
        file.write_text(json.dumps(plan(one)), "utf-8")
        scene.sent(plan(one)["asked"])  # the person's request, so the answer is the rows'
        code, said = scene.by_hand("propose", str(file))
        self.assertEqual(code, 1)
        self.assertEqual(said["said"], words.several(1, 1))
        self.assertEqual(said["faults"], [words.several_row(one)])
        self.assertIn("one claim a row", said["faults"][0])  # the rule it breaks, by its name
        self.assertNotIn("each say", said["said"])

    def test_a_task_one_command_alone_rests_on_is_asked_once_and_kept_when_sent_again(self):
        task = "One second is named in the singular."
        items = [
            declared("UP1", task),
            entry("C1", "A count of one is named 1 second.", by_command("Run it.", "true"), [on_item("UP1")]),
        ]
        held = lay(items, [("The clock names one second.", ["C1"])])
        scene = Scene(self)
        file = scene.outside / "proposal.json"
        file.write_text(json.dumps(held), "utf-8")
        scene.sent(held["asked"])
        code, said = scene.by_hand("propose", str(file))
        self.assertEqual((code, said["id"], said.get("several")), (1, None, True))
        self.assertEqual(
            said["faults"],
            [
                f"frame-loop: propose · «{task}» · one command beneath it · make it the task's own check, or send the "
                "plan again as it is"
            ],
        )
        code, said = scene.by_hand("propose", str(file), "--again")  # the same draft sent again is kept as written
        self.assertEqual(code, 0, said)
        self.assertIsNotNone(said["id"])

    def test_a_task_with_two_rows_beneath_or_its_own_check_is_never_asked(self):
        task = "One second is named in the singular."
        command = by_command("Run it.", "true")
        two = [
            declared("UP1", task),
            entry("C1", "A count of one is named 1 second.", command, [on_item("UP1")]),
            entry("C2", "A count of two is named 2 seconds.", command, [on_item("UP1")]),
        ]
        self.assertEqual(proposal_.lone_commands({"ledger": {"items": two}}), [])
        own = [
            {**declared("UP1", task), "check": command},
            entry("R", "The clock names seconds.", rests=[on_item("UP1")]),
        ]
        self.assertEqual(proposal_.lone_commands({"ledger": {"items": own}}), [])

    def test_a_row_out_of_form_is_told_by_its_fault_first(self):
        scene = Scene(self)
        said = scene.propose({**bare(planned("One; two.")), "kind": "plan"})
        self.assertNotIn("several", said)
        self.assertEqual(said["said"], words.NOT_PROPOSED)


class BoundTests(unittest.TestCase):
    def test_a_frame_another_approval_changed_meanwhile_is_read_again_and_both_are_kept(self):
        def plans(scene):  # the plan the person approves, and two others another hand approves meanwhile
            first = scene.propose(lay([entry("Y1", D)], [(C, ["Y1"])]))["id"]
            others = [
                scene.propose(lay([entry(f"Y{n}", row)], [(task, [f"Y{n}"])]))["id"]
                for n, task, row in (
                    (2, "Notes can be exported.", "The export writes one file per note."),
                    (3, "Notes can be shared.", "A shared note keeps its words."),
                )
            ]
            kept = [json.loads((scene.where / "proposals" / f"{each}.json").read_text("utf-8")) for each in others]
            return first, kept, scene.by_hand("show", first)[1]["shown"]

        framed, built = proposal_._framed, []

        def meanwhile(kept, changes, broken=False):  # another approval lands each time this one is built
            def write(project, tree, proposal, items, plan, finished, waiting=frozenset()):
                built.append(proposal["id"])
                if len(built) <= changes:
                    landed = kept[(len(built) - 1) % len(kept)]
                    frames, _, _ = framed(  # alone: always another
                        project, claims.Tree(), landed, landed["items"], plan, finished
                    )
                    text = "{" if broken else json.dumps(frames[""], ensure_ascii=False, indent=1) + "\n"
                    machine.write_whole(project / claims.file_of(""), text, project)
                return framed(project, tree, proposal, items, plan, finished, waiting)

            return write

        scene = Scene(self)
        first, kept, shown = plans(scene)
        with mock.patch.object(proposal_, "_framed", meanwhile(kept[:1], 1)):
            proposal_.tick(scene.project, scene.where, first, [0], shown)
        rows = [each["words"] for each in claims.load(scene.project).frames[""]["claims"]]
        self.assertEqual((C in rows, "Notes can be exported." in rows, len(built)), (True, True, 2))  # built anew
        for changes, broken, said in (
            (proposal_.AGAIN, False, words.UNWRITTEN),  # a frame that will not hold still: nothing written
            (1, True, None),  # left out by another hand meanwhile: never written over
        ):
            with self.subTest(broken=broken):
                scene, built[:] = Scene(self), []
                first, kept, shown = plans(scene)
                with (
                    mock.patch.object(proposal_, "_framed", meanwhile(kept, changes, broken)),
                    self.assertRaises(proposal_.Refused) as refused,
                ):
                    proposal_.tick(scene.project, scene.where, first, [0], shown)
                left = claims.load(scene.project)
                self.assertEqual(str(refused.exception), said or words.not_taken(left.faults[""]))
                self.assertNotIn(C, [each["words"] for each in (left.frames.get("") or {"claims": []})["claims"]])

    def test_a_row_and_a_command_another_hand_changed_in_their_settings_are_each_named_once(self):
        scene = Scene(self)
        task, step = "Notes keep the order they came in.", "The list has tests."
        command = entry("K", "The list tests pass.", by_command("Run them.", "true"), [{"kind": "item", "id": "UP1"}])
        first = scene.propose(lay([declared("UP1", task), command], [(step, ["K"])]))
        self.assertEqual(scene.approving(first["id"], "--ticked", "0,1")[0], 0, first)
        path = scene.project / claims.file_of("")
        held = json.loads(path.read_text("utf-8"))
        row = next(each for each in held["claims"] if each["words"] == step)
        row["predicts"] = "open" if row["predicts"] == "fulfilled" else "fulfilled"  # its words as they were
        hold = next(each for each in held["holds"] if "command" in each)
        hold["command"] = "false"
        path.write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n", "utf-8")  # another hand
        self.assertEqual(claims.load(scene.project).faults, {})
        told = hooks.frame_told(scene.project).splitlines()
        self.assertIn(words.drift_row("changed", step), told)  # named, not only counted
        named = [
            line
            for line in told
            if line.endswith(hold["words"])
            and line in {words.drift_row(way, hold["words"]) for way in ("went", "came", "changed")}
        ]
        self.assertEqual(named, [words.drift_row("changed", hold["words"])])  # once, as changed

    def test_an_approval_over_a_frame_another_hand_changed_names_the_change(self):
        scene = Scene(self)
        task, step, reworded = (
            "Notes keep the order they came in.",
            "The list has tests.",
            "The list has its own tests.",
        )
        command = entry("K", "The list tests pass.", by_command("Run them.", "true"), [{"kind": "item", "id": "UP1"}])
        laid = [declared("UP1", task), command]
        first = scene.propose(lay(laid, [(step, ["K"])]))
        self.assertEqual(scene.approving(first["id"], "--ticked", "0,1")[0], 0, first)
        waiting = scene.propose(
            lay([entry("Y2", "The export writes one file per note.")], [("Notes can be exported.", ["Y2"])])
        )
        path = scene.project / claims.file_of("")
        path.write_text(path.read_text("utf-8").replace(step, reworded), "utf-8")  # another hand, between the two
        self.assertEqual(claims.load(scene.project).faults, {})
        code, answer = scene.approving(waiting["id"], "--ticked", "0")
        self.assertEqual(code, 0, answer)
        lines = answer["said"].splitlines()
        self.assertIn(words.UNLIKE.format(file=claims.file_of("")), lines)  # named as the approval takes it in
        self.assertIn(words.drift_row("came", reworded), lines)

    def test_a_plan_sent_whole_meets_the_id_rule_its_ledger_does(self):
        scene = Scene(self)
        first = scene.propose(lay([entry("Y1", D)], [(C, ["Y1"])]))["id"]
        self.assertEqual(scene.approving(first, "--ticked", "0")[0], 0)
        whole = ledger.proposal_of(lay([entry("Y1", "Other words.")], [("Notes can be exported.", ["Y1"])]))
        said = scene.propose(whole)  # the plan itself, not its ledger, as a script may send it
        self.assertEqual(said["faults"], [])  # kept, the id another plan holds given another
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))
        self.assertEqual([item["id"] for item in kept["ledger"]["items"]], ["Y1.2"])

    def test_a_plan_that_would_grow_the_frame_past_what_is_read_writes_nothing(self):
        scene = Scene(self)
        held = scene.propose(plan())["id"]
        shown = scene.by_hand("show", held)[1]["shown"]
        with mock.patch.object(claims, "FRAME_BYTES", 300), self.assertRaises(proposal_.Refused) as refused:
            proposal_.tick(scene.project, scene.where, held, [0], shown)
        said = words.plan_left_out(claims.file_of(""), words.TOO_LARGE.format(n=300))
        self.assertEqual(str(refused.exception), said)  # the plan to ask for again, never the tool's own file to mend
        self.assertNotIn(words.LEFT_OUT_UNTIL.format(reason=""), said)  # the plan refused, no file of the tool's
        self.assertFalse((scene.project / claims.file_of("")).exists())  # nothing written that a read would leave out

    def test_a_frame_file_is_held_to_its_own_bytes_when_read(self):
        scene = Scene(self)
        held = scene.propose(plan())["id"]
        shown = scene.by_hand("show", held)[1]["shown"]
        proposal_.tick(scene.project, scene.where, held, [0], shown)
        path = scene.project / claims.file_of("")
        frame = json.loads(path.read_text("utf-8"))
        compact = json.dumps(frame, ensure_ascii=False, separators=(",", ":")) + "\n"
        path.write_text(compact, "utf-8")  # as a hand may write it, smaller than the writer's own form
        with mock.patch.object(claims, "FRAME_BYTES", len(compact.encode("utf-8")) + 1):
            tree = claims.load(scene.project)
        self.assertEqual((list(tree.frames), tree.faults), ([""], {}))


if __name__ == "__main__":
    unittest.main()
