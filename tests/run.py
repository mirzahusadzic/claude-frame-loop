"""Runs every test, in the suite's own order or, with `reverse`, in the reverse of it: no test may lean on another
having run first.

    python3 tests/run.py
    python3 tests/run.py reverse
"""

import sys
import unittest
from pathlib import Path


def flat(suite):
    for each in suite:
        if isinstance(each, unittest.TestSuite):
            yield from flat(each)
        else:
            yield each


class Kept(unittest.TextTestResult):
    """Fails a test that leaves the tracer other than it found it, and puts that tracer back: scripts/coverage.sh
    measures the whole suite in this one process by coverage's tracer, so one left cleared or changed would hide every
    test after it."""

    def startTest(self, test):
        self.tracer = sys.gettrace()
        super().startTest(test)

    def stopTest(self, test):
        if sys.gettrace() is not self.tracer:
            sys.settrace(self.tracer)
            try:
                raise AssertionError("the test left the tracer other than it found it: keep it, and put it back")
            except AssertionError:
                self.addFailure(test, sys.exc_info())
        super().stopTest(test)


def main(argv):
    found = list(flat(unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent))))
    if argv == ["reverse"]:
        found.reverse()
    elif argv:
        print(__doc__.strip())
        return 2
    return 0 if unittest.TextTestRunner(resultclass=Kept).run(unittest.TestSuite(found)).wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
