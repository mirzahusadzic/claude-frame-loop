"""What an agent is told of laying out a plan. A command sent with no words takes its row's with nothing told, as there
is nothing to learn from it."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from scene import Scene
from test_mends import C, MendTests, draft

from frameloop import words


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

    def test_a_question_with_no_words_still_goes_back(self):
        sent = draft(lambda d: d["items"][1].update(check={"how": "person"}))
        said = Scene(self).propose(sent)
        self.assertIsNone(said["id"])
        self.assertIn(words.EXPECTED["row-question"], said["faults"][0])


if __name__ == "__main__":
    unittest.main()
