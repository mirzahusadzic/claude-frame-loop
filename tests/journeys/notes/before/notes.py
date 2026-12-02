"""A small notes tool: add a note, and list the notes."""

import json
import sys
from pathlib import Path

STORE = Path("notes.json")


def load():
    return json.loads(STORE.read_text("utf-8")) if STORE.exists() else []


def add(text):
    notes = load()
    notes.insert(0, text)
    STORE.write_text(json.dumps(notes), "utf-8")


def show():
    for n, text in enumerate(load(), 1):
        print(f"{n}. {text}")


if __name__ == "__main__":
    verb, words = sys.argv[1], sys.argv[2:]
    if verb == "add":
        add(" ".join(words))
    elif verb == "list":
        show()
