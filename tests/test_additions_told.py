"""What a plan's work added beyond what the person approved is told in the plan's report beside its tasks, for as long
as it holds, also once its plan finished with one the reader is not certain of. The reader goes by a rule and is no
model (`test_added.by_rule`), so these tests hold what is told of a finding, never how often a reviewer is right."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest
from unittest import mock

from reviewed import added_asked, answers, approve_plan, ends, session_told, states, told
from scene import SEEN, by_command, declared, entry, lay
from test_added import CLEAN, HALF, KEEPS, NEWLY, SAVES, SAVING, STEP, TASK, R, T, by_rule, laid, pressed
from test_added_more import locked
from test_plan_in_crossings import asked as kept_line
from test_whole_task import made

from frameloop import added, hooks, machine, review, words

SAVED = f"«{NEWLY}» | search.js:2"
RUNS = entry("C1", "The second file loads.", by_command("Run it.", "true"), T)
MAYBE = f"{SAVED} · {words.ADDED['unsure']}"


def finished(test):
    """A plan that finished with an addition the reader is not certain of, as its task holds a command of it and so was
    not sent: the scene."""
    scene = laid(test, [R, entry("C1", "It runs.", by_command("Run it.", "true"), T)], [(STEP, ["R1", "C1"])], MAY)
    made(scene, (STEP, "search.js", SAVING))
    ends(scene)
    assert hooks.see(scene.project).tree.over
    return scene


MAY = (("T1", "The search finds notes where that is true."),)


def ended(test, text, *tasks, tries=1):
    """A plan of one search ended with `text` as its code, and what the person reads of that; `tasks` are the reviewer's
    answers to the task in its own words, a yes where none is given. One turned down is written anew `tries` times, as
    the agent is sent back for it twice."""
    scene = laid(test, [R], [(STEP, ["R1"])])
    if tasks:
        answers(scene, "yes", tasks=tasks)
    for n in range(tries):
        made(scene, (STEP, "search.js", f"{text}// {n}\n" if n else text))
        block = ends(scene, stop_hook_active=n > 0)[1]
    return scene, block


def beyond(block):
    """The rows of a report that tell what the work added, each with the lines under its words."""
    lines, found = block.split("\n"), []
    for n, line in enumerate(lines):
        if line.startswith("  ◦ addition "):
            said = line[len("  ◦ addition ") :].strip()
            found.append(" | ".join([said, lines[n + 1].strip()] if said.startswith("«") else [said]))
    return found


def approve(scene, items, order, asked="Made up."):
    """A new plan of the person's request, approved whole as the picker has it."""
    kept = scene.propose(lay(items, order, asked=asked))
    held = scene.by_hand("show", kept["id"])[1]["proposal"]
    code, said = scene.approving(kept["id"], "--ticked", ",".join(map(str, range(len(held["items"])))))
    assert code == 0, said
    scene.hook("UserPromptSubmit", prompt="Go on.")


def asked_for(scene):
    """What a person who types /frame-loop reads of the additions: how many its first line counts, and the rows."""
    line = scene.by_hand("line", scene.session)[1]
    return line["added"], beyond("\n".join(line["tasks"]))


class ReportTests(unittest.TestCase):
    def test_a_done_search_one_that_saves_and_half_a_search_that_saves_get_three_reports(self):
        by_rule(self)
        scene, plain = ended(self, CLEAN)
        self.assertRegex(plain, r"^frame-loop · 1 of 1 task passed · \d+ s · ")
        self.assertEqual((beyond(plain), states(scene)[TASK]), (["none found"], "fulfilled"))
        scene, more = ended(self, SAVING)
        self.assertRegex(more, r"^frame-loop · 1 of 1 task passed · 1 addition · \d+ s · ")
        self.assertEqual((beyond(more), states(scene)[TASK]), ([SAVED], "fulfilled"))
        no = "The lines look in the title alone."
        scene, half = ended(self, HALF, told(("no", no)), tries=3)
        self.assertRegex(half, r"^frame-loop · none of 1 task passed · 1 addition · \d+ s · ")
        self.assertIn(f"✗ failed    1  {TASK}\n                 «{no}»", half)
        self.assertTrue(beyond(half)[0].startswith(SAVED))
        self.assertEqual(states(scene)[TASK], "open")


class StandingTests(unittest.TestCase):
    def test_a_repair_takes_an_addition_away_and_a_finished_plan_keeps_its_own(self):
        by_rule(self)
        no = told(("no", "It looks in the title alone."))
        scene, half = ended(self, HALF, no, no, no, "yes", tries=3)
        self.assertEqual((beyond(half)[0][: len(SAVED)], asked_for(scene)), (SAVED, (["1 addition"], [SAVED])))
        made(scene, (STEP, "search.js", CLEAN))
        self.assertEqual(asked_for(scene), ([], []))  # the step is under way again
        self.assertEqual(beyond(ends(scene)[1]), ["none found"])
        self.assertEqual((asked_for(scene), states(scene)[TASK]), (([], []), "fulfilled"))
        scene = finished(self)
        scene.write("search.js", CLEAN)  # by the person's own hand, once the plan is over
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        self.assertEqual(asked_for(scene), (["1 possible addition"], [f"{MAYBE} · file changed later"]))


class Case(unittest.TestCase):
    def setUp(self):
        by_rule(self)

    def ends(self, items, order, *work, files=()):
        """What the person reads as a plan of these items ends with this work, and what else its first step wrote."""
        scene = laid(self, items, order)
        scene.declare("", order[0][0])
        for path, text in files:
            scene.write(path, text)
        made(scene, *work)
        return ends(scene)[1]


class LaterTests(Case):
    """For how long an addition is shown, and where."""

    def one(self, *more):
        return ended(self, SAVING, *more)[0]

    def test_a_new_session_and_the_status_tell_it_and_the_line_above_the_prompt_does_not(self):
        scene = self.one()
        said = f"frame-loop · addition · «{NEWLY}» · search.js:2"
        scene.session = "a-made-up-session-after-it"
        told_first = scene.hook("SessionStart", source="startup")["hookSpecificOutput"]["additionalContext"]
        self.assertIn(f"{said} · {words.ADDED['theirs']}", told_first.split("\n"))
        self.assertIn(said, scene.by_hand("status")[1].split("\n"))
        self.assertEqual(asked_for(scene), (["1 addition"], [SAVED]))
        line = scene.by_hand("line", scene.session)[1]
        self.assertNotIn("addition", json.dumps([line["line"], line["alert"], line["flags"], line["tension"]]))

    def test_a_tool_call_carries_it_on_and_nothing_found_is_not_told_again(self):
        scene = self.one()
        scene.call(lambda: scene.write("notes.md", "Made up.\n"))
        self.assertEqual(asked_for(scene), (["1 addition"], [SAVED]))
        scene, _ = ended(self, CLEAN)
        self.assertEqual(asked_for(scene), ([], []))
        self.assertNotIn("addition", scene.by_hand("status")[1])

    def test_where_git_cannot_say_an_addition_stands_with_no_word_that_its_file_changed(self):
        scene = finished(self)
        scene.write("search.js", SAVING + "// more\n")
        scene.hook("UserPromptSubmit", prompt="I changed it.")
        self.assertEqual(asked_for(scene), (["1 possible addition"], [f"{MAYBE} · file changed later"]))
        with mock.patch.object(added.work, "changed", side_effect=added.work.GitFailed()):
            seen = hooks.see(scene.project)
            self.assertEqual(
                [(each.record["added"][0]["at"], each.moved) for each in added.standing(seen)],
                [(["search.js:2"], frozenset())],
            )

    def test_the_next_approval_and_no_plan_that_only_waits_takes_a_finished_plan_and_its_additions_out(self):
        scene = finished(self)
        plan = [declared("T1", "Queries are kept."), entry("R1", SAVES, rests=T)], [(KEEPS, ["R1"])]
        scene.propose(lay(*plan, asked="Made up."))  # it waits in the picker, and the person asks how things stand
        for _ in range(2):
            scene.hook("UserPromptSubmit", prompt="Is it there?")
            ends(scene)
            self.assertEqual(asked_for(scene), (["1 possible addition"], [MAYBE]))
            self.assertIn("frame-loop · addition · " + MAYBE.replace(" | ", " · "), scene.by_hand("status")[1])
        approve(scene, *plan)
        self.assertEqual(asked_for(scene), ([], []))
        self.assertNotIn("frame-loop · addition", scene.by_hand("status")[1])

    def test_with_another_plan_in_the_project_each_addition_names_its_plan(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        approve_plan(
            scene, [(KEEPS, {SAVES: "T1"})], ("Queries are kept " + "for good " * 12 + "here.",), None, lead="X"
        )
        scene.hook("UserPromptSubmit", prompt="Go on.")
        made(scene, (STEP, "search.js", SAVING))
        self.assertEqual(beyond(ends(scene)[1]), [f"{SAVED} · the plan of «{TASK}»"])
        self.assertEqual(asked_for(scene), (["1 addition"], [f"{SAVED} · the plan of «{TASK}»"]))
        made(scene, (KEEPS, "keep.js", "localStorage.setItem('last', '');\n"))
        block = ends(scene)[1]
        self.assertRegex(beyond(block)[0], r"^none found · the plan of «Queries are kept (for good )+for goo…»$")
        self.assertIn("· 1 addition ·", block)  # it stands, though this report is of the other plan
        self.assertEqual(asked_for(scene), (["1 addition"], [f"{SAVED} · the plan of «{TASK}»"]))

    def test_a_changed_approval_ends_what_was_found_before_it(self):
        scene = self.one()
        self.assertEqual(asked_for(scene)[0], ["1 addition"])
        more = [declared("T1", TASK), R, entry("R2", SAVES, rests=T)]
        pressed(scene, more, [(STEP, ["R1", "R2"])], {"words": "Saving is wanted.", "about": TASK})
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual(asked_for(scene), ([], []))
        made(scene, (STEP, "search.js", SAVING))
        self.assertEqual(beyond(ends(scene)[1]), [f"{SAVED} · {words.ADDED['needed']}"])  # its row is approved now

    def test_a_plan_the_persons_own_answer_ended_is_told_after_the_next_turn_and_from_then_on(self):
        scene = laid(self, [R, entry("R2", "The search ends.", rests=T)], [(STEP, ["R1"]), (KEEPS, ["R2"])])
        made(scene, (STEP, "search.js", SAVING))
        self.assertEqual(beyond(ends(scene)[1]), [])
        pressed(scene, [], [], {"words": "Leave the rest.", "about": [KEEPS, TASK]})
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        self.assertEqual(asked_for(scene), ([], ["not reviewed · check still to come"]))
        self.assertEqual(beyond(ends(scene)[1]), [SAVED])
        scene.write("search.js", CLEAN)
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        self.assertEqual(asked_for(scene), (["1 addition"], [f"{SAVED} · file changed later"]))
        machine.set_switch(scene.where, False)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual(asked_for(scene), (["1 addition"], [f"{SAVED} · file changed later"]))

    def test_with_the_check_off_since_a_finished_plan_still_tells_its_own(self):
        scene = self.one()
        machine.set_switch(scene.where, False)
        scene.hook("UserPromptSubmit", prompt="Go on.")
        self.assertEqual(asked_for(scene), (["1 addition"], [SAVED]))
        ends(scene)
        self.assertEqual((asked_for(scene), len(added_asked(scene))), ((["1 addition"], [SAVED]), 1))

    def test_what_another_hand_wrote_or_took_out_of_the_records_is_not_told(self):
        for change in (lambda path: path.unlink(), lambda path: path.write_text(path.read_text("utf-8") + "\n")):
            scene = self.one()
            paths = [path for path in (scene.where / "reviews").rglob("*.json") if NEWLY in path.read_text("utf-8")]
            change(*paths)
            scene.hook("UserPromptSubmit", prompt="Go on.")
            self.assertEqual(asked_for(scene), ([], []))


class HeardTests(Case):
    """What Claude is told of an addition: the same as the person reads, and which is not its to change."""

    def lines(self, text):
        return [line for line in text.split("\n") if line.startswith("frame-loop · addition")]

    def acts(self, text):
        return [state for state, act in words.NEXT_ACTS if words.NEXT_ACT.format(state=state, act=act) in text]

    def heard(self, scene, event, **more):
        out = scene.hook(event, **more, **{hooks.ROOT: str(scene.project)})
        return out["hookSpecificOutput"]["additionalContext"]

    def test_claude_reads_with_the_next_message_what_the_report_said_and_that_no_possible_one_is_its_to_change(self):
        scene = laid(self, [R, RUNS], [(STEP, ["R1"]), (KEEPS, ["C1"])])
        made(scene, (STEP, "search.js", CLEAN), (KEEPS, "keep.js", "x;\n"))
        read = beyond(ends(scene)[1])
        self.assertEqual(len(read), 2)
        for told_of, rows in ((scene, read), (finished(self), [f"{MAYBE} · {words.ADDED['theirs']}"])):
            rows = [f"frame-loop · addition · {row}".replace(" | ", " · ") for row in rows]
            self.assertEqual(self.lines(session_told(told_of)), rows)
            self.assertNotIn("frame-loop · addition", session_told(told_of))  # once, as the report

    def test_claude_hears_of_a_failed_task_alone_while_it_mends_it_and_of_the_addition_after_that(self):
        no = told(("no", "It looks in the title alone."))
        left = f"frame-loop · addition · {SAVED} · {words.ADDED['theirs']}"
        for tries, end, more in ((1, words.BLOCK_GOES_ON, []), (3, "", [left])):
            scene, half = ended(self, HALF, no, tries=tries)
            self.assertEqual((len(beyond(half)), half.endswith(words.BLOCK_GOES_ON)), (len(more), bool(end)))
            heard = self.heard(scene, "UserPromptSubmit", prompt=scene.notice() if end else "Thanks.")
            self.assertEqual(self.lines(heard), [line.replace(" | ", " · ") for line in more])
            self.assertEqual(self.acts(heard), [words.NEXT_ACTS[0][0]])  # of the failed task alone

    def test_an_addition_asks_of_the_session_sent_back_for_it_alone_and_never_what_a_finding_of_a_lens_does(self):
        said = f"◦ Security   «{NEWLY}»\n             search.js:2"
        self.assertEqual(len(self.acts("\n".join(words.acts(said)))), 1)
        self.assertEqual(words.acts(said.replace("Security", "addition")), [])
        scene, _ = ended(self, SAVING)
        (state,) = self.acts(self.heard(scene, "UserPromptSubmit", prompt=scene.notice()))
        self.assertEqual(state[:11], "an addition")
        scene.session = "a-made-up-session-after-it"
        first = self.heard(scene, "SessionStart", source="startup")
        said = f"frame-loop · addition · «{NEWLY}» · search.js:2"
        self.assertEqual(self.lines(first), [f"{said} · {words.ADDED['theirs']}"])
        self.assertEqual(self.acts(first), [])
        self.assertEqual(self.lines(scene.by_hand("status")[1]), [said])  # which the person reads too

    def test_the_line_asked_for_in_crossings_counts_the_plans_additions(self):
        for scene, of, more in (
            (finished(self), MAY[0][1], " · 1 possible addition"),
            (ended(self, CLEAN)[0], TASK, ""),
        ):
            (line,) = kept_line(scene)
            self.assertIn(f"the plan of «{of}» · 1 of 1 task passed{more} · beside what this message asks", line)
            self.assertNotIn(NEWLY, line)


class RowTests(Case):
    def test_half_a_search_reads_the_same_with_an_addition_and_without(self):
        read = []
        for text in (HALF, HALF.replace("  localStorage.setItem('queries', word);\n", "")):
            scene, half = ended(self, text, told(("no", "It looks in the title alone.")), tries=3)
            task = half[half.index("  ✗ ") : half.index("  ◦ ")]
            read.append((task, states(scene)[TASK]))
        self.assertEqual(read[0], read[1])
        self.assertEqual(read[0][1], "open")

    def test_an_agreed_extra_is_a_task_and_an_addition_a_row_of_its_own(self):
        items = [R, entry("X1", "The last filter is kept.", SEEN)]
        work = (STEP, "search.js", SAVING), ("The filter stays.", "filter.js", "export const kept = 1;\n")
        block = self.ends(items, [(STEP, ["R1"]), ("The filter stays.", ["X1"])], *work)
        self.assertIn("· 2 of 2 tasks passed · 1 addition ·", block)
        self.assertIn("✓ passed    2  Extra: The filter stays.", block)
        self.assertEqual(beyond(block), [SAVED])

    def test_beside_words_that_were_not_sent_an_addition_is_a_possible_one(self):
        items = [R, entry("C1", "Saving is shown by test -n here.", by_command("Run it.", "test -n here"), T)]
        block = self.ends(items, [(STEP, ["R1", "C1"])], (STEP, "search.js", SAVING))
        self.assertIn("· 1 of 1 task passed · 1 possible addition ·", block)
        self.assertEqual(beyond(block), [f"{SAVED} · not certain"])

    def test_a_step_that_commands_alone_check_is_named_and_the_rest_told(self):
        order, theirs = [(STEP, ["R1"]), (KEEPS, ["C1"])], (KEEPS, "keep.js", "x;\n")
        part = f"not reviewed · {KEEPS} · checked by commands alone"
        for text, said in ((CLEAN, "none found in what was reviewed"), (SAVING, SAVED)):
            block = self.ends([R, RUNS], order, (STEP, "search.js", text), theirs)
            self.assertEqual(beyond(block), [said, part])

    def test_a_plan_that_commands_alone_check_never_reads_none_found(self):
        block = self.ends([RUNS], [(STEP, ["C1"])], (STEP, "search.js", SAVING))
        self.assertEqual(beyond(block), [f"not reviewed · {STEP} · checked by commands alone"])
        self.assertIn("frame-loop · 1 of 1 task passed\n", block)

    def test_tests_and_documents_are_named_nowhere_and_a_file_held_back_once(self):
        files = (("a.key", "x"), ("test_a.py", "a = 1\n"), ("b.md", "One.\n"), ("yarn.lock", "x\n"), ("p.bin", "\0\1"))
        block = self.ends([R], [(STEP, ["R1"])], (STEP, "search.js", CLEAN), files=files)
        self.assertEqual([block.count(name) for name in ("a.key", "test_a.py", "b.md")], [1, 0, 0])
        self.assertEqual(beyond(block)[0], "none found in what was reviewed")
        self.assertIn("not reviewed · p.bin · no line to show", beyond(block))
        block = self.ends([R], [(STEP, ["R1"])], (STEP, "search.js", CLEAN), files=files[1:3])
        self.assertEqual(beyond(block), ["none found"])

    def test_with_no_answer_the_report_says_why_and_never_none_found(self):
        def fails(where, asked, *rest):
            return (1, {}) if "approved" in json.loads(asked["prompt"]) else asks(where, asked, *rest)

        def uncited(where, asked, *rest):
            answer = {"structured_output": {"lenses": {"added": [{"lines": [], "sentence": "It saves."}]}}, "usage": {}}
            return (0, answer) if "approved" in json.loads(asked["prompt"]) else asks(where, asked, *rest)

        asks = review._call
        for patch, why in (
            (mock.patch.object(review, "_call", fails), words.REVIEW_SILENT),
            (mock.patch.object(review, "_call", uncited), words.ADDED_UNNAMED),
            (mock.patch.object(added, "ask", side_effect=locked), "check still to come"),
        ):
            with patch:
                block = self.ends([R], [(STEP, ["R1"])], (STEP, "search.js", SAVING))
            self.assertEqual(beyond(block), [f"not reviewed · {why}"])
            self.assertIn("· 1 of 1 task passed · ", block)
            self.assertNotIn("1 addition", block)

    def test_with_the_check_off_or_scope_off_nothing_is_said_of_additions(self):
        for off in (True, False):
            scene = laid(self, [R], [(STEP, ["R1"])])
            if off:
                machine.set_switch(scene.where, False)
                scene.hook("UserPromptSubmit", prompt="Go on.")
            else:
                patch = mock.patch.object(added.lens, "ticked", return_value=("security",))
                patch.start()
                self.addCleanup(patch.stop)
            made(scene, (STEP, "search.js", SAVING))
            self.assertNotIn("addition", ends(scene)[1])


if __name__ == "__main__":
    unittest.main()
