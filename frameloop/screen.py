"""What is sent: a secret is cut from a change before anything leaves this machine, and where one is left, nothing
is sent at all.

A change is cut by its stretches (a hunk with the lines around it), so a key and the secret written beside it go
together; anything else that holds one is refused whole. The kind each pattern finds is said in words.py.
"""

from __future__ import annotations

import re
from typing import Optional

# A piece of a name of words: a word, capitals, a number with a letter after it, or a letter with a number after it. A
# run of letters or digits reads one way alone: one that could be split anywhere was tried in every split, without end.
NAMED = (
    r"(?:[A-Z]?[a-z]{2,}(?![a-z])|[A-Z][a-z](?![a-z])|[A-Z]{2,}(?=[A-Z][a-z]|[0-9._/-]|[\s\"',;)\]}]|$)"
    r"|[0-9]+(?![0-9])(?:[a-z](?![a-z])|(?![a-z](?![a-z])))"
    r"|(?![A-Za-z](?:[0-9][a-z])+(?![a-z0-9]))(?:(?<![0-9])[a-z]|[A-Z])(?=[0-9]))"
)
LEAST = "20"  # the characters from which on a value counts as a key, a password or a token under such a name
# A name that ends in a key, secret, token or password, in any case; never a word that merely ends in one (monkey).
NAME = (
    r"(?<![A-Za-z0-9])(?:(?:KEY|[Kk]ey|SECRET|[Ss]ecret|TOKEN|[Tt]oken|PASSWORD|[Pp]assword|PASSWD|[Pp]asswd)"
    r"|[A-Za-z][A-Za-z0-9]*?(?:Key|KEY|Secret|SECRET|Token|TOKEN|Password|PASSWORD|Passwd|PASSWD))"
)
# How code gives a name its value. After the quote and the bracket that end the name comes its type, before a sign or
# after a colon, or the sign alone; or the value stands as what is used where the name has none, after a comma or an
# `or`. Then come the calls the value is handed to, and what a language writes before a quote, as b"".
GIVEN = (
    r"(?:[\"']?\]?(?:\s*:\s*(?:&'\w+\s)?[^\n=\"'`;(){}]{1,40}=|\s+[A-Za-z_][\w.]{0,40}\s*=|\[\w*\]\s*="
    r"|\s*(?:(?::|\?\??|\|\|)?=>?|:))"
    r"|[\"']\x20*,(?=\x20*[\"'`])|[\"']?[\])]?\s*(?:\|\||\?\?|or)(?=\s*[\"'`]))\s*"
    r"(?:(?:(?:(?:new\s+)?[A-Za-z_][A-Za-z0-9_:.]{0,40})?\(\s*){1,3}(?=[A-Za-z]{0,2}[\"'`]))?(?:[A-Za-z]{1,2}(?=[\"'`]))?"
)
PATTERNS = (
    # A key's random body holds a digit; a name of words with an sk segment, as with-sk-learn-pipeline, holds none.
    ("api-key", r"\b(sk-(?=[A-Za-z0-9_-]*\d)[A-Za-z0-9_-]{20,}|sk-ant-[A-Za-z0-9_-]{20,})"),
    ("aws-key", r"\bA[KS]IA[0-9A-Z]{16}\b"),  # one that stays, or a temporary one
    ("aws-secret", r"(?i)secret[_-]?access[_-]?key" + GIVEN + r"[\"'`]?[A-Za-z0-9/+=]{40}"),
    ("aws-session", r"(?i)session[_-]?token" + GIVEN + r"[\"'`]?[A-Za-z0-9/+=]{100,}"),
    ("github-token", r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}"),
    ("slack-token", r"\b(?:xox[a-z]-|xapp-(?=[A-Za-z0-9-]*\d))[A-Za-z0-9-]{10,}"),
    (
        "private-key",
        r"-----BEGIN\x20([A-Z]+\x20)?PRIVATE\x20KEY-----|-----BEGIN\x20PGP\x20PRIVATE\x20KEY\x20BLOCK-----",
    ),
    ("google-key", r"\bAIza[0-9A-Za-z_-]{35}"),
    ("stripe-key", r"\b[rs]k_(?:live|test)_[0-9A-Za-z]{24,}"),
    ("web-token", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    # Such a name given a long value with a digit in it, but no value that is itself a name built of words, or a path of
    # such names: two words of it before its first slash, or two that stand alone anywhere in it. A run of small letters
    # and digits with nothing between its words is no name, as a random key often reads like one.
    (
        "assigned-key",
        NAME + GIVEN + r"[\"'`]?"
        r"(?=[^\s\"'`]*\d)(?!(?=(?:" + NAMED + r"(?:[._-]|/(?=[A-Za-z0-9]))?)+(?![A-Za-z0-9/+=]))"
        r"(?=[a-z0-9]*[^a-z0-9\s\"'`])"
        r"(?:(?=(?:[A-Za-z0-9._-]*?(?:[A-Z]?[a-z]{3,}|(?<![A-Za-z0-9])[A-Z]{3,}(?![A-Za-z0-9]))){2})"
        r"|(?=(?:[A-Za-z0-9._/-]*?(?<![A-Za-z0-9])[a-z]{4,}(?![A-Za-z0-9])){2}))"
        r"(?![A-Za-z._-]*[0-9]+[A-Za-z._-]+[0-9]+[A-Za-z._-]+[0-9]))[A-Za-z0-9/+_=.-]{" + LEAST + r",}",
    ),
    # The same names with a quoted random value that the words-only guards would call a name: hex has no words, and
    # these symbols are not in a name. Both need a digit, that length, the whole quoted value, and a name above.
    (
        "assigned-key",
        NAME + GIVEN + r"[\"'`](?:(?=[^\"'`\n]*\d)(?=[^\"'`\n]*[#$%&*!^~])[A-Za-z0-9/+_=.\-!#$%&*?@^~]{" + LEAST + r",}"
        r"|(?=[0-9A-Fa-f]*\d)[0-9A-Fa-f]{" + LEAST + r",})[\"'`]",
    ),
    # Each is a provider's token prefix and body, known whole: a prefix alone, a short or truncated body, or the same
    # text inside a longer word is no secret.
    (
        "api-key",
        r"(?<![A-Za-z0-9_-])(?:glpat-[A-Za-z0-9_-]{20,}|npm_[A-Za-z0-9]{36}|dop_v1_[0-9a-f]{64}"
        r"|shp(?:at|ca|pa|ss)_[0-9A-Fa-f]{32}|SK[0-9A-Fa-f]{32})(?![A-Za-z0-9_-])",
    ),
)
COMPILED = tuple((kind, re.compile(pattern)) for kind, pattern in PATTERNS)
MARK = re.compile(r"(?:\[\d+\]\x20)?([-+\x20])")  # what a change writes before each line, numbered or not
HUNK = re.compile(r"^(?:@@\x20|diff\x20--git\x20)", re.M)  # where a diff's next stretch, or its next file, begins


def secret_in(*texts: str) -> Optional[str]:
    """The kind of the first secret any of the texts looks like it holds, or None."""
    for text in texts:
        for each in (text, *_sides(text)):
            for kind, pattern in COMPILED:
                if pattern.search(each):
                    return kind
    return None


def _sides(text: str) -> list[str]:
    """A change as the file reads after it and as it read before, without the marks of its lines, which would stand
    between a name and the value on the line under it. Nothing for a text that marks no line."""
    lines = [(MARK.match(line), line) for line in text.split("\n")]
    if not any(mark and mark[1] != " " for mark, _ in lines):
        return []
    return ["\n".join(_unmarked(lines, other)) for other in ("-", "+")]


def _unmarked(lines: list, other: str) -> list[str]:
    """The lines of one side of a change, as the file has them: each but those marked as the `other` side's."""
    return [line[mark.end() :] if mark else line for mark, line in lines if not mark or mark[1] != other]


def lines_with(text: str) -> list[tuple[int, int, str]]:
    """Where a text looks like it holds a secret, as (its first line, its last, its kind), counted from 1 and in order,
    a line told once by the first pattern that finds it; never the secret itself."""
    found: list = []
    for kind, pattern in COMPILED:
        for each in pattern.finditer(text):
            first = text.count("\n", 0, each.start()) + 1
            last = first + each.group().count("\n")
            if not any(first <= b and a <= last for a, b, _ in found):
                found.append((first, last, kind))
    return sorted(found)


def cut(diff: str) -> tuple[Optional[str], Optional[str]]:
    """A change as it may be sent, and the kind of the first secret cut from it. Each stretch that holds a secret is
    taken out whole. The change is refused, (None, kind), where a secret is left with those taken out, where nothing
    of the change is left, or where it holds one and is no diff to cut."""
    starts = [found.start() for found in HUNK.finditer(diff)]
    if not any(diff.startswith("@@ ", at) for at in starts):
        found = secret_in(diff)
        return (None, found) if found else (diff, None)
    pieces = [diff[a:b] for a, b in zip([0, *starts], [*starts, len(diff)])]
    kept, first = [], None
    for piece in pieces:
        found = secret_in(piece) if piece.startswith("@@ ") else None
        first = first or found
        kept.append("" if found else piece)
    rest = "".join(kept)
    left = any(piece.startswith("@@ ") for piece in kept)
    late = secret_in(rest)
    if late or (first and not left):
        return None, late or first
    return rest, first
