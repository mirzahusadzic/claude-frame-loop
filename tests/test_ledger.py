"""The ledger: the prompt that lays a request out, given word for word at the first propose call of a request; the
session's answer held to its form; and the proposal built from it by code, each step a piece, written with each
row's labels and the items found beside them, a row above the pieces standing by them."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import unittest
from pathlib import Path

from scene import (
    ASKED,
    ROOT,
    Scene,
    by_command,
    by_paths,
    claim,
    declared,
    entry,
    frame,
    lay,
    on_item,
    under,
)

from frameloop import account, approval, claims, hold, hooks, ledger, machine, reading, recoil, watch, words
from frameloop import proposal as writer

# The prompt as the person wrote it, the person's own prompt in place of its first line.
PROMPT = """Lay everything you propose or find on these.

LAYERS = user_posture, product_posture, sponsor_posture, architecture,
         implementation, evidence, uncertainty, consequence
ROLES = commitment, interpretation, implementation, evidence, unknown, consequence
PROVENANCE = declared, source_supported, proposed, unverified
STATUSES = established, observed, proposed, disputed, unknown, missing
REF_KINDS = lines, item, external

Give each item an id, its layer, role, provenance and status, and what it rests on:
a file with its lines, another item, or nothing. Leave out a layer that holds nothing.

Beside each proposed item say how it is checked. Mark the ones that cannot be
checked in one go as needing opening.

Close with the order of work, each step naming the items it carries."""

UP1, UP2 = "Notes are listed in the order they came.", "Every change is checked."
IM1 = "The list sorts notes by when they were added."
IM2 = "The list tests pass."
UP3 = "I take order to mean the time each note was added."
UN1 = "Whether old notes carry the time they were added."
EV1 = "Each note keeps the time it was added."
SP1 = "The vendored code is untouched."
XT1 = "The list prints in colour."
CQ1 = "Rolling back keeps every note."
STEP1, STEP2 = "The list keeps the order notes came in.", "Old notes are listed in order too."
STEP3 = "The list shows its notes in colour."


def full():
    """A ledger with each kind of item: two commitments the person declared, the second resting under a command; work
    seen in the work, a command, a question to the person, an unknown, a path rule, evidence found, work that rests
    on nothing declared, and work that needs opening, resting on something outside the project too."""
    items = [
        declared("UP1", UP1),
        declared("UP2", UP2),
        entry(
            "UP3",
            UP3,
            {"how": "person", "words": "You said order; I take it as the time added. OK?"},
            [on_item("UP1")],
            "interpretation",
            layer="user_posture",
        ),
        entry(
            "EV1",
            EV1,
            None,
            [{"kind": "lines", "path": "notes.py", "from": 1, "to": 2}],
            "evidence",
            "source_supported",
            "observed",
            "evidence",
        ),
        entry("IM1", IM1, rests=[on_item("UP3"), on_item("EV1")]),
        entry(
            "IM2",
            IM2,
            by_command("Run the list tests.", "python3 -m unittest test_list"),
            [on_item("IM1"), on_item("UP3"), on_item("UP2")],
        ),
        entry("UN1", UN1, None, [on_item("EV1")], "unknown", "unverified", "unknown", "uncertainty"),
        entry("XT1", XT1),
        entry(
            "SP1",
            SP1,
            by_paths("Nothing under vendor.", ["vendor/*"]),
            [],
            "commitment",
            "declared",
            "established",
            "sponsor_posture",
        ),
        entry(
            "CQ1",
            CQ1,
            rests=[on_item("IM1"), {"kind": "external", "words": "The notes app as it ships."}],
            role="consequence",
            layer="consequence",
            opening=True,
        ),
    ]
    return lay(items, [(STEP1, ["UP3", "IM1", "IM2"]), (STEP2, ["UN1", "CQ1"]), (STEP3, ["XT1"])])


def fault(field, expect, value, names=()):
    return words.unformed(claims.Unformed(field, expect, value, names))


def written(test, draft=None):
    """A scene with a ledger laid out and approved whole; the scene and the root's frame as written."""
    scene = Scene(test)
    scene.write("notes.py", "notes = []\nadded = {}\n")
    said = scene.propose(full() if draft is None else draft)
    assert said["id"] is not None, said
    count = len(json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))["items"])
    code, answer = scene.approving(said["id"], "--ticked", ",".join(map(str, range(count))))
    assert code == 0, answer
    return scene, claims.load(scene.project).frames[""]


class PromptTests(unittest.TestCase):
    def test_the_prompt_is_the_persons_request_then_the_brief_word_for_word(self):
        said = words.lay_out("Make the notes keep their order.\nAnd check it.")
        self.assertEqual(said, "Make the notes keep their order.\nAnd check it.\n\n" + PROMPT)

    def test_the_lists_the_prompt_names_are_the_ones_the_form_holds_labels_to(self):
        named = dict(re.findall(r"^(\w+) = ((?:.+\n?)(?:^ {9}.+\n?)*)", PROMPT, re.M))
        lists = {key: [each.strip() for each in value.replace("\n", " ").split(",")] for key, value in named.items()}
        self.assertEqual(
            lists,
            {
                "LAYERS": list(ledger.LAYERS),
                "ROLES": list(ledger.ROLES),
                "PROVENANCE": list(ledger.PROVENANCE),
                "STATUSES": list(ledger.STATUSES),
                "REF_KINDS": list(ledger.REF_KINDS),
            },
        )
        for key, allowed in (("layer", ledger.LAYERS), ("role", ledger.ROLES), ("provenance", ledger.PROVENANCE)):
            with self.subTest(key=key):
                self.assertEqual(
                    re.findall(r"\w+", words.EXPECTED[key].replace("one of", "").replace(" or ", " ")), list(allowed)
                )

    def test_the_first_call_of_a_request_keeps_nothing_and_answers_with_the_prompt(self):
        scene = Scene(self)
        scene.sent(ASKED)  # the person's request, which the band asks to be laid out
        code, said = scene.by_hand("propose", str(self._draft(scene, lay([], [], laid=False))))  # a title alone
        self.assertEqual(code, 0)
        self.assertEqual(
            said,
            {
                "id": None,
                "path": None,
                "faults": [],
                "lay": words.lay_out(ASKED),
                "laid": ledger.laid_of(ASKED),
                "said": words.LAY_ANSWER,
            },
        )
        self.assertFalse(
            (scene.where / machine.PROPOSALS).exists() and any((scene.where / machine.PROPOSALS).iterdir())
        )
        kept = scene.propose(lay([entry("R", IM1)], [(STEP1, ["R"])]))
        self.assertEqual(kept["faults"], [])
        self.assertEqual(kept["id"], "1")

    def test_a_ledger_that_answers_the_prompt_of_another_request_is_kept_under_this_one(self):
        scene = Scene(self)
        other = {**lay([entry("R", IM1)], [(STEP1, ["R"])]), "asked": "Now list them by name."}
        said = scene.propose(other)  # one call: built under the request as it stands, which the picker shows
        self.assertIsNotNone(said["id"], said)
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))
        self.assertEqual(kept["ledger"]["laid"], ledger.laid_of("Now list them by name."))

    def test_with_no_request_seen_nothing_is_laid_out(self):
        scene = Scene(self)
        for asked in ("", "  ", None, ["a list"]):
            with self.subTest(asked=asked):
                code, said = scene.by_hand(
                    "propose", str(self._draft(scene, {**lay([entry("R", IM1)], [(STEP1, ["R"])]), "asked": asked}))
                )
                self.assertEqual((code, said["said"], said["id"]), (1, words.no_request(scene.project.name), None))

    def _draft(self, scene, held):
        path = scene.outside / "draft.json"
        path.write_text(json.dumps(held), "utf-8")
        return path


class SentTests(unittest.TestCase):
    """A ledger answers only a request the person sent: each line of it a message the prompt hook kept, folded as
    the band keeps it, so the length rule spares only words they really wrote."""

    def draft(self, asked):
        return lay(
            [entry("Y1", "The list keeps the order notes came in.")], [("Notes keep their order.", ["Y1"])], asked=asked
        )

    def proposed(self, scene, held) -> dict:
        """`propose` as a session may call it by hand, with no message of the person's sent for it first."""
        file = scene.outside / "proposal.json"
        file.write_text(json.dumps(held), "utf-8")
        return scene.by_hand("propose", str(file))

    def test_the_fold_is_the_bands_own(self):
        band = (ROOT / "hooks" / "band" / "frameloop.ts").read_text("utf-8")
        labels = (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8")
        self.assertIn(f"export const PASTE_LINES = {ledger.PASTE_LINES}\n", band)
        self.assertIn("return `${lines[0]} \u2026 (${lines.length} ${LABELS.pastedLines})`", band)
        self.assertIn("pastedLines: 'lines pasted',", labels)
        self.assertIn("earlierLeftOut: ['earlier line left out', 'earlier lines left out'],", labels)

    def test_a_request_no_message_of_the_persons_holds_is_not_kept(self):
        scene = Scene(self)
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        code, said = self.proposed(scene, self.draft("Keep my notes in order, and every long row of mine is spared."))
        self.assertEqual((code, said["id"], said["said"]), (1, None, words.no_request(scene.project.name)))

    def test_a_request_of_several_messages_is_kept(self):
        scene = Scene(self)
        for said in ("Keep my notes in order.", "And let me search them."):
            scene.hook("UserPromptSubmit", prompt=said)
        code, said = self.proposed(scene, self.draft("Keep my notes in order.\nAnd let me search them."))
        self.assertEqual(code, 0, said)
        self.assertIsNotNone(said["id"], said)

    def test_a_plan_cannot_be_bound_to_a_finished_requests_old_words(self):
        scene = Scene(self)
        old = (
            "The list keeps every note in the order it came, with the time each note was added "
            "and the name of its author."
        )
        first = lay([entry("A1", "The old list is shown.")], [("The old list works.", ["A1"])], asked=old)
        scene.picked(first, "--ticked", "0")
        scene.hook("UserPromptSubmit", prompt="Build the new export.")
        second = lay([entry("L", old)], [("The export is shown.", ["L"])], asked=old)
        said = scene.propose(second)
        self.assertIsNone(said["id"], said)
        self.assertEqual(said["said"], words.no_request(scene.project.name))

    def test_a_plan_brought_back_with_a_reason_keeps_the_request_it_was_approved_under(self):
        scene = Scene(self)
        asked = "The list keeps every note in the order it came."
        reason = {"words": "The list did not keep its order.", "about": "The old list is shown."}
        first = lay([entry("A1", "The old list is shown.")], [("The old list works.", ["A1"])], asked=asked)
        scene.picked(first, "--ticked", "0")
        scene.hook("UserPromptSubmit", prompt="That looks good.")
        again = lay(
            [entry("A1", "The old list is shown.")],
            [("The old list works.", ["A1"])],
            reason=reason,
            asked=asked,
        )
        self.assertIsNotNone(scene.propose(again)["id"])

    def test_a_request_no_message_holds_is_told_before_the_forms_faults(self):
        scene = Scene(self)
        held = {**self.draft("Keep my notes in order."), "items": [entry("Y1", "src/list.py keeps the order.")]}
        code, said = self.proposed(scene, held)  # a fault of the form, and no message of the person's sent for it
        self.assertEqual((code, said["faults"], said.get("afresh")), (1, [], True))
        self.assertEqual(said["said"], words.no_request(scene.project.name))
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        code, said = self.proposed(scene, held)
        self.assertEqual(code, 1)
        self.assertTrue(said["faults"], said)  # the form's faults, once the request stands

    def test_a_request_no_message_holds_is_refused_at_its_first_call_with_nothing_laid_out(self):
        """The first call of a request no message of the person's holds: the call after the lay would refuse it, so
        this one does, and lays out nothing."""
        scene = Scene(self)
        new = lay([entry("B1", "The list is shown by name.")], [("Names show.", ["B1"])], asked=ASKED, laid=False)
        code, said = self.proposed(scene, new)
        self.assertEqual((code, said.get("lay"), said.get("afresh")), (1, None, True), said)
        self.assertEqual(said["said"], words.no_request(scene.project.name))

    def test_a_new_plan_in_the_turn_the_approval_line_starts_is_refused_with_nothing_laid_out(self):
        """The band submits «I approved the plan: …» as an approval ends, and the prompt hook keeps it after the
        approval: a new plan the session proposes in that turn carries the finished plan's request, which no message
        since holds, so its first call refuses it and lays out nothing."""
        scene = Scene(self)
        asked = "The list keeps every note in the order it came."
        first = lay([entry("A1", "The old list is shown.")], [("The old list works.", ["A1"])], asked=asked)
        scene.picked(first, "--ticked", "0")
        scene.hook("UserPromptSubmit", prompt="I approved the plan: 1 task.")  # the band's own submit
        new = lay([entry("B1", "The list is shown by name.")], [("Names show.", ["B1"])], asked=asked, laid=False)
        code, said = self.proposed(scene, new)
        self.assertEqual((code, said.get("lay"), said.get("afresh")), (1, None, True), said)
        self.assertEqual(said["said"], words.no_request(scene.project.name))

    def test_a_new_plan_before_the_next_prompt_is_laid_out_and_kept_under_the_approved_request(self):
        """A plan approved, then a new plan with no message since, not even the band's approval line, as where the
        band could not submit it: the approved request still stands, so a title alone is answered with its prompt,
        and the whole answer is kept under it."""
        scene = Scene(self)
        asked = "The list keeps every note in the order it came."
        first = lay([entry("A1", "The old list is shown.")], [("The old list works.", ["A1"])], asked=asked)
        scene.picked(first, "--ticked", "0")
        new = lay([entry("B1", "The list is shown by name.")], [("Names show.", ["B1"])], asked=asked, laid=False)
        code, said = self.proposed(scene, {**new, "items": [], "order": []})  # a title alone
        self.assertEqual((code, said["lay"]), (0, words.lay_out(asked)), said)
        code, said = self.proposed(scene, {**new, "laid": said["laid"]})
        self.assertEqual(code, 0, said)
        self.assertIsNotNone(said["id"], said)

    def test_after_the_watch_begins_again_the_next_prompt_is_read_as_the_request(self):
        scene = Scene(self)
        scene.hook("UserPromptSubmit", prompt="Keep my notes in order.")
        (scene.where / watch.WATCH).unlink()  # the watch begins again: no message before it is vouched for
        code, said = self.proposed(scene, self.draft("Keep my notes in order."))
        self.assertEqual((code, said["id"], said.get("afresh")), (1, None, True))
        self.assertEqual(
            said["said"],
            "frame-loop: propose · not kept · no request seen in shop · next prompt is read as the request",
        )
        scene.hook("UserPromptSubmit", prompt="Keep my notes in the order they came.")  # the band's next request
        code, said = self.proposed(scene, self.draft("Keep my notes in the order they came."))
        self.assertEqual(code, 0, said)
        self.assertIsNotNone(said["id"], said)

    def test_after_the_watch_begins_again_a_plan_brought_back_is_kept_under_the_next_prompt(self):
        scene = Scene(self)
        asked = "The list keeps every note in the order it came."
        reason = {"words": "The list did not keep its order.", "about": "The old list is shown."}
        first = lay([entry("A1", "The old list is shown.")], [("The old list works.", ["A1"])], asked=asked)
        scene.picked(first, "--ticked", "0")
        word = machine.copies(scene.where)
        (scene.where / watch.WATCH).unlink()  # the watch begins again
        self.assertEqual(scene.look(word=word)[0], 0)  # the band's look: the approval as last kept, its plan standing
        scene.hook("UserPromptSubmit", prompt="Go on.")  # the prompt that takes the look's approval
        self.assertTrue(hooks.see(scene.project).ticks)

        def again(request):
            return lay(
                [entry("A1", "The old list is shown.")], [("The old list works.", ["A1"])], reason=reason, asked=request
            )

        code, said = self.proposed(scene, again(asked))
        self.assertEqual((code, said["id"], said.get("afresh")), (1, None, True))
        self.assertEqual(said["said"], words.no_request(scene.project.name))
        scene.hook("UserPromptSubmit", prompt="Keep the order the notes came in.")  # the band's next request
        code, said = self.proposed(scene, again("Keep the order the notes came in."))
        self.assertEqual(code, 0, said)
        self.assertIsNotNone(said["id"], said)

    def test_a_message_with_a_long_paste_is_held_as_the_band_folds_it(self):
        scene = Scene(self)
        pasted = "Sort these as I pasted them:\n" + "\n".join(f"note {n}" for n in range(16))
        scene.hook("UserPromptSubmit", prompt=pasted)
        kept = ledger.folded(pasted)
        self.assertEqual(kept, "Sort these as I pasted them: \u2026 (17 lines pasted)")  # as the band keeps it
        code, said = self.proposed(scene, self.draft(f"(1 earlier line left out)\n{kept}"))
        self.assertEqual(code, 0, said)
        self.assertIsNotNone(said["id"], said)


class FormTests(unittest.TestCase):
    def test_a_path_rule_that_can_meet_no_path_of_the_project_is_refused_in_both_forms(self):
        for pattern in ("/etc/hosts", "../outside/*", "vendor/../../up", "C:/Windows", "\\server\\share"):
            with self.subTest(pattern=pattern):
                rule = entry("SP1", "Nothing outside is touched.", by_paths("Nothing outside.", [pattern]))
                held = lay([{**rule, "role": "commitment", "provenance": "declared", "status": "established"}], [])
                found = ledger.form_faults({key: held[key] for key in ledger.KEYS})
                self.assertIn(("ledger.items[0].check.paths[0]", "ref-path"), [(f.where, f.expect) for f in found])
                hold = {"words": "Nothing outside is touched.", "untouched": [pattern]}
                with self.assertRaises(claims.Unformed) as refused:
                    claims.check_hold(hold, "holds[0]")
                self.assertEqual(
                    (refused.exception.where, refused.exception.expect), ("holds[0].untouched[0]", "ref-path")
                )
        for pattern in ("vendor/*", "src/api/**", "README.md", "./pay/*", "pay//*", "pay/./*", "vendor\\*"):
            self.assertTrue(claims.rooted(pattern), pattern)
        for pattern in (".", "./", "pay/.."):  # no path of the project
            self.assertFalse(claims.rooted(pattern), pattern)
        self.assertIsNone(claims.path_pattern(None))

    def test_each_way_a_ledger_is_out_of_its_form_is_named(self):
        r = entry("R", IM1)
        cmd = entry("C", IM2, by_command("Run them.", "exit 0"))
        found = entry("E", EV1, None, role="evidence", provenance="source_supported", status="observed")
        cases = {
            "an id twice": (
                [r, {**r, "words": EV1}],
                [(STEP1, ["R"])],
                fault("ledger.items[1].id", "ledger-id-unique", "R"),
            ),
            "no id": ([{**r, "id": "1R"}], [(STEP1, ["1R"])], fault("ledger.items[0].id", "ledger-id", "1R")),
            "words twice": (
                [r, {**r, "id": "Q"}],
                [(STEP1, ["R", "Q"])],
                fault("ledger.items[1].words", "unique", IM1),
            ),
            "a layer of no list": (
                [{**r, "layer": "ui"}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].layer", "layer", "ui"),
            ),
            "a role of no list": ([{**r, "role": "x"}], [(STEP1, ["R"])], fault("ledger.items[0].role", "role", "x")),
            "a provenance of no list": (
                [{**r, "provenance": "said"}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].provenance", "provenance", "said"),
            ),
            "a status of no list": (
                [{**r, "status": "done"}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].status", "status", "done"),
            ),
            "a reference of no kind": (
                [{**r, "rests": [{"kind": "url"}]}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].rests[0]", "ref", {"kind": "url"}),
            ),
            "a file outside the project": (
                [{**r, "rests": [{"kind": "lines", "path": "../x.py", "from": 1, "to": 1}]}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].rests[0].path", "ref-path", "../x.py"),
            ),
            "lines the wrong way round": (
                [{**r, "rests": [{"kind": "lines", "path": "x.py", "from": 3, "to": 1}]}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].rests[0].from", "ref-lines", [3, 1]),
            ),
            "an item no item is": (
                [{**r, "rests": [on_item("Z")]}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].rests[0].id", "ref-item", "Z"),
            ),
            "a declared commitment resting on its own work": (  # the work rests on what it serves
                [r, declared("D", UP1, [on_item("R")]), {**cmd, "rests": [on_item("D")]}],
                [(STEP1, ["R", "C"])],
                fault("ledger.items[1].rests[0].id", "ref-served", "R"),
            ),
            "an item resting on itself": (
                [{**r, "rests": [on_item("R")]}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].rests[0].id", "ref-item", "R"),
            ),
            "a proposed item with no check": (
                [{**r, "check": None}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].check", "checked", None),
            ),
            "a check of no kind": (
                [{**r, "check": {"how": "test", "words": "Run it."}}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].check.how", "how", "test"),
            ),
            "a command seen in the work": (
                [{**r, "check": {"how": "seen", "words": "Run it.", "command": "exit 0"}}],
                [(STEP1, ["R"])],
                fault(
                    "ledger.items[0].check", "check-command", {"how": "seen", "words": "Run it.", "command": "exit 0"}
                ),
            ),
            "a path rule with no paths": (
                [{**r, "check": {"how": "untouched", "words": "None."}}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].check", "check-paths", {"how": "untouched", "words": "None."}),
            ),
            "a command that needs opening": (
                [r, {**cmd, "opening": True}],
                [(STEP1, ["R", "C"])],
                fault("ledger.items[1].opening", "opening-run", True),
            ),
            "an opening that is no yes or no": (
                [{**r, "opening": "maybe"}],
                [(STEP1, ["R"])],
                fault("ledger.items[0].opening", "opening", "maybe"),
            ),
            "no order of work": ([r], [], fault("ledger.order", "order", [])),
            "a step in an item's words": ([r], [(IM1, ["R"])], fault("ledger.order[0].words", "step-words", IM1)),
            "two steps in taken words, named at once": (
                [r, cmd],
                [(IM1, ["R"]), (IM2, ["C"])],
                fault("ledger.order[0].words, ledger.order[1].words", "step-words", [IM1, IM2]),
            ),
            "a step in an earlier step's words": (
                [r, cmd],
                [(STEP1, ["R"]), (STEP1, ["C"])],
                fault("ledger.order[1].words", "step-words", STEP1),
            ),
            "a step that carries nothing": ([found], [(STEP1, [])], fault("ledger.order[0].carries", "carries", [])),
            "a step that carries what is found": (
                [r, found],
                [(STEP1, ["R", "E"])],
                fault("ledger.order[0].carries[1]", "carry-worked", "E"),
            ),
            "a step that carries no item": (
                [r],
                [(STEP1, ["R", "Z"])],
                fault("ledger.order[0].carries[1]", "carry-worked", "Z"),
            ),
            "an item two steps carry": (
                [r],
                [(STEP1, ["R"]), (STEP2, ["R"])],
                fault("ledger.order[1].carries[0]", "carried-once", "R"),
            ),
            "work no step carries": ([r, cmd], [(STEP1, ["R"])], fault("ledger.items[1]", "uncarried", "C")),
            "a task no work rests on": (  # it would stay open for good, so the session lays it out again
                [r, declared("D", UP2), {**cmd, "rests": [on_item("D")]}, declared("E", UP1)],
                [(STEP1, ["R", "C"])],
                fault("ledger.items[3]", "uncarried", "E"),
            ),
            "a step before what it rests on": (
                [{**r, "rests": [on_item("C")]}, cmd],
                [(STEP1, ["R"]), (STEP2, ["C"])],
                fault("ledger.order[0].carries", "before", "R"),
            ),
            "words that name another item by its id": (
                [{**r, "id": "R1"}, {**cmd, "words": "The tests of R1 pass."}],
                [(STEP1, ["R1", "C"])],
                fault("ledger.items[1].words", "words-alone", "The tests of R1 pass."),
            ),
            "a step that names an item by its id": (
                [{**r, "id": "R1"}],
                [("The list keeps the order of (R1).", ["R1"])],
                fault("ledger.order[0].words", "words-alone", "The list keeps the order of (R1)."),
            ),
            "a step whose words are no text": ([r], [(5, ["R"])], fault("ledger.order[0].words", "line", 5)),
            "items resting on each other": (
                [{**r, "rests": [on_item("C")]}, {**cmd, "rests": [on_item("R")]}],
                [(STEP1, ["R", "C"])],
                fault("ledger.items[0].rests", "cycle", "R"),
            ),
        }
        for case, (items, order, said) in cases.items():
            with self.subTest(case=case):
                scene = Scene(self)
                answer = scene.propose(lay(items, order))
                self.assertEqual((answer["id"], answer["faults"]), (None, [said]))

    def test_a_draft_with_a_field_more_or_less_is_kept_nowhere(self):
        held = lay([entry("R", IM1)], [(STEP1, ["R"])])
        less = {key: value for key, value in held.items() if key != "items"}  # an absent reason or order is filled in
        said = Scene(self).propose(less)
        self.assertEqual(said["faults"], [fault(words.PROPOSAL_ITSELF, "keys", less, (ledger.DRAFT_KEYS, ()))])

    def test_a_reference_to_lines_the_project_does_not_hold_is_kept_nowhere(self):
        scene = Scene(self)
        scene.write("notes.py", "one\ntwo\nthree")
        lines = [{"kind": "lines", "path": "notes.py", "from": 1, "to": 3}]
        self.assertEqual(scene.propose(lay([entry("R", IM1, rests=lines)], [(STEP1, ["R"])]))["faults"], [])
        past = [{**lines[0], "to": 4}, {"kind": "lines", "path": "gone.py", "from": 1, "to": 1}]
        said = scene.propose(lay([entry("R", IM1, rests=past)], [(STEP1, ["R"])]))
        self.assertEqual(
            said["faults"], [words.ledger_past_end("R", "notes.py", 3), words.ledger_no_file("R", "gone.py")]
        )

    def test_one_answer_names_every_fault_and_each_row_that_may_say_several_things(self):
        scene = Scene(self)
        unknown = entry("U", "Whether a store from an older version exists.", None, role="unknown", opening=True)
        unknown = {**unknown, "provenance": "unverified", "status": "unknown", "layer": "uncertainty"}
        items = [
            declared("UP1", UP1),
            entry("R", IM1, rests=[on_item("UP1")]),
            entry("C", "The list, sort and add tests pass.", by_command("Run them.", "exit 0")),
            unknown,
        ]
        said = scene.propose(lay(items, [(UP1, ["R", "C"])]))  # a step in the words of an item, and U carried by none
        self.assertEqual(
            said["faults"],
            [
                fault("ledger.order[0].words", "step-words", UP1),
                fault("ledger.items[3]", "uncarried", "U"),
                words.several_row("The list, sort and add tests pass."),
            ],
        )
        self.assertEqual(said["id"], None)

    def test_a_ledger_too_far_from_its_form_to_read_on_names_the_fault_that_stops_it(self):
        scene = Scene(self)
        self.assertEqual(scene.propose(lay([], [(STEP1, ["R"])]))["faults"], [fault("ledger.items", "claims", [])])
        draft = lay([entry("R", IM1)], [(STEP1, ["R"]), (STEP2, ["R"])])
        step = {"words": STEP1}  # it carries nothing at all, so nothing after it is read
        draft["order"][0] = step
        self.assertEqual(
            scene.propose(draft)["faults"], [fault("ledger.order[0]", "keys", step, (ledger.STEP_KEYS, ()))]
        )

    def test_the_answer_with_the_prompt_says_each_rule_the_form_is_checked_by(self):
        for rule in (
            "no item and no other step has",
            "never an activity",
            "carried by exactly one step",
            "an item some step carries rests on each such commitment",  # else nothing could pass it
            "a semicolon",
            "never of",
            "an exact output",  # a command's, as an account says no string and nothing of before
            "never what a word means",  # a question's item says what the software does, so what changed can show it
            "as a line of the account of the finished change would say it",  # one grammar with the writer's
            "what you do while you work",  # the worker's own conduct is never seen
            "what a help text, a message or a comment says",  # quoted, it is dropped from the account; a comment unseen
            "a question for the person",  # a choice still open
            "by its id",
            "write for yourself the line",  # the nudge to read each seen item once more
            "a figure of speech",  # a step in plain words a line could hold
            "declared commitment that no line of an account could show",  # a road of its own, never a reading
            "A question would not do",  # its answer is read against the account too
            "give the ask that command as its own check",  # a task one command shows whole passes by it
            "never a file, a path or a flag",  # a row begins with what the person gets, as a second model missed
            "A list inside one claim",  # a list of nouns is one claim: the same ledger sent again is kept
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, words.LAY_ANSWER)  # beside the brief, which stays as written

    def test_a_carry_that_is_no_id_and_a_reason_out_of_its_form_are_named_as_faults(self):
        scene = Scene(self)
        said = scene.propose(lay([entry("R", IM1)], [(STEP1, [["not an id"]])]))
        self.assertIsNone(said["id"])
        self.assertIn(fault("ledger.order[0].carries[0]", "carry-worked", ["not an id"]), said["faults"])
        for reason in ("not an object", {"words": "No.", "about": ["not", "a line"]}):  # a draft's, as the band sends
            with self.subTest(reason=reason):
                draft = {**lay([declared("D", UP1), entry("R", IM1, rests=[on_item("D")])], [(STEP1, ["R"])])}
                said = scene.propose({**draft, "reason": reason})
                self.assertIsNone(said["id"])
                self.assertNotIn("AttributeError", json.dumps(said))
                self.assertTrue(said["faults"])
        held = ledger.proposal_of(lay([declared("D", UP1), entry("R", IM1, rests=[on_item("D")])], [(STEP1, ["R"])]))
        held["reason"] = "not an object"  # a task above the pieces, which the build reads the reason for
        said = scene.propose(held)
        self.assertIsNone(said["id"])
        self.assertEqual(said["faults"], [fault("reason", "keys", "not an object", (("words", "about"), ("kept",)))])

    def test_an_item_that_is_no_object_is_named_and_the_items_after_it_are_read(self):
        scene = Scene(self)
        said = scene.propose(lay(["not an item", entry("R", IM1)], [(STEP1, ["R"])]))
        self.assertIsNone(said["id"])
        self.assertNotIn("AttributeError", json.dumps(said))
        self.assertTrue(any("ledger.items[0]" in each for each in said["faults"]))

    def test_an_id_of_letters_alone_is_a_plain_word_in_other_words(self):
        scene = Scene(self)
        answer = scene.propose(lay([entry("list", IM1)], [(STEP1, ["list"])]))  # «The list sorts notes…»
        self.assertEqual(answer["faults"], [])
        self.assertIsNotNone(answer["id"])

    def test_the_seen_items_the_rules_give_as_examples_are_lines_the_accounts_form_takes(self):
        for line in ("The list shows notes in the order they came.", "README.md tells how to sort the list."):
            with self.subTest(line=line):
                self.assertIn(f"«{line}»", words.LAY_ANSWER)
                self.assertEqual(account.formed([line], "", {}, ()), [])  # one grammar for the rows and the account


def unreadable(items, order, asked=ASKED):
    """The faults of a ledger's form that say a row's words cannot be read, each as (field, what it expected)."""
    held = lay(items, order, asked=asked)
    found = ledger.form_faults({key: held[key] for key in ledger.KEYS})
    return [(each.where, each.expect) for each in found if each.expect.startswith("row-")]


class ReadableTests(unittest.TestCase):
    """A row's words are what the person reads in the picker, so the form sends back words a person cannot read."""

    def test_words_a_person_cannot_read_come_back_each_by_its_rule(self):
        long = "The list shows every note in the order it came, the oldest first, with the time it was added."
        cases = {
            "longer than 80 characters": (long, "row-long"),
            "more than one sentence": ("The list is sorted. Old notes come first.", "row-sentences"),
            "opening with a file": ("notes.py sorts the list by when notes came.", "row-path"),
            "opening with a folder": ("`src/list` keeps the order notes came in.", "row-path"),
            "this ledger's own words": ("Each part of the list keeps its order.", "row-own-words"),
            "and in the plural": ("The list shows its items in order.", "row-own-words"),
        }
        for name, (said, expect) in cases.items():
            with self.subTest(name):
                self.assertEqual(unreadable([entry("R", said)], [(STEP1, ["R"])]), [("ledger.items[0].words", expect)])
                self.assertEqual(unreadable([entry("R", IM1)], [(said, ["R"])]), [("ledger.order[0].words", expect)])

    def test_one_row_may_break_several_rules_and_each_is_named(self):
        said = "notes.py sorts the list. Each item of it keeps the order notes came in, the oldest one first."
        where = "ledger.items[0].words"
        self.assertEqual(
            unreadable([entry("R", said)], [(STEP1, ["R"])]),
            [(where, "row-sentences"), (where, "row-path"), (where, "row-long"), (where, "row-own-words")],
        )

    def test_a_question_asks_one_thing_and_ends_on_its_question_mark(self):
        for said, faults in {
            "You said order. I take it as the time added. OK?": [],
            "You said order; I take it as the time added.": ["row-question"],
            "Is it the time added? Or the title?": ["row-question"],
            "Does each part of the list keep its order?": ["row-own-words"],
        }.items():
            with self.subTest(said=said):
                asks = entry("Q", UP3, {"how": "person", "words": said}, role="interpretation")
                got = unreadable([asks], [(STEP1, ["Q"])])
                self.assertEqual(got, [("ledger.items[0].check.words", expect) for expect in faults])

    def test_the_persons_own_words_are_spared(self):
        asked = "Keep each item of my notes in the order it came, the oldest first, with the time it was added."
        theirs = "Each item of my notes stays in the order it came, the oldest first, with its time."
        mine = "The list prints each item in the order it came."
        whole = "Keep each item of my notes in the order it came, the oldest first, with the time it was added"
        self.assertGreater(len(theirs), ledger.ROW_CHARS)
        self.assertEqual(unreadable([entry("R", mine)], [(STEP1, ["R"])], asked), [])  # a word they used
        self.assertEqual(unreadable([declared("UP1", whole + "."), entry("R", mine)], [(STEP1, ["R"])], asked), [])
        self.assertEqual(
            unreadable([entry("R", theirs)], [(STEP1, ["R"])], asked), [("ledger.items[0].words", "row-long")]
        )
        self.assertEqual(unreadable([entry("R", mine)], [(STEP1, ["R"])]), [("ledger.items[0].words", "row-own-words")])

    def test_the_fault_says_what_was_expected_and_what_it_got(self):
        said = "Each part of the list keeps its order."
        held = lay([entry("R", said)], [(STEP1, ["R"])])
        found = ledger.form_faults({key: held[key] for key in ledger.KEYS})
        self.assertEqual(
            [words.unformed(each) for each in found], [fault("ledger.items[0].words", "row-own-words", said, ("part",))]
        )
        self.assertIn("none of this ledger's own words", words.EXPECTED["row-own-words"])
        self.assertIn(f"at most {ledger.ROW_CHARS} characters", words.EXPECTED["row-long"])

    def test_the_session_is_told_what_a_row_is_before_the_rules(self):
        told = words.LAY_ANSWER
        lead = "A row's words are what the person reads in the picker."
        self.assertIn(lead, told)
        self.assertIn(f"at most {ledger.ROW_CHARS} characters", told)
        self.assertIn("The check's words are for the reader, and keep the rules below.", told)
        self.assertLess(told.index(lead), told.index("Before you send it, hold it to these rules."))
        self.assertIn("- Word the check of each item checked seen as a line of the account", told)


class BuildTests(unittest.TestCase):
    def test_each_step_is_a_piece_and_each_item_takes_its_road(self):
        built = ledger.proposal_of(full())
        rows = {each["words"]: each for each in built["items"]}
        self.assertEqual(list(rows), [UP1, UP2, STEP1, STEP2, STEP3])  # the person's, then a row a piece: no other
        self.assertEqual(
            [(each["owner"], each["narrows"], each["predicts"], each.get("ask")) for each in rows.values()],
            [
                ("parts", None, "fulfilled", None),  # the work rests on it
                ("parts", None, "fulfilled", None),  # the list tests rest on it
                ("work", None, "fulfilled", None),
                ("work", None, "open", None),  # a part needs opening, another is an unknown
                ("work", None, "fulfilled", words.LEDGER_EXTRA),  # nothing declared under it
            ],
        )
        self.assertEqual([rows[said]["of"] for said in (STEP1, STEP2, STEP3)], [UP1, UP1, STEP3])
        pieces = (STEP1, STEP2, STEP3)
        parts = {said: [(part["id"], part.get("ask")) for part in rows[said]["ledger"]["parts"]] for said in pieces}
        self.assertEqual(
            parts,
            {
                STEP1: [("UP3", "You said order; I take it as the time added. OK?"), ("IM1", None)],
                STEP2: [("UN1", words.LEDGER_UNKNOWN), ("CQ1", words.LEDGER_OPENING)],
                STEP3: [("XT1", None)],  # the piece is asked as extra whole, its part not again
            },
        )
        self.assertEqual(
            rows[STEP1]["ledger"],
            {
                "step": 1,
                "rests": [on_item("UP1"), on_item("UP2")],  # UP2 under the list tests it carries
                "parts": [
                    {
                        **ledger.kept_labels(full()["items"][2]),
                        "words": UP3,
                        "check": full()["items"][2]["check"],
                        "ask": "You said order; I take it as the time added. OK?",
                    },
                    {**ledger.kept_labels(full()["items"][4]), "words": IM1, "check": full()["items"][4]["check"]},
                ],
            },
        )
        self.assertEqual(rows[STEP2]["ledger"]["rests"], [on_item("UP1")])  # through what CQ1 rests on
        self.assertEqual(rows[STEP2]["step"]["lines"], [CQ1])  # UN1, a risk the person takes, is no line of it
        self.assertEqual(rows[STEP3]["ledger"]["rests"], [])
        self.assertEqual(
            rows[STEP1]["step"],
            {
                "maker": ledger.MAKER,
                "lines": [UP3, IM1],
                "reversal": {
                    "words": words.NOT_SO.format(words=STEP1),
                    "lines": [words.NOT_SO.format(words=UP3), words.NOT_SO.format(words=IM1)],
                },
            },
        )  # made by code before approval: no model is asked
        self.assertEqual([rows[said]["step"] for said in (UP1, UP2)], [None, None])  # above the pieces: never read
        self.assertEqual(
            built["holds"],
            [
                {
                    "words": IM2,
                    "command": "python3 -m unittest test_list",
                    "piece": STEP1,
                    "ledger": ledger.kept_labels(full()["items"][5]),
                },
                {"words": SP1, "untouched": ["vendor/*"], "ledger": ledger.kept_labels(full()["items"][8])},
            ],
        )
        self.assertEqual(built["found"], [{"words": EV1, **ledger.kept_labels(full()["items"][3])}])
        self.assertEqual(built["ledger"], {key: full()[key] for key in ledger.KEYS})
        self.assertEqual(writer.faults(built), [])

    def test_a_piece_its_commands_alone_show_has_no_step_and_is_never_read(self):
        held = lay([entry("C", IM2, by_command("Run them.", "exit 0"))], [(STEP1, ["C"])])
        built = ledger.proposal_of(held)
        self.assertEqual([(each["words"], each["step"]) for each in built["items"]], [(STEP1, None)])
        self.assertEqual([hold["piece"] for hold in built["holds"]], [STEP1])

    def test_a_step_that_looks_like_several_claims_is_sent_back_once(self):
        scene = Scene(self)
        held = lay([entry("R", IM1)], [("The list sorts; the page shows it.", ["R"])])
        said = scene.propose(held)
        self.assertEqual((said["id"], said.get("several")), (None, True))
        self.assertEqual(said["faults"], [words.several_row("The list sorts; the page shows it.")])
        path = scene.outside / "again.json"
        path.write_text(json.dumps(held), "utf-8")
        self.assertEqual(scene.by_hand("propose", str(path), "--again")[1]["id"], "1")


class WrittenTests(unittest.TestCase):
    def test_one_approval_writes_each_row_with_its_labels_and_the_found_items_beside_them(self):
        scene, held = written(self)
        built = ledger.proposal_of(full())
        self.assertEqual([each["words"] for each in held["claims"]], [each["words"] for each in built["items"]])
        asked = [each["ledger"] for each in built["items"]]
        unasked = [
            {**each, "parts": [{k: v for k, v in part.items() if k != "ask"} for part in each["parts"]]}
            if "parts" in each
            else each
            for each in asked
        ]
        self.assertEqual([each["ledger"] for each in held["claims"]], unasked)  # a part's question is the picker's
        plan = claims.plan_of(held["claims"][0])
        self.assertEqual(held["found"], [{**each, "plan": plan} for each in built["found"]])
        self.assertEqual(held["holds"], [{**each, "plan": plan} for each in built["holds"]])
        self.assertTrue(all("ask" not in each for each in held["claims"]))  # a question is the picker's alone
        self.assertEqual(approval.approved(scene.where), set(claims.ticks("", held)))
        piece = held["claims"][2]
        part = {**piece["ledger"]["parts"][1], "status": "established"}
        relabelled = {**piece, "ledger": {**piece["ledger"], "parts": [piece["ledger"]["parts"][0], part]}}
        self.assertFalse(approval.claim_is_persons(approval.approved(scene.where), "", held, relabelled))

    def test_show_names_each_question_the_person_said_yes_to_in_the_plan_they_approved(self):
        asked = [UP3, "You said order; I take it as the time added. OK?"]
        fresh = Scene(self)
        fresh.write("notes.py", "notes = []\nadded = {}\n")
        self.assertEqual(fresh.by_hand("show", fresh.propose(full())["id"])[1]["settled"], [])  # nothing approved yet
        scene, _ = written(self)
        relaid = {**full(), "reason": {"words": "The readers did not agree.", "about": UP1}}
        self.assertEqual(scene.by_hand("show", scene.propose(relaid)["id"])[1]["settled"], [asked])
        about = {**full(), "reason": {"words": "The readers did not agree.", "about": UP3}}
        self.assertEqual(scene.by_hand("show", scene.propose(about)["id"])[1]["settled"], [])  # asked again on purpose
        (scene.where / "approved.json").write_text(json.dumps({"ticks": [], "sets": {}}), "utf-8")
        self.assertEqual(scene.by_hand("show", scene.propose(relaid)["id"])[1]["settled"], [])  # not ticked: asked
        steps = [(STEP1, ["UP3", "IM1", "IM2"]), (STEP2, ["UN1"]), (STEP3, ["XT1", "CQ1"])]
        risky, _ = written(self, lay(full()["items"], steps))  # UN1 a risk alone in its piece, CQ1 opening another
        drafted = lay(full()["items"], steps, reason={"words": "The readers did not agree.", "about": UP2})
        again = risky.by_hand("show", risky.propose(drafted)["id"])[1]["settled"]
        self.assertEqual(again, [asked, [UN1, words.LEDGER_UNKNOWN]])  # the risk taken, and the question

    def test_a_piece_and_its_rows_have_handles_and_a_row_above_them_none(self):
        scene, held = written(self)
        named = {
            said
            for (_, cid), _ in reading.handles(claims.load(scene.project)).items()
            for said in [next(each["words"] for each in held["claims"] if claims.row_id("", each) == cid)]
        }
        self.assertEqual(named, {STEP1, STEP2, STEP3})
        out = scene.shell(f": frame-loop carries {UP2}", call="carries-above")
        self.assertIn(words.carries_unknown(UP2, scene.project.name), json.dumps(out, ensure_ascii=False))

    def test_an_id_the_frame_gives_to_something_else_takes_another(self):
        scene, _ = written(self)
        again = lay(
            [
                declared("UP1", "Notes are kept for a year."),
                entry("R", "Old notes are dropped.", rests=[on_item("UP1")]),
            ],
            [("Notes older than a year are dropped.", ["R"])],
        )
        said = scene.propose(again)  # kept, the id the frame gives to other words renamed with the rest on it
        self.assertEqual(said["faults"], [])
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))["ledger"]
        self.assertEqual([item["id"] for item in kept["items"]], ["UP1.2", "R"])
        self.assertEqual(kept["items"][1]["rests"], [on_item("UP1.2")])
        same = lay(
            [declared("UP1", UP1), entry("R1", "Old notes keep their order.", rests=[on_item("UP1")])],
            [("Old notes are kept in order.", ["R1"])],
        )
        said = scene.propose(same)
        self.assertIsNone(said["id"])  # its words already stand in a plan still in the frame
        self.assertTrue(said["faults"])

    def test_a_pieces_parts_and_its_checks_are_the_persons_own_words_to_the_account_check(self):
        scene, _ = written(self)
        asked = reading.asked_at(claims.load(scene.project), approval.approved(scene.where), "")
        for said in (UP1, STEP1, UP3, IM1, UN1, CQ1, IM2, SP1):  # rows, parts, a command and a path rule alike
            with self.subTest(said=said):
                self.assertIn(said, asked)


class FrameTests(unittest.TestCase):
    def _loaded(self, held):
        scene = Scene(self)
        scene.write(".frame/frame.json", json.dumps(held))
        return claims.load(scene.project)

    def test_a_frame_of_pieces_that_names_an_id_twice_or_rests_on_nothing_is_left_out(self):
        piece_row = {**claim(STEP1), "ledger": {"step": 1, "rests": [on_item("UP1")]}}
        top = {**claim(UP1, owner="parts"), "ledger": ledger.kept_labels(declared("UP1", UP1))}
        row = {**claim(IM1, narrows=under("", STEP1)), "ledger": ledger.kept_labels(entry("IM1", IM1))}
        base = {**frame("", [top, piece_row, row]), "version": 2, "found": []}
        self.assertEqual(self._loaded(base).faults, {})
        bare = {
            key: value for key, value in base.items() if key != "found"
        }  # as a frame of pieces stood before ledgers
        self.assertEqual(self._loaded(bare).frames[""], bare)
        twice = {**base, "found": [{"words": EV1, **ledger.kept_labels(entry("IM1", EV1, None, role="evidence"))}]}
        nothing = {**base, "claims": [top, {**piece_row, "ledger": {"step": 1, "rests": [on_item("UP9")]}}, row]}
        above_put = {**base, "claims": [top, piece_row, {**row, "narrows": under("", UP1)}]}
        cases = {
            "an id twice": (twice, words.fault(words.LEDGER_ID_TWICE, ".frame/frame.json", id="IM1")),
            "a rest on nothing": (
                nothing,
                words.fault(words.LEDGER_REF_NONE, ".frame/frame.json", words=STEP1, id="UP9"),
            ),
            "a row put with the row above": (
                above_put,
                words.fault(words.PUT_WITH_NONE, ".frame/frame.json", words=IM1, piece=UP1),
            ),
            "found items that are no list": (
                {**base, "found": {}},
                words.unformed_file(".frame/frame.json", claims.Unformed("found", "list", {})),
            ),
            "a found item with no words": (
                {**base, "found": [ledger.kept_labels(entry("E", EV1))]},
                words.unformed_file(
                    ".frame/frame.json",
                    claims.Unformed(
                        "found[0]",
                        "keys",
                        ledger.kept_labels(entry("E", EV1)),
                        (ledger.FOUND_KEYS, ledger.FOUND_MAYBE),
                    ),
                ),
            ),
        }
        for case, (held, said) in cases.items():
            with self.subTest(case=case):
                self.assertEqual(self._loaded(held).faults, {"": said})

    def test_a_plan_stands_only_where_it_lays_out_again_just_what_the_root_holds(self):
        built = ledger.proposal_of(full())
        self.assertFalse(ledger.stands(None, built))  # no root of pieces yet: nothing to stand as
        holds = [*built["holds"], {"words": "The vendored code is untouched.", "untouched": ["vendor/*"]}]
        rows = [writer._claim(item) for item in built["items"]]
        root = {**claims.empty_pieces(""), "claims": rows, "holds": holds, "found": built["found"]}
        self.assertTrue(ledger.stands(root, built))
        other = {**built, "found": [{**built["found"][0], "words": "Found in other words."}, *built["found"][1:]]}
        self.assertFalse(ledger.stands(root, other))  # an item found, said otherwise: the plan does not stand

    def test_a_contract_runs_at_a_done_of_a_piece_it_joins_and_once_at_the_same_addresses(self):
        joins = {"provider": STEP1, "dependents": [STEP2]}
        pact = {"words": "The viewer reads the list.", "command": "false", "contract": joins}
        rows = [
            {**claim(said), "ledger": {"step": n, "rests": [], "parts": []}} for n, said in enumerate((STEP1, STEP2), 1)
        ]
        tree = claims.Tree(frames={"": {**claims.empty_pieces(""), "claims": rows, "holds": [pact], "found": []}})
        key = claims.hold_tick("", pact)
        self.assertEqual(
            hold.done(hold.due(tree, {}, set()), set(), Path("."), 0.0), ([], {})
        )  # none of its pieces done
        done = {claims.claim_id("", STEP1): "at"}
        kept = {claims.digest("checked", key, "at")}
        self.assertEqual(
            hold.done(hold.due(tree, done, kept), set(), Path("."), 0.0)[0],
            [("command", pact["words"], "held", [], key, "")],
        )

    def test_the_walk_reaches_the_declared_commitments_at_any_depth_through_every_kind_of_item(self):
        top = {**claim(UP1, owner="parts"), "ledger": ledger.kept_labels(declared("UP1", UP1))}
        made = entry("IM1", IM1, rests=[on_item("IM2"), on_item("ZZ")])  # ZZ: an id the frame does not hold
        part = {**ledger.kept_labels(made), "words": IM1, "check": made["check"]}
        piece_row = {**claim(STEP1), "ledger": {"step": 1, "rests": [on_item("UP1")], "parts": [part]}}
        back = ledger.kept_labels(entry("IM2", IM2, rests=[on_item("IM1"), on_item("UP1")]))  # back to IM1: a loop
        holds = [
            {"words": "The list tests pass.", "command": "true", "piece": STEP1, "ledger": back},
            {"words": "The vendored code is untouched.", "untouched": ["vendor/*"]},  # no labels: no item
        ]
        held = {**frame("", [top, piece_row], holds=holds), "version": 2, "found": []}
        self.assertEqual(ledger.reach(held), {"UP1": {"UP1"}, "IM1": {"UP1"}, "IM2": {"UP1"}})

    def test_a_row_above_the_pieces_passes_when_every_row_of_its_pieces_does(self):
        piece_row = {**claim(STEP1), "ledger": {"step": 1, "rests": [on_item("UP1")]}}
        top = {**claim(UP1, owner="parts"), "ledger": ledger.kept_labels(declared("UP1", UP1))}
        lone = {**claim(UP2, owner="parts"), "ledger": ledger.kept_labels(declared("UP2", UP2))}
        row = {**claim(IM1, narrows=under("", STEP1)), "ledger": ledger.kept_labels(entry("IM1", IM1))}
        held = {**frame("", [top, lone, piece_row, row]), "version": 2, "found": []}
        tree = claims.Tree(frames={"": held})
        ticks = set(claims.ticks("", held))
        rests = {"outcome": "rests"}

        def standing(on=True, row_reading=rests, own=rests):
            pieces = {
                ("", claims.claim_id("", STEP1)): recoil.Piece(True, False, True, False, rests, True),
                ("", claims.claim_id("", IM1)): recoil.Piece(True, False, True, False, row_reading, True),
                ("", claims.claim_id("", UP1)): recoil.Piece(True, False, True, False, own, True),
            }
            shown = recoil.standings(tree, ticks, on, pieces=pieces)
            return shown[("", claims.claim_id("", UP1))].tension, shown[("", claims.claim_id("", UP2))].tension

        self.assertEqual(standing(), ("fulfilled", "open"))  # no piece rests on UP2: it stays open
        self.assertEqual(standing(own=None), ("unread", "open"))  # never by its pieces alone: its own reading
        self.assertEqual(standing(row_reading=None), ("open", "open"))
        self.assertEqual(standing(on=False), ("open", "open"))
        self.assertFalse(recoil.ready(tree, ticks, recoil.standings(tree, ticks, True, pieces={}), {}))


class AcyclicRoadsTests(unittest.TestCase):
    def test_duplicate_ids_keep_the_old_walk_answer(self):
        """The helper is called directly: the form refuses duplicate ids first, so no proposal reaches it with them,
        and a direct call keeps the old walk's answer."""
        first = entry("R", IM1, rests=[on_item("Q")])
        second = entry("R", EV1, rests=[])
        third = entry("Q", IM2, rests=[])
        self.assertIsNone(ledger._acyclic([first, second, third], "ledger"))

    def test_the_old_walk_reads_a_shared_rest_once(self):
        """The helper is called directly: two items resting on one item, which the walk reads once."""
        top = entry("T", IM1, rests=[on_item("A"), on_item("B")])
        left, right = entry("A", IM2, rests=[on_item("D")]), entry("B", EV1, rests=[on_item("D")])
        shared = entry("D", "Each note keeps its tags.", rests=[])
        self.assertIsNone(ledger._acyclic_walk([top, left, right, shared], "ledger"))


if __name__ == "__main__":
    unittest.main()
