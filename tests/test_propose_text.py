"""What an agent is told of laying out a plan. The tool's own text stays within what the host hands on, its example is a
sound plan, each rule the form sends a plan back for is told in the field it is about, and a command sent with no words
takes its row's with nothing told, as there is nothing to learn from it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import importlib.util
import json
import re
import unittest

from scene import ROOT, Scene
from test_mends import C, MendTests, draft

from frameloop import ledger, words

_SPEC = importlib.util.spec_from_file_location("told", ROOT / "scripts" / "told.py")  # by its path: no package
told = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(told)
LABELS = (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8")
SCHEMA = told.block(LABELS, "SCHEMA")


def said_by(source: str, key: str) -> str:
    """The text `source` gives a key, its pieces joined, as the session reads it."""
    return told.joined(re.search(rf"{key}\s*({told.JOINED})", source).group(1))


def field(name: str, after: str = "") -> str:
    """The description of a field of the propose tool, the first of that name past the words `after`."""
    within = SCHEMA[SCHEMA.index(after) :] if after else SCHEMA
    return said_by(within[re.search(rf"\b{name}: {{", within).start() :], "description:")


FRONT = said_by(told.block(LABELS, "LABELS"), "\n  tool:")
FIELDS = {
    "items": field("items"),
    "words": field("words"),
    "rests": field("rests"),
    "check": field("check"),
    "check.words": field("words", "how: {"),
    "command": field("command"),
    "provider": field("provider"),
    "opening": field("opening"),
    "order": field("order"),
    "order.words": field("words", "order: {"),
    "reason": field("reason"),
}
REQUEST = "Show how many notes there are."


def example() -> dict:
    """The plan the front text shows, as the band sends it for that request."""
    held = json.JSONDecoder().raw_decode(FRONT.split("\nExample\n`", 1)[1])[0]
    return {**held, "reason": None, "asked": REQUEST, "laid": None}


class PlaceTests(unittest.TestCase):
    """Each rule stands in the one place an agent needs it: one nothing else holds in the front text, one about a
    field in that field, and a rare one in the guide."""

    def test_each_rule_stands_in_its_one_place(self):
        fields = "\n".join(FIELDS.values())
        for place, others, rules in (
            (
                FRONT,
                (fields, words.LAY_ANSWER),
                (
                    "before the first edit when they ask for work that no approved plan covers",
                    "Don’t call it for a question",
                    "Send the whole plan in one call",
                    "For the full guide, at any time, send only a title",
                    "in plain words of your own",
                    "Leave none out",
                    "One item says one thing",
                    "one review reads each finished step’s code change, and nothing else",
                    "Ask which lines would show it",
                    "It proves only what it tests",
                    "old behaviour that stays",
                    "such as what a word of theirs means",
                    "The item says what the software does if they say yes",
                    "files that must stay as they are",
                    "takes the command as its own check",
                    "an item checked `seen`, even where commands cover it too",
                    "No review reads tests or documents",
                    "never call them verified",
                ),
            ),
            (
                words.LAY_ANSWER,
                (FRONT, fields),
                (
                    "Use the same word for the same thing",
                    "a semicolon, a colon before a clause",
                    "A list inside one claim",
                    "nor a figure of speech",
                    "never what a word means",
                    "A risk says what could go wrong for them",
                    "What you do while you work and what anything costs",
                    "a command that fails on the old code",
                    "an exact fact alone",
                    "drop none to make a task pass",
                    "a step of its own, checked by a command",
                    "only the code is reviewed, while commands and path rules hold over both",
                    "check that they fit by a contract",
                    "never that it comes first",
                ),
            ),
        ):
            for rule in rules:
                with self.subTest(rule=rule):
                    self.assertIn(rule, place)
                    self.assertFalse([other for other in others if rule in other])

    def test_what_the_tool_mends_or_tells_after_the_call_is_not_told_before_it(self):
        for gone in ("sent back", "renamed", "Frame files", "retell", "no earlier than"):
            with self.subTest(gone=gone):
                self.assertNotIn(gone, FRONT)


class ExampleTests(unittest.TestCase):
    def test_the_example_is_taken_as_a_sound_plan(self):
        scene = Scene(self)
        kept = scene.propose(example())
        self.assertEqual(kept["faults"], [])
        self.assertEqual(kept["said"], words.PROPOSED.format(id=kept["id"]))  # nothing mended, nothing to tell
        self.assertEqual(scene.approving(kept["id"], "--ticked", "0,1")[0], 0)

    def test_the_example_keeps_the_rules_the_text_gives(self):
        held = example()
        task, seen, run = held["items"]
        self.assertNotIn("check", task)  # it passes with the work under it
        self.assertEqual([each["check"]["how"] for each in (seen, run)], ["seen", "command"])
        self.assertEqual([each["rests"] for each in (seen, run)], [[{"kind": "item", "id": task["id"]}]] * 2)
        for each in held["items"]:
            self.assertLessEqual(len(each["words"]), ledger.ROW_CHARS)


class FieldTests(unittest.TestCase):
    def test_each_rule_that_sends_a_plan_back_is_told_in_its_field(self):
        long = "The count follows " + "each note, " * 7 + "added or removed."
        cap = f"at most {ledger.ROW_CHARS} characters"

        def asked(question):
            return lambda d: d["items"][1].update(check={"how": "person", "words": question})

        def run(**check):
            return lambda d: d["items"][2].update(check=check)

        joined = run(how="contract", command="true", provider="x", dependents=["y"])
        for broken, at, name, rule in (
            (lambda d: d["items"][1].update(words=long), "items[1].words", "words", cap),
            (
                lambda d: d["order"][0].update(words=long),
                "order[0].words",
                "order.words",
                "the same rules as the words",
            ),
            (asked("Archived notes count too"), "check.words", "check.words", "ending on its one question mark"),
            (asked(f"Should {long}?"), "check.words", "check.words", cap),
            (run(how="command", command="true\ntrue"), "check.command", "command", "one line"),
            (run(how="command"), "items[2].check", "command", "for a command or a contract"),
            (run(how="untouched"), "items[2].check", "check", "`untouched` one gives the `paths`"),
            (joined, "items[2].check", "provider", "the words of the step"),
            (lambda d: d.update(reason={"words": "Wrong."}), "reason", "reason", "{ words, about }"),
            (
                lambda d: d.update(reason={"words": "Wrong.", "about": "Nothing here."}),
                "reason.about",
                "reason",
                "the words of the task",
            ),
        ):
            with self.subTest(at=at, rule=rule):
                held = example()
                broken(held)
                back = Scene(self).propose(held)
                self.assertIsNone(back["id"])
                self.assertIn(at, back["faults"][0])
                self.assertIn(rule, FIELDS[name])

    def test_a_risk_the_field_tells_of_is_taken_with_no_check(self):
        self.assertIn("is a `risk` with no check", FIELDS["check"])
        labels = {"kind": "work", "role": "unknown", "provenance": "unverified"}  # as the field asked for it before
        for sent in ({"kind": "risk"}, labels):
            with self.subTest(sent=sent):
                held, scene = example(), Scene(self)
                risk = {
                    "id": "R1",
                    "words": "Counting may be slow on old machines.",
                    "rests": held["items"][1]["rests"],
                }
                held["items"].append({**risk, **sent})
                kept = scene.propose(held)
                self.assertEqual((kept["faults"], kept["said"]), ([], words.PROPOSED.format(id=kept["id"])))
                self.assertEqual(scene.approving(kept["id"], "--ticked", "0,1,2")[0], 0)
                closed = [each["words"] for each in scene.framed()["claims"] if each.get("ground") == words.RISK_TAKEN]
                self.assertEqual(closed, [risk["words"]])  # taken by the person as they approved, and never work to do

    def test_no_field_asks_for_a_label_its_kind_fills_in(self):
        """Every session said of them that it was told to leave out what the form asked for."""
        for label in ("layer", "role", "provenance", "status"):
            with self.subTest(label=label):
                self.assertNotRegex(SCHEMA, rf"\b{label}: {{")


class GuideTests(unittest.TestCase):
    def test_a_title_alone_brings_the_guide_each_time_it_is_sent(self):
        scene = Scene(self)
        first = scene.propose({"title": "Notes", "asked": REQUEST, "laid": None})
        for title in ("Notes", "Another title"):  # the band sends the digest of the guide it gave for this request
            with self.subTest(title=title):
                again = scene.propose({"title": title, "asked": REQUEST, "laid": first["laid"]})
                self.assertEqual((again["id"], again["faults"], again["said"]), (None, [], words.LAY_ANSWER))
                self.assertEqual(again["lay"], words.lay_out(REQUEST))

    def test_steps_with_no_items_are_a_plan_that_lacks_them(self):
        held = {key: value for key, value in example().items() if key != "items"}
        back = Scene(self).propose(held)
        self.assertIn("missing keys items", back["faults"][0])

    def test_a_title_alone_after_a_fault_brings_the_guide_too(self):
        scene = Scene(self)
        held = example()
        held["items"][1]["words"] = "The count " + "x" * 80
        fault = scene.propose(held)
        self.assertIn(words.LAY_ANSWER, fault["rules"])
        again = scene.propose({"title": "Notes", "asked": REQUEST, "laid": fault["laid"]})
        self.assertEqual((again["faults"], again["said"]), ([], words.LAY_ANSWER))


class WordlessTests(MendTests):
    """A command, path rule or contract with no words of its own takes its row's words, and nothing is told of it."""

    def test_a_command_with_no_words_takes_its_rows_in_silence(self):
        for sent in ({}, {"words": ""}, {"words": None}):
            with self.subTest(sent):
                check = {"how": "command", "command": "true", **sent}
                out = self.mended(lambda d: d["items"][2].update(check=check))  # noqa: B023
                self.assertEqual(out, draft())

    def test_a_path_rule_with_no_words_takes_its_rows_in_silence(self):
        check = {"how": "untouched", "paths": ["notes.py"]}
        out = self.mended(lambda d: (d["items"][2].update(check=check), d["order"][0].update(carries=["S1"])))
        self.assertEqual(out["items"][2]["check"], {**check, "words": C})

    def test_a_seen_check_with_no_words_takes_its_rows_in_silence(self):
        self.assertIn("none needed for any other, which takes its item's own", FIELDS["check.words"])
        scene = Scene(self)
        kept = scene.propose(example())
        parts = scene.by_hand("show", kept["id"])[1]["proposal"]["items"][1]["ledger"]["parts"]
        self.assertEqual(parts[0]["check"], {"how": "seen", "words": parts[0]["words"]})

    def test_a_question_with_no_words_still_goes_back(self):
        sent = draft(lambda d: d["items"][1].update(check={"how": "person"}))
        said = Scene(self).propose(sent)
        self.assertIsNone(said["id"])
        self.assertIn(words.EXPECTED["row-question"], said["faults"][0])


if __name__ == "__main__":
    unittest.main()
