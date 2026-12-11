"""Scaled frames, blocks and statuses: many plans, tasks, pieces, parts and holds, and words outside the form.

Each test covers one case with valid frame v2 JSON built directly, ticks made with `scene.approve("")`, and the
check switched off so no reader runs. Status and line go through the real `hooks/hand.sh`; the block goes through a
real Stop hook after a real change of the work, since a turn's end with no change tells no block. A close of many
tasks at once is not covered here: closes are proposal/picker behaviour owned by the Node file, so the Python
emphasis stays on scaled frames, blocks and statuses.
"""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import unittest
from pathlib import Path

import launch
from scene import Scene, claim, frame

from frameloop import cells, claims, hooks, machine, now, reading, words
from frameloop import piece as piece_mod

ROOT = Path(__file__).resolve().parent.parent
HAND = ROOT / "hooks" / "hand.sh"


def hand(scene, *argv):
    """The band's real command line in the project: text for `status`, JSON for `line`."""
    done = launch.run(HAND, *argv, cwd=scene.project, capture_output=True, text=True, env={**os.environ})
    assert done.returncode == 0, (done.stderr or done.stdout).strip()
    out = done.stdout.strip()
    try:
        return json.loads(out)
    except ValueError:
        return out


def prepare(test, held):
    """A project holding `held` as its frame, everything ticked, the check off so nothing is ever read."""
    scene = Scene(test)
    scene.frame(held)
    scene.commit()
    if "" in claims.load(scene.project).frames:
        scene.approve("")
    machine.set_switch(scene.where, False)
    return scene


def touch(scene):
    """A real change of the work inside the turn, outside the plan: the turn's end touches no task."""
    scene.write("scratch.txt", "a note\n")


def every(scene):
    """The block a turn's end draws where it touched every task, so each is listed: the turn's end's own writer, so
    the layout held at scale is the one the person reads."""
    return hooks._pieces_block(hooks.see(scene.project), now.Spent(0, 0, 0, None), [], [], [])[0]


def numbered(rows):
    """Each task row's numbered core, the block's own `n  words`, once per row."""
    return [
        (words.BLOCK_EXTRA_TASK if extra else words.BLOCK_TASK).format(n=n, words=said)
        for n, extra, said, _, _, _ in rows
    ]


def sourced(rows):
    """Each task row as `/frame-loop` lists it, from the same source the line answers with."""
    return [words.open_task(n, said, state, detail, extra) for n, extra, said, state, detail, _ in rows]


def prefixes(block, cores):
    """The state column before each numbered core, one entry per core."""
    found = []
    for core in cores:
        lines = [line for line in block.splitlines() if core in line]
        assert len(lines) == 1, core
        found.append(lines[0][: lines[0].index(core)])
    return found


def scaled_frame(nplans):
    """One above-pieces task and one command-only piece per plan, each plan marked with its own id."""
    taken, held = [], []
    for i in range(nplans):
        plan = f"plan-{i:02d}"
        task = f"Count the clients for batch {i:02d}."
        piece = f"Tally file {i:02d} lists each count."
        taken += [{**claim(task, owner="parts", step=None), "plan": plan}, {**claim(piece, step=None), "plan": plan}]
        held.append({"words": f"Run ledger audit {i:02d}.", "command": "true", "piece": piece, "plan": plan})
    return frame("", taken, held)


def task_labels(ident):
    """A declared commitment's labels as a task row above the pieces keeps them."""
    return {
        "id": ident,
        "layer": "user_posture",
        "role": "commitment",
        "provenance": "declared",
        "status": "established",
        "rests": [],
    }


def piece_labels(rests, parts=()):
    """A piece's own row labels: the tasks it rests on, and the parts it reads."""
    return {
        "step": 1,
        "rests": [{"kind": "item", "id": ident} for ident in rests],
        **({"parts": list(parts)} if parts else {}),
    }


def seen_part(ident, said):
    """A part read in the work, in its check's words."""
    return {
        "id": ident,
        "words": said,
        "layer": "implementation",
        "role": "implementation",
        "provenance": "proposed",
        "status": "proposed",
        "rests": [],
        "check": {"how": "seen", "words": said},
    }


def mapped_frame(ntasks, npieces, nparts=0, nholds=0):
    """Tasks above, `npieces` pieces all resting on the first task, one piece carrying `nparts` seen parts."""
    taken, held = [], []
    for t in range(1, ntasks + 1):
        taken.append(
            {
                **claim(f"Count the clients for batch {t:02d}.", owner="parts", step=None),
                "plan": "plan-00",
                "ledger": task_labels(f"T{t:02d}"),
            }
        )
    for p in range(1, npieces + 1):
        piece = f"Tally file {p:02d} lists each count."
        parts = (
            [seen_part(f"PP{k:02d}", f"Tally file {p:02d} lists count {k:02d}.") for k in range(1, nparts + 1)]
            if p == 1
            else []
        )
        taken.append({**claim(piece, step=None), "plan": "plan-00", "ledger": piece_labels(["T01"], parts)})
    names = [f"Tally file {p:02d} lists each count." for p in range(1, npieces + 1)]
    for h in range(1, nholds + 1):
        held.append(
            {
                "words": f"Run ledger audit {h:02d}.",
                "command": "true",
                "piece": names[(h - 1) % len(names)],
                "plan": "plan-00",
            }
        )
    return frame("", taken, held)


class ScaledScreensTests(unittest.TestCase):
    def test_scaled_plans_have_no_duplicate_rows_and_line_count_equals_block(self):
        for nplans in (1, 40):
            with self.subTest(plans=nplans):
                scene = prepare(self, scaled_frame(nplans))
                tree = claims.load(scene.project)
                self.assertEqual(claims.plans(tree.frames[""]), {f"plan-{i:02d}" for i in range(nplans)})
                status = hand(scene, "status")
                self.assertEqual(status, hooks.frame_told(scene.project))
                for row in tree.frames[""]["claims"]:
                    self.assertEqual(status.count(row["words"]), 1)
                turned = scene.person(lambda scene=scene: touch(scene))
                block = every(scene)
                rows = hooks._task_rows(hooks.see(scene.project))
                cores = numbered(rows)
                self.assertFalse(any(core in turned for core in cores))  # a change outside the plan lists no task
                self.assertEqual(len(cores), len(set(cores)))  # no duplicate rows
                for core in cores:
                    self.assertEqual(block.count(core), 1)
                widths = {cells.cells(prefix) for prefix in prefixes(block, cores)}
                self.assertEqual(len(widths), 1)  # the state column is one column in cells
                line = hand(scene, "line", scene.session)
                self.assertEqual(line["tasks"], sourced(rows))  # count equals the block's rows
                self.assertEqual(len(set(line["tasks"])), len(rows))  # once each

    def test_scaled_tasks_pieces_parts_and_commands_count_equals_with_no_duplicate(self):
        for ntasks, npieces in ((1, 1), (60, 30)):
            with self.subTest(tasks=ntasks, pieces=npieces):
                scene = prepare(self, mapped_frame(ntasks, npieces))
                tree = claims.load(scene.project)
                raw = (scene.project / claims.file_of("")).read_bytes()
                self.assertLessEqual(len(raw), claims.FRAME_BYTES)
                block = every(scene)
                rows = hooks._task_rows(hooks.see(scene.project))
                cores = numbered(rows)
                self.assertEqual(len(rows), ntasks)  # task lines count 1, then 60
                self.assertEqual(len(cores), len(set(cores)))  # and no duplicate
                for core in cores:
                    self.assertEqual(block.count(core), 1)
                _, keeps = piece_mod.numbered(tree)
                self.assertEqual(len(keeps), npieces)  # Work/piece mapping 1, then 30
                self.assertTrue(all(numbers == [1] for numbers in keeps.values()))
        scene = prepare(self, mapped_frame(60, 30, nparts=20, nholds=40))
        tree = claims.load(scene.project)
        raw = (scene.project / claims.file_of("")).read_bytes()
        self.assertLessEqual(len(raw), claims.FRAME_BYTES)
        piece = next(
            each
            for each in tree.frames[""]["claims"]
            if each["owner"] == "work" and len(each["ledger"].get("parts", ())) == 20
        )
        self.assertEqual(len(piece["ledger"]["parts"]), 20)
        parts, tasks, _ = reading.cost(tree.frames[""]["claims"], {piece["words"]})
        self.assertEqual((parts, tasks), (20, 1))  # 20 parts read, resting on one task; cost reads nothing
        self.assertEqual(scene.calls("gadfly"), [])  # no model was called
        status = hand(scene, "status")
        holds = [line for line in status.splitlines() if line.startswith(words.HOLD_COMMAND.split("{whose}")[0])]
        self.assertEqual(len(holds), 40)  # 40 held commands are 40 rows in the status
        said = words.pieces_block(0, [], [(f"audit {h}", "held", None, (), False) for h in range(40)])
        self.assertIn(words.BLOCK_CHECKS.format(n=40, m=40), said)  # one summary, and count equals

    def test_status_block_and_line_agree_on_same_state_in_one_column_widths(self):
        cjk = "Wire the 低 latency path for the north region 🚀."
        self.assertNotEqual(cells.cells(cjk), len(cjk))
        for nplans in (1, 40):
            with self.subTest(plans=nplans):
                taken, held = [], []
                for i in range(nplans):
                    plan, task = f"plan-{i:02d}", (cjk if i == 0 else f"Count the clients for batch {i:02d}.")
                    piece = f"Tally file {i:02d} lists each count."
                    taken += [
                        {**claim(task, owner="parts", step=None), "plan": plan},
                        {**claim(piece, step=None), "plan": plan},
                    ]
                    held.append(
                        {"words": f"Run ledger audit {i:02d}.", "command": "true", "piece": piece, "plan": plan}
                    )
                scene = prepare(self, frame("", taken, held))
                status = hand(scene, "status")
                scene.person(lambda scene=scene: touch(scene))
                block = every(scene)
                line = hand(scene, "line", scene.session)
                rows = hooks._task_rows(hooks.see(scene.project))
                cores = numbered(rows)
                self.assertEqual(line["tasks"], sourced(rows))  # exactly the source rows, once each
                for n, extra, said, state, _, _ in rows:
                    named = words.TASK_STATES[state]  # same state in every view
                    core = (words.BLOCK_EXTRA_TASK if extra else words.BLOCK_TASK).format(n=n, words=said)
                    self.assertIn(named, next(line for line in block.splitlines() if core in line))
                    self.assertIn(named, next(line for line in status.splitlines() if said in line))
                widths = {cells.cells(prefix) for prefix in prefixes(block, cores)}
                self.assertEqual(len(widths), 1)  # one column in cells, CJK and emoji words alike

    def test_unshown_words_leave_one_inert_fault_line_and_valid_marks_keep_widths_in_one_column(self):
        bad = [
            "Tab\tinside.",
            'Quote "a\nb" loudly.',
            "Control\x01here.",
            "Bidi ‮here.",
            "Lone mark a͏here.",
            "Stray emoji a️here.",
        ]
        scene = prepare(self, frame("", [claim(said, step=None) for said in bad], []))
        tree = claims.load(scene.project)
        self.assertEqual(tree.frames, {})
        status = hand(scene, "status")
        faults = [line for line in status.splitlines() if line.startswith("frame-loop: .frame/frame.json · ")]
        self.assertEqual(len(faults), 1)  # exactly one inert fault line, not many drawn rows
        block = scene.person(lambda scene=scene: touch(scene))
        block_faults = [line for line in block.splitlines() if line.startswith("frame-loop: .frame/frame.json · ")]
        self.assertEqual(len(block_faults), 1)
        self.assertNotIn("Tab\tinside.", status + block)  # a newline inside quotes is no second row
        self.assertEqual(words.inert("a\tb"), "a\\u0009b")  # controls are neutralized
        self.assertEqual(words.inert("Control\x01here."), "Control\\u0001here.")
        self.assertEqual(cells.cells(words.inert("a\tb")), len(words.inert("a\tb")))
        rtl, mark = "סדר את ההערות לפי הסדר.", "Café counts are kept per client."
        scene = prepare(self, frame("", [claim(rtl, owner="parts", step=None), claim(mark, step=None)], []))
        tree = claims.load(scene.project)
        self.assertEqual(tree.faults, {})
        status, block = hand(scene, "status"), every(scene)
        rows = hooks._task_rows(hooks.see(scene.project))
        cores = numbered(rows)
        for said in (rtl, mark):
            self.assertEqual(sum(said in line for line in status.splitlines()), 1)  # one row each
            self.assertEqual(block.count(next(core for core in cores if said in core)), 1)
        self.assertNotEqual(cells.cells(mark), len(mark))
        widths = {cells.cells(prefix) for prefix in prefixes(block, cores)}
        self.assertEqual(len(widths), 1)  # cell alignment holds with RTL and combining marks


if __name__ == "__main__":
    unittest.main()
