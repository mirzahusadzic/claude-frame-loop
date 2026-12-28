"""The rare roads: a record an earlier release kept, a file gone between two looks, git failing in mid-event, a draft
out of its form. Each is reached here by itself, and gives what its caller can go on with, never an error."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import errno
import json
import unittest
from types import SimpleNamespace
from unittest import mock

from scene import Scene, declared, entry, lay, on_item

from frameloop import __main__ as command
from frameloop import claims, hooks, host, ledger, machine, mends, piece, review, watch, words, work

MINE, OTHERS = "mine", "others"


class DraftTests(unittest.TestCase):
    """What the session may send out of its form, and what an earlier release or another hand left in a frame."""

    def test_an_item_out_of_its_form_is_no_work(self):
        self.assertFalse(ledger.works({}))
        self.assertFalse(ledger.works({"kind": "work", "check": 3}))

    def test_ids_are_renamed_where_they_stand_and_all_else_stays_as_sent(self):
        sent = {"items": ["a word", {"id": "A", "rests": None}, {"id": 4, "rests": [on_item("A"), "A"]}]}
        items = ["a word", {"id": "A.1", "rests": None}, {"id": 4, "rests": [{**on_item("A"), "id": "A.1"}, "A"]}]
        self.assertEqual(ledger._named_anew(sent, {"A": "A.1"}), {"items": items})
        steps = [{"words": "It is so.", "carries": ["A", 4]}, "a step"]
        out = ledger._named_anew({**sent, "order": steps}, {"A": "A.1"})
        self.assertEqual(out["order"], [{"words": "It is so.", "carries": ["A.1", 4]}, "a step"])

    def test_a_task_found_too_in_its_very_words_stays_the_task_and_rests_on_nothing(self):
        same = "Notes keep the order they came in."
        found = {"id": "F1", "kind": "found", "words": same, "rests": [{"kind": "external", "words": "a note"}]}
        items = [declared("T1", same), found, entry("S1", "The list shows the oldest first.", rests=[on_item("T1")])]
        out, told = mends.mended(Scene(self).project, lay(items, [("The list is in order.", ["S1"])]))
        self.assertEqual([(each["id"], each["rests"]) for each in out["items"] if each["words"] == same], [("T1", [])])
        self.assertIn(words.mended(same, "once"), told)

    def test_a_row_an_earlier_release_narrowed_is_no_work_a_plan_keeps(self):
        row = {"words": "It holds.", "narrows": "The step.", "owner": "seen"}
        row["ledger"] = {"id": "OLD", "role": "implementation", "provenance": "proposed"}
        self.assertEqual(ledger.kept_work({"claims": [row], "holds": []}, set()), set())

    def test_an_item_found_that_has_no_id_is_passed_by(self):
        frame = {"claims": [], "holds": [], "found": [{"words": "No id."}, {"id": "F1", "words": "One."}]}
        self.assertEqual(ledger._items(frame), {"F1": {"id": "F1", "words": "One."}})

    def test_an_id_the_frame_gives_to_other_words_is_named_with_them(self):
        frame = {"claims": [], "holds": [], "found": [{"id": "F1", "words": "One."}]}
        built = {"items": [], "holds": [], "found": [{"id": "F1", "words": "Another."}]}
        self.assertEqual(ledger.taken(frame, built), [words.ledger_id_taken("F1", "One.")])
        self.assertIn("One.", words.ledger_id_taken("F1", "One."))


class FileTests(unittest.TestCase):
    def test_a_frame_nested_past_what_python_reads_is_left_out_with_one_sentence(self):
        scene = Scene(self)
        scene.write(".frame/frame.json", "[" * (claims.FRAME_BYTES - 8))
        tree = claims.load(scene.project)
        self.assertEqual(tree.faults, {"": words.fault(words.NOT_JSON, claims.file_of(""))})

    def test_a_disk_that_is_full_names_no_file_and_leaves_the_one_there_as_it_was(self):
        scene = Scene(self)
        kept = scene.where / "kept.json"
        machine.write_whole(kept, "before\n")
        full = OSError(errno.ENOSPC, "No space left on device")  # as a write says it, with no file named
        name = "write_text" if host.WINDOWS else "write_new"
        with mock.patch.object(host, name, side_effect=full), self.assertRaises(OSError) as raised:
            machine.write_whole(kept, "after\n")
        self.assertIs(raised.exception, full)
        self.assertIsNone(full.filename)
        self.assertEqual(kept.read_text("utf-8"), "before\n")

    def test_an_approval_cut_short_that_another_event_finished_first_leaves_nothing_to_do(self):
        scene = Scene(self)
        with mock.patch.object(hooks.os.path, "lexists", return_value=True), mock.patch.object(watch, "hand") as hand:
            hooks._finish_cut(scene.project)  # the journal was there as it was looked for, and gone as it was read
        hand.assert_not_called()

    def test_an_approval_cut_short_waits_for_the_next_event_where_the_lock_is_held(self):
        scene = Scene(self)
        scene.where.mkdir(parents=True, exist_ok=True)
        (scene.where / machine.JOURNAL).write_text("{}", "utf-8")
        for error in (machine.Locked("held"), PermissionError("no")):
            with self.subTest(error=error), mock.patch.object(watch, "hand", side_effect=error) as hand:
                hooks._finish_cut(scene.project)
                hand.assert_called_once()
        self.assertTrue((scene.where / machine.JOURNAL).exists())

    def test_a_watch_kept_before_bytes_were_recorded_vouches_for_all_but_a_strict_reader(self):
        scene = Scene(self)
        scene.hook("SessionStart", source="startup")
        at = scene.where / machine.WATCH
        held = json.loads(at.read_text("utf-8"))
        held.pop(watch.CONTENT, None)
        at.write_text(json.dumps(held), "utf-8")
        self.assertTrue(watch.own(scene.where, machine.RISES))
        self.assertFalse(watch.own(scene.where, machine.RISES, strict=True))


class GitTests(unittest.TestCase):
    """Git failing, or a chain that holds less than what is asked of it."""

    def test_filters_git_cannot_list_are_asked_about_by_no_plan(self):
        scene = Scene(self)
        with mock.patch.object(work, "filter_commands", side_effect=work.GitFailed("made up")):
            self.assertEqual(command._filters_to_ask(scene.project, scene.where, {"kind": "piece"}), [])

    def test_a_marker_names_no_file_where_a_tree_is_gone(self):
        scene = Scene(self)
        window = {"claim": MINE, "tree": "after"}
        with (
            mock.patch.object(piece, "waiting", return_value=[{"from": "before", "tree": "after"}]),
            mock.patch.object(work, "changed", side_effect=work.GitFailed("made up")),
        ):
            self.assertEqual(hooks._took_in(scene.project, scene.where, "s1", window), [])

    def test_a_log_of_head_that_goes_on_past_the_moves_read_says_nothing_of_who_brought_what(self):
        scene = Scene(self)
        for n in range(3):
            scene.write("notes.py", f"N = {n}\n")
            scene.git("add", "notes.py")
            scene.git("commit", "-qm", f"note {n}")
        self.assertEqual(work._brought(scene.project, scene.where, 0), set())
        with mock.patch.object(work, "MOVES", 2):
            self.assertIsNone(work._brought(scene.project, scene.where, 0))

    def test_a_chain_kept_before_owners_gives_an_address_and_a_review_the_whole_change(self):
        scene = Scene(self)
        with mock.patch.object(work, "trees", return_value={"a.py": "blob"}):
            found = piece._parts(scene.project, scene.where, "tree", MINE, ["a.py"], None)
        self.assertEqual([each[0] for each in found], ["a.py"])
        turn = SimpleNamespace(kind="turn", tree="after", carries=(MINE,), done=(MINE,), addresses=())
        held = SimpleNamespace(snaps=[SimpleNamespace(kind="prompt", tree="before", done=(), addresses=()), turn])
        with (
            mock.patch.object(piece, "turns", return_value=[1]),
            mock.patch.object(piece, "own_paths", return_value=None),
            mock.patch.object(piece, "moved_by", return_value=None),  # whose its changes since are, nobody knows
            mock.patch.object(piece, "walked_from", return_value=0),
            mock.patch.object(work, "hidden", return_value=frozenset()),
            mock.patch.object(work, "changed", return_value=["a.py", "b.py"]),
        ):
            spans = review.spans(scene.project, scene.where, held, MINE)
        self.assertEqual([tuple(each)[:3] for each in spans], [("before", "after", ("a.py", "b.py"))])


class LineTests(unittest.TestCase):
    """Whose a line is, at the edges of what a chain can tell."""

    def test_a_file_shut_at_a_turns_end_is_read_as_it_was_first_opened_since(self):
        shut, text = [f"{work.SHUT}\n", "A = 1\n"], ["A = 2\n"]
        turns = [
            SimpleNamespace(tree="0", windows=None),
            SimpleNamespace(tree="1", windows=None),
            SimpleNamespace(tree="3", windows=((MINE, "2"), (OTHERS, "3"))),
        ]
        reads = {"1": shut, "2": shut, "3": text}
        with (
            mock.patch.object(work, "lines", lambda project, where, tree, path: reads[tree]),
            mock.patch.object(work, "is_shut", lambda lines: lines is shut),
        ):
            held = SimpleNamespace(snaps=turns)
            self.assertEqual(
                piece._until_read(None, None, held, 0, "a.py"), ([(None, shut), (MINE, shut), (OTHERS, text)], "3")
            )
            held = SimpleNamespace(snaps=turns[:2])
            self.assertEqual(piece._until_read(None, None, held, 0, "a.py"), ([], "0"))  # nobody opened it since

    def test_an_earlier_turns_edits_stay_where_the_chain_no_longer_has_its_prompt(self):
        rows = [
            {"event": "prompt", "session": "s1", "commit": "gone", "tree": "0"},
            {"event": "stray", "session": "s1", "from": "0", "tree": "1"},
            {"event": "turn", "session": "s1", "tree": "1"},
            {"event": "prompt", "session": "s1", "commit": "here", "tree": "1"},
            {"event": "marker", "session": "s1", "verb": "carries", "claim": MINE, "tree": "1"},
        ]
        held = SimpleNamespace(snaps=[SimpleNamespace(kind="prompt", session="s1")], index=lambda commit: None)
        self.assertEqual(len(piece.waiting(rows[:4], "s1", None, MINE, "1")), 1)
        self.assertEqual(piece._taken_up(held, rows, "s1", None, 2), (2, 5, 1, {}))

    def less(self, tags, texts, objects):
        """What `_less` writes of one file, its text and its object at the work and at each tree gone over."""
        with (
            mock.patch.object(work, "lines", lambda project, where, tree, path: texts[int(tree)]),
            mock.patch.object(work, "entries", lambda p, w, tree, paths: {"a": ("100644", objects[int(tree)])}),
            mock.patch.object(work, "blob", lambda project, where, text: text),
            mock.patch.object(work, "rewritten", lambda project, where, tree, files: files),
        ):
            over = tuple(str(n) for n in range(1, len(texts)))
            return piece._less(None, None, piece.Owners({"a": tags}), "0", over, frozenset({MINE}))

    def undone(self, tags, texts, objects):
        """What `_undone` writes of one file, its text and its object at the work and at each tree gone over: the work
        as it stands, "0", where it writes nothing."""
        with (
            mock.patch.object(work, "lines", lambda project, where, tree, path: texts[int(tree)]),
            mock.patch.object(work, "entries", lambda p, w, tree, paths: {"a": ("100644", objects[int(tree)])}),
            mock.patch.object(work, "blob", lambda project, where, text: text),
            mock.patch.object(work, "rewritten", lambda project, where, tree, files: files),
        ):
            over = tuple(str(n) for n in range(1, len(texts)))
            held, owners = SimpleNamespace(snaps=[]), piece.Owners({"a": tags})
            made, files = piece._undone(None, None, held, owners, "0", over, frozenset({MINE}), OTHERS)
        self.assertEqual(made is owners, files == "0")
        return files

    def test_a_file_held_whole_leaves_where_it_was_set_aside_and_stays_where_it_was_not(self):
        whole = work.Whole(MINE, ())
        self.assertEqual(self.less(whole, [["x\n"], []], ["1", "2"]), {"a": None})
        self.assertEqual(self.less(whole, [["x\n"], ["x\n"]], ["1", "1"]), {})
        self.assertEqual(self.undone(whole, [["x\n"], []], ["1", "2"]), {"a": None})
        self.assertEqual(self.undone(whole, [["x\n"], ["x\n"]], ["1", "1"]), "0")

    def test_lines_that_were_never_out_or_cannot_be_told_apart_stay_as_they_stand(self):
        self.assertEqual(self.less([MINE, OTHERS], [["x\n", "y\n"], ["x\n", "y\n"]], ["1", "1"]), {})
        self.assertEqual(self.less([MINE], [["x\n", "y\n"], []], ["1", "2"]), {})  # more lines than owners
        self.assertEqual(self.undone([MINE, OTHERS], [["x\n", "y\n"], ["x\n", "y\n"]], ["1", "1"]), "0")
        self.assertEqual(self.undone([MINE], [["x\n", "y\n"], []], ["1", "2"]), "0")  # more lines than owners

    def test_two_records_of_one_whole_file_are_one_in_a_set(self):
        self.assertEqual(len({work.Whole(MINE, ((MINE, "1"),)), work.Whole(MINE, ((MINE, "1"),)), work.Whole(None)}), 2)

    def test_a_step_of_commands_alone_is_closed_by_no_row_of_its_own(self):
        self.assertFalse(piece.closed(claims.Tree(), "", {"rows": [], "holds": []}))


class ToldTests(unittest.TestCase):
    def test_a_review_names_the_one_model_an_answer_gives_and_none_where_it_gives_none(self):
        self.assertEqual(review._served({"model": "made-up"}), "made-up")
        self.assertIsNone(review._served({"model": ""}))

    def test_a_task_against_its_prediction_is_told_with_it(self):
        told = words.task_told("Notes stay.", "failed", None, "fulfilled")
        self.assertIn(words.TENSIONS["fulfilled"], told)
        self.assertNotEqual(told, words.task_told("Notes stay.", "failed", None))


if __name__ == "__main__":
    unittest.main()
