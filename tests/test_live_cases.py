"""The live run's own parts, with no terminal and no session started: each text a person or a session can read has a
walk that shows it, or a reason none does; each walk is in its form; and a case is never passed by a screen that lacks
what it expects."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

LIVE = Path(__file__).resolve().parent / "live"
sys.path.append(str(LIVE))  # last, as the suite has a run.py of its own

import texts  # noqa: E402  (tests/live/texts.py)

run = texts.run
START = {
    "approved",
    "asked",
    "before",
    "beside",
    "check",
    "env",
    "files",
    "folders",
    "git",
    "inside",
    "keys",
    "lacks",
    "mode",
}
START |= {"router", "size", "theme"}  # what a walk may say of how it starts
CASE = {"case", "do", "see", "not", "times", "told", "untold", "shows", "seconds", "brief", "other"}
VERBS = set(re.findall(r'verb == "(\w+)"', (LIVE / "run.py").read_text("utf-8")))  # what `run.act` does


def desk(screen: str, asked: str = "", sent=()) -> types.SimpleNamespace:
    """A desk whose screen holds this, after the line `asked` was sent and `sent` went to the model."""
    return types.SimpleNamespace(screen=lambda: screen, asked=asked, api=types.SimpleNamespace(sent=list(sent)))


class ListedTexts(unittest.TestCase):
    """Each text you can read has a live case, or is listed with the reason."""

    @classmethod
    def setUpClass(cls):
        cls.listed, cls.texts = texts.listed(), texts.texts()

    def test_the_list_holds_each_text_of_the_tool_and_no_other(self):
        self.assertEqual(set(self.listed), {name for _, name, *_ in self.texts})

    def test_each_text_has_a_walk_there_is_or_a_reason_with_a_test_there_is(self):
        walks = set(run.names())
        for name, (how, where) in self.listed.items():
            with self.subTest(text=name):
                self.assertIn(how, ("screen", "claude", "none"))
                if how != "none":
                    self.assertIn(where, walks)
                    continue
                why, _, test = where.partition("; ")
                self.assertIn(why, texts.REASONS)  # one still owed has none
                self.assertRegex(Path(test).name, r"^test_\w+\.py$|\.spec\.ts$|\.test\.tsx$")
                self.assertTrue((run.ROOT / test).is_file(), test)

    def test_a_text_with_hardly_a_letter_is_named_by_a_case_of_its_walk(self):
        for _, name, _, only_named in self.texts:
            how, where = self.listed[name]
            if only_named and how != "none":
                named = {each for case in run.walk_of(where)["cases"] for each in case.get("shows", ())}
                self.assertIn(name, named, where)

    def test_a_text_counts_where_it_stands_whole_and_not_inside_a_longer_word(self):
        patterns = {name: pattern for _, name, pattern, _ in self.texts}
        self.assertTrue(patterns["THOUSANDS"].search("1 model call, 1.3k tokens"))
        self.assertFalse(patterns["THOUSANDS"].search("a desk of tokens"))
        self.assertTrue(patterns["NOT_PROPOSED"].search("a line · propose · not kept · more"))
        self.assertFalse(patterns["NOT_PROPOSED"].search("propose · kept"))


class WalkForms(unittest.TestCase):
    def test_each_walk_is_in_its_form(self):
        plans, known = {each.stem for each in run.PLANS.glob("*.json")}, {name for _, name, *_ in texts.texts()}
        for name in run.names():
            walk = run.walk_of(name)
            with self.subTest(walk=name):
                self.assertLessEqual(set(walk), {"what", "start", "cases"})
                self.assertLessEqual(set(walk.get("start", {})), START)
                self.assertIn(walk.get("start", {}).get("approved", "two-tasks"), plans)
                said = [case["case"] for case in walk["cases"]]
                self.assertEqual(len(said), len(set(said)), "two cases of one name")
                for case in walk["cases"]:
                    self.assertLessEqual(set(case), CASE, case["case"])
                    self.assertTrue(case.keys() & {"see", "not", "times", "told"}, case["case"])  # it expects something
                    self.assertLessEqual(set(case.get("shows", ())), known, case["case"])
                    for verb, *given in (*walk.get("start", {}).get("before", ()), *case.get("do", ())):
                        verb, *given = given if verb == "other" else (verb, *given)
                        self.assertIn(verb, VERBS, case["case"])
                        for step in given[0] if verb == "session" else ():
                            for plan in (step.get(key) for key in ("propose", "each") if isinstance(step, dict)):
                                self.assertTrue(not isinstance(plan, str) or plan in plans, plan)

    def test_no_walk_or_plan_holds_a_made_up_secret_whole(self):
        for file in (*run.WALKS.glob("*.json"), *run.PLANS.glob("*.json")):
            text = file.read_text("utf-8")
            self.assertEqual([name for name, secret in run.KEYS.items() if secret in text], [], file.name)


class Judged(unittest.TestCase):
    """What a case makes of a screen."""

    def test_what_is_expected_and_not_there_is_named(self):
        case = {"see": ["1 of 2 tasks passed", "Done."], "not": ["failed"]}
        self.assertEqual(run.missing(desk("frame-loop · 1 of 2 tasks\n  passed\nDone.\n"), case), [])  # words that wrap
        self.assertEqual(run.missing(desk("Done.\n"), case), ["not there: 1 of 2 tasks passed"])
        self.assertEqual(
            run.missing(desk("frame-loop · 1 of 2 tasks passed\nDone.\n1 command failed\n"), case), ["there: failed"]
        )

    def test_what_stood_before_the_last_line_sent_does_not_count(self):
        screen = "❯ Go on.\nIt is done.\n❯ And the export.\nI will look.\n"
        self.assertEqual(
            run.missing(desk(screen, "And the export."), {"see": ["It is done."]}), ["not there: It is done."]
        )
        self.assertEqual(run.missing(desk(screen, "And the export."), {"see": ["I will look."]}), [])

    def test_a_pane_and_the_talk_beside_it_are_read_apart(self):
        rows = ["The plan is in   │ OK, build     ", "the picker.      │ it · 1 left   "]
        self.assertEqual(
            run.missing(desk("\n".join(rows)), {"see": ["The plan is in the picker.", "OK, build it"]}), []
        )
        self.assertEqual(run.missing(desk("\n".join(rows)), {"see": ["in OK"]}), ["not there: in OK"])

    def test_what_claude_was_told_and_how_often_a_text_stands_are_held(self):
        sent = [{"messages": [{"content": [{"text": "frame-loop: marker · not read"}]}]}]
        self.assertEqual(run.missing(desk("", sent=sent), {"told": ["marker · not read"]}), [])
        self.assertEqual(run.missing(desk("", sent=sent), {"told": ["check on"]}), ["not told to Claude: check on"])
        self.assertEqual(run.missing(desk("", sent=sent), {"untold": ["check on"]}), [])
        self.assertEqual(run.missing(desk("", sent=sent), {"untold": ["not read"]}), ["told to Claude: not read"])
        self.assertEqual(run.missing(desk("one, one"), {"times": {"one": 1}}), ["there 2 times: one"])


class Recorded(unittest.TestCase):
    """What the record of the last whole run may say."""

    def covered(self, change) -> int:
        """What `--covered` answers of a record that holds each case as passed, once `change` was made to it."""
        held = {"code": run.code(), "walks": {}}
        for name in run.names():
            cases = {case["case"]: True for case in run.walk_of(name)["cases"]}
            held["walks"][name] = {"as": run.cases_of(name), "cases": cases}
        change(held)
        with tempfile.TemporaryDirectory() as folder, mock.patch("builtins.print"):
            record = Path(folder) / "ran.json"
            record.write_text(json.dumps(held), "utf-8")
            with mock.patch.object(run, "RECORD", record):
                return run.covered()

    def test_it_holds_only_where_every_case_passed_on_the_code_as_it_stands(self):
        walk = run.names()[0]
        first = run.walk_of(walk)["cases"][0]["case"]
        self.assertEqual(self.covered(lambda held: None), 0)
        self.assertEqual(self.covered(lambda held: held.update(code="another")), 1)
        self.assertEqual(self.covered(lambda held: held["walks"][walk]["cases"].update({first: False})), 1)
        self.assertEqual(self.covered(lambda held: held["walks"][walk]["cases"].pop(first)), 1)
        self.assertEqual(self.covered(lambda held: held["walks"][walk].update({"as": "another"})), 1)
        self.assertEqual(self.covered(lambda held: held["walks"].pop(walk)), 1)

    def test_a_plan_of_many_steps_is_made_from_the_one_it_gives(self):
        plan = run.plan_of("eighty-steps")
        self.assertGreaterEqual(len(plan["order"]), 50)
        self.assertEqual(len({each["words"] for each in plan["order"]}), len(plan["order"]))
        self.assertNotIn("{n}", json.dumps(plan))


class CoveredTests(unittest.TestCase):
    """A run after a change: a walk alone, where only its own cases changed."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.walk("one", "first")
        self.walk("two", "second")
        for name, value in (("WALKS", self.folder), ("RECORD", self.folder / "kept" / "ran.json")):
            swap = mock.patch.object(run, name, value)
            swap.start()
            self.addCleanup(swap.stop)

    def walk(self, name: str, case: str) -> None:
        (self.folder / f"{name}.json").write_text(json.dumps({"cases": [{"case": case}]}), "utf-8")

    def ran(self, *names) -> int:
        went = lambda name: {case["case"]: [] for case in run.walk_of(name)["cases"]}  # noqa: E731
        with mock.patch.object(run, "walked", went), mock.patch("builtins.print"):
            return run.ran(list(names))

    def covered(self) -> int:
        with mock.patch("builtins.print"):
            return run.covered()

    def test_a_walk_changed_since_asks_for_its_own_run_alone(self):
        self.ran("one", "two")
        self.walk("two", "another")
        self.assertEqual(self.covered(), 1)
        self.ran("two")
        self.assertEqual(self.covered(), 0)

    def test_the_code_changed_since_asks_for_a_whole_run(self):
        self.ran("one", "two")
        with mock.patch.object(run, "code", lambda: "another"):
            self.assertEqual(self.covered(), 1)
            self.ran("two")
            self.assertEqual(self.covered(), 1)


if __name__ == "__main__":
    unittest.main()
