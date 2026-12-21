"""What of a change no review is given: its tests and its documents, told from code by their names."""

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
            ("paper/main.tex", intent.DOC),  # a paper's prose, never sent as code
            ("docs/guide.html", intent.DOC),
        ):
            with self.subTest(path=path):
                self.assertEqual(intent.kind(path), found)


if __name__ == "__main__":
    unittest.main()
