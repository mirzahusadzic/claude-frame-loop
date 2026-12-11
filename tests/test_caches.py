"""A known tool's cache folder that ignores itself whole is no one's work; any other folder hidden by a .gitignore of
its own still is, so hiding work that way stays seen."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from pathlib import Path

from scene import Scene

from frameloop import work


class CacheTests(unittest.TestCase):
    def test_a_tools_own_cache_is_not_work_and_another_hidden_folder_still_is(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        scene.commit()
        scene.hook("SessionStart")
        scene.write(".ruff_cache/.gitignore", "# Automatically created by ruff.\n*\n")
        scene.write(".ruff_cache/0.17.4/1234", "cache\n")
        scene.write(".pytest_cache/.gitignore", "# Created by pytest automatically.\n*\n")
        scene.write(".pytest_cache/v/cache/nodeids", "[]\n")
        scene.write("stuff/.gitignore", "*\n")  # a folder that hides itself, named as no tool's cache
        scene.write("stuff/code.py", "x = 1\n")
        hidden = work.hidden(scene.where, work.snapshot(scene.project, scene.where))
        self.assertNotIn(".ruff_cache/0.17.4/1234", hidden)
        self.assertNotIn(".pytest_cache/v/cache/nodeids", hidden)
        self.assertIn("stuff/code.py", hidden)

    def test_a_cache_named_folder_that_does_not_ignore_itself_is_still_work(self):
        scene = Scene(self)
        scene.write("README.md", "A list of notes.\n")
        scene.write(".gitignore.local", "")
        scene.commit()
        scene.hook("SessionStart")
        scene.write(".ruff_cache/.gitignore", "*.py\n")  # it hides code, not itself whole
        scene.write(".ruff_cache/code.py", "x = 1\n")
        hidden = work.hidden(scene.where, work.snapshot(scene.project, scene.where))
        self.assertIn(".ruff_cache/code.py", hidden)

    def test_a_cache_rule_that_cannot_be_read_is_no_tools_cache(self):
        gone = Path(Scene(self).project) / ".ruff_cache" / ".gitignore"  # gone between git's read and this one
        self.assertFalse(work._tools_cache(gone))


if __name__ == "__main__":
    unittest.main()
