"""A finished step no review could answer for: told as not reviewed with why, never passed, and holding nothing. And a
step whose change is past what a review reads: held open with no call, until the person approves a split of it into
smaller steps, or accepts it without a review."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from types import SimpleNamespace

from reviewed import (
    FINDS,
    HITS,
    KEEPS,
    LISTED,
    ONE,
    SORTED,
    TWO,
    answers,
    ends,
    planned,
    row,
    session_told,
    states,
    tasks_asked,
    work,
)
from scene import Scene, declared, entry, lay, on_item
from test_propose_text import FIELDS
from test_settled_by_you import answered, asks

from frameloop import claims, hooks, recoil, words

LIMIT, LIMIT_KB = 256 * 1024, "256 KB"  # what a review reads of a step's change

NORTH, SOUTH = "Notes from the north keep their order.", "Notes from the south are listed once."  # the split's steps
NAMES, NAMED = "Each note is given a name as it comes.", "A new note is named."
CHECKED = "The tests of step 1 pass."  # the command of the step KEEPS
SMALLER = {"words": "The change is too large to review in one step.", "about": KEEPS}
ALONE = {"words": "A table of names has no smaller step.", "about": NAMES}


def plan_of(scene, said):
    return claims.plan_of(scene.row("", said))


def finished(scene):
    return hooks.finished(hooks.see(scene.project))


def rows_asked(call):
    return [each["item"] for each in json.loads(call["stdin"])["items"]]


def line_of(block, said):
    return next(each for each in block.split("\n") if said in each)


class FailedTests(unittest.TestCase):
    """One plan of two steps: one passes, the other's review fails twice; then a turn's end alone, and a new done."""

    @classmethod
    def setUpClass(cls):
        test = SimpleNamespace(addCleanup=cls.addClassCleanup)
        cls.scene = scene = planned(test)
        answers(scene, "yes")
        work(scene, FINDS, "def find(word): ...\n")
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        cls.before = len(scene.calls())
        # the first call ends badly, the second gives a yes for one row and nothing for the other
        answers(scene, {"exit": 1}, {"structured_output": {"items": {"I1": row("yes")}}})
        work(scene, KEEPS, "notes = sorted(notes)\n")
        cls.out, cls.block = ends(scene)
        cls.calls = sorted(scene.calls()[cls.before :], key=rows_asked)  # reviewed in no promised order
        cls.after, cls.finished = states(scene), finished(scene)
        seen = hooks.see(scene.project)
        cls.ready = recoil.ready(seen.tree, seen.ticks, seen.shown, seen.sets)
        cls.status = scene.by_hand("status")[1]
        cls.told = session_told(scene)
        ends(scene)
        cls.idle = len(scene.calls()) - cls.before
        answers(scene, "yes")
        scene.done(KEEPS)
        ends(scene)
        cls.again, cls.last, cls.tasks = len(scene.calls()) - cls.before, states(scene), tasks_asked(scene)

    def test_a_review_that_fails_twice_reads_as_not_reviewed_with_its_reason(self):
        self.assertEqual((self.after[KEEPS], self.after[ONE]), ("unreviewed", "unreviewed"))
        line = line_of(self.block, KEEPS)
        self.assertIn(words.STATE_NOT_REVIEWED, line)
        self.assertIn(words.REVIEW_UNANSWERED, line)
        self.assertIn(words.STATE_NOT_REVIEWED, line_of(self.block, ONE))
        self.assertIn(f"1 of 2 tasks passed{words.SEP}1 {words.STATE_NOT_REVIEWED}", self.block.split("\n")[0])
        for said in (KEEPS, ONE):
            self.assertIn(words.STATE_NOT_REVIEWED, line_of(self.status, said))
        self.assertNotIn("decision", self.out)  # and the turn is not held open by it
        self.assertNotIn(words.CLOSE_WAY.format(words=ONE, state=words.STATE_NOT_REVIEWED), self.told)

    def test_a_plan_with_a_step_not_reviewed_waits_for_the_person_and_is_not_told_ready(self):
        self.assertEqual(self.finished, set())
        self.assertFalse(self.ready)

    def test_a_new_done_asks_again_and_a_turns_end_alone_does_not(self):
        self.assertEqual((self.idle, self.again), (3, 5))  # the step's two and the other task's; its own and its task's
        self.assertEqual(self.tasks, [[TWO], [ONE]])  # and the task that passed is not asked about again
        self.assertEqual((self.last[KEEPS], self.last[ONE]), ("fulfilled", "fulfilled"))

    def test_a_failure_asks_once_more_for_every_row_together(self):
        self.assertEqual([rows_asked(call) for call in self.calls], [[SORTED, LISTED]] * 2 + [[TWO]])


def table(name, lines):
    """A file of a line of code for each of `lines` numbers, about 36 bytes a line in a change."""
    return "".join(f"{name}_{n:05} = 'a made-up note'\n" for n in range(lines))


def split_plan():
    """The step KEEPS in two smaller ones, its rows moved to them, its command left out."""
    items = [
        declared("T1", ONE),
        entry("N1", SORTED, rests=[on_item("T1")]),
        entry("N2", LISTED, rests=[on_item("T1")]),
    ]
    return lay(items, [(NORTH, ["N1"]), (SOUTH, ["N2"])], title="Smaller steps", reason=SMALLER)


def offered(scene, held):
    """A plan proposed, and what `show` gives the picker of it."""
    kept = scene.propose(held)
    assert kept["id"] is not None, kept
    code, given = scene.by_hand("show", kept["id"])
    assert code == 0, given
    return kept["id"], given


def approved(scene, ident, given):
    every = ",".join(str(n) for n in range(len(given["proposal"]["items"])))
    code, answer = scene.approving(ident, "--ticked", every)
    assert code == 0, answer
    scene.hook("UserPromptSubmit", prompt="Made up.")  # as the band sends the approval on
    return answer


class JoinedTests(unittest.TestCase):
    def test_a_step_a_contract_joins_can_be_split_and_the_contract_leaves_with_it(self):
        """Kept, the contract would name a step that is gone, so no split of it could be approved."""
        scene, fits = Scene(self), "The two steps fit together."
        joins = {"how": "contract", "words": "Run it.", "command": "true", "provider": KEEPS, "dependents": [FINDS]}
        rows = [entry(f"W{n}", said, rests=[on_item("T1")]) for n, said in enumerate((SORTED, LISTED, HITS), 1)]
        items = [declared("T1", ONE), *rows, entry("K", fits, joins, [on_item("T1")])]
        approved(scene, *offered(scene, lay(items, [(KEEPS, ["W1", "W2"]), (FINDS, ["W3"])], title="Two steps")))
        scene.by_hand("switch", "on")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        work(scene, KEEPS, table("name", 9000))
        self.assertIn(KEEPS, ends(scene)[1])
        ident, split = offered(scene, split_plan())
        self.assertEqual((split["proposal"]["split"], split["leaves"]), (KEEPS, [fits]))  # the picker asks both
        approved(scene, ident, split)
        self.assertEqual(claims.load(scene.project).faults, {})
        self.assertNotIn(KEEPS, states(scene))
        self.assertEqual([states(scene)[each] for each in (NORTH, SOUTH, FINDS)], ["unread"] * 3)


class LargeTests(unittest.TestCase):
    """One plan of three steps, two of them past what a review reads: one split, the other accepted as it is."""

    @classmethod
    def setUpClass(cls):
        test = SimpleNamespace(addCleanup=cls.addClassCleanup)
        steps = [(KEEPS, {SORTED: "T1", LISTED: "T1"}), (FINDS, {HITS: "T1"}), (NAMES, {NAMED: "T2"})]
        cls.scene = scene = planned(test, steps=steps, tasks=(ONE, TWO))
        answers(scene, "yes")
        work(scene, FINDS, "def find(word): ...\n")
        cls.whole = scene.by_hand("show", offered(scene, {**split_plan(), "reason": {**SMALLER, "about": KEEPS}})[0])[1]
        ends(scene)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        cls.before = len(scene.calls())
        scene.declare("", KEEPS)
        for name in ("north", "south"):  # neither past the limit alone
            scene.write(f"{name}.py", table(name, 4600))
        scene.done(KEEPS)
        work(scene, NAMES, table("name", 9000))
        cls.out, cls.block = ends(scene)
        cls.held, cls.open = states(scene), finished(scene)
        cls.told = session_told(scene)
        scene.done(KEEPS)
        ends(scene)
        cls.asked = len(scene.calls()) - cls.before
        # the split, then its two steps landed one after the other
        ident, cls.split = offered(scene, split_plan())
        cls.untouched = states(scene)
        approved(scene, ident, cls.split)
        cls.laid = states(scene)
        for name in ("north", "south"):
            (scene.project / f"{name}.py").unlink()
        for said, name in ((NORTH, "north"), (SOUTH, "south")):
            scene.declare("", said)
            scene.write(f"{name}.py", table(name, 4600))
            scene.done(said)
        ends(scene)
        cls.calls = sorted(scene.calls()[cls.before :], key=rows_asked)  # reviewed in no promised order
        cls.landed, cls.waits = states(scene), finished(scene)
        # the other accepted without a review, and its file changed after
        ident, cls.accept = offered(scene, lay([], [], title="Names", reason=ALONE, asked=TWO))
        cls.answer = approved(scene, ident, cls.accept)
        cls.accepted, cls.finished = states(scene), finished(scene)
        cls.status = scene.by_hand("status")[1]
        work(scene, NAMES, table("name", 9001))
        cls.later_out, cls.later = ends(scene)
        cls.at_last, cls.count = states(scene), len(scene.calls()) - cls.before
        cls.asks = [each[:2] for each in asks(scene)]
        answered(scene, 0)
        cls.settled = finished(scene)

    def test_a_step_past_the_limit_is_held_open_with_advice_and_no_call(self):
        self.assertEqual(self.asked, 0)
        self.assertEqual((self.held[KEEPS], self.held[ONE], self.held[FINDS]), ("open", "open", "fulfilled"))
        line = line_of(self.block, KEEPS)
        self.assertIn(words.OPEN, line)
        self.assertRegex(line, r"\b2[5-9]\d KB of code\b.*\b256 KB\b.*split it.*accept it without a review")
        self.assertEqual(self.out.get("decision"), "block")
        self.assertEqual(self.open, set())  # the plan stays open too

    def test_the_picker_asks_to_split_it_and_the_new_steps_take_its_place(self):
        self.assertEqual(self.split["proposal"]["split"], KEEPS)
        self.assertEqual(self.split["leaves"], [CHECKED])  # its rows moved, so its command alone would go unsaid
        self.assertIn(KEEPS, self.untouched)  # nothing of it is written before the yes
        self.assertNotIn(KEEPS, self.laid)
        self.assertEqual((self.laid[NORTH], self.laid[SOUTH]), ("unread", "unread"))
        self.assertEqual(self.laid[FINDS], "fulfilled")  # another step of the same task stays as it was
        self.assertEqual([rows_asked(call) for call in self.calls], [[SORTED], [LISTED]])
        for call, name, other in zip(self.calls, ("north", "south"), ("south", "north")):
            patch = json.loads(call["stdin"])["patch"]
            self.assertIn(f"+++ b/{name}.py", patch)
            self.assertNotIn(f"+++ b/{other}.py", patch)
            self.assertLessEqual(len(patch.encode("utf-8")), LIMIT)
        self.assertEqual((self.landed[NORTH], self.landed[SOUTH]), ("fulfilled", "fulfilled"))
        self.assertEqual(self.landed[ONE], "open")  # as the other step past the limit is still to be settled

    def test_a_step_not_held_gives_way_to_none(self):
        self.assertNotIn("split", self.whole["proposal"])
        self.assertIn(KEEPS, self.whole["leaves"])  # left out as any row of a plan laid out again

    def test_the_picker_asks_to_accept_it_without_a_review_and_it_reads_as_not_reviewed(self):
        asks = [(item["words"], item["ask"]) for item in self.accept["proposal"]["items"] if "ask" in item]
        self.assertEqual(asks, [(NAMES, words.ACCEPT_ASK)])
        self.assertEqual(self.answer["said"], f"{words.ANSWERED}\n  1  {NAMES} · accepted without a review")
        self.assertEqual((self.accepted[NAMES], self.accepted[TWO]), ("unreviewed", "unreviewed"))
        # with that step's code past what a review reads, nobody can say of the other task that all its plan did it
        self.assertEqual((self.waits, self.finished, self.at_last[ONE]), (set(), set(), "unreviewed"))
        self.assertEqual(self.asks, [(ONE, words.ACCEPT_ASK)])
        self.assertEqual(self.settled, {plan_of(self.scene, NAMES)})
        for said in (NAMES, TWO):
            self.assertIn(words.STATE_NOT_REVIEWED, line_of(self.status, said))
        # changed after it was accepted, it stays as the person took it
        self.assertEqual((self.at_last[NAMES], self.count), ("unreviewed", 2))
        self.assertNotIn("decision", self.later_out)
        self.assertNotIn(words.STATE_OPEN_AGAIN, self.later)

    def test_the_rules_for_a_plan_name_the_limit_beforehand(self):
        # in a field of the tool, which the host hands the model whole
        self.assertRegex(FIELDS["order"], rf"{LIMIT_KB}\b[^.]*several steps$")


if __name__ == "__main__":
    unittest.main()
