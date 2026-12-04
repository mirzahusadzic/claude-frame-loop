"""Text as a terminal draws it, in cells, as the band's hooks/band/cells.ts measures it.

A character is what a person sees as one: a letter with its marks, a Hangul syllable of its jamo, a flag of two
letters, or an emoji with its tone, its selector and what a joiner joins to it. It takes the cells of its first code
point, two where that is wide or fullwidth, and two where a selector asks an emoji's look; a mark, a joiner or a
selector alone takes none. A test holds the two tables as one.
"""

from __future__ import annotations

import bisect
import re
import unicodedata

# Each range of code points Unicode 17 calls wide or fullwidth, in hex, the unassigned ones between two of them taken
# in; hooks/band/cells.ts holds the same text.
WIDE_RANGES = ",".join(
    (
        "1100-115f,231a-231b,2329-232a,23e9-23ec,23f0,23f3,25fd-25fe,2614-2615,2630-2637,2648-2653,267f,268a-268f,2693",
        "26a1,26aa-26ab,26bd-26be,26c4-26c5,26ce,26d4,26ea,26f2-26f3,26f5,26fa,26fd,2705,270a-270b,2728,274c,274e",
        "2753-2755,2757,2795-2797,27b0,27bf,2b1b-2b1c,2b50,2b55,2e80-303e,3041-3247,3250-a4c6,a960-a97c,ac00-d7a3",
        "f900-faff,fe10-fe19,fe30-fe6b,ff01-ff60,ffe0-ffe6,16fe0-1b2fb,1d300-1d376,1f004,1f0cf,1f18e,1f191-1f19a",
        "1f200-1f320,1f32d-1f335,1f337-1f37c,1f37e-1f393,1f3a0-1f3ca,1f3cf-1f3d3,1f3e0-1f3f0,1f3f4,1f3f8-1f43e,1f440",
        "1f442-1f4fc,1f4ff-1f53d,1f54b-1f54e,1f550-1f567,1f57a,1f595-1f596,1f5a4,1f5fb-1f64f,1f680-1f6c5,1f6cc",
        "1f6d0-1f6d2,1f6d5-1f6df,1f6eb-1f6ec,1f6f4-1f6fc,1f7e0-1f7f0,1f90c-1f93a,1f93c-1f945,1f947-1f9ff,1fa70-1faf8",
        "20000-3fffd",
    )
)
WIDE = tuple(
    (int(first, 16), int(last or first, 16))
    for first, _, last in (each.partition("-") for each in WIDE_RANGES.split(","))
)
_STARTS = [start for start, _ in WIDE]
_PLAIN = re.compile(r"[\x20-\x7e]*")
_PICTURED = (0xA9, 0xAE, 0x203C, 0x2049, 0x3030, 0x303D, 0x3297, 0x3299)


def _wide(point: int) -> bool:
    at = bisect.bisect_right(_STARTS, point) - 1
    return at >= 0 and point <= WIDE[at][1]


def _unseen(point: int) -> bool:
    """What draws nothing alone: a mark, a joiner, a tag, or a Hangul vowel or final that follows its initial."""
    return (
        point in (0x200C, 0x200D)
        or 0xE0020 <= point <= 0xE007F
        or 0x1160 <= point <= 0x11FF
        or 0xD7B0 <= point <= 0xD7FF
        or unicodedata.category(chr(point)).startswith("M")
    )


def _joins(point: int) -> bool:
    """What joins the character before it: what draws nothing alone, and an emoji's skin tone."""
    return _unseen(point) or 0x1F3FB <= point <= 0x1F3FF


def _pictured(point: int) -> bool:
    """What a joiner joins into one emoji: a pictograph on each side of it."""
    return 0x1F000 <= point <= 0x1FAFF or 0x2100 <= point <= 0x2BFF or point in _PICTURED


def _flag(point: int) -> bool:
    return 0x1F1E6 <= point <= 0x1F1FF


def chars(text: str) -> list:
    """The characters of a text, as a person sees them, in order."""
    found, i = [], 0
    while i < len(text):
        first, i = ord(text[i]), i + 1
        start = i - 1
        if _flag(first) and i < len(text) and _flag(ord(text[i])):
            i += 1
        while i < len(text) and _joins(ord(text[i])):
            joiner, i = text[i] == "\u200d", i + 1
            if joiner and _pictured(first) and i < len(text) and _pictured(ord(text[i])):
                i += 1
        found.append(text[start:i])
    return found


def cells_of(one: str) -> int:
    """The cells one character takes."""
    first = ord(one[0])
    if first < 0x20 or 0x7F <= first < 0xA0 or _unseen(first):
        return 0
    return 2 if _wide(first) or "\ufe0f" in one or (_flag(first) and len(one) > 1 and _flag(ord(one[1]))) else 1


def cells(text: str) -> int:
    """The cells a text takes."""
    return len(text) if _PLAIN.fullmatch(text) else sum(cells_of(one) for one in chars(text))


def head_in(text: str, n: int) -> str:
    """The longest start of a text that fits in `n` cells, cut between characters."""
    used, kept = 0, []
    for one in chars(text):
        used += cells_of(one)
        if used > n:
            break
        kept.append(one)
    return "".join(kept)
