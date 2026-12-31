"""A desk for a live run: the real Claude Code in a terminal of tmux, with a copy of this plugin, a home, settings and a
project of its own in a temporary folder, and a stand-in for every model. Keys go in as a person presses them, and the
screen is read as they see it, with its colours."""

import copy
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

from api import TOKEN, Api, Router

ROOT = Path(__file__).resolve().parent.parent.parent
WORK = ROOT / "tests" / ".work"
PLUGIN = (".claude-plugin/plugin.json", "frameloop/*.py", "hooks/*", "hooks/band/*", "types/*")  # what a session loads
FAKES = ROOT / "tests" / "bin"  # the reviewer's stand-in, first on the session's PATH
FAKE_PLUGINS = ROOT / "tests" / "live"  # the stand-in of each other plugin, a folder by its name
MARK = ".made-by-the-suite"  # machine.SUITE_MARK
KEY = "stand-in-for-the-api-in-a-live-run"
OWN = ("CLAUDE", "ANTHROPIC", "FRAME_LOOP", "GIT_", "TMUX", "CODEX", "OPENROUTER")  # nothing of who runs this
ALLOWED = ("Read", "Edit", "Write", "Bash", "mcp__frame-loop__propose", "mcp__frame-loop__amend")
COLOURS = re.compile("\x1b\\[[0-9;:]*m|\x1b\\]8;[^\x1b\x07]*(?:\x1b\\\\|\x07)")  # and the marks of a link
CONF = """set -g default-terminal "tmux-256color"
set -as terminal-features ",*:RGB"
set -g status off
set -g focus-events on
set -g escape-time 0
"""


class Late(Exception):
    """What was waited for never stood on the screen: what it was, and the screen."""


class Desk:
    """One session at a desk of its own. `files` stand in the project before it starts, committed. The plugin is a copy
    of the one at `code`: Claude Code lets no session write inside a plugin it loaded, as the project then would lie."""

    def __init__(
        self,
        files=None,
        width=120,
        height=44,
        theme="dark",
        mode="dontAsk",
        env=None,
        git=True,
        router=False,
        lacks=(),
        inside=False,
        folders=(),
        beside=(),
        code=ROOT,
    ):
        self.folder = Path(tempfile.mkdtemp(prefix="live-")).resolve()
        self.plugin, self.project, self.settings = (self.folder / name for name in ("plugin", "shop", "settings"))
        # the tool follows the pin only to a home named so, that lies here and holds the mark
        # (`machine._made_by_the_suite`)
        self.home = self.plugin / "tests" / ".work" / "home-live"
        self.project = self.home if inside else self.project  # a project that holds the tool's own folder
        self.folders = [str(self.folder / name) for name in folders]  # folders a session may work in too
        self.plugins = [shutil.copytree(FAKE_PLUGINS / name, self.folder / name) for name in beside]  # loaded with ours
        for each in (self.home, self.project, self.settings, *map(Path, self.folders)):
            each.mkdir(parents=True, exist_ok=True)
        for each in (each for pattern in PLUGIN for each in Path(code).glob(pattern) if each.is_file()):
            to = self.plugin / each.relative_to(code)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(each, to)
        (self.home / MARK).write_text("A home made by a live run.\n", "utf-8")
        self.router = Router() if router else None
        if self.router:  # the copy alone asks at its port, and its token is the stand-in's
            asks = self.plugin / "frameloop" / "router.py"
            asks.write_text(
                re.sub(r"(HOST, PORT = .*?), \d+", rf"\1, {self.router.port}", asks.read_text("utf-8")), "utf-8"
            )
            held = self.home / ".codex" / "unified-router" / "openrouter.env"
            held.parent.mkdir(parents=True)
            held.write_text(f"CODEX_ROUTER_TOKEN={TOKEN}\n", "utf-8")
        self.socket, self.api = f"loop-{self.folder.name}", Api()
        self.width, self.height, self.theme, self.mode = width, height, theme, mode
        self.other = None  # a second terminal at the same project
        self.session, self.asked = str(uuid.uuid4()), ""  # the line last sent
        self.log, self.scenario = self.folder / "calls.jsonl", self.folder / "reviews.json"
        self.env = {key: value for key, value in os.environ.items() if not key.startswith(OWN)}
        self.env.update(
            HOME=str(self.home),
            PATH=os.pathsep.join([str(FAKES), self._programs(lacks)]),
            FRAME_LOOP_TESTS_HOME=str(self.home),
            FAKE_LOG=str(self.log),
            FAKE_CLAUDE=str(self.scenario),
            ANTHROPIC_BASE_URL=self.api.url,
            ANTHROPIC_API_KEY=KEY,
            CLAUDE_CONFIG_DIR=str(self.settings),
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            DISABLE_AUTOUPDATER="1",
            GIT_CONFIG_NOSYSTEM="1",
            TERM="xterm-256color",
            COLORTERM="truecolor",
            LANG="en_US.UTF-8",
            **(env or {}),
        )
        self.log.write_text("", "utf-8")
        self.reviews("yes")
        (self.settings / ".claude.json").write_text(json.dumps(self._known()), "utf-8")
        (self.folder / "tmux.conf").write_text(CONF, "utf-8")
        for path, text in (files or {"README.md": "A list of notes.\n"}).items():
            self.write(path, text)
        if git:
            self.git("init", "-q", "-b", "main")
            self.git("config", "user.name", "A Tester")
            self.git("config", "user.email", "tester@example.invalid")
            self.git("add", "-A")
            self.git("commit", "-q", "-m", "Begin")
        self._stays_here()

    def _programs(self, lacks) -> str:
        """The PATH of this session: the computer's own, or a folder of links to all it holds but what it `lacks`."""
        if not lacks:
            return os.environ.get("PATH", "")
        links = self.folder / "programs"
        links.mkdir()
        for each in (each for at in os.get_exec_path() if os.path.isdir(at) for each in Path(at).iterdir()):
            if each.name not in lacks and not os.path.lexists(links / each.name):
                (links / each.name).symlink_to(each)
        return str(links)

    def _stays_here(self) -> None:
        """No desk begins whose records would lie anywhere but in its own home."""
        asked = [str(self.plugin / "hooks" / "hand.sh"), "where"]
        said = subprocess.run(asked, cwd=self.project, env=self.env, capture_output=True, text=True).stdout
        folder = json.loads(said or "{}").get("folder") or str(self.home)  # none where the project is no repository
        if not Path(folder).is_relative_to(self.home):
            raise RuntimeError(
                f"live: the records of this desk would lie at {folder or 'no folder'}, not in its own home"
            )

    def _known(self) -> dict:
        """What Claude Code asks on a first start, answered: the theme, the key and that the folder is trusted."""
        trusted = {"hasTrustDialogAccepted": True, "hasCompletedProjectOnboarding": True}
        return {
            "hasCompletedOnboarding": True,
            "theme": self.theme,
            "customApiKeyResponses": {"approved": [KEY[-20:]], "rejected": []},
            "projects": {each: trusted for each in (str(self.project), *self.folders)},
            "numStartups": 5,
        }

    # The project and the stand-ins.

    def git(self, *args) -> str:
        done = subprocess.run(
            [shutil.which("git"), *args], cwd=self.project, env=self.env, check=True, capture_output=True, text=True
        )
        return done.stdout

    def write(self, path, text) -> None:
        to = self.project / path
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_text(text, "utf-8")

    def updated(self) -> None:
        """The plugin's own copy with a band that is another now: a reload keeps one that is as it was."""
        band = self.plugin / "hooks" / "band.tsx"
        band.write_text(band.read_text("utf-8") + "// a later release\n", "utf-8")

    def reviews(self, *said, tasks=("yes",), added=(), **more) -> None:
        """What the reviewer answers from the next review on, the last one for every one after it, and apart from those
        what it says as a plan ends, of the tasks in their own words and, with `added`, of what the work added."""
        given = [json.loads(call["stdin"]) for call in self.calls()]
        asked = [each for each in given if "approved" not in each]
        whole = sum(each["task"] == "\n".join(row["item"] for row in each.get("items", ())) != "" for each in asked)
        held = {"reviews": [*(["yes"] * (len(asked) - whole)), *said], "tasks": [*(["yes"] * whole), *tasks], **more}
        held["added"] = [*([[]] * (len(given) - len(asked))), *added]
        self.scenario.write_text(json.dumps(held), "utf-8")

    def calls(self) -> list:
        return [json.loads(line) for line in self.log.read_text("utf-8").splitlines()]

    @property
    def machine(self) -> Path:
        """The project's machine folder, in the desk's own home."""
        found = [each for each in (self.home / ".frame/loop/claude").glob("shop-*") if each.is_dir()]
        return found[0]

    def status(self) -> str:
        """The whole plan as the status tells it at a terminal."""
        asked = [str(self.plugin / "hooks" / "hand.sh"), "status"]
        return subprocess.run(asked, cwd=self.project, env=self.env, capture_output=True, text=True).stdout

    def handle(self, step) -> str:
        """The handle of a step by its words, as the status shows it; what no step has is given back as it came."""
        found = re.search(rf"{re.escape(step)}[^\n]*\n\s*handle: (\w+)", self.status())
        return found[1] if found else step

    def hand(self, command) -> None:
        """A shell command run in the project by a hand outside the session."""
        env = {**self.env, "PLUGIN": str(self.plugin)}
        subprocess.run(["sh", "-c", command], cwd=self.project, env=env, capture_output=True)

    def frame(self, case) -> None:
        """The frame file of a shared case by its name, or the one approved here with each [path, value] of a list set
        in it, and each [path] alone taken out."""
        file, kept = self.project / ".frame" / "frame.json", self.folder / "frame.json"
        if not kept.exists():
            shutil.copy2(file, kept)
        if isinstance(case, str):
            file.write_bytes((ROOT / "contract" / "cases" / case / "frame.json").read_bytes())
            return
        frame = json.loads(kept.read_text("utf-8"))
        for (*to, last), *value in case:
            held = frame
            for each in to:
                held = held[each]
            if value:
                held[last] = value[0]
            else:
                del held[last]
        file.write_text(json.dumps(frame), "utf-8")

    # The terminal.

    def tmux(self, *args) -> str:
        done = subprocess.run(["tmux", "-L", self.socket, *args], env=self.env, capture_output=True, text=True)
        return done.stdout

    def beside(self) -> "Desk":
        """A second terminal at the same project, with a session and a model's stand-in of its own."""
        other = copy.copy(self)
        other.socket, other.api, other.router = f"{self.socket}-b", Api(), None  # the router is the first's to close
        other.session, other.asked = str(uuid.uuid4()), ""
        other.env = {**self.env, "ANTHROPIC_BASE_URL": other.api.url}
        other.start()
        return other

    def shell(self) -> "Desk":
        """A shell of the person's own at the project, in a second terminal."""
        other = copy.copy(self)
        other.socket, other.api, other.router, other.asked = f"{self.socket}-s", Api(), None, ""
        other.env = {**self.env, "PLUGIN": str(self.plugin), "PS1": "❯ "}
        other._open("sh")
        return other

    def anew(self, how: str) -> None:
        """The session left, then taken up again (`resume`), or a new one begun in the same project (`new`)."""
        self.type("/exit")
        time.sleep(2)
        self.tmux("kill-server")
        time.sleep(0.5)
        self.asked = ""
        if how == "new":
            self.session = str(uuid.uuid4())
        self.start(resumed=how == "resume")

    def start(self, *more, resumed=False) -> None:
        """The session started, up to its prompt."""
        quiet = json.dumps({"theme": self.theme, "spinnerTipsEnabled": False})
        run = [
            shutil.which("claude"),
            *(word for each in (self.plugin, *self.plugins) for word in ("--plugin-dir", str(each))),
            "--setting-sources",
            "project",
            "--settings",
            quiet,
        ]
        run += [
            "--resume" if resumed else "--session-id",
            self.session,
            "--model",
            "opus",
            "--permission-mode",
            self.mode,
            "--allowedTools",
        ]
        run += [*ALLOWED, *more, *(word for each in self.folders for word in ("--add-dir", each))]
        self._open(*run)

    def _open(self, *run) -> None:
        """A terminal of its own that runs this, up to its prompt."""
        size = ["-x", str(self.width), "-y", str(self.height)]
        conf = str(self.folder / "tmux.conf")
        self.tmux("-f", conf, "new-session", "-d", "-s", "p", *size, "-c", str(self.project), *run)
        self.until("❯", seconds=30)

    def press(self, *keys, wait=0.25) -> None:
        for key in keys:
            self.tmux("send-keys", "-t", "p", key)
            time.sleep(wait)

    def paste(self, text) -> None:
        """Text put in at once, as the terminal hands a paste over."""
        self.tmux("set-buffer", "--", text)
        self.tmux("paste-buffer", "-p", "-t", "p")
        time.sleep(0.5)

    def type(self, text, enter=True) -> None:
        """A line typed, and sent. What stands in it between « and » is a pattern, read off the screen: its group."""
        text = re.sub("«(.+)»", lambda held: re.search(held[1], flat(self.screen()))[1], text)
        self.tmux("send-keys", "-t", "p", "-l", text)
        time.sleep(0.3)
        if enter:
            self.asked = text
            self.press("Enter")

    def resize(self, width, height) -> None:
        self.width, self.height = width, height
        self.tmux("resize-window", "-t", "p", "-x", str(width), "-y", str(height))
        time.sleep(0.8)

    def screen(self, colours=False) -> str:
        said = self.tmux("capture-pane", "-t", "p", "-p", "-e", "-N")
        return said if colours else "\n".join(line.rstrip() for line in COLOURS.sub("", said).split("\n"))

    def still(self, seconds=8, quiet=0.6) -> str:
        """The screen once nothing on it has moved for `quiet` seconds."""
        end, last, since = time.monotonic() + seconds, None, time.monotonic()
        while time.monotonic() < end:
            now = self.screen()
            if now != last:
                last, since = now, time.monotonic()
            elif time.monotonic() - since >= quiet:
                break
            time.sleep(0.1)
        return last

    def until(self, *wanted, seconds=20, gone=()) -> str:
        """The screen once each of `wanted` stands on it, and none of `gone`; `Late` where that never comes."""
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            now = flat(self.screen())
            if all(flat(each) in now for each in wanted) and not any(flat(each) in now for each in gone):
                return self.screen()
            time.sleep(0.1)
        missing = [each for each in wanted if flat(each) not in flat(self.screen())]
        raise Late(f"never seen: {missing or f'gone {list(gone)}'}\n{self.screen()}")

    def close(self) -> None:
        self.tmux("kill-server")
        self.api.close()
        if self.router:
            self.router.close()


def flat(text) -> str:
    """A text with each run of blanks and line ends as one space, as a line that wraps reads."""
    return re.sub(r"\s+", " ", text).strip()
