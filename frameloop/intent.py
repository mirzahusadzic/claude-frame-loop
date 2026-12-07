"""What a change's account must never be written from: the intent beside the code. Tests and docs say what someone
meant the software to do, and so do the comments and docstrings inside it. An account written with them in tells the
intended behaviour of broken code as if it were the code's, and a reader passes it (the skeleton test of 0.3.0). So
the account's writer reads the code with every comment and docstring taken out; the docs on their own, as what they
tell a reader; and the tests not at all.

Python is stripped exactly, by its own parser and tokenizer. Every other language loses its whole-line comments, by
the markers its file's ending names, and keeps a comment at the end of a line of code; a language not named keeps
everything. Which way each path was read is kept with the account, so a leak is never silent."""

from __future__ import annotations

import ast
import io
import tokenize
from pathlib import PurePosixPath

FORM = 2  # raised with every change to what kind or stripped find, so accounts are written again
EXACT, MARKERS, NONE = "exact", "markers", "none"
TEST, DOC, CODE = "test", "doc", "code"
DOC_ENDINGS = (".md", ".markdown", ".rst", ".adoc", ".txt", ".tex")  # a paper is prose, told as a page
BUILT_FROM = {"requirements.txt", "constraints.txt", "cmakelists.txt"}  # text files the software is built from: code
# The markers that open a whole-line comment, by a file's ending. A C or C++ line opening `#` is the preprocessor's,
# code; so is a shell script's first line `#!`, which a whole-line `#` comment takes out all the same.
SLASHES = ("//", "/*", "*")
MARKED = {
    **{end: SLASHES for end in (".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".m", ".mm")},
    **{end: SLASHES for end in (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".java", ".kt", ".kts", ".scala")},
    **{end: SLASHES for end in (".rs", ".go", ".cs", ".swift", ".dart", ".php", ".css", ".scss", ".zig")},
    **{end: ("#",) for end in (".sh", ".bash", ".zsh", ".rb", ".pl", ".r", ".yaml", ".yml", ".toml", ".cfg", ".ini")},
    **{end: ("--",) for end in (".sql", ".lua", ".hs", ".elm")},
    **{end: (";",) for end in (".lisp", ".el", ".clj", ".scm")},
    ".py": ("#",),  # Python that does not parse is read by its markers
    ".pyi": ("#",),
}


def kind(path: str) -> str:
    """Whether a path is a test, a doc or code, by its name alone."""
    pure = PurePosixPath(path)
    name, parts = pure.name.lower(), [part.lower() for part in pure.parts[:-1]]
    tested = name.startswith("test_") or any(mark in name for mark in ("_test.", ".test.", ".spec.", "_spec."))
    if tested or any(part in ("test", "tests", "spec", "specs", "__tests__") for part in parts):
        return TEST
    if name in BUILT_FROM:
        return CODE
    if name.endswith(DOC_ENDINGS) or "docs" in parts or "doc" in parts:
        return DOC
    return CODE


def stripped(path: str, text: str) -> tuple[str, str]:
    """The code of a file with its intent taken out, and how: EXACT, MARKERS or NONE."""
    ending = PurePosixPath(path).suffix.lower()
    if ending in (".py", ".pyi"):
        found = _python(text)
        if found is not None:
            return found, EXACT
    markers = MARKED.get(ending)
    if markers is None:
        return text, NONE
    kept = [line for line in text.splitlines(keepends=True) if not line.lstrip().startswith(markers)]
    return "".join(kept), MARKERS


def _python(text: str):
    """Python with every docstring and comment taken out, token by token, so a line that holds code beside a
    docstring keeps its code; or None where it does not parse."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return None
    starts = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and body:
            first = body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                if isinstance(first.value.value, str):
                    starts.add((first.value.lineno, first.value.col_offset))
    # what Python's own parser took, its tokenizer takes too, and a token taken out moves no other back
    tokens = [
        each
        for each in tokenize.generate_tokens(io.StringIO(text).readline)
        if each.type != tokenize.COMMENT and not (each.type == tokenize.STRING and each.start in starts)
    ]
    said = tokenize.untokenize(tokens)
    # untokenize fills the rows a docstring left with lone continuations, which are no code
    return "".join(line.rstrip() + "\n" for line in said.splitlines() if line.strip() != "\\")
