"""A small notes tool: add a note, list the notes, and export them."""

import json
import re
import sys
from pathlib import Path

STORE = Path("notes.json")


def load():
    return json.loads(STORE.read_text("utf-8")) if STORE.exists() else []


def add(text):
    notes = load()
    notes.append(text)
    STORE.write_text(json.dumps(notes), "utf-8")


def show():
    for n, text in enumerate(load(), 1):
        print(f"{n}. {text}")


def name_of(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "note"


def export(folder):
    target = Path(folder)
    if not target.is_dir():
        print(f"There is no folder {folder} to write the notes into.", file=sys.stderr)
        sys.exit(1)
    for text in load():
        path = target / f"{name_of(text)}.txt"
        if not path.exists():
            path.write_text(text + "\n", "utf-8")


if __name__ == "__main__":
    verb, words = sys.argv[1], sys.argv[2:]
    if verb == "add":
        add(" ".join(words))
    elif verb == "list":
        show()
    elif verb == "export":
        export(words[0])
