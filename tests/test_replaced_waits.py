"""What the last look at a step whose code later steps replaced costs a turn's end."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import collections
import unittest
from unittest import mock

from reviewed import answers, asked, planned
from test_replaced_code import Replaced

from frameloop import piece, work


class CostTests(Replaced):
    def test_each_change_is_followed_once_as_the_plan_ends(self):
        steps = [(f"Part {n} is written.", {f"Part {n} is there.": f"T{n + 1}"}) for n in range(6)]
        scene = planned(self, steps=steps, tasks=tuple(f"Part {n} works." for n in range(6)))
        answers(scene, "yes")
        for n, (said, _) in enumerate(steps):
            with mock.patch.object(piece, "_steps", wraps=piece._steps) as compared:
                self.next(scene, said, f"def part_{n}():\n    return {n}\n", path=("keep.py", "find.py")[n % 2])
        self.assertEqual(len(asked(scene)), 7)  # a review a step, and the one last look for the four replaced
        pairs = collections.Counter(tuple(map(tuple, call.args)) for call in compared.call_args_list)
        self.assertLessEqual(max(pairs.values()), 3, pairs.most_common(3))

    def test_what_is_kept_is_let_go_as_the_next_event_begins(self):
        made = mock.Mock(side_effect=["first", "second"])
        self.assertEqual([work.once(("kept",), made) for _ in range(2)], ["first", "first"])
        work.forget()
        self.assertEqual(work.once(("kept",), made), "second")


if __name__ == "__main__":
    unittest.main()
