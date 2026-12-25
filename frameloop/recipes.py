"""Arrangements of who reviews that the settings pane can fill in, for the person to change and save, or not: who the
plan's rows go to, and which lens has a reviewer of its own. Nothing is sent or written by choosing one. A model of the
person's router is named by its family, and the newest their router serves is taken."""

from __future__ import annotations

import re
from typing import NamedTuple, Optional, Union

from frameloop import lens, router, words


class Family(NamedTuple):
    """The models of one family, by the word the person knows it by and the form of its names, the version in it."""

    word: str
    form: str


ASTRA = Family("Astra", r"openrouter/openai/gpt-([\d.]+)-astra")
FLASH = Family("Flash", r"deepseek/deepseek-v([\d.]+)-flash-(\d+)")
OPUS = Family("Opus", r"anthropic/claude-opus-([\d-]+)")  # one whose calls an amount of money can hold


class Use(NamedTuple):
    """Who reviews one check: a model of the person's own sign-in or a family of their router's, how hard it thinks,
    and for a lens how its own reviewer is asked."""

    who: Union[router.Named, Family]
    effort: Optional[str] = None
    terms: lens.Terms = lens.AS_EVER


ONCE = lens.Terms(once=True)
CAPPED = lens.Terms(True, 32_000, 16_000, 2)  # its money holds where the router tells a price, its tokens wherever not
# By the name the person reads, who has the plan's rows and each lens with a reviewer of its own; every other lens goes
# with the rows. None names a model given only under an agreement with its maker, and where Security has a reviewer of
# its own, that is another company's model than the one that has the rows.
RECIPES = {
    "everyday": {lens.SCOPE: Use(ASTRA, "medium")},
    "sensitive": {lens.SCOPE: Use(router.DEFAULT), "security": Use(ASTRA, "medium", ONCE)},
    "infrastructure": {
        lens.SCOPE: Use(ASTRA, "medium"),
        "concurrency": Use(router.DEFAULT, None, ONCE),
        "failures": Use(router.DEFAULT, None, ONCE),
    },
    "economy": {lens.SCOPE: Use(FLASH)},
    "release": {
        lens.SCOPE: Use(ASTRA, "medium"),
        "security": Use(OPUS, "medium", CAPPED),
        "failures": Use(OPUS, "medium", CAPPED),
    },
}


def offered(served: list) -> list[dict]:
    """Each recipe as the settings pane offers it: its name and what it does, what of it the router does not serve, and
    who it gives each check it says anything of."""
    found = []
    for name, uses in RECIPES.items():
        picked = {check: _named(use, served) for check, use in uses.items()}
        lacks = list(dict.fromkeys(use.who.word for check, use in uses.items() if picked[check] is None))
        sets = [{"name": check, **who._asdict(), **uses[check].terms._asdict()} for check, who in picked.items() if who]
        said, needs = words.recipe(name, lacks)
        found.append({"name": name, "said": said, "needs": needs, "sets": [] if lacks else sets})
    return found


def _named(use: Use, served: list) -> Optional[router.Named]:
    """Who a check goes to: the one named, or the newest of the family the router serves; None where it serves none."""
    if isinstance(use.who, router.Named):
        return use.who
    held = [(tuple(map(int, re.findall(r"\d+", " ".join(m.groups())))), m[0]) for m in map(_form(use.who), served) if m]
    return router.Named(max(held)[1], use.effort) if held else None


def _form(family: Family):
    return re.compile(family.form).fullmatch
