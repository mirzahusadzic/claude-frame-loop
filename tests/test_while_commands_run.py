"""Files that change while the commands of a check run: told once by that check, as nobody can tell a command's writing
from a hand's, and never again while they stand as it left them; what another session's own call changed is told by
that session alone, and a change made before the first command is no command's."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import tempfile
import time
import unittest
from pathlib import Path

from desk import FIRST, FOUND, KEPT, PASSED, SECOND, Desk
from reviewed import FINDS, KEEPS
from test_unfinished import checked, rows

from frameloop import machine, words, work

EARLY, LATE, BY_HAND = "early.txt", "late.txt", "hand.txt"
SCRIPT = """test -f {began} && exit 0
touch {began}; echo early > early.txt
for i in $(seq 300); do test -f {go} && break; sleep 0.1; done
echo late > late.txt"""  # the first command of a plan writes twice, the second time once it may go on


class Running(unittest.TestCase):
    """A session's check whose command has written once and waits, as other work goes on."""

    last = None  # the session whose check tells what it found only once `self.tell` is there

    def desk(self, sessions=(FIRST, SECOND), script=SCRIPT, **more):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.began, self.go, self.tell = (Path(folder.name, name) for name in ("began", "go", "tell"))
        run = Path(folder.name, "run.sh")
        run.write_text(script.format(began=self.began, go=self.go), "utf-8")
        self.told = 0
        return Desk(self, sessions, command=f"sh {run}", **more)

    def runs(self, desk):
        """The first session's step done, and its check at its command."""
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        self.one = self.check(desk, FIRST)
        self.until((desk.scene.project / EARLY).exists)

    def check(self, desk, session):
        child = checked(desk, session, self.tell if session == self.last else None)
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        return child

    def until(self, there, seconds=20):
        end = time.monotonic() + seconds
        while not there():
            self.assertLess(time.monotonic(), end, "it never came")
            time.sleep(0.05)

    def over(self, *checks):
        self.go.touch()
        for child in checks:
            self.assertEqual(child.wait(40), 0)

    def reports(self, desk):
        """Of each turn's end since the last look, whose it was and what it says of files no step has."""
        turns = rows(desk, "turn")[self.told :]
        self.told += len(turns)
        lines = [(row["session"], line) for row in turns for line in row["said"].splitlines()]
        return [(session, line.partition(" · ")[2]) for session, line in lines if " file" in line]

    def ran(self, n):
        return words.commands_wrote(n).partition(" · ")[2]

    def kept(self, desk):
        """The files the newest turn's end keeps as changed outside the plan."""
        return (rows(desk, "turn")[-1].get("outside") or {}).get("paths")


class OverlapTests(Running):
    """Another session's turn ends while the commands of the first one's check run, or after them."""

    def both(self, desk, first=True):
        """Both checks over, the second begun while the first one's command waits, or once that one is over."""
        if not first:
            self.over(self.one)
        two = self.check(desk, SECOND)
        if first:
            time.sleep(2)
        self.over(self.one, two)

    def test_each_file_is_told_by_that_check_alone(self):
        for first in (True, False):
            with self.subTest("ends meanwhile" if first else "ends after it"):
                desk = self.desk()
                self.runs(desk)
                desk.made(SECOND, FINDS, "find.py", FOUND)
                self.both(desk, first)
                self.assertEqual(self.reports(desk), [(FIRST, self.ran(2))])
                for session in (FIRST, SECOND):
                    desk.prompt(session)
                    self.assertNotIn("file", desk.ends(session))
                self.assertEqual((self.reports(desk), self.kept(desk)), ([], None))
                self.assertEqual(
                    (desk.sent("kept", "found", "early"), desk.stand()), ([["kept"], ["found"]], (PASSED,) * 2)
                )

    def test_one_changed_again_since_is_told_by_itself(self):
        desk = self.desk()
        self.runs(desk)
        desk.made(SECOND, FINDS, "find.py", FOUND)
        self.both(desk)
        self.reports(desk)
        desk.scene.write(EARLY, "By hand.\n")
        desk.prompt(SECOND)
        self.assertIn(words.outside_plan(1).partition(" · ")[2], desk.ends(SECOND))
        self.assertEqual(self.kept(desk), [EARLY])

    def test_what_the_other_session_changed_for_no_step_is_told_there_alone(self):
        told = {FIRST: self.ran(2), SECOND: words.not_linked(1).partition(" · ")[2]}
        for first, self.last in ((FIRST, SECOND), (SECOND, FIRST)):
            with self.subTest(f"{first} tells first"):
                desk = self.desk()
                self.runs(desk)
                desk.write(SECOND, "loose.py", "a = 1\n")
                checks = {FIRST: self.one, SECOND: self.check(desk, SECOND)}
                time.sleep(2)
                self.over(checks[first])
                self.assertEqual(self.reports(desk), [(first, told[first])])
                self.tell.touch()
                self.over(checks[self.last])
                self.assertEqual(self.reports(desk), [(self.last, told[self.last])])
                self.assertEqual(self.kept(desk), ["loose.py"])

    def test_a_file_both_changed_is_told_and_the_other_sessions_lines_stay_its_steps(self):
        desk = self.desk()
        self.runs(desk)
        desk.made(SECOND, FINDS, EARLY, "early\n" + FOUND)
        self.both(desk)
        self.assertEqual(self.reports(desk)[0], (FIRST, self.ran(2)))
        self.assertEqual(desk.stand()[0], PASSED)

    def test_a_hands_file_is_told_once_whoever_ends_first(self):
        desk = self.desk()
        self.runs(desk)
        desk.scene.write(BY_HAND, "By hand.\n")
        desk.made(SECOND, FINDS, "find.py", FOUND)
        self.both(desk)
        self.assertEqual(self.reports(desk), [(FIRST, self.ran(3))])
        desk.prompt(SECOND)
        self.assertNotIn("file", desk.ends(SECOND))


class BeforeTests(Running):
    """What changes between the end of a turn and its check's first command."""

    def waits(self, desk, change):
        """The first session's check held back from its commands as another's would, and a change made meanwhile."""
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        lock = machine.waited(desk.scene.where, machine.COMMANDS_LOCK, time.monotonic() + 5)
        with lock:
            one = self.check(desk, FIRST)
            time.sleep(3)
            self.assertFalse(self.began.exists())
            change()
        self.over(one)

    def test_a_hands_change_is_no_commands_and_is_told_by_the_next_turns_end(self):
        desk = self.desk((FIRST,))
        self.waits(desk, lambda: desk.scene.write(BY_HAND, "By hand.\n"))
        self.assertEqual(self.reports(desk), [(FIRST, self.ran(2))])
        desk.prompt(FIRST)
        self.assertIn("linked", desk.ends(FIRST))
        self.assertEqual(self.kept(desk), [BY_HAND])

    def test_one_in_the_steps_own_lines_opens_it_again(self):
        desk = self.desk((FIRST,))
        self.waits(desk, lambda: desk.scene.write("keep.py", KEPT.replace("append", "insert")))
        self.assertEqual(self.reports(desk), [(FIRST, self.ran(2))])
        desk.prompt(FIRST)
        desk.ends(FIRST)
        self.assertNotEqual(desk.stand()[0], PASSED)


class KeptTests(Running):
    """What is kept of such a turn."""

    def test_a_path_git_hides_stays_known_as_hidden_in_the_work_as_it_is_kept(self):
        desk = self.desk((FIRST,), SCRIPT + "\necho made-up > secret.txt")
        (desk.scene.project / ".git/info/exclude").write_text("secret.txt\n", "utf-8")
        desk.made(FIRST, KEEPS, "keep.py", KEPT)
        with machine.waited(desk.scene.where, machine.COMMANDS_LOCK, time.monotonic() + 5):
            one = self.check(desk, FIRST)
            time.sleep(3)
            desk.scene.write(BY_HAND, "By hand.\n")  # so the work is kept as no snapshot has it
        self.over(one)
        tree = rows(desk, "ended")[-1]["commit"] + "^{tree}"
        tree = desk.scene.snapped("rev-parse", tree).strip()
        self.assertIn("secret.txt", desk.scene.snapped("ls-tree", "--name-only", tree).split())
        self.assertNotIn(BY_HAND, desk.scene.snapped("ls-tree", "--name-only", tree).split())
        self.assertEqual(work.hidden(desk.scene.where, tree), {"secret.txt"})


if __name__ == "__main__":
    unittest.main()
