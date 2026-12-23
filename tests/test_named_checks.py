"""A plan's path rules and commands read as the agent meant them: a task only a path rule holds is that rule in the
person's words, a reason may name a command or a rule, and the agent is told which commands a new plan takes out."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import Scene, by_command, by_paths, declared, entry, lay, on_item

from frameloop import claims, ledger, words

COUNT, KEPT = "The list says how many notes there are.", "README.md stays as it is."
RULE, SHOWN, TESTS = "No line of the readme changes.", "The count follows each note.", "The tests of the count pass."
STEP, OTHER = "The list counts its notes", "The page shows the count"


def rested(ident, said, check, *on):
    return entry(ident, said, check, [on_item(each) for each in on])


def base(*more, steps=(), **how) -> dict:
    """A plan of one task and one step, with `more` beside them."""
    return lay(
        [declared("T1", COUNT), rested("W1", SHOWN, {"how": "seen"}, "T1"), *more], [(STEP, ["W1"]), *steps], **how
    )


class NamedChecksTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)

    def sent(self, draft) -> tuple:
        """What propose answers a draft with, by its lines, and the plan it kept."""
        said = self.scene.propose(draft)
        self.assertIsNotNone(said["id"], said)
        held = json.loads((self.scene.where / "proposals" / f"{said['id']}.json").read_text("utf-8"))
        return said["id"], said["said"].split("\n")[1:], held

    def approved(self, draft) -> dict:
        ident, _, held = self.sent(draft)
        code, answer = self.scene.approving(ident, "--ticked", ",".join(map(str, range(len(held["items"])))))
        self.assertEqual(code, 0, answer)
        return self.scene.framed()

    def test_a_task_only_a_path_rule_holds_is_that_rule_in_its_own_words(self):
        rules = [rested("W2", RULE, by_paths(RULE, ["README.md"]), "T2")]
        _, told, held = self.sent(base(declared("T2", KEPT), *rules))
        self.assertEqual([(each["words"], each["untouched"]) for each in held["holds"]], [(KEPT, ["README.md"])])
        self.assertEqual(held["holds"][0]["ledger"]["provenance"], "declared")
        self.assertEqual((held["found"], ledger.put_off(held)), ([], {}))  # so the picker asks nothing of it
        self.assertEqual(told, [words.mended(KEPT, "how", how="untouched"), words.mended(RULE, "rule", task=KEPT)])
        self.assertIn(f"«{KEPT}»", told[1])  # nothing was sent twice, and which check holds it now is named
        licence = "The licence stays as it is."
        shared = {**rules[0], "rests": [on_item("T2"), on_item("T3")]}
        _, told, _ = self.sent(base(declared("T2", KEPT), declared("T3", licence), shared))  # one rule for two tasks
        self.assertEqual(told[1::2], [words.mended(RULE, "rule", task=each) for each in (KEPT, licence)])
        both = [*rules, rested("W3", "The licence stays.", by_paths("It stays.", ["LICENSE", "README.md"]), "F1")]
        about = entry("F1", "The licence is a page too.", None, [on_item("T2")], "evidence", "source_supported")
        _, told, held = self.sent(base(declared("T2", KEPT), about, *both))  # a rule more, that rests on it further off
        self.assertEqual([(e["words"], e["untouched"]) for e in held["holds"]], [(KEPT, ["README.md", "LICENSE"])])
        self.assertEqual(ledger.put_off(held), {})
        theirs = {**rules[0], "role": "commitment", "provenance": "declared"}  # the person said the rule too
        _, _, held = self.sent(base(declared("T2", KEPT), theirs))
        self.assertEqual([each["words"] for each in held["holds"]], [KEPT, RULE])
        frame = self.approved(base(declared("T2", KEPT), *rules))
        self.assertEqual([each["words"] for each in frame["holds"]], [KEPT])

    def test_a_task_only_a_contract_holds_is_that_contract(self):
        pact = {"how": "contract", "words": "Run it.", "command": "true", "provider": STEP, "dependents": [OTHER]}
        more = [
            declared("T2", "The page and the list agree."),
            rested("W3", "The page shows it.", {"how": "seen"}, "T1"),
        ]
        _, told, held = self.sent(base(*more, rested("W2", "They fit.", pact, "T2"), steps=[(OTHER, ["W3"])]))
        self.assertEqual([(each["words"], "contract" in each) for each in held["holds"]], [(more[0]["words"], True)])
        self.assertEqual(told[0], words.mended(more[0]["words"], "how", how="contract"))
        self.assertEqual(ledger.put_off(held), {})
        self.approved(base(*more, rested("W2", "They fit.", pact, "T2"), steps=[(OTHER, ["W3"])]))
        again = {**base(), "reason": {"words": "It does not fit.", "about": f"{more[0]['words'].upper()}"}}
        self.assertEqual(self.sent(again)[2]["reason"]["about"], STEP)  # the step whose work the other uses

    def test_a_reason_about_a_command_or_a_path_rule_is_about_its_step(self):
        checks = [
            rested("W2", TESTS, by_command("Run them.", "false"), "T1"),
            rested("W3", RULE, by_paths(RULE, ["README.md"]), "T1"),
            entry("T2", "LICENSE stays.", by_paths("It stays.", ["LICENSE"]), (), "commitment", "declared"),
        ]
        first = base(*checks)
        first["order"][0]["carries"].append("W2")
        self.approved(first)
        again = base(rested("W2", "The count tests are green.", by_command("Run them.", "true"), "T1"))
        again["order"][0]["carries"].append("W2")
        for about, now in ((TESTS, STEP), ("W2", STEP), (RULE, STEP), ("LICENSE stays.", "LICENSE stays.")):
            with self.subTest(about=about):  # the person's own rule stands in no step, so it is named as it is
                _, told, held = self.sent({**again, "reason": {"words": "The command is at fault.", "about": about}})
                self.assertEqual((held["reason"]["about"], held["plan"]), (now, held.get("plan")))
                self.assertIn(held["plan"], claims.plans(self.scene.framed()))
                line = words.mended(STEP, "meant", name=about)
                self.assertEqual(line in told, now == STEP, told)

    def test_the_agent_is_told_which_commands_a_new_plan_takes_out(self):
        first = base(rested("W2", TESTS, by_command("Run them.", "false"), "T1"))
        first["order"][0]["carries"].append("W2")
        self.approved(first)
        again = base(rested("W2", "The count tests are green.", by_command("Run them.", "true"), "T1"))
        again["order"][0]["carries"].append("W2")
        ident, told, _ = self.sent({**again, "reason": {"words": "The command is at fault.", "about": COUNT}})
        self.assertIn(words.mended(TESTS, "leaves"), told)
        self.assertEqual(self.scene.by_hand("show", ident)[1]["leaves"], [TESTS])  # as the person is asked

    def test_a_task_and_a_row_in_the_same_words_keep_their_own_ids(self):
        first = lay([declared("T1", COUNT), rested("W1", COUNT, {"how": "seen"}, "T1")], [(STEP, ["W1"])])
        self.approved(first)
        again = lay([declared("A1", COUNT), rested("A2", COUNT, {"how": "seen"}, "A1")], [(STEP, ["A2"])])
        _, _, held = self.sent({**again, "reason": {"words": "It is wrong.", "about": COUNT}})
        self.assertEqual([each["id"] for each in held["ledger"]["items"]], ["T1", "W1"])
        self.assertTrue(held["reason"].get("kept"))  # laid out as it stands: the person may keep it closed

    def test_an_opening_sent_as_one_or_yes_is_true(self):
        for sent, now in (
            (1, True),
            ("yes", True),
            ("On", True),
            ("TRUE", True),
            ("no", False),
            (0, False),
            ({}, False),
        ):
            with self.subTest(sent=sent):
                row = entry("W2", "The count is fast.", None, [on_item("T1")], opening=sent)
                draft = base(row)
                draft["order"][0]["carries"].append("W2")
                _, _, held = self.sent(draft)
                self.assertIs(next(e for e in held["ledger"]["items"] if e["id"] == "W2")["opening"], now)


if __name__ == "__main__":
    unittest.main()
