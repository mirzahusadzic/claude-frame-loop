"""Two windows of one project each keep a plan, and neither knows the ids of the other's. The one approved second finds
its own taken: it is built again with free ids and nothing else of it moved, shown again, and builds at its own OK."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import io
import json
import re
import unittest
from unittest import mock

from scene import Scene, by_command, by_paths, declared, entry, lay, on_item

from frameloop import __main__ as command
from frameloop import approval, claims, ledger, machine, proposal, words

ORDER, COUNT, FIND, LATER = (
    "Notes are listed in the order they came.",
    "The list says how many notes there are.",
    "Notes can be searched.",
    "Notes can be printed.",
)
ROW, STEP = "A word gives each note that holds it.", "The search reads each note"


def plan(title, task, row, step, check=None, more=(), **given):
    """A plan of one task and one row, its ids those every plan begins with."""
    items = [declared("T1", task), entry("W1", row, *([check] if check else []), rests=[on_item("T1")]), *more]
    return lay(items, [(step, ["W1", *(each["id"] for each in more if each["id"].startswith("W"))])], title, **given)


def count():
    return plan("Count", COUNT, "The count follows each note.", "The list counts its notes")


def find(more=(), **given):
    return plan("Find", FIND, ROW, STEP, more=more, **given)


def order():
    return plan("Order", ORDER, "The list sorts by time.", "The list sorts its notes", by_command("Run it.", "true"))


def named(held) -> str:
    """All a plan holds but its number, each id that was made free read as it was."""
    text = json.dumps({key: value for key, value in held.items() if key != "id"}, ensure_ascii=False, sort_keys=True)
    return re.sub(r'"([A-Z][0-9]+)\.[0-9]+"', r'"\1"', text)


class SameIdsTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(self)

    def keep(self, window, draft) -> tuple[str, str]:
        """A plan kept in one window, which names no plan of another's as waiting; its number and the digest the picker
        shows it by."""
        self.scene.session = f"window-{window}"
        said = self.scene.propose(draft, current=draft["reason"] is None)
        self.assertIsNotNone(said["id"], said)
        return said["id"], self.scene.by_hand("show", said["id"])[1]["shown"]

    def held(self, ident) -> dict:
        return proposal.read(self.scene.where, ident)[0]

    def ids(self, ident) -> list:
        return [item["id"] for item in self.held(ident)["ledger"]["items"]]

    def ok(self, kept) -> tuple[int, dict]:
        """OK pressed on a plan as its window shows it."""
        every = ",".join(map(str, range(len(self.held(kept[0])["items"]))))
        return self.scene.by_hand("approve", kept[0], "--ticked", every, "--shown", kept[1])

    def built(self, kept) -> None:
        code, said = self.ok(kept)
        self.assertEqual(code, 0, said)

    def stands(self) -> tuple:
        files = [path.read_bytes() for path in claims.frame_files(self.scene.project)]
        return files, approval.approved(self.scene.where)

    def shown_again(self, kept) -> tuple[str, str]:
        """OK on a plan an id of which is taken: nothing is written, and the same plan comes back with free ids."""
        before = self.stands()
        code, said = self.ok(kept)
        self.assertEqual((code, said.get("faults"), said.get("why")), (1, [], words.FRAME_MOVED), said)
        self.assertNotEqual(said["id"], kept[0])
        self.assertEqual(self.stands(), before)  # to the byte
        self.assertEqual(named(self.held(said["id"])), named(self.held(kept[0])))  # nothing else of it moved
        return said["id"], self.scene.by_hand("show", said["id"])[1]["shown"]

    def test_the_second_plan_is_shown_again_with_free_ids_and_builds_at_its_own_ok(self):
        a, b = self.keep("a", count()), self.keep("b", find())
        self.built(a)
        again = self.shown_again(b)
        self.assertEqual(self.ids(again[0]), ["T1.2", "W1.2"])
        self.assertEqual(self.ok((again[0], b[1]))[1]["said"], words.changed_since_shown(again[0]))  # its own OK alone
        self.built(again)
        tasks = [row["words"] for row in self.scene.framed()["claims"] if row["owner"] == "parts"]
        self.assertEqual(tasks, [COUNT, FIND])

    def test_a_plan_read_again_after_the_other_was_approved_has_free_ids_before_its_ok(self):
        a, b = self.keep("a", count()), self.keep("b", find())
        self.built(a)
        code, said = self.scene.by_hand("show", b[0])
        self.assertEqual((code, self.ids(said["proposal"]["id"])), (0, ["T1.2", "W1.2"]))
        self.assertIn(FIND, said["sieve"])  # its request goes with it, though the other's OK began a new one
        self.assertEqual(self.scene.by_hand("show", b[0])[1], said)  # once: no second one is made of it
        self.assertEqual(self.shown_again(b)[0], said["proposal"]["id"])
        self.built((said["proposal"]["id"], said["shown"]))

    def test_ids_made_free_beside_an_open_plan_are_made_free_again(self):
        self.built(self.keep("a", order()))
        a, b = self.keep("a", count()), self.keep("b", find())
        self.assertEqual(self.ids(a[0]), self.ids(b[0]))
        self.built(a)
        code, said = self.scene.by_hand("show", b[0])  # held back, as two plans are open: its ids are free by then
        self.assertEqual((code, self.ids(said["proposal"]["id"])), (0, ["T1.2.2", "W1.2.2"]))
        self.assertTrue(said["full"])
        self.assertEqual(self.ok((said["proposal"]["id"], said["shown"]))[1]["said"].count("plans are open"), 1)
        self.built(self.keep("a", {**lay([], []), "reason": {"words": "Not wanted.", "about": ORDER}}))
        self.built((said["proposal"]["id"], said["shown"]))

    def test_the_ids_of_a_finished_plan_are_free_as_they_are(self):
        a, b = self.keep("a", count()), self.keep("b", find())
        self.built(a)
        self.built(self.keep("a", {**lay([], []), "reason": {"words": "Not wanted.", "about": COUNT}}))
        self.assertEqual(self.scene.by_hand("show", b[0])[1]["proposal"]["id"], b[0])
        self.built(b)

    def test_all_a_plan_holds_keeps_its_place_and_its_words(self):
        """A rule, a command, a risk, a question, what was found, and a task left for later with no work under it."""
        more = (
            entry("W2", "The search tests pass.", by_command("Run them.", "true"), rests=[on_item("T1")]),
            entry("W3", "Short words are found too.", {"how": "person", "words": "Is a short word one letter?"}),
            entry("W4", "A long word may be slow.", None, role="unknown", status="unknown", rests=[on_item("T1")]),
            entry("R1", "The notes stay as they are.", by_paths("The notes stay as they are.", ["notes.txt"])),
            entry("F1", "Notes lie in one file.", None, provenance="source_supported", status="observed"),
            declared("T2", LATER),
        )
        a, b = (
            self.keep("a", plan("Count", COUNT, "It counts.", "The list counts", more=more[:1])),
            self.keep("b", find(more=more)),
        )
        self.assertIn("T2", ledger.left(self.held(b[0])["found"]))
        self.built(a)
        again = self.shown_again(b)
        renamed = self.ids(again[0])
        self.assertEqual({"T1.2", "W1.2", "W2.2"} & set(renamed), {"T1.2", "W1.2", "W2.2"})
        self.assertEqual({"W3", "W4", "R1", "F1", "T2"} & set(renamed), {"W3", "W4", "R1", "F1", "T2"})  # none taken
        for asked in ("leaves", "settled", "ticked"):
            self.assertEqual(*(self.scene.by_hand("show", each[0])[1][asked] for each in (b, again)))
        self.built(again)

    def test_a_task_left_for_later_whose_id_was_taken_stays_among_what_was_found(self):
        self.scene.session = "window-a"
        first = count()
        first["items"][0]["id"] = "T2"
        first["items"][1]["rests"] = [on_item("T2")]
        a, b = self.keep("a", first), self.keep("b", find(more=(declared("T2", LATER),)))
        self.built(a)
        again = self.shown_again(b)
        self.assertEqual(ledger.left(self.held(again[0])["found"]), ["T2.2"])
        self.built(again)
        self.assertNotIn(LATER, [row["words"] for row in self.scene.framed()["claims"]])

    def test_a_plan_laid_out_again_gives_up_the_id_of_its_new_row_alone(self):
        self.built(self.keep("a", order()))
        wider = plan(
            "Order",
            ORDER,
            "The list sorts by time.",
            "The list sorts its notes",
            by_command("Run it.", "true"),
            more=(entry("W2", "Notes of one minute keep their order.", rests=[on_item("T1")]),),
            reason={"words": "Two notes may come in one minute.", "about": ORDER},
        )
        b = self.keep("b", wider)
        other = count()
        other["items"][1]["id"], other["order"][0]["carries"] = "W2", ["W2"]
        self.built(self.keep("a", other))
        again = self.shown_again(b)
        self.assertEqual(self.ids(again[0]), ["T1", "W1", "W2.2"])  # its own plan's stay its own
        self.assertEqual(self.held(again[0])["plan"], self.held(b[0])["plan"])
        self.built(again)
        self.assertEqual(len(claims.plans(self.scene.framed())), 2)

    def test_a_free_id_is_none_its_own_plan_gives_to_a_task_left_as_it_is(self):
        """The first free name of the new row stands in its own plan already, at work the reason says nothing of."""
        row, step, more = "The list sorts by time.", "The list sorts its notes", declared("T2", LATER)
        printed = entry("W2.2", "Each note is printed whole.", rests=[on_item("T2")])
        self.built(self.keep("a", plan("Order", ORDER, row, step, more=(more, printed))))
        late = entry("W2", "Notes of one minute keep their order.", rests=[on_item("T1")])
        about = {"words": "Two notes may come in one minute.", "about": ORDER}
        b = self.keep("b", plan("Order", ORDER, row, step, more=(late,), reason=about))
        other = count()
        other["items"][1]["id"], other["order"][0]["carries"] = "W2", ["W2"]
        self.built(self.keep("a", other))
        again = self.shown_again(b)
        self.assertEqual(self.ids(again[0]), ["T1", "W1", "W2.3"])
        self.built(again)
        self.assertIn("Each note is printed whole.", json.dumps(self.scene.framed()["claims"]))

    def test_a_task_in_the_words_of_one_approved_since_is_refused_with_them(self):
        a, b = self.keep("a", count()), self.keep("b", plan("Count too", COUNT, ROW, STEP))
        self.built(a)
        before = self.stands()
        code, said = self.ok(b)
        self.assertEqual((code, said.get("written")), (1, []), said)
        self.assertIn(COUNT, said["said"])
        self.assertEqual(self.scene.by_hand("show", b[0])[1]["proposal"]["id"], b[0])  # no free id would let it in
        self.assertEqual(self.stands(), before)

    def test_what_changed_since_the_first_was_shown_counts_for_the_one_built_again(self):
        a, b = self.keep("a", count()), self.keep("b", find())
        self.built(a)
        self.scene.write("search.py", "found = []\n")
        again = self.scene.by_hand("show", b[0])[1]["proposal"]["id"]
        trees = {row["id"]: row["tree"] for row in machine.logged(self.scene.where) if row.get("event") == "proposal"}
        self.assertNotEqual(again, b[0])
        self.assertEqual(trees[again], trees[b[0]])

    def test_a_frame_that_moved_once_more_as_it_was_built_again_is_told_as_moved(self):
        a, b = self.keep("a", count()), self.keep("b", find())
        self.built(a)
        before, out, kept = self.stands(), io.StringIO(), self.held(b[0])
        with (
            mock.patch.object(command, "_project", return_value=(self.scene.project, None)),
            mock.patch.object(command, "_out", return_value=None),
            mock.patch.object(
                proposal, "freed", side_effect=[kept, None]
            ),  # free ids as it wrote, and none right after
            mock.patch.object(command.sys, "stdout", out),
        ):
            self.assertEqual(command.approve(b[0], [0, 1], b[1]), 1)
        self.assertEqual(json.loads(out.getvalue()), {"written": [], "approved": 0, "said": words.FRAME_MOVED})
        self.assertEqual(self.stands(), before)


if __name__ == "__main__":
    unittest.main()
