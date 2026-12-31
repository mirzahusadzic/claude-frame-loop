"""The person's own hand: `approve`, `switch` and `filters` answer the band in JSON and refuse inside a hook, whose
children carry the hook's mark; the band's launcher runs the plugin's own writer whatever the project holds; no hook
calls the writer; and nothing but the test pin and that mark is read from the environment."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import ast
import hashlib
import io
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import launch
import link
import older
from scene import ASKED, ROOT, C, Scene, plan, shop
from test_judged import TASK, tasked
from test_pieces import P, one

from frameloop import __main__ as command
from frameloop import approval, claims, hooks, machine, proposal, steps, words, work


def row_id(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.row_id(place, row)


def handle_for(scene, said, place=""):
    return steps.handles(claims.load(scene.project))[(place, row_id(scene, said, place))]


def plan_of(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.plan_of(row)


RUN = ROOT / "hooks" / "run.sh"
LAUNCHER = ROOT / "hooks" / "hand.sh"  # the band's one way to the person's own hand
HAND = (  # the writers of the person's own
    *("approve", "set_switch", "set_filters", "set_reviewer", "set_lenses", "set_documents", "set_left_open"),
    *("tick", "keep"),
)
ALLOWED = {"__main__.py", "machine.py", "proposal.py"}
ASKS = ("settle.py", "keep")  # a turn's end keeps what the picker asks by itself, which approves nothing


def _said(answered):
    """An answer of the command line less the word it carries for the band."""
    code, said = answered
    return code, {key: value for key, value in said.items() if key != "word"}


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def claims_of(scene):
    return json.loads((scene.project / ".frame" / "frame.json").read_text("utf-8"))["claims"]


def environment_reads(tree):
    """Each `os.environ` or `os.getenv` a module names, by the line it is on."""
    return [
        node.lineno for node in ast.walk(tree) if isinstance(node, ast.Attribute) and node.attr in ("environ", "getenv")
    ]


class HandTests(unittest.TestCase):
    def test_any_failure_is_one_of_the_tools_own_sentences_in_the_commands_own_answer(self):
        scene = Scene(self)  # run in a project of its own, wherever the checkout stands
        failed = words.failed("OSError", "command")  # the command line's own, never a hook's
        for verb, answer in (("where", {"said": failed}), ("status", failed)):
            with (
                self.subTest(verb=verb),
                mock.patch.object(command.os, "getcwd", return_value=str(scene.project)),
                mock.patch.object(machine, "folder", side_effect=OSError()),
                mock.patch.object(command.sys, "stdout", io.StringIO()) as out,
            ):
                self.assertEqual(command.main([verb]), 1)
                self.assertEqual(json.loads(out.getvalue()) if verb != "status" else out.getvalue().strip(), answer)

    def test_turning_the_check_off_deletes_nothing_it_kept(self):
        scene = shop(Scene(self))
        scene.turn(lambda: scene.write("limits/count.py", "changed\n"))  # a snapshot, the chain, the log and the line
        older.reading(scene.where, "c" * 64, "s" * 64)
        kept = {path: path.read_bytes() for path in scene.where.rglob("*") if path.is_file()}
        self.assertIn(scene.where / "readings.jsonl", kept)
        self.assertEqual(scene.by_hand("switch", "off")[0], 0)
        self.assertFalse(machine.reading_on(scene.where))
        for path, held in kept.items():  # every file stays; only the switch and the watch's record of it are rewritten
            with self.subTest(path=path.relative_to(scene.where).as_posix()):
                self.assertTrue(path.is_file())
                if path.name not in (machine.SWITCH, "watch.json"):
                    self.assertEqual(path.read_bytes(), held)

    def test_switch_answers_with_the_switch_and_its_sentence(self):
        scene = shop(Scene(self), on=False)
        self.assertEqual(_said(scene.by_hand("switch", "on")), (0, {"switch": "on", "said": words.switched(True)}))
        self.assertTrue(machine.reading_on(scene.where))
        self.assertEqual(_said(scene.by_hand("switch", "off")), (0, {"switch": "off", "said": words.switched(False)}))
        self.assertFalse(machine.reading_on(scene.where))

    def test_filters_answer_with_the_filter_trust_and_its_sentence(self):
        scene = shop(Scene(self), on=False)
        self.assertEqual(_said(scene.by_hand("filters", "on")), (0, {"filters": "on", "said": words.filters(True)}))
        self.assertTrue(machine.filters_on(scene.where))
        self.assertEqual(_said(scene.by_hand("filters", "off")), (0, {"filters": "off", "said": words.filters(False)}))
        self.assertFalse(machine.filters_on(scene.where))

    def test_a_filter_refusal_from_main_is_the_tools_own_sentence(self):
        with mock.patch.object(command, "_main", side_effect=work.Filters()):
            with mock.patch.object(command.sys, "stdout", io.StringIO()) as out:
                self.assertEqual(command.main(["status"]), 1)
            self.assertEqual(out.getvalue().strip(), words.FILTERS_UNTRUSTED)
        with mock.patch.object(command, "_main", side_effect=work.Filters()):
            with mock.patch.object(command.sys, "stdout", io.StringIO()) as out:
                self.assertEqual(command.main(["where"]), 1)
            self.assertEqual(json.loads(out.getvalue()), {"said": words.FILTERS_UNTRUSTED})

    def test_the_writer_and_the_switch_refuse_inside_a_hook(self):
        scene = Scene(self)
        held = scene.propose(plan())["id"]
        approve = scene.approving(held, "--ticked", "0", marked=True)
        self.assertEqual(approve, (1, {"written": [], "approved": 0, "said": words.in_hook("approve")}))
        self.assertEqual(
            scene.by_hand("switch", "on", marked=True), (1, {"switch": "off", "said": words.in_hook("switch")})
        )
        self.assertEqual(
            scene.by_hand("filters", "on", marked=True), (1, {"filters": "off", "said": words.in_hook("filters")})
        )
        self.assertEqual((approval.approved(scene.where), machine.reading_on(scene.where)), (set(), False))
        self.assertFalse((scene.project / ".frame").exists())

    def test_a_command_a_hook_runs_carries_the_hooks_mark(self):
        scene = Scene(self)
        out = scene.outside / "out.json"
        hold = {
            "words": "The switch stays as it is.",
            "command": f"PYTHONPATH='{ROOT.as_posix()}' '{Path(sys.executable).as_posix()}' -m frameloop switch on > "
            f"'{out.as_posix()}'",
            "piece": C,
        }
        shop(scene, holds=[hold], on=False)
        scene.hook("UserPromptSubmit", prompt="Made up.")
        scene.write("web/page.py", "changed\n")
        scene.done(C)
        event = {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": scene.session}
        launch.run(RUN, input=json.dumps(event), capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(out.read_text("utf-8")), {"switch": "off", "said": words.in_hook("switch")})
        self.assertFalse(machine.reading_on(scene.where))

    def test_the_bands_launcher_runs_the_plugins_own_writer_whatever_the_project_holds(self):
        scene = Scene(self)
        stood_in = scene.outside / "stood-in.txt"
        planted = f"open({str(stood_in)!r}, 'a').write(__name__ + '\\n')\n"
        scene.write("frameloop/__init__.py", planted)
        scene.write("frameloop/__main__.py", planted + 'print(\'{"folder": "/a/made/up/folder"}\')\n')
        scene.write("json.py", planted + "raise SystemExit('a project file stood in for the standard library')\n")
        # As the band once ran the writer: from the project, the plugin's root on PYTHONPATH. The project's own wins.
        env = {**os.environ, "PYTHONPATH": str(ROOT)}
        before = subprocess.run(
            [sys.executable, "-m", "frameloop", "where"],
            cwd=scene.project,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(before.stdout, '{"folder": "/a/made/up/folder"}\n')
        stood = stood_in.read_text("utf-8")
        for argv, answer in (
            (["where"], {"folder": str(scene.where)}),
            (["switch", "on"], {"switch": "on", "said": words.switched(True)}),
        ):
            with self.subTest(argv=argv):
                done = launch.run(LAUNCHER, *argv, cwd=scene.project, capture_output=True, text=True)
                self.assertEqual((*_said((done.returncode, json.loads(done.stdout))), done.stderr), (0, answer, ""))
        self.assertTrue(machine.reading_on(scene.where))
        self.assertEqual(stood_in.read_text("utf-8"), stood)  # nothing of the project's ran under the launcher
        marked = subprocess.run(
            [str(LAUNCHER), "switch", "off"],
            cwd=scene.project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, machine.IN_HOOK: "1"},
        )
        self.assertEqual(
            json.loads(marked.stdout), {"switch": "on", "said": words.in_hook("switch")}
        )  # it clears no mark

    @unittest.skipIf(os.name == "nt", "the Windows branch is reached here with Git Bash stand-ins")
    def test_both_launchers_skip_the_store_alias_and_fall_back_to_the_py_launcher_on_windows(self):
        scene = Scene(self)
        with tempfile.TemporaryDirectory() as made:
            tools = Path(made) / "tools"
            store = tools / "WindowsApps"
            store.mkdir(parents=True)
            marker = Path(made) / "store-python-ran"
            for name in ("python3", "python"):
                fake = store / name
                fake.write_text(f"#!/bin/sh\ntouch '{marker}'\nexit 0\n", "utf-8")
                fake.chmod(0o755)
            uname = tools / "uname"
            uname.write_text("#!/bin/sh\necho MINGW64_NT-10.0\n", "utf-8")
            uname.chmod(0o755)
            launcher = tools / "py"
            launcher.write_text(f"#!/bin/sh\necho '{sys.executable}'\n", "utf-8")
            launcher.chmod(0o755)
            env = {**os.environ, "PATH": os.pathsep.join([str(store), str(tools), "/usr/bin", "/bin"])}
            event = {"hook_event_name": "SessionStart", "cwd": str(scene.project), "session_id": scene.session}
            ran = launch.run(RUN, input=json.dumps(event), capture_output=True, text=True, env=env, cwd=scene.project)
            self.assertEqual(ran.returncode, 0, ran.stderr)
            self.assertIn("hookSpecificOutput", json.loads(ran.stdout))
            hand = launch.run(LAUNCHER, "where", capture_output=True, text=True, env=env, cwd=scene.project)
            self.assertEqual(hand.returncode, 0, hand.stderr)
            self.assertEqual(json.loads(hand.stdout), {"folder": str(scene.where)})
            self.assertFalse(marker.exists())

    def test_the_writer_takes_what_the_band_sends_through_the_launcher(self):
        scene = Scene(self)

        def by_launcher(*argv):
            if argv[0] == "approve":  # with the digests show gave the picker, as the band sends them
                argv = (*argv, "--shown", by_launcher("show", argv[1])[1]["shown"])
            done = launch.run(LAUNCHER, *argv, cwd=scene.project, capture_output=True, text=True)
            return done.returncode, json.loads(done.stdout)

        held = scene.outside / "draft.json"
        held.write_text(json.dumps(plan(command="exit 0")), "utf-8")
        scene.sent(ASKED)  # the person's request, as they sent it
        self.assertEqual(by_launcher("propose", str(held))[0], 0)
        nothing = by_launcher("approve", "1", "--ticked", "")  # as the band sends it with nothing ticked
        self.assertEqual(nothing, (1, {"written": [], "approved": 0, "said": words.PIECE_WHOLE}))
        self.assertEqual((approval.approved(scene.where), (scene.project / ".frame").exists()), (set(), False))
        self.assertEqual(
            by_launcher("approve", "1", "--ticked", "0")[1]["approved"], len(approval.approved(scene.where))
        )
        self.assertEqual([each["words"] for each in claims_of(scene)], [C])

    def test_a_project_whose_path_holds_a_space_walks_from_its_start_to_a_command_run_at_a_turns_end(self):
        scene = Scene(self, name="my shop")
        ran = scene.outside / "it ran"
        draft = scene.outside / "draft.json"
        check = {"words": "The count tests pass.", "command": f"touch {shlex.quote(str(ran))}"}
        draft.write_text(json.dumps(one("The count is kept for a year.", "C1", check)), "utf-8")

        def hook(event, **more):  # every event through the hooks' own launcher, from the folder with a space
            payload = {"hook_event_name": event, "cwd": str(scene.project), "session_id": scene.session, **more}
            done = launch.run(RUN, input=json.dumps(payload), capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            return json.loads(done.stdout) if done.stdout.strip() else {}

        def by_launcher(*argv):  # the band's verbs, through their own launcher, from the same folder
            done = launch.run(LAUNCHER, *argv, cwd=scene.project, capture_output=True, text=True)
            return done.returncode, json.loads(done.stdout)

        hook("SessionStart")
        scene.sent(ASKED)  # the person's request, as they sent it
        code, said = by_launcher("propose", str(draft))
        self.assertEqual(code, 0, said)
        shown = by_launcher("show", said["id"])[1]["shown"]
        self.assertEqual(by_launcher("approve", said["id"], "--ticked", "0", "--shown", shown)[0], 0)
        hook("UserPromptSubmit", prompt="Go.")
        scene.write("count.py", "count = 1\n")
        handle = handle_for(scene, "The count is kept for a year.")
        call = {"tool_name": "Bash", "tool_use_id": "done", "tool_input": {"command": f": frame-loop done {handle}"}}
        hook("PreToolUse", **call)
        hook("PostToolUse", **call, tool_response={})
        hook("Stop", stop_hook_active=False)
        self.assertTrue(ran.exists())  # the person's command ran at the turn's end, from a path with a space

    def test_the_settings_an_earlier_release_read_stop_nobody_and_change_nothing(self):
        scene, handle = tasked(self)
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="reader-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        scene.shell(f": frame-loop done {handle}", call="reader-1")
        event = {"hook_event_name": "Stop", "cwd": str(scene.project), "session_id": scene.session}
        env = {**os.environ, "FRAME_LOOP_READER": "luna", "FRAME_LOOP_POINTING": "on"}  # left in a person's shell
        done = launch.run(
            RUN, input=json.dumps({**event, "stop_hook_active": False}), capture_output=True, text=True, env=env
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(scene.calls()), 2)  # the step's review and the task's, as with neither set
        self.assertEqual(scene.standing("", TASK).tension, "fulfilled")
        self.assertEqual(set(re.findall(r"FRAME_LOOP_\w+", RUN.read_text("utf-8"))), {machine.IN_HOOK})

    def test_the_writer_and_the_switch_answer_the_word_the_band_keeps_and_the_look_reads_it_alone(self):
        scene = Scene(self)
        held = scene.propose(plan())["id"]
        nothing = {"approved.json": None, "switch": None}
        self.assertEqual(scene.by_hand("look"), (0, {"copies": nothing, "digests": nothing}))
        code, approved = scene.approving(held, "--ticked", "0")
        word = {"approved.json": (scene.where / "approved.json").read_text("utf-8"), "switch": None}
        self.assertEqual((code, approved["word"]), (0, word))
        code, switched = scene.by_hand("switch", "on")
        word["switch"] = "on\n"
        self.assertEqual((code, switched["word"]), (0, word))
        digests = {"approved.json": _sha(scene.where / "approved.json"), "switch": _sha(scene.where / "switch")}
        self.assertEqual(scene.by_hand("look"), (0, {"copies": word, "digests": digests}))
        (scene.where / "switch").unlink()
        link.make(self, scene.where / "switch", scene.where / "approved.json")
        self.assertEqual(scene.by_hand("look")[1]["copies"]["switch"], "")  # no plain file: never the word

    def test_status_shows_the_frame_as_a_session_is_told_it(self):
        scene = shop(Scene(self), on=False)
        self.assertEqual(scene.by_hand("status"), (0, hooks.frame_told(scene.project)))

    def test_where_names_the_machine_folder_and_outside_a_repository_none(self):
        scene = Scene(self)
        here = {"folder": str(scene.where)}  # a path alone, no sentence
        self.assertEqual(scene.by_hand("where"), (0, here))
        scene.write("deep/down/file.txt")
        self.assertEqual(scene.by_hand("where", cwd=scene.project / "deep" / "down"), (0, here))
        self.assertEqual(scene.by_hand("where", cwd=scene.outside), (1, {"folder": None, "said": words.NOT_GIT}))
        self.assertFalse(scene.where.exists())  # asking makes nothing

    def test_anything_else_is_answered_with_how_to_use_it(self):
        scene = Scene(self)
        for argv in (
            (),
            ("switch", "maybe"),
            ("approve",),
            ("approve", "1", "--ticked"),
            ("approve", "1", "--x", "0"),
            ("where", "now"),
        ):
            with self.subTest(argv=argv):
                self.assertEqual(scene.by_hand(*argv), (2, words.usage()))

    def test_no_hook_ever_calls_the_persons_writer(self):
        reached = []
        for path in sorted((ROOT / "frameloop").glob("*.py")):
            if path.name not in ALLOWED:
                for node in ast.walk(ast.parse(path.read_text("utf-8"))):
                    named = getattr(node, "attr", getattr(node, "id", None))
                    if named in HAND and (path.name, named) != ASKS:
                        reached.append(path.name)
        self.assertEqual(reached, [])
        scene = shop(Scene(self), holds=[{"words": "The tests pass.", "command": "exit 0", "piece": C}])
        with (
            mock.patch.object(machine, "approve") as ticked,
            mock.patch.object(machine, "set_switch") as switched,
            mock.patch.object(machine, "set_filters") as filtered,
            mock.patch.object(machine, "set_reviewer") as named,
            mock.patch.object(proposal, "tick") as written,
        ):
            scene.hook("SessionStart")
            scene.call(lambda: scene.write("limits/count.py", "changed\n"))
            scene.turn(lambda: (scene.write("web/page.py", "changed\n"), scene.done(C)))
            scene.hook("UserPromptSubmit", prompt="Made up.")
        counts = (ticked.call_count, switched.call_count, filtered.call_count, named.call_count, written.call_count)
        self.assertEqual(counts, (0, 0, 0, 0, 0))

    def test_no_module_opens_a_connection_of_its_own(self):
        """Every model is reached through a program frame-loop runs, `claude`, but the one the person names, which its
        own module asks of the router on this computer (tests/test_router_review.py)."""
        network = {"socket", "ssl", "http", "urllib", "ftplib", "smtplib", "asyncio", "socketserver", "xmlrpc"}
        for path in sorted((ROOT / "frameloop").glob("*.py")):
            tree = ast.parse(path.read_text("utf-8"))
            imported = {
                alias.name.split(".")[0]
                for node in ast.walk(tree)
                if isinstance(node, ast.Import)
                for alias in node.names
            }
            imported |= {
                (node.module or "").split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
            }
            with self.subTest(module=path.name):
                self.assertEqual(imported & network, {"http"} if path.name == "router.py" else set())

    def test_nothing_but_the_test_pin_and_the_hooks_mark_is_read_from_the_environment(self):
        found = {}
        for path in sorted((ROOT / "frameloop").glob("*.py")):
            source = path.read_text("utf-8")
            lines = source.splitlines()
            found.update({f"{path.name}:{n}": lines[n - 1].strip() for n in environment_reads(ast.parse(source))})
        self.assertEqual(
            sorted(found.values()),
            sorted(
                [
                    "pinned = os.environ.get(PIN)",
                    # handed on to git, less what would point it at another repository: no setting is read
                    "return {**{name: value for name, value in os.environ.items() if name not in ELSEWHERE}, "
                    "**(more or {})}",
                    # handed on to a one-time call of `claude`, with what stops it asking twice: no setting is read
                    "return _spawn(command, cwd, seconds, {**os.environ, **more} if more else None, given, "
                    "stoppable=True)",
                    "if os.environ.get(machine.IN_HOOK):",
                    # the person's recoil, read by the history alone: whether it keeps a row for Crossings
                    "return os.environ.get(RECOIL_SETTING) in KEEPING",
                    # the host's own name for the session's folder, no setting: what a hook takes where no start is
                    "named = os.environ.get(HOST_PROJECT)",
                    # the host's own name for the process a session runs in, no setting: whether that one is gone
                    "began = host.began(pid) if os.environ.get(HOST_PROCESS) == str(pid) else None",
                ]
            ),
        )
        self.assertIn(f"export {machine.IN_HOOK}=1", RUN.read_text("utf-8"))
        self.assertNotIn(machine.IN_HOOK, LAUNCHER.read_text("utf-8"))
        for launcher in (RUN, LAUNCHER):
            self.assertNotIn("FRAME_LOOP_TIER", launcher.read_text("utf-8"))  # the tiers are gone, and no name of them
            self.assertNotIn("TRAINING_OK", launcher.read_text("utf-8"))


class CheckTests(unittest.TestCase):
    """A plan asks no model before approval: `show` gives it with its own digest and the switch, and there is no
    examination to run or to read."""

    def scene(self, on=True):
        scene = Scene(self)
        scene.write("notes.py")
        scene.commit()
        machine.set_switch(scene.where, on)
        scene.hook("UserPromptSubmit", prompt="Made up.")  # the switch as the person set it, taken by the watch
        return scene

    def test_show_gives_the_plan_by_its_own_digest_and_the_switch_and_examine_is_no_verb(self):
        scene = self.scene()
        held = scene.propose(plan())["id"]
        code, shown = scene.by_hand("show", held)
        raw = (scene.where / "proposals" / f"{held}.json").read_bytes()
        # and no count of calls to a model
        given = [
            "blocking",
            "check",
            "filters",
            "full",
            "leaves",
            "lenses",
            "proposal",
            "revision",
            "settled",
            "shown",
            "sieve",
            "ticked",
        ]
        self.assertEqual((code, sorted(shown)), (0, given))
        self.assertEqual((shown["shown"], shown["check"]), (hashlib.sha256(raw).hexdigest(), "on"))
        self.assertEqual(scene.by_hand("examine", held, "--session", scene.session), (2, words.usage()))
        self.assertEqual(sorted(path.name for path in (scene.where / "proposals").iterdir()), [f"{held}.json"])
        self.assertEqual(scene.calls(), [])  # no model asked
        off = self.scene(on=False)
        self.assertEqual(off.by_hand("show", off.propose(plan())["id"])[1]["check"], "off")


class NoCountTests(unittest.TestCase):
    """What a check will cost is counted nowhere before it runs: one step finished is one review."""

    def test_the_switch_turned_on_over_a_finished_step_says_it_is_on_and_no_more(self):
        scene, handle = tasked(self)
        scene.by_hand("switch", "off")
        scene.hook("UserPromptSubmit", prompt="Go.")
        scene.shell(f": frame-loop carries {handle}", call="s-0")
        scene.write("list.py", "notes = sorted(notes)\n")
        done = scene.shell(f": frame-loop done {handle}", call="s-1")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(scene.by_hand("switch", "on")[1]["said"], "frame-loop: check on")
        self.assertEqual(done["hookSpecificOutput"]["additionalContext"], words.check_comes(words.done_noted(P), False))


if __name__ == "__main__":
    unittest.main()
