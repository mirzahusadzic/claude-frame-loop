"""Documents are kept out of the automatic checks: no review is given one. Work on
documents alone finishes quietly by its commands, never told passed nor counted as verified; in a mixed change only
the code is reviewed; and the person's commands and path rules still hold over documents."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import shlex
import time
import unittest

from scene import Scene, by_command, by_paths, declared, entry, lay, on_item, told_pieces
from test_footprint import work_on
from test_judged import handle_for, judging, plan_of
from test_pieces import P as STEPPED

from frameloop import hooks, intent, machine, review, words

TASK = "The guide tells how notes are sorted."
STEP = "The guide says how the list sorts."
PART = "The guide names the order of the list."
VIS = "grep -qx Vis guide.md"


def planned(test, command, untouched=None, stood=()):
    """A task of the person's and one step resting on it, a part seen in the work and a check by `command`, its
    `{outside}` the scene's folder beside the project, with `untouched` a path rule of the root, and each file of
    `stood` written before the plan; approved, with the check on and the stand-in reviewer
    saying yes to every row. The scene and the step's handle."""
    scene = Scene(test)
    for path, text in {"list.py": "notes = []\n", **dict(stood)}.items():  # work that stands before the plan
        scene.write(path, text)
    command = command.format(outside=shlex.quote(str(scene.outside)))
    items = [
        declared("UP1", TASK),
        entry("R", PART, rests=[on_item("UP1")]),
        entry("C", "The guide check passes.", by_command("Run it.", command), [on_item("UP1")]),
    ]
    if untouched:
        items.append(entry("U", "The frozen pages are untouched.", by_paths("Nothing under frozen.", untouched)))
    ident = scene.propose(lay(items, [(STEP, ["R", "C"])]))["id"]
    code, said = scene.approving(ident, "--ticked", "0,1")
    test.assertEqual(code, 0, said)
    machine.set_switch(scene.where, True)
    scene.hook("UserPromptSubmit", prompt="On.")  # the person's switch, taken
    scene.fakes()
    return scene, handle_for(scene, STEP)


def done_with(scene, handle, files):
    """A turn that carries the step, writes `files` and declares it done: what the person read at its end."""

    def change():
        scene.shell(f": frame-loop carries {handle}", call=f"carry-{len(scene.calls())}-{time.monotonic_ns()}")
        for path, text in files.items():
            scene.write(path, text)
        scene.shell(f": frame-loop done {handle}", call=f"done-{len(scene.calls())}-{time.monotonic_ns()}")

    return scene.person(change)


class DocumentTests(unittest.TestCase):
    def test_a_documents_only_task_ends_with_no_model_call(self):
        scene, handle = planned(self, "true")
        person = done_with(scene, handle, {"guide.md": "Notes are sorted by the day they were added.\n"})
        self.assertEqual(scene.calls(), [])
        for said in (STEP, TASK):  # settled quietly: never passed, and nothing left open
            self.assertEqual(scene.standing("", said).tension, "documents")
        self.assertNotIn(TASK, person)  # not in the turn's block
        self.assertNotIn(words.FULFILLED, person)
        context = json.dumps(scene.hook("UserPromptSubmit", prompt="Next."))
        for said in (TASK, STEP):  # nor in what the session is reminded of
            self.assertNotIn(said, context)
        live = machine.live(scene.where, scene.session)
        self.assertEqual((live["tension"]["fulfilled"], live["tension"]["open"]), (0, 0))  # never counted as verified
        self.assertNotIn("tasks", live)  # and /frame-loop lists no task open
        self.assertEqual(live["parts"], {"passed": 0, "total": 0, "pieces": 0})  # nor a part or a piece
        status = scene.by_hand("status")[1]
        self.assertIn(words.CLAIM.format(tension=words.DOCUMENTS, words=TASK), status)  # plainly, as documents
        self.assertEqual(hooks.finished(hooks.see(scene.project)), {plan_of(scene, STEP)})  # its plan frees its slot

    def test_only_code_reaches_the_review(self):
        scene, handle = judging(self)
        work_on(
            scene,
            {
                "list.py": "notes = sorted(notes)\n",
                "guide.md": "The guide tells the weather on the islands.\n",
                "test_list.py": "def test_sorted():\n    assert 'the sorting promise'\n",
            },
            f"carries {handle}",
            f"done {handle}",
        )
        (call,) = scene.calls()
        self.assertIn("sorted(notes)", call["stdin"])
        for unsent in ("weather on the islands", "guide.md", "the sorting promise", "test_list.py"):
            self.assertNotIn(unsent, call["stdin"])  # a document no more than a test, nor named

    def test_a_large_document_leaves_code_within_the_limit(self):
        scene, handle = judging(self)
        pages = {
            "guide.md": "".join(f"Section {n} of the guide tells the islands.\n" for n in range(7000)),
            "page.md": "w" * (review.LIMIT_BYTES + 1000),
        }
        work_on(scene, {"list.py": "notes = sorted(notes)\n", **pages}, f"carries {handle}", f"done {handle}")
        self.assertEqual(scene.standing("", STEPPED).tension, "fulfilled")  # never refused for a document's size
        (call,) = scene.calls()
        self.assertIn("sorted(notes)", call["stdin"])
        self.assertLess(len(call["stdin"]), 10000)

    def test_commands_and_path_rules_still_hold_over_documents(self):
        scene, handle = planned(self, VIS, untouched=["frozen/*"], stood={"frozen/old.md": "As it was.\n"})
        done_with(scene, handle, {"guide.md": "Hvar\n"})  # no line Vis: the command fails
        self.assertEqual(scene.calls(), [])
        self.assertEqual(scene.standing("", STEP).tension, "open")  # its command keeps it open
        self.assertEqual(scene.standing("", TASK).tension, "open")
        self.assertIn([TASK], [each[1:2] for each in machine.live(scene.where, scene.session)["tasks"]])
        done_with(scene, handle, {"guide.md": "Vis\nHvar\n"})  # the command holds: settled, still unreviewed
        self.assertEqual(scene.calls(), [])
        self.assertEqual(scene.standing("", TASK).tension, "documents")
        said = work_on(scene, {"frozen/old.md": "Changed.\n"})  # a document under a path rule
        rule = words.TOUCHED.format(words="The frozen pages are untouched.", paths="frozen/old.md")
        self.assertIn(rule, told_pieces("\n".join(said)))
        self.assertEqual(scene.standing("", TASK).tension, "open")  # the rule broken opens it

    def test_the_lay_prompt_keeps_seen_rows_about_what_the_software_does(self):
        said = " ".join(words.LAY_ANSWER.split())
        self.assertIn("where a change mixes documents and code, only the code is reviewed", said)

    def test_the_lay_prompt_keeps_commands_for_documents(self):
        said = " ".join(words.LAY_ANSWER.split())
        self.assertIn("approved commands and path rules hold over documents too", said)

    def test_a_commit_over_documents_stands_as_documents(self):
        committed = "The guide is kept in a commit of its own."

        def plan(files):  # a step that writes `files`, then one its command alone shows, both done in one turn
            scene = Scene(self)
            scene.write("list.py", "notes = []\n")
            items = [
                declared("UP1", TASK),
                entry("R", PART, rests=[on_item("UP1")]),
                entry("C", "The commit check passes.", by_command("Run it.", "true"), [on_item("UP1")]),
            ]
            ident = scene.propose(lay(items, [(STEP, ["R"]), (committed, ["C"])]))["id"]
            self.assertEqual(scene.approving(ident, "--ticked", "0,1,2")[0], 0)
            machine.set_switch(scene.where, True)
            scene.hook("UserPromptSubmit", prompt="On.")
            scene.fakes()
            first, then = handle_for(scene, STEP), handle_for(scene, committed)

            def change():
                scene.shell(f": frame-loop carries {first}", call="carry-first")
                for path, text in files.items():
                    scene.write(path, text)
                scene.shell(f": frame-loop done {first}", call="done-first")
                scene.shell(f": frame-loop carries {then}", call="carry-then")  # it changes no file: a commit alone
                scene.shell(f": frame-loop done {then}", call="done-then")

            scene.turn(change)
            return scene

        scene = plan({"guide.md": "Notes are sorted by day.\n"})
        self.assertEqual(scene.calls(), [])
        self.assertEqual(scene.standing("", committed).tension, "documents")  # never passed by its command alone
        self.assertEqual(scene.standing("", TASK).tension, "documents")
        mixed = plan({"guide.md": "Notes are sorted by day.\n", "list.py": "notes = sorted(notes)\n"})
        self.assertEqual(mixed.standing("", committed).tension, "fulfilled")  # a turn of code too: its command passes

    def test_a_later_document_edit_leaves_a_finished_task(self):
        scene, handle = planned(self, "echo run >> {outside}/runs.log")
        runs = lambda: len((scene.outside / "runs.log").read_text("utf-8").splitlines())  # noqa: E731
        done_with(scene, handle, {"list.py": "notes = sorted(notes)\n", "guide.md": "Notes are sorted.\n"})
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")  # the code reviewed, and passed
        read, ran = len(scene.calls()), runs()
        self.assertEqual(ran, 1)
        work_on(scene, {"guide.md": "Notes are sorted by day.\n"}, f"carries {handle}")  # documents alone, later
        self.assertEqual(scene.standing("", STEP).tension, "fulfilled")  # where its done left it
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")  # no task opens again
        self.assertEqual(len(scene.calls()), read)  # and nothing is asked again
        self.assertEqual(runs(), 2)  # its commands run again

    def test_names_like_readme_count_as_documents(self):
        for path, found in (
            ("guide.md", intent.DOC),
            ("notes.mdx", intent.DOC),
            ("manual.asciidoc", intent.DOC),
            ("paper/main.tex", intent.DOC),
            ("spec.pdf", intent.DOC),
            ("letter.docx", intent.DOC),
            ("plan.odt", intent.DOC),
            ("README", intent.DOC),  # by its name, with no ending
            ("readme.rst", intent.DOC),
            ("CHANGELOG", intent.DOC),
            ("Contributing.md", intent.DOC),
            ("LICENSE", intent.DOC),
            ("docs/guide.html", intent.DOC),  # a page only under a folder of the docs
            ("doc/index.htm", intent.DOC),
            ("site/index.html", intent.CODE),  # a page the software serves
            ("requirements.txt", intent.CODE),  # what the software is built from
            ("constraints.txt", intent.CODE),
            ("CMakeLists.txt", intent.CODE),
            ("docs/build.py", intent.CODE),  # a folder alone never makes a script a document
            ("doc/conf.py", intent.CODE),
            ("notes.py", intent.CODE),
            ("license.py", intent.CODE),  # code named like a document is code: only the bare name is one
            ("src/changelog.ts", intent.CODE),
            ("readme_test.go", intent.TEST),
            ("tests/README.md", intent.DOC),  # a document under tests is a document still
            ("tests/fixtures/notes.txt", intent.DOC),
        ):
            with self.subTest(path=path):
                self.assertEqual(intent.kind(path), found)

    def test_the_lay_prompt_tells_how_documents_are_checked(self):
        said = " ".join(words.LAY_ANSWER.split())
        for gone in ("README.md tells how to sort the list.", "one thing a page then tells"):
            self.assertNotIn(gone, said)  # no page is given to a model
        for kept in (
            "Work on documents alone finishes with no review",
            "only the code is reviewed",
            "Give a document the person asks for a step of its own, checked by a command",
            "never call it verified",
        ):
            self.assertIn(kept, said)


if __name__ == "__main__":
    unittest.main()
