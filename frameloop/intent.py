"""What a path holds, by its name alone: a test, a document or code. A review reads code alone, since tests and
documents say what someone meant the software to do: told beside broken code, they read as if they were the code's.
So work on documents alone stands by its commands, and no model reads it."""

from __future__ import annotations

from pathlib import PurePosixPath

TEST, DOC, CODE = "test", "doc", "code"
# A document by its ending: prose, a paper or a page a word processor keeps, never run.
DOC_ENDINGS = (".md", ".markdown", ".mdx", ".rst", ".adoc", ".asciidoc", ".txt", ".tex", ".pdf", ".doc", ".docx")
DOC_ENDINGS += (".rtf", ".odt")
DOC_NAMES = {"readme", "changelog", "contributing", "license"}  # a document by its whole name, with no ending
PAGE_ENDINGS = (".html", ".htm")  # a document only in a folder of the docs: elsewhere a page the software serves
DOC_FOLDERS = {"doc", "docs"}
BUILT_FROM = {"requirements.txt", "constraints.txt", "cmakelists.txt"}  # text files the software is built from: code


def kind(path: str) -> str:
    """Whether a path is a test, a document or code, by its name alone."""
    pure = PurePosixPath(path)
    name, parts = pure.name.lower(), [part.lower() for part in pure.parts[:-1]]
    if name in BUILT_FROM:
        return CODE
    if name.endswith(DOC_ENDINGS) or name in DOC_NAMES:  # a document under tests is a document still
        return DOC
    if name.endswith(PAGE_ENDINGS) and DOC_FOLDERS & set(parts):  # a folder alone never makes a script a document
        return DOC
    tested = name.startswith("test_") or any(mark in name for mark in ("_test.", ".test.", ".spec.", "_spec."))
    if tested or any(part in ("test", "tests", "spec", "specs", "__tests__") for part in parts):
        return TEST
    return CODE
