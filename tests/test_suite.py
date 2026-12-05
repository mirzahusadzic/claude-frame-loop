"""The suite runs in each form the guide names: whole by tests/run.py, and one file alone, as `python3 tests/<file>`
or as `python3 -m unittest tests/<file>` from the top of the repository."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import ast
import io
import subprocess
import sys
import unittest
from pathlib import Path

import run

ROOT = Path(__file__).resolve().parent.parent


class SuiteTests(unittest.TestCase):
    def test_one_test_file_runs_alone_by_unittest_from_the_top(self):
        for form in (["tests/test_words.py"], ["tests.test_words"]):
            with self.subTest(form=form):
                done = subprocess.run(
                    [sys.executable, "-m", "unittest", *form],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )
                self.assertEqual(done.returncode, 0, done.stderr[-400:])
                self.assertIn("OK", done.stderr.splitlines()[-1])

    def test_each_test_file_runs_every_test_it_defines_alone(self):
        for path in sorted((ROOT / "tests").glob("test_*.py")):
            with self.subTest(file=path.name):  # its main guard last, so run alone it never stops before a class
                body = ast.parse(path.read_text("utf-8")).body
                guards = [
                    k
                    for k, node in enumerate(body)
                    if isinstance(node, ast.If) and "__main__" in ast.unparse(node.test)
                ]
                self.assertEqual(guards, [len(body) - 1])

    def test_a_test_that_leaves_the_tracer_changed_fails_and_the_tracer_is_put_back(self):
        """scripts/coverage.sh measures the suite by its tracer in one process: a test that cleared it once left every
        test after it unmeasured."""
        before = sys.gettrace()

        def other(frame, event, arg):
            return None

        class Leaves(unittest.TestCase):
            def test_leaves(self):
                sys.settrace(other)

            def test_keeps(self):
                held = sys.gettrace()
                sys.settrace(other)
                sys.settrace(held)

        try:
            ran = unittest.TextTestRunner(stream=io.StringIO(), resultclass=run.Kept).run(
                unittest.defaultTestLoader.loadTestsFromTestCase(Leaves)
            )
            after = sys.gettrace()
        finally:
            sys.settrace(before)
        self.assertEqual([test.id().rsplit(".", 1)[-1] for test, _ in ran.failures], ["test_leaves"])
        self.assertEqual(ran.testsRun, 2)
        self.assertIs(after, before)


if __name__ == "__main__":
    unittest.main()
