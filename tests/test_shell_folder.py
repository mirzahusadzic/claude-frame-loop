"""A shell call made from a folder outside the project is told to the session in that call's own result, so a
command it runs next, a commit among them, is not run in another repository unseen."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scene import Scene

from frameloop import hooks, words


def context(said: dict) -> str:
    return (said.get("hookSpecificOutput") or {}).get("additionalContext", "")


class ShellFolderTests(unittest.TestCase):
    def test_a_shell_outside_the_project_is_told(self):
        scene = Scene(self)
        other = Path(tempfile.mkdtemp(dir=scene.outside)).resolve()  # another folder, the shell moved there
        given = {"command": "git status"}
        with mock.patch.dict(os.environ, {hooks.HOST_PROJECT: str(scene.project)}):
            for cwd, told in ((scene.project, False), (scene.project / "deep", False), (other, True)):
                with self.subTest(cwd=cwd):
                    cwd.mkdir(exist_ok=True)
                    scene.hook("PreToolUse", tool_name="Bash", tool_use_id="c", tool_input=given, cwd=str(cwd))
                    said = scene.hook(
                        "PostToolUse",
                        tool_name="Bash",
                        tool_use_id="c",
                        tool_input=given,
                        tool_response={},
                        cwd=str(cwd),
                    )
                    line = words.shell_elsewhere(str(other), str(scene.project.resolve()))
                    self.assertEqual(line in context(said), told, context(said))
                    self.assertNotIn(line, said.get("systemMessage", ""))  # the session's alone


if __name__ == "__main__":
    unittest.main()
