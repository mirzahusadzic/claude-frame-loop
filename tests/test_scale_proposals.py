"""What a session start and a prompt read when the machine holds many proposals, and never a proposal's contents."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from pathlib import Path
from unittest import mock

import scale
from scene import planned

from frameloop import host, machine, proposal


class ProposalTests(unittest.TestCase):
    def test_a_prompt_and_a_session_start_read_no_proposal_with_two_hundred_kept(self):
        empty = scale.make_scene(self, 1)
        many = scale.make_scene(self, 1)
        for _ in range(200):
            proposal.keep(many.where, planned())
        for scene in (empty, many):  # the frame each scene wrote by hand is told once, and no event counted tells it
            scene.hook("SessionStart", source="startup")

        def run(scene):
            real = host.state
            states = []

            def counted(path, *args, **more):
                if Path(path).parent == scene.where / machine.PROPOSALS:
                    states.append(str(path))
                return real(path, *args, **more)

            result = []
            with mock.patch.object(host, "state", side_effect=counted):
                with mock.patch.object(proposal, "read", wraps=proposal.read) as read:
                    for name, more in scale.EVENTS:
                        at, reads = len(states), read.call_count
                        with scale.measured(scene) as held:
                            scene.hook(name, **more)
                        result.append((name, held.counts(), held.reads, len(states) - at, read.call_count - reads))
            return result

        empty_runs = run(empty)
        many_runs = run(many)
        self.assertTrue(all(reads == 0 for _, _, _, _, reads in (*empty_runs, *many_runs)))
        self.assertTrue(all(states == 0 for _, _, _, states, _ in empty_runs))
        for (name, empty_counts, _, empty_states, _), (other, many_counts, _, _, _) in zip(empty_runs, many_runs):
            self.assertEqual(name, other)
            self.assertEqual(
                (empty_counts.opened, empty_counts.parsed, empty_counts.processes),
                (many_counts.opened, many_counts.parsed, many_counts.processes),
            )
            self.assertEqual(many_counts.calls, 0)
            self.assertEqual(empty_states, 0)
        at = {name: states for name, _, _, states, _ in many_runs}
        print(
            f"proposals: start state reads={at['SessionStart']}, prompt state reads={at['UserPromptSubmit']}, "
            f"all events={sum(at.values())}, proposal content reads=0"
        )


if __name__ == "__main__":
    unittest.main()
