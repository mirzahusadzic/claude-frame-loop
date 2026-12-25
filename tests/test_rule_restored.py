"""A path rule follows the files themselves: a file of it changed is broken until it stands as it did, by whoever puts
it back, or until the person changes it by their own hand; and a turn that breaks one is sent back once."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from reviewed import KEEPS, RULE, ends, planned
from scene import by_paths, declared, entry, lay, on_item

from frameloop import hold, hooks, machine, work

KEPT, OLD, NEW = "kept/old.md", "As it was.\n", "Changed.\n"
WAY = "put those files back as they were; where the work needs the change, change nothing more of them and tell the "
WAY += "person why, as the person decides"


class RuleTests(unittest.TestCase):
    def ruled(self, **more):
        """A plan whose rule keeps the folder `kept`, with one file in it, approved and a prompt sent."""
        scene = planned(self, rule=["kept/*"], **{"command": None, **more})
        ends(scene)
        scene.write(KEPT, OLD)  # the person's own, there as the next turn begins
        scene.hook("UserPromptSubmit", prompt="Made up.")
        return scene

    def turn(self, scene, prompted=True, went_on=False, **files):
        """The turn's end after these files are written, or taken away with None, a turn that went on where the last
        end held it open: whether it held the turn open, and the rule's row of the block, or how many checks held,
        None where it shows neither."""
        for name, text in files.items():
            path = {"kept": KEPT, "more": "kept/more.md", "other": "other.py"}[name]
            (scene.project / path).unlink() if text is None else scene.write(path, text)
        out, block = ends(scene, stop_hook_active=went_on)
        if prompted:
            scene.hook("UserPromptSubmit", prompt="Made up.")
        lines = [" ".join(line.split()) for line in block.split("\n")]
        rows = [line for line in lines if RULE in line] or [line for line in lines if line.startswith("✓ held")]
        self.assertLessEqual(len(rows), 1, block)
        return out.get("decision") == "block", rows[0] if rows else None

    def failing(self, scene):
        """The paths the newest turn's end keeps as broken, and whether the rule's last result is a failure."""
        rules = hold.last_rules(work.chain(scene.project, scene.where))
        failed = [each["name"] for each in machine.lasts(scene.where).values() if each["kind"] == "path"]
        return sorted(path for files in rules.values() for path in files), failed == [RULE]

    def holds(self, scene, said):
        self.assertIn(said, ("✓ held commands 1 of 1", "✓ held commands 2 of 2"))
        self.assertEqual(self.failing(scene), ([], False))

    def broken(self, scene, said, *paths):
        self.assertEqual(said, f"✗ failed {RULE} · kept/* · touched: {', '.join(paths)}")
        self.assertEqual(self.failing(scene), (list(paths), True))


class RestoredTests(RuleTests):
    """What puts a file back, whoever does it."""

    def test_a_file_put_back_counts_as_kept_in_that_same_turn(self):
        for name, text, was in (("kept", NEW, OLD), ("kept", None, OLD), ("more", NEW, None)):
            with self.subTest(file=name, text=text):
                scene = self.ruled()
                path = {"kept": KEPT, "more": "kept/more.md"}[name]
                self.broken(scene, self.turn(scene, **{name: text})[1], path)  # changed, taken away or made
                held, said = self.turn(scene, **{name: was})
                self.assertFalse(held)
                self.holds(scene, said)

    def test_a_turn_that_changes_a_file_and_puts_it_back_breaks_nothing(self):
        scene = self.ruled()
        scene.write(KEPT, NEW)
        held, said = self.turn(scene, kept=OLD, other="notes = []\n")
        self.assertFalse(held)
        self.holds(scene, said)

    def test_files_put_back_one_by_one_hold_once_the_last_is(self):
        scene = self.ruled()
        self.broken(scene, self.turn(scene, kept=NEW, more=NEW)[1], "kept/more.md", KEPT)
        self.broken(scene, self.turn(scene, more=None)[1], KEPT)
        self.holds(scene, self.turn(scene, kept=OLD)[1])

    def test_a_file_the_commands_of_a_turns_end_put_back_holds_at_the_next_with_no_work_changed(self):
        scene = self.ruled(command=f"printf 'As it was.\\n' > {KEPT}")
        scene.declare("", KEEPS)
        scene.write("keep.py", "notes = []\n")
        scene.done(KEEPS)
        self.broken(scene, self.turn(scene, kept=NEW)[1], KEPT)  # as the turn left it, before its commands
        self.holds(scene, self.turn(scene)[1])
        self.assertIsNone(self.turn(scene)[1])  # and told once


class LeftTests(RuleTests):
    """A file left broken."""

    def test_a_file_left_broken_keeps_its_rule_broken_whatever_else_changes(self):
        scene = self.ruled()
        self.turn(scene, kept=NEW)
        for n in range(2):
            self.broken(scene, self.turn(scene, other=f"notes = [{n}]\n")[1], KEPT)
        self.assertIsNone(self.turn(scene)[1])  # nothing changed: nothing new to show
        self.assertEqual(self.failing(scene), ([KEPT], True))  # and it stands as it was
        self.assertIn(RULE, "\n".join(hooks.frame_told(scene.project).splitlines()))
        self.holds(scene, self.turn(scene, kept=OLD)[1])

    def test_what_the_person_changes_between_two_turns_is_theirs(self):
        scene = self.ruled()
        self.turn(scene, prompted=False, other="notes = []\n")
        scene.write(KEPT, NEW)  # by their own hand, before their next prompt
        scene.hook("UserPromptSubmit", prompt="Made up.")
        held, said = self.turn(scene, other="notes = [1]\n")
        self.assertFalse(held)
        self.holds(scene, said)
        self.broken(scene, self.turn(scene, kept=OLD)[1], KEPT)  # what they left is what stands from then on

    def test_a_broken_file_the_person_changes_is_as_they_leave_it(self):
        scene = self.ruled()
        self.assertTrue(self.turn(scene, prompted=False, kept=NEW, more=NEW)[0])
        self.assertFalse(self.turn(scene, prompted=False, went_on=True)[0])  # the agent leaves it so
        scene.write(KEPT, "Mine.\n")
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.broken(scene, self.turn(scene, other="notes = []\n")[1], "kept/more.md")  # the other as before


class SentBackTests(RuleTests):
    """What a broken rule does to the turn."""

    def test_the_turn_that_breaks_a_rule_is_sent_back_once(self):
        for on in (True, False):  # the person's switch says nothing of what a command or a path rule shows
            with self.subTest(on=on):
                scene = self.ruled(on=on)
                held, said = self.turn(scene, kept=NEW)
                self.assertTrue(held)
                self.broken(scene, said, KEPT)
                self.assertFalse(self.turn(scene, other="notes = []\n")[0])  # told, and never sent back again
                self.assertFalse(self.turn(scene, kept="Changed once more.\n")[0])
                self.assertTrue(self.turn(scene, more=NEW)[0])  # another file of it broken: another break

    def test_the_way_back_is_told_with_the_other_ways_as_a_session_starts(self):
        scene = self.ruled()
        out = scene.hook("SessionStart", source="startup")
        self.assertIn(f"  failed, touched: <files> → {WAY}\n", out["hookSpecificOutput"]["additionalContext"])

    def test_a_turn_held_open_goes_on_with_no_prompt_and_what_it_changes_is_its_own(self):
        scene = self.ruled()
        self.assertTrue(self.turn(scene, prompted=False, kept=NEW)[0])
        scene.write("kept/more.md", NEW)  # the agent goes on
        scene.hook("UserPromptSubmit", prompt="And tidy up.")  # a line the person sends as it works
        held, said = self.turn(scene, went_on=True)
        self.assertFalse(held)  # sent back once already
        self.broken(scene, said, "kept/more.md", KEPT)

    def test_a_broken_rule_keeps_its_plans_tasks_open(self):
        scene = self.ruled()
        self.turn(scene, kept=NEW)
        self.assertTrue(hooks.see(scene.project).failing)
        self.turn(scene, kept=OLD)
        self.assertFalse(hooks.see(scene.project).failing)


class BesideTests(RuleTests):
    """Two sessions in one project, and a rule approved while a turn goes on."""

    def test_what_a_turn_breaks_before_another_sessions_prompt_is_told_at_its_own_end(self):
        scene = self.ruled()
        first, scene.session = scene.session, "beside"
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.session = first
        self.holds(scene, self.turn(scene, prompted=False, other="notes = []\n")[1])
        scene.write(KEPT, NEW)  # the other session's, still in its turn
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.assertFalse(self.turn(scene, prompted=False, other="notes = [1]\n")[0])  # not this session's
        scene.session = "beside"
        held, said = self.turn(scene)
        self.assertTrue(held)
        self.broken(scene, said, KEPT)

    def test_a_rule_approved_in_the_middle_of_a_turn_is_held_from_there(self):
        scene = planned(self, command=None)
        scene.write(KEPT, NEW)  # before any rule kept it
        items = [
            declared("T9", "The notes are counted, the kept ones left alone."),
            entry("W9", "A count follows each note.", rests=[on_item("T9")]),
            entry("U9", RULE, by_paths(RULE, ["kept/*"])),
        ]
        kept = scene.propose(lay(items, [("The notes are counted.", ["W9"])], title="Count the notes"))
        self.assertIsNotNone(kept["id"], kept)
        _, shown = scene.by_hand("show", kept["id"])
        ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
        self.assertEqual(scene.approving(kept["id"], "--ticked", ticked)[0], 0)
        scene.hook("UserPromptSubmit", prompt="Approved.")  # as the band sends it
        self.holds(scene, self.turn(scene, prompted=False, other="notes = []\n")[1])
        scene.hook("UserPromptSubmit", prompt="Made up.")
        self.broken(scene, self.turn(scene, kept=OLD)[1], KEPT)


class KeptTests(RuleTests):
    """What the turn's record keeps of a rule."""

    def test_a_record_with_no_rules_or_rules_out_of_form_starts_afresh(self):
        self.assertEqual(work._path_rules({"a": {"kept/x": "100644:1", "kept/y": None}})["a"]["kept/y"], None)
        for said in (None, [], {"a": 1}, {"a": {"kept/x": 1}}):
            with self.subTest(said=said):
                self.assertEqual(work._path_rules(said), {})

    def test_the_rules_broken_are_carried_on_by_a_turn_that_changes_nothing(self):
        scene = self.ruled()
        self.turn(scene, kept=NEW)
        self.turn(scene)
        self.turn(scene)
        self.broken(scene, self.turn(scene, other="notes = []\n")[1], KEPT)

    def test_where_git_has_lost_the_tree_before_the_broken_files_are_carried_on(self):
        scene = self.ruled()
        self.turn(scene, prompted=False, kept=NEW)
        tree = work.chain(scene.project, scene.where).snaps[-1].tree
        scene.write("other.py", "notes = []\n")
        (scene.where / "objects" / tree[:2] / tree[2:]).unlink()
        ends(scene)
        self.assertEqual(self.failing(scene)[0], [KEPT])


if __name__ == "__main__":
    unittest.main()
