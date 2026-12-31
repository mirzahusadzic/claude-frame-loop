"""What a plan's work added, in the cases around `test_added`: who else wrote in a file, what is held back, an approval
that changed, work nobody can show, and what no report, task or session is told of it. The reader goes by a rule."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import unittest
from unittest import mock

from reviewed import added_asked, approve_plan, ends, locked_out, states, tasks_asked
from scene import by_command, declared, entry, on_item
from test_added import CLEAN, FINDS, HALF, KEEPS, RISK, SAVES, SAVING, STEP, TASK, R, T, by_rule, kept, laid, pressed
from test_review_record import run
from test_whole_task import made

from frameloop import added, claims, hooks, machine, review, words

KEY = "AKIA" + "Q7RK2ZPX9VLM4TNB"  # made up
HELPER = CLEAN.replace("n.title.includes(word) || n.body.includes(word)", "holds(n, word)")
HELPER += "\nfunction holds(n, word) {\n  return n.title.includes(word) || n.body.includes(word);\n}\n"
KEEP = "localStorage.setItem('queries', '');\n"


def found(scene, n=-1):
    """Where the newest answer kept found an addition, or why it says nothing."""
    held = kept(scene)[n]
    return held["why"] or [at for each in held["added"] for at in each["at"]]


class Case(unittest.TestCase):
    def setUp(self):
        by_rule(self)

    def ended(self, items, order, *work):
        scene = laid(self, items, order)
        made(scene, *work)
        ends(scene)
        return scene


class WhoseTests(Case):
    def test_a_helper_and_two_tasks_that_share_a_file_add_nothing(self):
        scene = self.ended([R], [(STEP, ["R1"])], (STEP, "search.js", HELPER))
        self.assertEqual(found(scene), [])
        items = [R, declared("T2", SAVES), entry("R2", "Queries stay on this device.", rests=[on_item("T2")])]
        order = [(STEP, ["R1"]), (KEEPS, ["R2"])]
        scene = self.ended(items, order, (STEP, "search.js", CLEAN), (KEEPS, "search.js", SAVING))
        self.assertEqual((found(scene), len(added_asked(scene))), ([], 1))

    def test_an_agreed_extra_adds_nothing_with_no_task_over_it_either(self):
        order = [(STEP, ["R1"]), (KEEPS, ["X1"])]
        work = (STEP, "search.js", CLEAN), (KEEPS, "search.js", SAVING)
        self.assertEqual(found(self.ended([R, entry("X1", SAVES)], order, *work)), [])

    def test_a_plan_of_extras_alone_is_asked_about_too(self):
        scene = laid(self, [entry("X1", FINDS)], [(STEP, ["X1"])], tasks=())
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        self.assertEqual((tasks_asked(scene), found(scene)), ([], ["search.js:2"]))

    def test_another_plans_work_is_none_of_this_one_and_its_approval_is_none_either(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        approve_plan(scene, [(KEEPS, {SAVES: "T1"})], ("Queries are kept.",), None, lead="X")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        made(scene, (KEEPS, "search.js", KEEP), (STEP, "search.js", CLEAN + KEEP))
        ends(scene)
        mine = next(n for n, sent in enumerate(added_asked(scene)) if TASK in json.dumps(sent["approved"]))
        self.assertNotIn("+localStorage", added_asked(scene)[mine]["patch"])
        self.assertEqual([found(scene, n) for n in (0, 1)], [[], []])
        scene = laid(self, [R], [(STEP, ["R1"])])
        approve_plan(scene, [(KEEPS, {SAVES: "T1"})], ("Queries are kept.",), None, lead="X")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        self.assertEqual(found(scene), ["search.js:2"])

    def test_a_risk_taken_is_no_approval(self):
        items = [R, entry("U1", SAVES, None, T, **RISK)]
        self.assertEqual(found(self.ended(items, [(STEP, ["R1", "U1"])], (STEP, "search.js", SAVING))), ["search.js:2"])

    def test_the_words_of_a_step_commands_alone_check_count_wherever_they_were_built(self):
        order = [(STEP, ["R1"]), (KEEPS, ["C1"])]
        for said, at in ((SAVES, []), ("The second file loads.", ["search.js:2"])):
            items = [R, entry("C1", said, by_command("Run it.", "true"), T)]
            scene = self.ended(items, order, (STEP, "search.js", SAVING), (KEEPS, "keep.js", "// 4417\n"))
            self.assertEqual((found(scene), kept(scene)[0]["unread"]), (at, [KEEPS]))
            self.assertNotIn("4417", json.dumps(added_asked(scene)))

    def test_a_line_moved_from_another_file_is_shown_beside_the_one_taken_out(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        scene.write("old.js", KEEP + "// end\n")
        scene.hook("UserPromptSubmit", prompt="Go on.")
        scene.declare("", STEP)
        scene.write("old.js", "// end\n")
        made(scene, (STEP, "search.js", KEEP + CLEAN))
        ends(scene)
        (sent,) = added_asked(scene)
        self.assertRegex(sent["patch"], r"old\.js(.|\n)*-localStorage")
        self.assertRegex(sent["patch"], r"search\.js(.|\n)*\+localStorage")

    def test_what_is_taken_out_again_is_no_addition(self):
        items, order = [R, entry("R2", "The search ends.", rests=T)], [(STEP, ["R1"]), (KEEPS, ["R2"])]
        scene = self.ended(items, order, (STEP, "search.js", SAVING), (KEEPS, "search.js", CLEAN + "// end\n"))
        self.assertEqual(found(scene), [])
        scene = self.ended(items, order, (STEP, "search.js", SAVING))
        scene.write("search.js", CLEAN)  # by a hand, between two turns
        scene.hook("UserPromptSubmit", prompt="Go on.")
        made(scene, (STEP, "search.js", "// It searches.\n" + CLEAN), (KEEPS, "more.js", "export {};\n"))
        ends(scene)
        self.assertEqual(found(scene), [])


class HeldBackTests(Case):
    def test_code_that_commands_alone_check_is_sent_in_no_line(self):
        items = [R, entry("C1", "The second file loads.", by_command("Run it.", "true"), T)]
        order = [(STEP, ["R1"]), (KEEPS, ["C1"])]
        scene = self.ended(items, order, (STEP, "search.js", CLEAN), (KEEPS, "keep.js", KEEP))
        self.assertEqual((found(scene), kept(scene)[0]["unread"]), ([], [KEEPS]))
        self.assertNotIn("localStorage", json.dumps(added_asked(scene)))
        with_theirs = CLEAN.replace("  return", "  const hidden = 4417;\n  return")
        scene = self.ended(items, order, (KEEPS, "search.js", with_theirs), (STEP, "search.js", with_theirs + "// x\n"))
        self.assertIn("\n …\n", added_asked(scene)[0]["patch"])
        self.assertNotIn("4417", json.dumps(added_asked(scene)))

    def test_a_line_they_put_in_the_place_of_another_is_hidden_too(self):
        items = [R, entry("C1", "The second file loads.", by_command("Run it.", "true"), T)]
        theirs = CLEAN.replace("n.title.includes(word)", "n.title.includes(word, 4417)")
        order = [(STEP, ["R1"]), (KEEPS, ["C1"])]
        scene = self.ended(items, order, (STEP, "search.js", CLEAN), (KEEPS, "search.js", theirs))
        self.assertRegex(added_asked(scene)[0]["patch"], r"\+export function search.*\n …\n")
        self.assertNotIn("4417", json.dumps(added_asked(scene)))

    def test_where_their_code_cannot_be_told_no_line_around_a_change_is_sent(self):
        items = [R, entry("C1", "The second file loads.", by_command("Run it.", "true"), T)]
        theirs = CLEAN.replace("  return", f"  const hidden = '{KEY}';\n  const other = 4417;\n  return")
        for large in (False, True):
            scene = laid(self, items, [(STEP, ["R1"]), (KEEPS, ["C1"])])
            made(scene, (KEEPS, "search.js", theirs if not large else theirs.replace(KEY, "x")))
            made(scene, (STEP, "search.js", (theirs if not large else theirs.replace(KEY, "x")) + "// mine\n"))
            change = review.change

            def shows(project, where, spans, change=change, large=large):
                text, left = change(project, where, spans)
                if large and "+  const other" in text:
                    raise review.Large(1)
                return text, left

            with mock.patch.object(review, "change", shows):
                ends(scene)
            self.assertIn("+// mine", added_asked(scene)[0]["patch"])
            self.assertNotIn("4417", json.dumps(added_asked(scene)))
            self.assertEqual(kept(scene)[0]["unread"], [KEEPS])

    def test_a_plan_that_commands_alone_check_is_asked_nothing_and_kept_as_not_examined(self):
        items = [entry("C1", "The search passes its tests.", by_command("Run them.", "true"), T)]
        scene = self.ended(items, [(STEP, ["C1"])], (STEP, "search.js", SAVING))
        self.assertEqual(
            (scene.calls(added=True), found(scene), kept(scene)[0]["added"]), ([], words.ADDED_ALONE, None)
        )
        self.assertEqual((kept(scene)[0]["unread"], states(scene)[TASK]), ([STEP], "fulfilled"))

    def test_a_description_with_a_secret_or_its_own_command_is_not_sent_and_leaves_no_certainty(self):
        run = "test -n made-up-place"
        cases = [
            (SAVES[:-1] + f" under {KEY}.", KEY),
            (SAVES[:-1] + f" as {run} shows.", run),
            (f"{KEY} opens it.", KEY),
        ]
        for said, private in cases:
            items = [R, entry("C1", said, by_command("Run it.", run), T)]
            scene = self.ended(items, [(STEP, ["R1", "C1"])], (STEP, "search.js", SAVING))
            (held,), (sent,) = kept(scene), added_asked(scene)
            self.assertEqual([(each["at"], each["certain"]) for each in held["added"]], [(["search.js:2"], False)])
            self.assertNotIn(private, json.dumps([held, sent]))
            self.assertEqual((held["kept"], len(sent["approved"])), ([STEP], 3))

    def test_a_task_that_holds_a_secret_is_named_as_a_task_alone(self):
        scene = laid(self, [R], [(STEP, ["R1"])], tasks=(("T1", f"{KEY} opens the search."),))
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        (held,), (sent,) = kept(scene), added_asked(scene)
        self.assertNotIn(KEY, json.dumps([held, sent]))
        self.assertEqual((held["kept"], held["added"][0]["certain"]), ([words.ADDED["task"]], False))

    def test_a_step_commands_alone_check_that_changed_no_code_leaves_nothing_unexamined(self):
        items = [R, entry("C1", "The search passes its tests.", by_command("Run them.", "true"), T)]
        order = [(STEP, ["R1"]), (KEEPS, ["C1"])]
        scene = self.ended(items, order, (STEP, "search.js", CLEAN), (KEEPS, "test_search.py", "TESTED = 1\n"))
        self.assertEqual((found(scene), kept(scene)[0]["unread"]), ([], []))
        self.assertEqual(kept(scene)[0]["left"], {})

    def test_with_a_secret_left_in_the_request_nothing_is_sent(self):
        scene, looks = laid(self, [R], [(STEP, ["R1"])]), review._secret
        made(scene, (STEP, "search.js", SAVING))
        with mock.patch.object(review, "_secret", lambda sent: looks(sent) or "approved" in sent["prompt"] and "x"):
            ends(scene)
        self.assertEqual((scene.calls(added=True), found(scene)), ([], words.secret("x")))

    def test_a_file_that_may_hold_keys_is_named_as_not_sent(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        scene.declare("", STEP)
        scene.write("search.js", CLEAN)
        scene.write("credentials.json", json.dumps({"save": "localStorage.setItem"}))
        scene.done(STEP)
        ends(scene)
        self.assertEqual((found(scene), kept(scene)[0]["left"]), ([], {"credentials.json": "key"}))


class AskedTests(Case):
    def left_open(self, scene):
        """Its plans are never noted as finished, so one can be changed after its end."""
        patch = mock.patch.object(hooks.finish, "note", return_value={})
        patch.start()
        self.addCleanup(patch.stop)
        return scene

    def test_a_changed_approval_is_asked_about_anew_and_the_same_is_not(self):
        scene = self.left_open(laid(self, [R], [(STEP, ["R1"])]))
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        ends(scene)
        self.assertEqual((found(scene), len(added_asked(scene))), (["search.js:2"], 1))
        more = [declared("T1", TASK), R, entry("R2", SAVES, rests=T)]
        pressed(scene, more, [(STEP, ["R1", "R2"])], {"words": "Saving is wanted.", "about": TASK})
        scene.hook("UserPromptSubmit", prompt="Go on.")
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        self.assertEqual((found(scene), len(added_asked(scene))), ([], 2))
        pressed(scene, more[:2], [(STEP, ["R1"])], {"words": "No saving after all.", "about": TASK})
        scene.hook("UserPromptSubmit", prompt="Go on.")
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        seen = hooks.see(scene.project)  # the code is left, its approval is not: the first answer stands, unasked
        now = added._look(seen, next(iter(claims.plans(seen.tree.frames[""]))))
        self.assertEqual((now.address, len(added_asked(scene))), (kept(scene)[0]["address"], 2))

    def test_the_same_lines_under_the_same_approval_keep_their_answer_where_the_step_is_another(self):
        scene = self.left_open(laid(self, [R], [(STEP, ["R1"])]))
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        made(scene, (STEP, "notes.md", "How to search.\n"))  # a document, which no such call is sent
        ends(scene)
        first, second = kept(scene)
        self.assertNotEqual(first["address"], second["address"])
        self.assertEqual((first["added"], len(added_asked(scene))), (second["added"], 1))
        self.assertEqual(second["left"], {"notes.md": "doc"})

    def test_a_plan_a_step_of_which_was_turned_down_is_asked_about_once_that_is_mended(self):
        scene = laid(self, [R], [(STEP, ["R1"])])
        scene.fakes(claude={"reviews": ["no", "yes"]})
        made(scene, (STEP, "search.js", HALF))
        ends(scene)
        self.assertEqual((kept(scene), added_asked(scene)), ([], []))
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        self.assertEqual((found(scene), len(added_asked(scene))), (["search.js:2"], 1))

    def test_a_plan_the_persons_own_answer_ended_is_asked_about_at_the_next_turns_end(self):
        scene = laid(self, [R, entry("R2", "The search ends.", rests=T)], [(STEP, ["R1"]), (KEEPS, ["R2"])])
        made(scene, (STEP, "search.js", SAVING))
        ends(scene)
        self.assertEqual(kept(scene), [])
        pressed(scene, [], [], {"words": "Leave the rest.", "about": [KEEPS, TASK]})
        scene.hook("UserPromptSubmit", prompt="Thanks.")
        ends(scene)
        ends(scene)
        self.assertEqual((found(scene), len(added_asked(scene))), (["search.js:2"], 1))

    def test_with_scope_off_or_the_check_off_nothing_is_asked_or_kept(self):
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
            ends(scene)
            self.assertEqual((added_asked(scene), kept(scene)), ([], []))
            self.assertFalse(added.near(hooks.see(scene.project)))


class NotExaminedTests(Case):
    def one(self, text=SAVING):
        scene = laid(self, [R], [(STEP, ["R1"])])
        made(scene, (STEP, "search.js", text))
        return scene

    def answered(self, said):
        """What is kept where the reviewer names `said`."""
        scene, asks = self.one(), review._call

        def reader(where, asked_, *rest):
            code, answer = asks(where, asked_, *rest)
            if "approved" in json.loads(asked_["prompt"]):
                answer = {**answer, "structured_output": {"lenses": {"added": said}}}
            return code, answer

        with mock.patch.object(review, "_call", reader):
            ends(scene)
        self.assertEqual((states(scene)[TASK], len(kept(scene))), ("fulfilled", 1))
        return kept(scene)[0]

    def test_an_answer_that_names_no_added_line_is_never_nothing_found(self):
        good = {"lines": [2], "sentence": "It saves."}
        for bad in ({"lines": [], "sentence": "x"}, {"lines": [99, 0, "2"], "sentence": "x"}, {"lines": [1]}, "x"):
            held = self.answered([bad, good])
            self.assertEqual(
                (held["why"], [each["at"] for each in held["added"]]), (words.ADDED_UNNAMED, [["search.js:2"]])
            )
        self.assertEqual(self.answered("none")["why"], words.ADDED_UNNAMED)
        self.assertEqual(self.answered([])["why"], None)

    def test_too_large_no_answer_and_a_fault_are_kept_and_hold_no_plan_open(self):
        def fails(where, asked_, *rest):
            return (1, {}) if "approved" in json.loads(asked_["prompt"]) else asks(where, asked_, *rest)

        def large(seen, look, *apart):
            return ("", 0, "too large", {}) if apart else shows(seen, look)

        asks, shows = review._call, added.whole._shown
        for patch, why in (
            (mock.patch.object(review, "_call", fails), words.REVIEW_SILENT),
            (mock.patch.object(added, "_less", side_effect=OSError), words.REVIEW_BROKEN.format(error="OSError")),
            (mock.patch.object(added.whole, "_shown", large), "too large"),
        ):
            scene = self.one()
            with patch:
                ends(scene)
            ends(scene)
            self.assertEqual((found(scene), kept(scene)[0]["added"], len(kept(scene))), (why, None, 1))
            self.assertTrue(hooks.see(scene.project).tree.over)

    def test_with_no_time_or_no_lock_the_next_turns_end_asks(self):
        scene, asks = self.one(), review._asked

        def late(where, sent, *rest):
            return (
                (review._spent(None, None), words.NO_TIME) if "approved" in sent["prompt"] else asks(where, sent, *rest)
            )

        with mock.patch.object(review, "_asked", late):
            ends(scene)
        self.assertEqual(found(scene), words.NO_TIME)
        ends(scene)
        self.assertEqual(found(scene), ["search.js:2"])
        scene = self.one()
        with mock.patch.object(added, "ask", side_effect=lambda *_: locked(*_)):
            ends(scene)
        self.assertEqual(kept(scene), [])
        ends(scene)
        self.assertEqual(found(scene), ["search.js:2"])


def locked(*given):
    with locked_out():
        return ASK(*given)


ASK = added.ask


class ToldTests(Case):
    def test_the_report_counts_the_call_and_neither_it_nor_the_session_is_told_a_finding(self):
        told = []
        for text in (CLEAN, SAVING):
            scene = laid(self, [R], [(STEP, ["R1"])])
            made(scene, (STEP, "search.js", text))
            out, block = ends(scene)
            told.append((out, block, scene.hook("UserPromptSubmit", prompt="Go on."), hooks.frame_told(scene.project)))
        one, other = (re.sub(r"\b\d+ s\b", "n s", json.dumps(each)) for each in told)  # the time each took aside
        self.assertEqual(one, other)
        self.assertIn("3 model calls", told[0][1])
        self.assertIn(words.ADDED["step"], told[0][1])


class ListedTests(Case):
    def listed(self, scene):
        """What the maintainer's list says of what was added, its head without who answered and what it took."""
        code, lines = run(str(scene.project), cwd=scene.outside)
        self.assertEqual(code, 0, lines)
        at = next(n for n, line in enumerate(lines) if words.ADDED["step"] in line)
        end = next((n for n, line in enumerate(lines) if n > at and not line.startswith(" ")), len(lines))
        return [" · ".join(lines[at].split(" · ")[:3]), *lines[at + 1 : end]]

    def test_each_addition_is_listed_with_all_that_was_not_examined_or_not_sent(self):
        run_, more = "test -n made-up-place", entry("C2", "It loads.", by_command("Load it.", "true"), T)
        items = [R, entry("C1", f"It saves as {run_} shows.", by_command("Run it.", run_), T), more]
        scene = laid(self, items, [(STEP, ["R1", "C1"]), (KEEPS, ["C2"])])
        scene.declare("", STEP)
        for path, text in (("search.js", SAVING), ("a.key", "x"), ("test_a.py", "a = 1\n"), ("b.md", "One.\n")):
            scene.write(path, text)
        scene.done(STEP)
        made(scene, (KEEPS, "keep.js", KEEP))
        ends(scene)
        self.assertEqual(
            self.listed(scene),
            [
                "frame-loop reviews · beyond what you approved · opus",
                "  addition · «The search now saves each query in the browser.» · search.js:2 · not certain",
                "  not examined · Saving is there.",
                "  not examined · b.md · doc",
                "  not examined · a.key · key",
                "  not examined · test_a.py · test",
                "  approved description not sent · The search is written.",
            ],
        )

    def test_nothing_found_reads_otherwise_than_nothing_said(self):
        head = "frame-loop reviews · beyond what you approved · "
        scene = self.ended([R], [(STEP, ["R1"])], (STEP, "search.js", CLEAN))
        self.assertEqual(self.listed(scene), [head + "opus", "  no addition found"])
        with mock.patch.object(added, "_less", side_effect=OSError):
            scene = self.ended([R], [(STEP, ["R1"])], (STEP, "search.js", CLEAN))
        why = words.REVIEW_BROKEN.format(error="OSError")
        self.assertEqual(self.listed(scene), [head + why, f"  not examined · {why}"])


if __name__ == "__main__":
    unittest.main()
