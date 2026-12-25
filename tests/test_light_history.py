"""The history is read without its heaviest part: who changed which line stays unread in each snapshot until it is asked
for, and then says what the whole record says, whatever the files are named."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import FINDS, KEEPS, planned, states, work

from frameloop import work as work_

STEP, OTHER = "a" * 64, "b" * 64
WHOLE = {"by": STEP, "left": [[STEP, "c" * 40]]}
RULES = {"d" * 64: {"session": None, "rules": "100644:blob"}}


def record(owners=None, **more) -> str:
    """A turn's record as `work.mark` writes it."""
    said = {"kind": "turn", "session": "made-up", "began": None, "carries": [STEP], **more}
    return json.dumps({**said, **({} if owners is None else {"owners": owners})}, sort_keys=True)


def read(*texts) -> list:
    """The snapshots a log of these records gives, the newest first in it, as the chain has them."""
    return list(work_._parsed("".join(f"{n:040x}\x1f{'e' * 40}\x1f{text}\x1e\n" for n, text in enumerate(texts)))[0])


class LightHistoryTests(unittest.TestCase):
    def test_who_changed_which_line_is_read_only_where_it_is_asked_for_and_once(self):
        text = record({"keep.py": [[STEP, 2], [None, 1]]})
        with mock.patch.object(work_, "_owners", side_effect=work_._owners) as asked:
            snaps = read(text, text, text)
            self.assertEqual(asked.call_count, 0)
            for _ in range(2):
                self.assertEqual(snaps[-1].owners, (("keep.py", ((STEP, 2), (None, 1))),))
            self.assertEqual(asked.call_count, 1)

    def test_a_file_named_as_the_records_own_keys_is_read_as_the_whole_record_says(self):
        odd = ("session", "rules", "owners", "taken", 'a", "session": "b', "z.py")
        for one in (WHOLE, work_.UNREAD, [[OTHER, 3]]):
            for two in (WHOLE, work_.UNREAD, [[STEP, 1]]):
                owners = {path: one if n % 2 else two for n, path in enumerate(odd)}
                for more in ({}, {"rules": RULES}, {"taken": {"session": [[1, 1, STEP, True, "f" * 40, 1, 2, ""]]}}):
                    with self.subTest(one=one, two=two, more=sorted(more)):
                        (snap,) = read(record(owners, **more))
                        self.assertEqual(snap.owners, work_._owners(owners))
                        self.assertEqual((snap.session, snap.carries), ("made-up", (STEP,)))
                        self.assertEqual(snap.rules, more.get("rules", {}))
                        self.assertEqual(len(snap.taken), len(more.get("taken", {})))

    def test_none_kept_none_in_form_and_nothing_owned_stay_apart(self):
        (none,), (empty,), (unformed,) = (read(record(owners)) for owners in (None, {}, {"keep.py": [[STEP, 0]]}))
        self.assertEqual((none.owners, empty.owners, unformed.owners), (None, (), None))
        self.assertIsNone(work_.Kept("{").read())  # no hook writes such a text
        out_of_order = json.dumps({"owners": {"keep.py": [[STEP, 1]]}, "kind": "turn", "session": "made-up"})
        (found,) = read(out_of_order)
        self.assertEqual(found.owners, (("keep.py", ((STEP, 1),)),))

    def test_a_prompt_after_many_turns_reads_no_more_of_them_than_after_a_few(self):
        scene, counts = planned(self), []
        scene.turn(lambda: work(scene, KEEPS, "def keep(notes):\n    return notes\n"))
        for turns in (range(1), range(1, 4)):
            for n in turns:
                scene.turn(lambda n=n: scene.write("README.md", f"Notes, {n}.\n"))
            with mock.patch.object(work_, "_owners", side_effect=work_._owners) as asked:
                scene.hook("UserPromptSubmit", prompt="Made up.")
            counts.append(asked.call_count)
        self.assertEqual(counts[0], counts[1])
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        self.assertEqual(states(scene)[FINDS], "unread")


if __name__ == "__main__":
    unittest.main()
