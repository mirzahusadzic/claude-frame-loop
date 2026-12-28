"""What a draft of a plan is mended of before its form is read. Each test sends a draft the form refuses as it was sent,
and holds the draft that comes back to be in its form, each mend to be told in one line, the row and what it is now,
and a second look at it to find nothing more to mend."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scene import Scene, by_command, by_paths, declared, entry, lay, on_item

from frameloop import __main__ as command
from frameloop import claims, ledger, mends, proposal, steps, words

T = "Notes keep the order they came in."
S = "The list shows the oldest note first."
C = "The order tests pass."
P = "The list is kept in order."
Q = "The page shows the list."
NEW = "The list shows each note once."


THEIRS = dict(zip(ledger.LISTS, ("user_posture", "commitment", "declared", "established")))
WORK = dict(zip(ledger.LISTS, ("implementation", "implementation", "proposed", "proposed")))


def draft(change=None) -> dict:
    """A plan of one task, a row seen in the work and a command, in one step; `change` makes the mistake in it."""
    held = lay(
        [
            declared("T1", T),
            entry("S1", S, rests=[on_item("T1")]),
            entry("C1", C, by_command(C, "true"), [on_item("T1")]),
        ],
        [(P, ["S1", "C1"])],
    )
    if change is not None:
        change(held)
    return held


def refused(held: dict) -> list:
    """What the form refuses of a draft, set out in full, and of the plan it builds."""
    full = ledger.expanded(held, None)
    return ledger.draft_faults(full) or proposal.faults(ledger.proposal_of(full))


class MendTests(unittest.TestCase):
    """The road every test of a mend goes: refused as sent, in its form once mended, told, and mended once."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)
        (self.project / "notes.py").write_text("one\ntwo\nthree", "utf-8")

    def mended(self, change, *told, held=None, taken=False) -> dict:
        """The draft as it comes back, where the lines told of it are `told`, each (row, what, slots). As it was sent
        the form refuses it, or with `taken` takes it, and what was wrong with it went untold."""
        sent = draft(change)
        self.assertEqual(refused(sent) == [], taken, refused(sent))
        before = json.dumps(sent)
        out, lines = mends.mended(self.project, sent, held)
        self.assertEqual(lines, [words.mended(said, what, **slots) for said, what, slots in told])
        self.assertEqual(json.dumps(sent), before)  # the draft it was given is left alone
        self.assertEqual(refused(out), [])
        self.assertEqual(mends.mended(self.project, out, held), (out, []))
        return out

    def row(self, held: dict, said: str) -> dict:
        return next(item for item in held["items"] if item["words"] == said)


class ToldTests(MendTests):
    def sound(self) -> dict:
        """Drafts in their form, by what each has that a mend could touch."""
        risk = entry("U1", "A large list may be slow.", None, role="unknown", provenance="unverified", status="unknown")
        found = entry(
            "F1", "The list is one file.", None, role="evidence", provenance="source_supported", status="observed"
        )
        lines = {"kind": "lines", "path": "notes.py", "from": 1, "to": 3}
        fits = {"how": "contract", "words": "They fit.", "command": "true", "provider": P, "dependents": [Q]}

        def with_all(held):
            held["items"] += [risk, found, entry("X1", "The page is left alone.", by_paths("Untouched.", ["page/**"]))]
            held["items"][1]["rests"] += [lines, on_item("F1"), {"kind": "external", "words": "What they said."}]
            held["order"][0]["carries"].append("U1")

        def joined(held):
            held["items"] += [entry("S2", Q, rests=[on_item("S1")]), entry("K1", "They fit.", fits)]
            held["order"].append({"words": Q, "carries": ["S2"]})

        def short(held):
            held["items"] = [
                {"id": "T1", "words": T, **THEIRS},
                {"id": "W1", "words": S, **WORK, "rests": [on_item("T1")], "check": {"how": "seen"}},
            ]
            del held["order"]

        return {"whole": draft(), "with all kinds": draft(with_all), "a contract": draft(joined), "short": draft(short)}

    def test_a_sound_plan_is_left_as_the_agent_sent_it(self):
        for name, held in self.sound().items():
            with self.subTest(name):
                self.assertEqual(refused(held), [])
                out, told = mends.mended(self.project, held)
                self.assertEqual((json.dumps(out), told), (json.dumps(held), []))

    def test_a_mend_is_told_by_its_row_and_what_it_is_now(self):
        scene = Scene(self)

        def turned(held):
            held["items"][0]["rests"] = [on_item("S1")]
            held["items"][1]["rests"] = []

        said = scene.propose(draft(turned))
        line = (
            "frame-loop: propose · mended «Notes keep the order they came in.» · S1 now rests on it, not the other way"
        )
        self.assertEqual(said["said"].split("\n"), [words.proposed(said["id"]), f"{line} round"])
        kept = proposal.read(scene.where, said["id"])[0]
        self.assertEqual(kept["ledger"]["items"], draft()["items"])
        self.assertEqual(scene.propose(draft())["said"], words.proposed("2"))  # nothing told of a sound plan

    def test_work_that_rests_on_its_task_already_keeps_its_one_link(self):
        out = self.mended(lambda d: d["items"][0].update(rests=[on_item("S1")]), (T, "served", {"id": "S1"}))
        self.assertEqual(out, draft())

    def test_nothing_is_mended_as_the_person_approves(self):
        scene = Scene(self)
        name = scene.propose(draft())["id"]
        held, raw = proposal.read(scene.where, name)
        with (
            mock.patch.object(command, "_project", return_value=(scene.project, None)),
            mock.patch.object(mends, "mended", side_effect=AssertionError),
            contextlib.redirect_stdout(io.StringIO()) as said,
        ):
            command.approve(name, list(range(len(held["items"]))), proposal.shown(raw))
        root = claims.load(scene.project).frames[""]
        self.assertEqual([row["words"] for row in root["claims"]], [T, P], said.getvalue())


class WordTests(MendTests):
    def test_words_over_two_lines_become_one(self):
        def broken(held):
            held["title"] = "Notes\nin order"
            held["items"][1].update(words="The list shows\n  the oldest\u200b note first.")
            held["items"][2]["check"]["words"] = "The order\ntests pass."
            held["items"][0]["words"] = "Notes keep the order · they came in."

        dashed = "Notes keep the order - they came in."
        out = self.mended(
            broken, (dashed, "line", {}), (S, "line", {}), (C, "line", {}), ("Notes in order", "title", {})
        )
        self.assertEqual([item["words"] for item in out["items"]], [dashed, S, C])
        self.assertEqual((out["title"], self.row(out, C)["check"]["words"]), ("Notes in order", C))

    def test_a_command_over_two_lines_is_never_joined(self):
        held = draft(lambda d: d["items"][2]["check"].update(command="true\nfalse"))
        out, told = mends.mended(self.project, held)
        self.assertEqual((out, told), (held, []))
        self.assertIn("`ledger.items[2].check.command`", refused(out)[0])

    def test_an_empty_title_takes_the_first_tasks_words(self):
        for sent in ("", " \n", None, 7):
            with self.subTest(repr(sent)):
                self.assertEqual(self.mended(lambda d: d.update(title=sent), (T, "title", {}))["title"], T)  # noqa: B023

        def absent(held):
            del held["title"]
            held["items"][0].update(role="interpretation", provenance="source_supported")  # no task: the first row

        held = draft(absent)
        self.assertEqual(mends.mended(self.project, held)[0]["title"], T)
        close = {"title": "", "items": [], "reason": {"words": "It is done.", "about": ["", P]}}
        self.assertEqual(mends.mended(self.project, close)[0]["title"], P)  # a reason alone, by what it is about
        alone = {"title": "", "items": []}
        self.assertEqual(mends.mended(self.project, alone), (alone, []))

    def test_a_label_in_other_letters_is_read_as_the_one_it_spells(self):
        for sent, told in (
            ({"role": "Implementation", "status": "Proposed"}, "role implementation, status proposed"),
            ({"layer": "user posture"}, "layer user_posture"),
        ):
            with self.subTest(told):
                self.mended(lambda d: d["items"][1].update(sent), (S, "labels", {"labels": told}))  # noqa: B023

        def found(held):
            held["items"].append(entry("F1", Q, None, provenance="source-supported", role="evidence"))

        out = self.mended(found, (Q, "labels", {"labels": "provenance source_supported"}))
        self.assertEqual(self.row(out, Q)["layer"], "implementation")  # one it knows stays as it was sent

    def test_a_label_of_no_list_or_left_out_is_never_made_up(self):
        for label in ledger.LISTS:
            for sent in ("code", None, 7, ["proposed"]):
                with self.subTest(label=label, sent=sent):
                    held = draft(lambda d: d["items"][1].update({label: sent}))  # noqa: B023
                    out, told = mends.mended(self.project, held)
                    self.assertEqual((out["items"][1][label], told), (sent, []))
                    self.assertNotEqual(refused(out), [])  # the agent's to say, so it goes back
            with self.subTest(label=label, sent="nothing"):
                out, told = mends.mended(self.project, draft(lambda d: d["items"][1].pop(label)))  # noqa: B023
                self.assertEqual((label in out["items"][1], told), (False, []))
                self.assertNotEqual(refused(out), [])

    def test_an_unknown_nothing_checks_is_a_risk_the_person_takes(self):
        def unknown(held):
            held["items"].append(entry("U1", Q, None, role="unknown", layer="uncertainty"))
            held["order"][0]["carries"].append("U1")

        out, told = mends.mended(self.project, draft(unknown))  # nothing to mend, whatever source it was given
        self.assertEqual((told, refused(out)), ([], []))
        built = ledger.proposal_of(ledger.expanded(out, None))
        self.assertIn(ledger.RISK, [part.get("ask") for part in built["items"][1]["ledger"]["parts"]])

    def test_fields_the_form_does_not_know_are_dropped(self):
        def more(held):
            held["notes"] = "mine"
            held["items"][1].update(priority="high", owner="me")

        out = self.mended(more, ("Notes", "fields", {"names": "notes"}), (S, "fields", {"names": "priority, owner"}))
        self.assertEqual(out, draft())

    def test_rows_the_form_must_name_are_left_as_they_were_sent(self):
        for rows in (["a row"], [{"id": "T1"}], None, {"id": "T1"}):
            with self.subTest(repr(rows)):
                held = draft(lambda d: d.update(items=rows))  # noqa: B023
                self.assertEqual(mends.mended(self.project, held)[0]["items"], rows)

    def test_a_row_with_no_words_goes_back_alone_the_rest_of_the_plan_mended(self):
        def broken(held):
            held["items"][0]["priority"], held["items"][2]["layer"] = 1, "Evidence"
            held["items"][1] = bare  # noqa: F821
            held["order"][0]["carries"] = [7, "C1"]

        for bare in ({"id": "S1", **WORK}, {"id": ["S1"], "words": ["Notes"]}, "S1", None):
            with self.subTest(repr(bare)):
                out, told = mends.mended(self.project, draft(broken))
                self.assertEqual((out["items"][1], told), (bare, []))
                faults = refused(out)
                self.assertEqual([each for each in faults if "`ledger.items[1]" not in each], [])
                self.assertNotEqual(faults, [])


def lines(first, last) -> dict:
    return {"kind": "lines", "path": "notes.py", "from": first, "to": last}


def outside(said) -> dict:
    return {"kind": "external", "words": said}


class LinkTests(MendTests):
    def test_a_link_in_the_wrong_form_is_read_as_what_it_names(self):
        up = on_item("T1")
        full = str(self.project / "notes.py")
        for sent, what, wanted in (
            (["T1"], "T1", [up]),
            ("T1", "T1", [up]),
            ([{"id": "T1"}], "T1", [up]),
            ([{"kind": "task", "id": "T1"}], "T1", [up]),
            ([{"kind": "item", "id": "T1", "words": T}], "T1", [up]),
            ([T.lower().rstrip(".")], "T1", [up]),  # a row by its words, near enough
            ([up, "notes.py:1-2"], "notes.py:1-2", [up, lines(1, 2)]),
            ([up, "notes.py:2"], "notes.py:2-2", [up, lines(2, 2)]),
            ([up, "./notes.py"], "notes.py:1-3", [up, lines(1, 3)]),
            ([up, {"path": full, "from": "2", "to": 3}], "notes.py:2-3", [up, lines(2, 3)]),
            ([up, {"kind": "file", "path": "notes.py"}], "notes.py:1-3", [up, lines(1, 3)]),
            ([up, "What they said."], "What they said.", [up, outside("What they said.")]),
            ([up, {"words": "What\nthey said."}], "What they said.", [up, outside("What they said.")]),
        ):
            with self.subTest(sent):
                out = self.mended(lambda d: d["items"][1].update(rests=sent), (S, "rests", {"link": what}))  # noqa: B023
                self.assertEqual(self.row(out, S)["rests"], wanted)

    def test_a_link_to_nothing_is_dropped_and_the_others_stay(self):
        for sent, name in ((on_item("Z9"), "Z9"), ({"kind": "external", "words": " "}, None), ({}, "{}")):
            with self.subTest(sent):
                told = (S, "nothing", {"id": name or str(sent)})
                self.assertEqual(self.mended(lambda d: d["items"][1]["rests"].append(sent), told), draft())  # noqa: B023
        own = self.mended(lambda d: d["items"][1]["rests"].append(on_item("S1")), (S, "loop", {"id": "S1"}))
        self.assertEqual(own, draft())
        self.assertEqual(self.mended(lambda d: d["items"][0].update(rests=None)), draft())  # none, and none told

    def test_a_bare_name_no_row_has_is_a_link_to_nothing(self):
        for sent, name in (("X7", "X7"), ("S1.4", "S1.4"), ({"id": "UP-9"}, "UP-9"), (7, "7")):
            with self.subTest(sent):
                out = self.mended(lambda d: d["items"][1]["rests"].append(sent), (S, "nothing", {"id": name}))  # noqa: B023
                self.assertEqual(out, draft())
        for said in ("RFC7231", "PEP8"):  # a source by its name stays
            with self.subTest(said):
                out = self.mended(lambda d: d["items"][1]["rests"].append(said), (S, "rests", {"link": said}))  # noqa: B023
                self.assertEqual(self.row(out, S)["rests"][1], outside(said))
        self.mended(lambda d: d["items"][1]["rests"].append(outside("S3")), taken=True)  # and so do words sent as words

    def test_lines_outside_a_file_are_put_right(self):
        for first, last, wanted in ((0, 2, (1, 2)), (3, 1, (1, 3)), (2, 90, (2, 3)), (80, 90, (1, 3))):
            with self.subTest((first, last)):
                told = (S, "rests", {"link": "notes.py:{}-{}".format(*wanted)})
                out = self.mended(lambda d: d["items"][1]["rests"].append(lines(first, last)), told, taken=last == 90)  # noqa: B023
                self.assertEqual(self.row(out, S)["rests"], [on_item("T1"), lines(*wanted)])

    def test_a_file_that_is_not_there_is_kept_as_words(self):
        (self.project / "empty.py").write_text("", "utf-8")
        for path in ("gone.py", "empty.py", "../outside.py"):
            with self.subTest(path):
                sent = {**lines(1, 2), "path": path}
                told = (S, "rests", {"link": path})
                out = self.mended(lambda d: d["items"][1]["rests"].append(sent), told, taken=path[0] != ".")  # noqa: B023
                self.assertEqual(self.row(out, S)["rests"], [on_item("T1"), outside(path)])

    def test_a_bad_id_gets_a_new_one_wherever_it_is_named(self):
        for sent, now in (("1", "N1"), (1, "N1"), ("Task 1", "Task-1"), ("", "N1"), ("x" * 40, "x" * 28)):
            with self.subTest(sent):

                def bad(held):
                    held["items"][1]["id"] = sent  # noqa: B023
                    held["items"][2]["rests"] = [on_item(sent)]  # noqa: B023
                    held["order"][0]["carries"] = [sent, "C1"]  # noqa: B023

                out = self.mended(bad, (S, "id", {"id": now}))
                self.assertEqual(self.row(out, S)["id"], now)
                self.assertEqual(self.row(out, C)["rests"], [on_item(now)])
                self.assertEqual(out["order"][0]["carries"], [now, "C1"])

    def test_an_id_that_is_no_text_gets_one_of_its_own(self):
        for sent in ({"id": "S1"}, ["S1"], None, True, 1.5):
            with self.subTest(repr(sent)):

                def bad(held):
                    held["items"][1]["id"] = sent  # noqa: B023
                    held["order"][0]["carries"] = ["C1"]

                out, told = mends.mended(self.project, draft(bad))
                self.assertEqual(refused(out), [])
                self.assertEqual(told[0], words.mended(S, "id", id="N1"))

    def test_an_id_two_rows_share_names_them_both(self):
        def twice(held):
            held["items"][2]["id"] = "S1"
            held["items"].append(entry("K1", "The page test passes.", by_command("Run it.", "true"), [on_item("S1")]))
            held["order"][0]["carries"] = ["S1", "K1"]

        out = self.mended(twice, (C, "id", {"id": "S1.2"}))
        self.assertEqual(self.row(out, "The page test passes.")["rests"], [on_item("S1"), on_item("S1.2")])
        self.assertEqual(out["order"][0]["carries"], ["S1", "S1.2", "K1"])

    def test_an_id_two_rows_share_is_one_of_them_in_each_step(self):
        def twice(held):
            held["items"][2]["id"] = "S1"
            held["order"] = [{"words": P, "carries": ["S1"]}, {"words": Q, "carries": ["S1"]}]

        out = self.mended(twice, (C, "id", {"id": "S1.2"}))
        self.assertEqual([step["carries"] for step in out["order"]], [["S1"], ["S1.2"]])

    def test_rows_that_rest_on_each_other_keep_their_task(self):
        def round_(held):
            held["items"][1]["rests"] = [on_item("C1")]
            held["items"][2]["rests"] = [on_item("S1"), on_item("T1")]

        out = self.mended(round_, (C, "loop", {"id": "S1"}))
        self.assertEqual(self.row(out, C)["rests"], [on_item("T1")])
        self.assertNotIn(ledger.EXTRA, json.dumps(ledger.proposal_of(out), ensure_ascii=False))

    def test_a_row_in_two_steps_stays_in_the_later_one(self):
        def two(held):
            held["order"].append({"words": Q, "carries": ["C1", "C1"]})

        out = self.mended(two, (C, "later", {"step": Q}))
        self.assertEqual(out["order"], [{"words": P, "carries": ["S1"]}, {"words": Q, "carries": ["C1"]}])

    def test_a_step_carries_work_alone(self):
        def more(held):
            held["order"] = [
                {"words": P, "carries": ["T1", {"id": "S1"}, "Z9", "C1"], "why": "The list."},
                {"words": Q, "carries": None},
            ]

        told = [(P, "fields", {"names": "why"}), (P, "dropped", {"id": "T1"}), (P, "dropped", {"id": "Z9"})]
        self.assertEqual(self.mended(more, *told, (Q, "empty", {})), draft())

    def test_a_step_with_no_words_of_its_own_takes_its_rows(self):
        for step in ("S1", {"carries": "S1"}, {"words": T, "carries": ["S1"]}, {"words": C, "carries": ["S1"]}):
            with self.subTest(step):

                def nameless(held):
                    held["order"] = [step, {"words": "The tests\npass now.", "carries": ["C1"]}]  # noqa: B023

                out = self.mended(nameless, ("The tests pass now.", "line", {}), (S, "called", {}))
                self.assertEqual(out["order"][0], {"words": S, "carries": ["S1"]})
        held = draft(lambda d: d["order"][0].update(words=T, carries=["T1"]))
        held["items"][0]["check"] = {"how": "seen", "words": T}  # the task's own words name it already, and no others
        self.assertIn("`ledger.order[0].words`", " ".join(refused(mends.mended(self.project, held)[0])))

    def test_a_step_that_is_no_step_is_left_out(self):
        for step, id_ in ((7.5, "7.5"), (None, "None"), ({"carries": ["T1"]}, "T1")):
            with self.subTest(repr(step)):
                told = (("step 1", "dropped", {"id": id_}), ("step 1", "empty", {}))
                self.assertEqual(self.mended(lambda d: d["order"].insert(0, step), *told), draft())  # noqa: B023

    def test_steps_stand_in_the_order_their_rows_rest(self):
        def late(held):
            held["items"] += [entry("S2", Q, rests=[on_item("S1")]), entry("S3", "It is quick.", rests=[on_item("T1")])]
            held["order"] = [
                {"words": "It is fast.", "carries": ["S3"]},
                {"words": "The page is made.", "carries": ["S2"]},
                {"words": P, "carries": ["S1", "C1"]},
            ]

        out = self.mended(late, ("Notes", "order", {}), taken=True)
        self.assertEqual([step["carries"] for step in out["order"]], [["S3"], ["S1", "C1"], ["S2"]])

    def test_a_tasks_own_check_in_the_last_step_moves_no_step_before_the_work_under_it(self):
        def change(held):  # the task's command in no step, a later step apart from it
            held["items"][0]["check"] = by_command("It runs.", "true")
            held["items"].append(entry("S2", Q, rests=[]))
            held["order"].append({"words": "The page tells of it.", "carries": ["S2"]})

        out = self.mended(change, (T, "last", {"step": "The page tells of it."}))
        self.assertEqual([step["carries"] for step in out["order"]], [["S1", "C1"], ["S2", "T1"]])

    def test_steps_that_rest_on_each_other_keep_the_order_they_came_in(self):
        for first, last in ((P, Q), (Q, P)):

            def both(held):
                held["items"][2]["rests"] = [on_item("S2")]
                held["items"] += [entry("S2", "The page is made.", rests=[on_item("S1")])]
                steps = {P: ["S1", "C1"], Q: ["S2"]}
                held["order"] = [{"words": said, "carries": steps[said]} for said in (first, last)]  # noqa: B023

            held = draft(both)
            self.assertEqual(mends.mended(self.project, held), (held, []))
            self.assertEqual(refused(held), [])


class CheckTests(MendTests):
    def test_a_check_is_read_by_what_it_holds(self):
        run, rule = by_command(C, "true"), by_paths(C, ["page/**"])
        fits = {"how": "contract", "words": C, "command": "true", "provider": P, "dependents": [Q]}
        for sent, how, wanted in (
            ({"how": "test", "words": C, "command": "true"}, "command", run),
            ({"words": C, "command": "true"}, "command", run),
            ({"how": "Command", "words": C, "command": "true"}, "command", run),
            ({"how": "rule", "words": C, "paths": "page/**"}, "untouched", rule),
            ({key: value for key, value in fits.items() if key != "how"}, "contract", fits),
        ):
            with self.subTest(sent):

                def broken(held):
                    held["items"][2]["check"] = sent  # noqa: B023
                    if how in ("untouched", "contract"):  # noqa: B023  (no step carries either)
                        held["items"].append(entry("S2", Q, rests=[on_item("T1")]))
                        held["order"] = [{"words": P, "carries": ["S1"]}, {"words": Q, "carries": ["S2"]}]

                out = self.mended(broken, (C, "how", {"how": how}))
                self.assertEqual(self.row(out, C)["check"], wanted)

    def test_a_check_named_alone_is_that_check(self):
        def named(held):
            held["items"][1]["check"] = "seen"

        out = self.mended(named, (S, "how", {"how": "seen"}))
        self.assertEqual(ledger.expanded(out, None)["items"], draft()["items"])

    def test_fields_a_check_cannot_use_are_dropped(self):
        def more(held):
            held["items"][1]["check"].update(paths=["notes.py"], provider=P)
            held["items"][2]["check"].update(timeout=5, dependents=[Q])

        told = [(S, "unused", {"names": "paths, provider"}), (C, "unused", {"names": "timeout, dependents"})]
        self.assertEqual(self.mended(more, *told), draft())

    def test_a_field_with_nothing_in_it_is_no_field(self):
        def empty(held):
            held["items"][0]["check"] = {"how": None, "words": ""}
            held["items"][1]["check"].update(command=None, paths=[])
            held["items"][1]["opening"] = None
            held["items"][2]["opening"] = "false"

        self.assertEqual(self.mended(empty), draft())  # nothing was said there, so nothing is told

    def test_a_check_that_runs_is_never_opened_later(self):
        self.assertEqual(self.mended(lambda d: d["items"][2].update(opening=True), (C, "one-go", {})), draft())
        self.assertEqual(self.mended(lambda d: d["items"][1].update(opening="True"), (S, "one-go", {})), draft())

    def test_an_unknown_sent_as_needing_opening_is_a_risk_the_person_takes(self):
        def unsure(held):
            held["items"][1].update(check=None, role="unknown", opening=True)

        self.assertEqual(self.row(self.mended(unsure, (S, "risk", {}), taken=True), S)["opening"], False)

    def test_work_with_no_check_that_needs_opening_is_left_to_the_end(self):
        waits = self.mended(lambda d: d["items"][1].update(check=None, opening="True"))
        self.assertIs(self.row(waits, S)["opening"], True)

    def test_a_path_in_full_is_read_from_the_top_of_the_project(self):
        def ruled(held):
            paths = [str(self.project / "page" / "**"), "notes.py"]
            held["items"].append(entry("X1", Q, by_paths("Untouched.", paths)))

        out = self.mended(ruled, (Q, "path", {"path": "page/**"}))
        self.assertEqual(self.row(out, Q)["check"]["paths"], ["page/**", "notes.py"])

    def test_a_contract_may_name_a_step_by_a_row_it_carries(self):
        for provider, dependents in (("S1", ["C1", "C1"]), (S, "C1"), (P.lower(), [Q, P]), (T, [Q])):
            with self.subTest(provider):

                def named(held):
                    fits = {"how": "contract", "words": "They fit.", "command": "true"}
                    fits.update(provider=provider, dependents=dependents)  # noqa: B023
                    held["items"].append(entry("K1", "They fit.", fits, [on_item("T1")]))
                    held["order"] = [{"words": P, "carries": ["S1"]}, {"words": Q, "carries": ["C1"]}]
                    if provider == T:  # noqa: B023  (the step was called as the task is, and takes its row's words)
                        held["order"][0]["words"] = T

                own = S if provider == T else P
                told = [(S, "called", {})] if provider == T else []
                out = self.mended(named, *told, ("They fit.", "steps", {"steps": f"{own}, {Q}"}))
                check = self.row(out, "They fit.")["check"]
                self.assertEqual((check["provider"], check["dependents"]), (own, [Q]))


class LostTests(MendTests):
    """What a plan once lost, or was refused for: all of it stands in the plan that opens."""

    def test_a_row_in_no_step_gets_a_step_of_its_own_at_the_end(self):
        def left(held):
            held["items"].append(entry("S2", Q, rests=[on_item("T1")]))

        out = self.mended(left, (Q, "alone", {}))
        self.assertEqual(out["order"], [{"words": P, "carries": ["S1", "C1"]}, {"words": Q, "carries": ["S2"]}])

    def test_a_risk_in_no_step_is_taken_in_with_nothing_told_as_nobody_works_on_it(self):
        def left(held):
            held["items"].append(entry("U1", Q, None, role="unknown", provenance="unverified", status="unknown"))

        out = self.mended(left)
        self.assertEqual(out["order"], [{"words": P, "carries": ["S1", "C1"]}, {"words": Q, "carries": ["U1"]}])

    def test_a_row_in_no_step_whose_words_are_a_tasks_goes_into_the_last_step(self):
        def left(held):
            held["items"].append(entry("S2", T, rests=[on_item("T1")]))
            held["order"] = [{"words": P, "carries": ["S1"]}, {"words": Q, "carries": ["C1"]}]

        out = self.mended(left, (T, "last", {"step": Q}))
        self.assertEqual(out["order"][-1], {"words": Q, "carries": ["C1", "S2"]})

    def test_a_command_beside_a_reviewed_row_is_a_check_of_its_own(self):
        def beside(held):
            held["items"][1]["check"]["command"] = "test -s notes.py"

        out = self.mended(beside, (S, "beside", {}))
        self.assertEqual(out["order"][0]["carries"], ["S1", "S1.2", "C1"])
        kept = ledger.set_out(out["items"][-1])
        self.assertEqual(out["items"][1]["check"], {"how": "seen", "words": S})
        self.assertEqual(kept["check"], {"how": "command", "words": S, "command": "test -s notes.py"})
        self.assertEqual((kept["id"], kept["rests"]), ("S1.2", [on_item("T1")]))

    def test_an_empty_list_of_steps_is_one_step_with_all_the_work(self):
        out = self.mended(lambda held: held.update(order=[]), ("Notes.", "whole", {}))
        self.assertEqual(out["order"], [{"words": "Notes.", "carries": ["S1", "C1"]}])

    def test_a_row_keeps_the_source_it_was_given(self):
        """Read as declared, what the agent read in a file would stand as the person's own word."""
        sent = draft(lambda d: d["items"][0].update(provenance="source_supported", status="observed"))
        self.assertEqual(mends.mended(self.project, sent), (sent, []))
        built = ledger.proposal_of(sent)
        self.assertEqual([row["words"] for row in built["found"]], [T])  # beside the plan, and no task of theirs
        self.assertEqual([row["words"] for row in built["items"] if row["owner"] == "parts"], [])

    def test_all_of_it_stands_in_the_plan_the_picker_shows(self):
        scene = Scene(self)

        def lost(held):
            held["items"][1]["check"]["command"] = "test -s notes.py"
            held["items"].append(entry("S2", Q, rests=[on_item("T1")]))

        said = scene.propose(draft(lost))
        self.assertEqual((said["faults"], len(said["said"].split("\n"))), ([], 3), said)
        held = proposal.read(scene.where, said["id"])[0]
        rows = [part["words"] for item in held["items"] for part in (item.get("ledger") or {}).get("parts", [])]
        self.assertEqual([item["words"] for item in held["items"] if item["owner"] == "parts"], [T])
        self.assertEqual(rows, [S, Q])
        self.assertEqual([hold["command"] for hold in held["holds"]], ["test -s notes.py", "true"])

    def test_an_approved_row_a_step_no_longer_has_is_asked_about(self):
        scene = Scene(self)

        def more(held):
            held["items"].append(entry("S2", Q, rests=[on_item("T1")]))
            held["order"][0]["carries"].append("S2")

        scene.picked(draft(more), "--ticked", "0,1")
        reason = {"words": "The list shows the newest note first.", "about": S}
        again = scene.propose({**draft(), "reason": reason})
        self.assertEqual(scene.by_hand("show", again["id"])[1]["leaves"], [Q])

        for said, left in (("The page shows the whole list.", [Q]), (Q.upper(), [])):  # its id is no word of it going

            def reworded(held):
                more(held)
                held["items"][-1]["words"] = said  # noqa: B023

            again = scene.propose({**draft(reworded), "reason": reason})
            self.assertEqual(scene.by_hand("show", again["id"])[1]["leaves"], left)

    def test_a_row_whose_id_another_row_takes_is_asked_about(self):
        scene, third = Scene(self), "Each note shows its date."

        def rows(*said):
            def change(held):
                held["items"] += [entry(f"S{n}", each, rests=[on_item("T1")]) for n, each in enumerate(said, 2)]
                held["order"][0]["carries"] += [f"S{n}" for n in range(2, len(said) + 2)]

            return change

        scene.picked(draft(rows(Q, third)), "--ticked", "0,1")
        reason = {"words": "The list shows the newest note first.", "about": S}
        for said, left in ((third, [Q]), ("The list has a heading.", [Q, third])):  # its rows numbered anew from S2
            again = scene.propose({**draft(rows(said)), "reason": reason})
            self.assertEqual(scene.by_hand("show", again["id"])[1]["leaves"], left)

    def test_a_step_moved_to_another_task_is_never_asked_as_left_out(self):
        scene, tags, shows = Scene(self), "Every note keeps its tags.", "The list shows each tag."
        first, kept, seen = entry("S1", S, rests=[on_item("T1")]), "Tags are kept.", "Tags are seen."
        tasks = [declared("T1", T), declared("T2", tags)]
        work = [entry("G1", Q, rests=[on_item("T2")]), entry("G2", shows, rests=[on_item("T2")])]
        order = [(P, ["S1"]), (kept, ["G1"]), (seen, ["G2"])]
        scene.picked(lay([*tasks, first, *work], order), "--ticked", "0,1,2,3,4")
        moved = [tasks[0], first, entry("G1", Q, rests=[on_item("T1")])]  # its old task keeps the other step
        again = scene.propose(lay(moved, order[:2], reason={"words": "The tags are for the list.", "about": T}))
        self.assertEqual(scene.by_hand("show", again["id"])[1]["leaves"], [])
        self.assertEqual(scene.approving(again["id"], "--ticked", "0,1,2")[0], 0)
        self.assertEqual({kept, seen} - {each["words"] for each in scene.framed()["claims"]}, set())


class ReasonTests(MendTests):
    """A reason finds the one row it means, and the plan it brings back keeps the task its rows rest on."""

    WHY = "The list shows the newest note first."

    def approved(self, change=None) -> Scene:
        scene = Scene(self)
        scene.picked(draft(change), "--ticked", "0,1")
        self.assertEqual(len(claims.plans(scene.framed())), 1)
        return scene

    def frame(self, *drafts) -> dict:
        """The frame that holds the plans these drafts build, each approved."""
        built = [ledger.proposal_of(each) for each in drafts]
        return {
            key: [{**each, "plan": str(n) * 16} for n, plan in enumerate(built) for each in plan[of]]
            for key, of in (("claims", "items"), ("holds", "holds"), ("found", "found"))
        }

    def about(self, scene, name) -> dict:
        return scene.propose({"title": "Notes", "reason": {"words": self.WHY, "about": name}})

    def kept(self, scene, said) -> dict:
        self.assertIsNotNone(said["id"], said)
        return proposal.read(scene.where, said["id"])[0]

    def found(self, frame, name) -> tuple:
        """What a reason about `name` is about, with its lines and its faults."""
        out, told, faults = mends.reasoned({"title": "Notes", "reason": {"words": self.WHY, "about": name}}, frame)
        return out["reason"]["about"], told, faults

    def test_a_name_that_fits_one_row_finds_it(self):
        frame = self.frame(draft())
        tree = claims.Tree(frames={"": frame})
        step, row = next(iter(steps.handles(tree).values())), next(iter(steps.check_handles(tree)))
        for name, said in {
            T.lower().rstrip("."): T,
            f" {T} ": T,
            f"«{T}»": T,
            f"1  {T}": T,
            "1": T,
            "task 1": T,
            "#1": T,
            1: T,
            "T1": T,
            step: P,
            row: S,
            "S1": S,
            f"Extra: {P}": P,
        }.items():
            with self.subTest(name):
                line = words.mended(said, "meant", name=str(name))
                self.assertEqual(self.found(frame, name), (said, [line], []))
        self.assertEqual(self.found(frame, ["S1", T.upper(), T])[0], [S, T])  # several, a row each
        scene = self.approved()
        answer = self.about(scene, "1")
        self.assertEqual(self.kept(scene, answer)["reason"]["about"], [T])
        self.assertIn(words.mended(T, "meant", name="1"), answer["said"].split("\n"))
        self.assertEqual(self.about(scene, T)["said"], words.proposed("3"))  # named by its words, nothing told

    def test_a_name_that_fits_two_rows_goes_back_naming_both(self):
        loud = "The LIST shows the oldest note first."

        def two(held):
            held["items"].append(entry("S2", loud, rests=[on_item("T1")]))
            held["order"][0]["carries"].append("S2")

        scene = self.approved(two)
        said = self.about(scene, S.lower())
        fault = f"frame-loop: propose · `reason.about` · one row by its own words · «{S.lower()}» fits «{S}», «{loud}»"
        self.assertEqual((said["id"], said["faults"]), (None, [fault]))  # and nothing of it is kept

    def test_a_number_is_the_one_a_plan_or_the_whole_frame_gives(self):
        tags = "Every note keeps its tags."
        rows = [declared("G1", tags), entry("G2", "The page shows each tag.", rests=[on_item("G1")])]
        # each plan numbers its one task 1, and the frame numbers them 1 and 2
        frame = self.frame(draft(), lay(rows, [("The tags are kept.", ["G2"])]))
        fault = f"frame-loop: propose · `reason.about` · one row by its own words · «1» fits «{T}», «{tags}»"
        self.assertEqual(self.found(frame, "1"), ("1", [], [fault]))
        self.assertEqual(self.found(frame, "2")[0], tags)

    def test_a_name_no_row_has_still_goes_back(self):
        frame = self.frame(draft())
        for name in ("The page is quick.", "9", "«»", True):
            with self.subTest(name):
                self.assertEqual(self.found(frame, name), (name, [], []))
        said = self.about(self.approved(), "9")
        self.assertEqual((said["id"], said["faults"]), (None, [words.reason_unknown("9", "")]))

    def test_a_reason_over_two_lines_with_a_field_too_many_is_read(self):
        scene = self.approved()
        reason = {"words": "It is no longer\nneeded.", "about": T, "kind": "close"}
        said = scene.propose({"title": "Notes", "reason": reason})
        held = self.kept(scene, said)["reason"]
        self.assertEqual((held["words"], held["about"]), ("It is no longer needed.", [T]))
        self.assertEqual(len(said["said"].split("\n")), 3)

    def test_a_no_to_a_row_offered_names_it_by_words_near_it(self):
        scene = Scene(self)
        scene.propose(draft())
        said = scene.propose({**draft(), "reason": {"words": "Say it in fewer words.", "about": S.lower()}})
        self.assertIsNone(self.kept(scene, said)["reason"])  # a fresh plan, as no plan was approved

    def again(self, scene, rests, about=T, step=P) -> tuple:
        """The plan brought back about its task, which it does not list, its one row resting on `rests`."""
        rows = [entry("S1", NEW, rests=rests)]
        reason = {"words": self.WHY, "about": about}
        said = scene.propose(lay(rows, [(step, ["S1"])], reason=reason))
        return self.kept(scene, said), said["said"].split("\n")[1:]

    def test_a_task_a_row_rests_on_is_added_as_it_was_approved(self):
        for name, rests in (("its id", [on_item("T1")]), ("its words", [T.lower()]), ("both", ["T1", T])):
            with self.subTest(name):
                sent = lay([entry("S1", S, rests=rests)], [(P, ["S1"])], reason={"words": self.WHY, "about": T})
                out, told = mends.mended(self.project, sent, self.frame(draft()))
                self.assertIn(words.mended(T, "kept"), told)
                self.assertEqual(
                    [(row["words"], row["rests"]) for row in out["items"]], [(S, [on_item("T1")]), (T, [])]
                )
        held, told = self.again(self.approved(), [on_item("T1")], about="1")
        self.assertEqual(told, [words.mended(T, "meant", name="1"), words.mended(T, "kept"), words.mended(C, "leaves")])
        self.assertEqual([item["words"] for item in held["items"]], [T, P])
        self.assertEqual(ledger.reach({"claims": held["items"], "holds": []})["S1"], {"T1"})  # and no extra

    def test_a_task_nothing_rests_on_stays_in_the_frame_as_it_is(self):
        scene = self.approved()
        held, told = self.again(scene, [], step=Q)
        self.assertEqual(told, [words.mended(T, "stays")])
        self.assertEqual([(item["words"], item["ask"]) for item in held["items"]], [(Q, ledger.EXTRA)])
        tree = claims.load(scene.project)
        after, _ = proposal._composed(tree, held, held["items"], held["plan"], set())  # as the approval would write it
        before = tree.frames[""]["claims"]
        self.assertEqual([claim for claim in after[""]["claims"] if claim["words"] != Q], before)

    def test_a_step_laid_out_again_without_its_task_stands_under_it_as_approved(self):
        for rests in ([], [{"kind": "external", "words": "What the person said."}]):
            with self.subTest(rests=rests):
                held, told = self.again(self.approved(), rests)
                self.assertEqual([(item["words"], item.get("ask")) for item in held["items"]], [(T, None), (P, None)])
                self.assertEqual(held["ledger"]["items"][0]["rests"], [*rests, on_item("T1")])
                self.assertEqual(told[:2], [words.mended(T, "kept"), words.mended(NEW, "rests", link="T1")])
                self.assertEqual(told[2:], [words.mended(C, "leaves")])  # the step came back without it
        rows = [declared("T2", Q), entry("S1", S, rests=[on_item("T2")])]  # moved under another task: as it says
        sent = lay(rows, [(P, ["S1"])], reason={"words": self.WHY, "about": T})
        out, _ = mends.mended(self.project, sent, self.frame(draft()))
        self.assertEqual([row["rests"] for row in out["items"]], [[], [on_item("T2")]])
        for each in (sent["items"][1], sent["order"][0]):  # words that are no text are the form's to name
            each["words"] = [each["words"]]
            mends.mended(self.project, sent, self.frame(draft()))

    def test_a_task_with_a_check_of_its_own_is_added_with_it(self):
        for check in ({"how": "seen", "words": T}, by_command(T, "true")):
            with self.subTest(check["how"]):

                def checked(held):
                    held["items"][0]["check"] = check  # noqa: B023
                    held["order"][0]["carries"].append("T1")

                reason = {"words": self.WHY, "about": T}
                sent = lay([entry("S1", S, rests=[on_item("T1")])], [(P, ["S1"])], reason=reason)
                out, told = mends.mended(self.project, sent, self.frame(draft(checked)))
                self.assertEqual((refused(out), out["items"][-1]["check"]), ([], check))
                self.assertEqual(out["order"], [{"words": P, "carries": ["S1", "T1"]}])
                self.assertEqual(told, [words.mended(T, "kept"), words.mended(T, "last", step=P)])


class KeptTests(MendTests):
    def test_a_check_with_nothing_to_run_still_goes_back(self):
        """What only the agent knows is never guessed, so each of these is refused with its mends made."""
        fits = {"how": "contract", "words": C, "command": "true"}
        for name, check in {
            "a command check with no command": {"how": "command", "words": C},
            "a command over two lines": by_command(C, "true\nfalse"),
            "a path rule with no paths": {"how": "untouched", "words": C},
            "a path rule outside the project": by_paths(C, ["/etc/hosts"]),
            "a path rule that climbs out": by_paths(C, ["../notes.py"]),
            "a path that is no text": by_paths(C, [7]),
            "paths that are no list": {"how": "untouched", "words": C, "paths": True},
            "a contract with no steps": fits,
            "a contract with words no step has": {**fits, "provider": P, "dependents": ["The page is quick."]},
            "a check that is no check": 7,
        }.items():
            with self.subTest(name):
                out, _ = mends.mended(self.project, draft(lambda d: d["items"][2].update(check=check)))  # noqa: B023
                self.assertNotEqual(refused(out), [])


if __name__ == "__main__":
    unittest.main()
