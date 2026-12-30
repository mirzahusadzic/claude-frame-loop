"""A change of approved work is sorted on what was approved and on what the person sent since, apart, before the changed
plan can reach the picker: whatever was sent first, whichever plan was approved in between."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import hashlib
import json
import unittest
from pathlib import Path

from scene import Scene, declared, entry, lay, on_item

from frameloop import claims, words

SEARCH, SORT = "Search titles and message bodies.", "Sort messages by date."
NEW, THANKS, DRAFTS = "Exclude archived messages.", "Thanks!", "Also search drafts."
FINDS, LISTED = "Search finds a word in titles and bodies.", "Messages are listed by date."
PRINT, PRINTED = "Print a conversation.", "A conversation is printed."
LEFT_OUT, SAME = "Search leaves archived messages out.", "The list is drawn once."
LISTS = "\n\nLay everything you propose or find on these."


def rows(n, task, work, same=False):
    more = [entry(f"S{n}", SAME, rests=[on_item(f"T{n}")])] if same else []
    return [declared(f"T{n}", task), entry(f"W{n}", work, rests=[on_item(f"T{n}")]), *more]


def matrix(n, task, work, step, same=False):
    return {**lay(rows(n, task, work, same), [(step, [f"W{n}", *([f"S{n}"] if same else [])])]), "title": step}


def changed(work="The query reads each title and body once.", about=FINDS, more=()):
    held = matrix(1, FINDS, work, "Search looks in both")
    items = held["items"] + rows(3, LEFT_OUT, "The query skips archived messages.")
    order = held["order"] + [{"words": "Search skips the archive", "carries": ["W3"]}]
    return {**held, "items": items, "order": order, "reason": {"words": "The request changed.", "about": about}}


class Asked(unittest.TestCase):
    def setUp(self):
        self.scene, self.given, self.asked = Scene(self), [], []
        self.since = {"n": 0, "sent": [], "approved": {}}  # as the band keeps what they sent in this session

    def says(self, text, on=""):
        self.scene.sent(text, again=True)
        self.since["n"] += 1
        self.since["sent"].append({"said": text, "on": on, "n": self.since["n"]})
        self.asked += [] if on else [text]

    def sends(self, held):
        request = "\n".join(self.asked)
        said = self.scene.by_hand(
            "propose", str(self.scene.drafted({**held, "asked": request, "laid": self.given, "since": self.since}))
        )[1]
        self.given += [said["laid"]] if said.get("laid") else []
        return said

    def kept(self, said) -> dict:
        self.assertIsNotNone(said.get("id"), said)
        return json.loads(Path(said["path"]).read_text("utf-8"))

    def brief(self, said) -> str:
        self.assertIn("lay", said, said)
        return said["lay"].split(LISTS)[0]

    def approves(self, said):
        held = self.kept(said)
        ticks = ",".join(str(n) for n in range(len(held["items"]) + len(held["holds"])))
        self.assertEqual(self.scene.approving(said["id"], "--ticked", ticks)[0], 0)
        if held["kind"] == "piece":
            shown = hashlib.sha256(Path(said["path"]).read_bytes()).hexdigest()
            self.since["approved"][held.get("plan") or shown] = self.since["n"]
        self.asked = []

    def one(self, same=False):
        self.says(SEARCH)
        self.sends({"title": "Search"})
        self.approves(self.sends(matrix(1, FINDS, "The query matches title and body.", "Search looks in both", same)))

    def two(self, same=False):
        self.one(same)
        self.then(SORT, LISTED, same)

    def then(self, text, task, same=False):
        self.says(text)
        self.sends({"title": "Another"})
        self.approves(self.sends(matrix(2, task, "The other work is done.", "The other work is there", same)))

    def parts(self, said) -> list:
        """The approved tasks, the request they were approved under, and what was sent before another plan and since."""
        tasks, asked, sent = said.split("\n\n")
        before, since = sent.split("\nBefore another plan was approved")[1].split("\nSince the newest approval:\n")
        return [tasks.split("\n")[1:], asked.split("\n")[1:], before.split("\n")[1:], since.split("\n")]


class ShownTests(Asked):
    def test_a_whole_matrix_sent_first_meets_what_was_approved_and_what_was_sent_since(self):
        self.one()
        self.says(NEW)
        said = self.parts(self.brief(self.sends(changed())))
        self.assertEqual(said, [[f"- {FINDS}"], [SEARCH], ["none"], [NEW]])
        self.assertEqual(self.kept(self.sends(changed()))["ledger"]["asked"], SEARCH)

    def test_a_title_alone_shows_the_new_words_alone_and_counts_for_no_change(self):
        self.one()
        self.says(NEW)
        self.assertEqual(self.brief(self.sends({"title": "Archive"})), NEW)
        said = self.brief(self.sends(changed()))
        self.assertIn(NEW, said)
        self.assertIn(SEARCH, said)


class BetweenTests(Asked):
    def test_of_two_open_plans_the_one_named_is_shown_and_nothing_of_the_other(self):
        self.one()
        self.says(NEW)
        early = self.parts(self.brief(self.sends({"title": "Archive", "change": FINDS})))
        self.assertEqual(early, [[f"- {FINDS}"], [SEARCH], ["none"], [NEW]])
        self.then(PRINT, PRINTED)  # another plan is approved before that change was proposed
        title = self.sends({"title": "Archive"})
        self.assertNotIn("lay", title)  # a third plan is refused as before
        self.assertIn("2 plans are open", title["said"])
        self.assertIn("`change`", title["said"])
        again = self.sends(changed())  # the sieve it had before that approval counts no more
        self.assertNotIn("finish or close", json.dumps(again, ensure_ascii=False))
        self.assertEqual(self.parts(self.brief(again)), [[f"- {FINDS}"], [SEARCH], [NEW, PRINT], ["none"]])
        self.assertNotIn(PRINTED, self.brief(again))
        self.assertEqual(self.kept(self.sends(changed()))["ledger"]["asked"], SEARCH)


class ApartTests(Asked):
    def test_a_second_change_is_sorted_from_the_tasks_as_the_first_left_them(self):
        self.one()
        self.says(NEW)
        self.sends({"title": "Archive", "change": FINDS})
        self.approves(self.sends(changed()))
        self.says(THANKS)
        self.says(DRAFTS)
        said = self.parts(self.brief(self.sends(changed("The query reads drafts too."))))
        self.assertEqual(said, [[f"- {FINDS}", f"- {LEFT_OUT}"], [SEARCH], ["none"], [THANKS, DRAFTS]])


class KeptTests(Asked):
    def test_the_plan_named_beside_a_title_alone_brings_both_before_any_matrix(self):
        self.one()
        self.says(NEW)
        said = self.brief(self.sends({"title": "Archive", "change": FINDS}))
        for each in (NEW, SEARCH, FINDS):
            self.assertIn(each, said)
        self.kept(self.sends(changed()))

    def test_a_message_sent_after_the_sieve_brings_it_again(self):
        self.one()
        self.says(NEW)
        self.sends(changed())
        self.says(DRAFTS)
        self.assertIn(DRAFTS, self.brief(self.sends(changed())))
        self.kept(self.sends(changed()))

    def test_a_change_typed_to_it_in_the_picker_needs_no_call_more(self):
        self.one()
        self.says(NEW)
        self.sends(changed())
        said = self.sends(changed())
        shown = self.scene.by_hand("show", said["id"])[1]
        self.assertIn(NEW, shown["sieve"])
        self.says("Skip them in the count too.", on=shown["proposal"]["plan"])
        self.kept(self.sends(changed("The query reads titles first.")))

    def test_a_mismatch_with_nothing_sent_since_needs_no_call_more(self):
        self.one()
        self.kept(self.sends(changed()))

    def test_a_request_no_longer_kept_is_never_another_plans(self):
        self.two()
        self.says(NEW)
        (self.scene.where / "proposals" / "1.json").unlink()
        said = self.brief(self.sends(changed()))
        self.assertEqual(self.parts(said), [[f"- {FINDS}"], ["none"], [SORT], [NEW]])
        self.assertEqual(self.kept(self.sends(changed()))["ledger"]["asked"], "")

    def test_words_that_two_plans_hold_go_back_before_any_sieve(self):
        self.two(same=True)
        self.says(NEW)
        self.given = []
        said = self.sends(changed(about=SAME))
        self.assertNotIn("lay", said)
        self.assertTrue(said["faults"])

    def test_a_plan_named_in_change_is_never_closed_by_a_reason_beside_it(self):
        self.one()
        self.says(NEW)
        why = {"words": "Leave archived ones out.", "about": FINDS}
        self.assertIn(NEW, self.brief(self.sends({"title": "Archive", "change": FINDS, "reason": why})))

    def test_a_name_in_change_that_no_one_plan_has_goes_back_with_what_it_must_be(self):
        self.two(same=True)
        for name, must in (("Nothing like it.", "change"), (SAME, "unique")):
            said = self.sends({"title": "Archive", "change": name})
            fault = words.unformed(claims.Unformed("change", must, name))
            self.assertEqual((said["id"], said["faults"], "lay" in said), (None, [fault], False))

    def test_a_matrix_with_change_and_no_reason_is_never_read_as_new_work(self):
        self.one()
        self.says(NEW)
        said = self.sends({**changed(), "change": FINDS, "reason": None})
        self.assertEqual((said["id"], "lay" in said), (None, False))
        self.assertIn("`reason`", said["faults"][0])

    def test_an_empty_change_is_none(self):
        self.one()
        self.says(NEW)
        self.assertEqual(self.brief(self.sends({"title": "Archive", "change": ""})), NEW)

    def test_a_close_stays_a_close_whatever_was_sent_since(self):
        self.one()
        self.says(NEW)
        close = {"title": "Close", "reason": {"words": "No longer wanted.", "about": FINDS}}
        self.assertEqual(self.kept(self.sends(close))["kind"], "close")

    def test_a_new_plan_answers_the_new_words_alone(self):
        self.one()
        self.says(NEW)
        self.sends({"title": "Archive"})
        held = matrix(3, LEFT_OUT, "The query skips archived messages.", "Search skips the archive")
        self.assertEqual(self.kept(self.sends(held))["ledger"]["asked"], NEW)

    def test_the_other_way_round_what_was_meant_for_the_first_plan_is_no_task_of_the_second(self):
        self.one()
        self.says(NEW)
        self.then(PRINT, PRINTED)
        why = {"words": "The request changed.", "about": PRINTED}
        said = self.parts(self.brief(self.sends({"title": "Print", "change": PRINTED, "reason": why})))
        self.assertEqual(said, [[f"- {PRINTED}"], [NEW, PRINT], ["none"], ["none"]])

    def test_messages_no_longer_held_are_counted_never_passed_over(self):
        self.one()
        self.says(NEW)
        self.says(THANKS)
        self.since["sent"] = self.since["sent"][-1:]
        said = self.parts(self.brief(self.sends(changed())))
        self.assertEqual(said[2:], [["(1 earlier line left out)"], [THANKS]])

    def test_a_close_approved_in_between_leaves_the_message_standing(self):
        self.two()
        self.says(NEW)
        self.approves(self.sends({"title": "Close", "reason": {"words": "No longer wanted.", "about": LISTED}}))
        self.assertEqual(self.parts(self.brief(self.sends(changed())))[2:], [[SORT], [NEW]])


if __name__ == "__main__":
    unittest.main()
