"""The light drawing, made from the dark one, from the top of the repository:
python3 scripts/make-light.py docs/images/cross-cut-dark.svg docs/images/cross-cut-light.svg

The dark drawing is the one that is drawn. This turns its colours for a white page, role by role:
the three text classes first (a colour that fills a band is too pale for words on white), then
every other colour by the table below. A colour the table does not name is kept."""

import re
import sys

CLASSES = {
    ".dim { fill: #9aa4ae; }": ".dim { fill: #59636e; }",
    ".warm { fill: #fbbc5d; }": ".warm { fill: #7f4c00; }",
    ".cool { fill: #7fb6f5; }": ".cool { fill: #1a63c4; }",
}
# the sun keeps its own light, whatever the page
KEPT = [
    '<radialGradient id="core"><stop offset="0" stop-color="#ffe2ad"/>'
    '<stop offset=".6" stop-color="#fbbc5d"/><stop offset="1" stop-color="#f99d12"/></radialGradient>'
]
TABLE = {
    # page and words
    "#0d1117": "#ffffff",
    "#e6edf3": "#1f2328",
    "#c9d1d9": "#30363d",
    "#9aa4ae": "#59636e",
    "#30363d": "#c4cbd2",
    "#6e7681": "#8c959f",
    "#b6bec8": "#3a4149",
    "#d6c4a4": "#5a4525",
    # amber: the reading, and what rises
    "#f99d12": "#f0960a",
    "#fbbc5d": "#dd8e0b",
    "#9c7a55": "#a98a68",
    # blue: the promise, and the frames
    "#7fb6f5": "#2b7de0",
    "#5aa1f2": "#1f6fd0",
    "#8fc0f8": "#2b7de0",
    "#4179c0": "#7fb0ea",
    "#2f5d99": "#a9c9f2",
    "#16233b": "#eef5fe",
    "#132036": "#e3eefc",
    "#101a2c": "#d8e7fb",
    "#1d3355": "#dbe9fb",
    "#2a4a78": "#b9d3f5",
    "#9fb0c9": "#8fa6c6",
    # the strata: pale stone on top, warm at the bottom
    "#171b20": "#f3f4f6",
    "#1a1c20": "#f1f2f3",
    "#231c15": "#f8ecd9",
    "#33200a": "#fbd49a",
    "#3a4048": "#d0d7de",
    "#4d3a22": "#e6c690",
    "#4b535e": "#c2c9d1",
    "#8a94a1": "#737c88",
    "#aab3be": "#5f6975",
    "#aab2bb": "#6a737d",
    # the marks of the code: dark at the mouth, paler as they are pressed
    "#c3cbd4": "#2f353c",
    "#a0a8b3": "#4a525c",
    "#88919c": "#5f6873",
    "#7a8390": "#77808c",
    "#6f7885": "#858e99",
    "#6a7380": "#98a1ab",
}


def light(svg: str) -> str:
    for old, new in CLASSES.items():
        assert svg.count(old) == 1, old
        svg = svg.replace(old, new.replace("#", "\0"))
    for kept in KEPT:
        assert svg.count(kept) == 1, kept[:40]
        svg = svg.replace(kept, kept.replace("#", "\0"))
    svg = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: TABLE.get(m.group(0).lower(), m.group(0)), svg)
    return svg.replace("\0", "#")


if __name__ == "__main__":
    open(sys.argv[2], "w", encoding="utf-8").write(light(open(sys.argv[1], encoding="utf-8").read()))
