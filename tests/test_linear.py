"""The two F-06 paths return what they did, and their work grows with the rows, never with their square."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import sys
import unittest

from frameloop import claims, ledger
from frameloop import piece as piece_mod


def item(ident, rests=(), declared=False):
    return {
        "id": ident,
        "rests": [{"kind": "item", "id": each} for each in rests],
        "role": "commitment" if declared else "implementation",
        "provenance": "declared" if declared else "proposed",
    }


def graphs():
    return {
        "chain": [item("A", ["B"]), item("B", ["C"]), item("C", declared=True)],
        "tree": [
            item("A", ["B", "C"]),
            item("B", ["D"]),
            item("C", ["E"]),
            item("D", declared=True),
            item("E", declared=True),
        ],
        "diamond": [
            item("A", ["B", "C"]),
            item("B", ["D"]),
            item("C", ["D"]),
            item("D", declared=True),
        ],
        "nothing": [item("A", ["MISSING"])],
        "loop": [item("A", ["A"])],
        "cycle": [item("A", ["B"]), item("B", ["C"], declared=True), item("C", ["A"])],
        "woven cycle": [
            item("A", ["D", "C"]),
            item("B", ["E", "C"]),
            item("C", ["E", "E"], declared=True),
            item("D", ["E", "B"]),
            item("E", ["D"], declared=True),
        ],
    }


def roots_reference(by_id, ident):
    found, seen, queue = [], set(), [ident]
    while queue:
        at = queue.pop(0)
        if at in seen:
            continue
        seen.add(at)
        if ledger.declared(by_id[at]):
            found.append(at)
        queue += [ref["id"] for ref in by_id[at]["rests"] if ref["kind"] == "item"]
    return found


def acyclic_reference(items, where):
    by_id = {item["id"]: item for item in items}
    for n, item in enumerate(items):
        seen, queue = set(), [ref["id"] for ref in item["rests"] if ref["kind"] == "item"]
        while queue:
            ident = queue.pop()
            claims.need(ident != item["id"], f"{where}.items[{n}].rests", "cycle", item["id"])
            if ident not in seen:
                seen.add(ident)
                queue += [ref["id"] for ref in by_id[ident]["rests"] if ref["kind"] == "item"]


def above_parts_reference(frame, claim):
    ident = (claim.get("ledger") or {}).get("id")
    return [
        each["words"]
        for each in frame["claims"]
        if each["narrows"] is None
        and each["owner"] == "work"
        and any(ref.get("id") == ident for ref in ((each.get("ledger") or {}).get("rests") or []))
    ]


def numbered_reference(tree):
    frame = tree.frames.get("")
    if frame is None:
        return [], {}
    above = [claim for claim in frame["claims"] if claim["owner"] == "parts" and claim["narrows"] is None]
    rests = {n: set(above_parts_reference(frame, claim)) for n, claim in enumerate(above, 1)}
    order = [claim["words"] for claim in frame["claims"]]
    pieces = sorted(piece_mod.of(tree).values(), key=lambda each: order.index(each["words"]))
    keeps = {each["words"]: [n for n in rests if each["words"] in rests[n]] for each in pieces}
    extras = [each["words"] for each in pieces if not keeps[each["words"]]]
    return [
        *((n, False, claim["words"]) for n, claim in enumerate(above, 1)),
        *((n, True, said) for n, said in enumerate(extras, len(above) + 1)),
    ], {said: numbers for said, numbers in keeps.items() if numbers}


def outcome(run, *args):
    try:
        return "return", run(*args)
    except claims.Unformed as error:
        return "unformed", error.where, error.expect, error.value, error.names
    except Exception as error:  # a dangling id is a KeyError today, and stays one
        return "raise", type(error), error.args


def task(said, ident, rests=()):
    return {
        "words": said,
        "narrows": None,
        "owner": "parts",
        "ledger": {"id": ident, "rests": [{"kind": "item", "id": each} for each in rests]},
    }


def work(said, rests=()):
    return {
        "words": said,
        "narrows": None,
        "owner": "work",
        "ledger": {"rests": [{"kind": "item", "id": each} for each in rests]},
    }


def numbered_trees():
    return [
        [task("Task A is kept.", "A"), task("Task B is kept.", "B"), work("Piece A is done.", ["A"])],
        [
            task("Task A is kept.", "A"),
            task("Task B is kept.", "B"),
            work("Piece A is done.", ["A", "B"]),
            work("Piece B is done.", ["B"]),
            work("Piece missing is done.", ["MISSING"]),
        ],
        [task("Task A is kept.", "A", ["B"]), task("Task B is kept.", "B", ["A"]), work("Piece A is done.", ["A"])],
        [
            {"words": "Task without an id is kept.", "narrows": None, "owner": "parts"},
            {
                "words": "Piece outside is done.",
                "narrows": None,
                "owner": "work",
                "ledger": {"rests": [{"kind": "external", "words": "Outside."}]},
            },
        ],
        [
            task("Task A is kept.", "A"),
            task("Task A is kept again.", "A"),
            work("Piece A is done.", ["A"]),
            {**work("A row put with Piece A.", ["A"]), "narrows": {"words": "Piece A is done."}},
        ],
    ]


class ReferenceTests(unittest.TestCase):
    def test_roots_keep_their_order_and_their_end_at_a_dangling_id_or_a_cycle(self):
        for name, items in graphs().items():
            with self.subTest(graph=name):
                by_id = {each["id"]: each for each in items}
                known = {}
                for ident in [*by_id, "MISSING"]:
                    expected = outcome(roots_reference, by_id, ident)
                    self.assertEqual(expected, outcome(ledger._roots, by_id, ident))
                    self.assertEqual(expected, outcome(ledger._roots, by_id, ident, known))

    def test_acyclic_names_the_same_first_item(self):
        for name, items in graphs().items():
            with self.subTest(graph=name):
                self.assertEqual(outcome(acyclic_reference, items, "ledger"), outcome(ledger._acyclic, items, "ledger"))
        broken = [{"id": "A"}]
        self.assertEqual(outcome(acyclic_reference, broken, "ledger"), outcome(ledger._acyclic, broken, "ledger"))
        duplicate = [item("A", ["A"]), item("A", ["B"])]
        self.assertEqual(outcome(acyclic_reference, duplicate, "ledger"), outcome(ledger._acyclic, duplicate, "ledger"))

    def test_numbered_keeps_its_rows_and_counts(self):
        for rows in numbered_trees():
            tree = claims.Tree(frames={"": {"claims": rows, "holds": []}})
            self.assertEqual(numbered_reference(tree), piece_mod.numbered(tree))

    def test_numbered_keeps_its_end_on_a_piece_outside_the_root(self):
        tree = claims.Tree(
            frames={
                "": {"claims": [work("Piece at the root is done.")], "holds": []},
                "deep": {"claims": [work("Piece away from the root is done.")], "holds": []},
            }
        )
        self.assertEqual(outcome(numbered_reference, tree), outcome(piece_mod.numbered, tree))


def within(frame, names):
    seen = False
    while frame is not None:
        seen = seen or frame.f_code.co_name in names
        frame = frame.f_back
    return seen


def events(names, path, run):
    count = 0

    def trace(frame, event, arg):
        nonlocal count
        if event == "line" and path in frame.f_code.co_filename and within(frame, names):
            count += 1
        return trace

    held = (
        sys.gettrace()
    )  # coverage's own, under scripts/coverage.sh: put back, or every test after this goes unmeasured
    sys.settrace(trace)
    try:
        run()
    finally:
        sys.settrace(held)
    return count


def chain_draft(n):
    asked = "Work the chain. The chain is complete."  # its one declared commitment in the request's words
    items = []
    for i in range(n - 1):
        words = f"Chain link {i:03d} holds."
        items.append(
            {
                "id": f"I{i}",
                "words": words,
                "layer": "implementation",
                "role": "implementation",
                "provenance": "proposed",
                "status": "proposed",
                "rests": [{"kind": "item", "id": f"I{i + 1}"}],
                "check": {"how": "seen", "words": words},
                "opening": False,
            }
        )
    items.append(
        {
            "id": f"I{n - 1}",
            "words": "The chain is complete.",
            "layer": "user_posture",
            "role": "commitment",
            "provenance": "declared",
            "status": "established",
            "rests": [],
            "check": None,
            "opening": False,
        }
    )
    return {
        "title": "Chain",
        "items": items,
        "order": [{"words": "The chain is carried.", "carries": [f"I{i}" for i in range(n - 1)]}],
        "reason": None,
        "asked": asked,
        "laid": ledger.laid_of(asked),
    }


def proposal_events(n):
    draft = chain_draft(n)
    self_check = ledger.form_faults({key: draft[key] for key in ledger.KEYS})
    if self_check:
        raise AssertionError(self_check[0])
    return events({"_roots", "_acyclic"}, "/frameloop/ledger.py", lambda: ledger.proposal_of(draft))


def status_tree(n):
    rows = []
    for i in range(n):
        rows.append(task(f"Task {i:04d} is kept.", f"T{i}"))
        rows.append(work(f"Piece {i:04d} is done.", [f"T{i}"]))
    return claims.Tree(frames={"": {"claims": rows, "holds": []}})


def status_events(n):
    tree = status_tree(n)
    return events({"numbered", "above_parts"}, "/frameloop/", lambda: piece_mod.numbered(tree))


class LinearTests(unittest.TestCase):
    def test_counting_lines_puts_back_the_tracer_it_found(self):
        """scripts/coverage.sh measures the suite in one process by its tracer: one cleared here left every test after
        this file unmeasured, so coverage told their lines missing."""
        before = sys.gettrace()

        def found(frame, event, arg):
            return found

        sys.settrace(found)
        try:
            events(set(), "nowhere", lambda: None)
            self.assertIs(sys.gettrace(), found)
        finally:
            sys.settrace(before)

    def test_a_proposals_roots_and_cycle_check_work_grows_at_most_linearly(self):
        counts = [proposal_events(n) for n in (100, 200, 400)]
        print("PROPOSAL_LINE_EVENTS", counts)
        for small, large in zip(counts, counts[1:]):
            self.assertLessEqual(large, small * 3)

    def test_status_numbering_work_grows_at_most_linearly(self):
        counts = [status_events(n) for n in (100, 200, 400)]
        print("STATUS_LINE_EVENTS", counts)
        for small, large in zip(counts, counts[1:]):
            self.assertLessEqual(large, small * 3)


if __name__ == "__main__":
    unittest.main()
