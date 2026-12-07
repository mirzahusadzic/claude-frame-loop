"""What a change's account is never written from: tests, docs, and the comments and docstrings in the code."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from frameloop import intent


class KindTests(unittest.TestCase):
    def test_a_path_is_a_test_a_doc_or_code_by_its_name_alone(self):
        for path, found in (
            ("notes.py", intent.CODE),
            ("src/app.ts", intent.CODE),
            ("requirements.txt", intent.CODE),  # what the software is built from
            ("test_notes.py", intent.TEST),
            ("tests/helpers.py", intent.TEST),
            ("src/app.test.ts", intent.TEST),
            ("pkg/store_test.go", intent.TEST),
            ("README.md", intent.DOC),
            ("notes.txt", intent.DOC),
            ("paper/main.tex", intent.DOC),  # a paper's prose, never read as code
            ("docs/guide.html", intent.DOC),
        ):
            with self.subTest(path=path):
                self.assertEqual(intent.kind(path), found)


class StrippedTests(unittest.TestCase):
    def test_python_loses_every_docstring_and_comment_and_keeps_its_strings(self):
        text = (
            '"""Notes, kept in the order added."""\n'
            "USAGE = 'notes.py add <text>'  # what it prints\n"
            "# the list is numbered from one\n"
            "def listed(notes):\n"
            '    """Numbered by place among all the notes."""\n'
            "    return [f'{n}. {note}' for n, note in enumerate(notes, 1)]\n"
            "class Store:\n"
            '    """Kept beside the script."""\n'
            "    path = 'notes.json'\n"
        )
        found, how = intent.stripped("notes.py", text)
        self.assertEqual(how, intent.EXACT)
        for gone in ("in the order added", "what it prints", "numbered from one", "among all", "beside the script"):
            self.assertNotIn(gone, found)
        for kept in (
            "USAGE = 'notes.py add <text>'",
            "def listed(notes):",
            "enumerate(notes, 1)",
            "path = 'notes.json'",
        ):
            self.assertIn(kept, found)

    def test_code_beside_a_docstring_keeps_its_line_and_nothing_is_left_where_one_was(self):
        text = (
            "class A:\n"
            '    def f(self): """the doc"""; return 1\n'
            "    def g(self):\n"
            '        """Many\n        lines."""\n'
            "        return 2\n"
        )
        found, how = intent.stripped("a.py", text)
        self.assertEqual(how, intent.EXACT)
        self.assertIn("def f(self):", found)  # the code beside a docstring stays
        self.assertIn("return 1", found)
        self.assertNotIn("the doc", found)
        self.assertNotIn("Many", found)
        self.assertNotIn("\\", found)  # no continuation is left where a docstring was

    def test_other_languages_lose_whole_line_comments_by_their_markers(self):
        text = (
            "#include <stdio.h>\n// sorts by date\n/* kept apart */\n * still the block\n"
            "int main(void) { return 0; } // trailing\n"
        )
        found, how = intent.stripped("main.c", text)
        self.assertEqual(how, intent.MARKERS)
        self.assertEqual(found, "#include <stdio.h>\nint main(void) { return 0; } // trailing\n")  # # is C's code
        shell, how = intent.stripped("run.sh", "# runs the tests\nmake test\n")
        self.assertEqual((shell, how), ("make test\n", intent.MARKERS))

    def test_python_that_does_not_parse_is_read_by_its_markers_and_a_language_not_named_is_kept_whole(self):
        self.assertEqual(intent.stripped("broken.py", "def (:\n# a note\n"), ("def (:\n", intent.MARKERS))
        self.assertEqual(intent.stripped("odd.zz", "; not ours\n"), ("; not ours\n", intent.NONE))

    def test_a_body_that_is_only_an_ellipsis_is_code_and_stays(self):
        text = "class Store:\n    ...\ndef listed(notes):\n    ...\n"
        self.assertEqual(intent.stripped("stubs.py", text), (text, intent.EXACT))

    def test_python_whose_docstring_shares_its_line_with_more_code_keeps_that_code_whole(self):
        text = 'def listed():\n    """Numbered."""; usage = """notes.py\nlist"""\n# the list\n'
        found, how = intent.stripped("notes.py", text)
        self.assertEqual(how, intent.EXACT)  # taken out token by token, the string after it stays whole
        self.assertIn('usage = """notes.py\nlist"""', found)
        self.assertNotIn("Numbered", found)
        self.assertNotIn("the list", found)


if __name__ == "__main__":
    unittest.main()
