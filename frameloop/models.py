"""Which version each Claude model of the person's sign-in is now, as «opus» is Opus 5.6. Claude Code tells it in the
list of its models that it gives whoever starts it, before anything is asked of one: so no model runs for it, and
nothing of the project is sent. That takes most of a second, so one file beside the projects' folders keeps the
answer, and every place that names a reviewer reads it there. It says how a name reads alone: which model is asked is
Claude Code's to decide, as each review is made."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Optional

from frameloop import claims, machine, review, router, work

FILE = "models.json"
FILE_BYTES = 4096
SECONDS = 20  # asked with nobody waiting for it
ASKED = {"type": "control_request", "request_id": "models", "request": {"subtype": "initialize"}}  # no prompt with it
STREAMS = ("--input-format", "stream-json", "--output-format", "stream-json", "--verbose")


def root() -> Path:
    return machine.home().joinpath(*machine.MACHINE)


def ask(where: Path) -> bool:
    """Asks Claude Code which version each short name means now, and keeps it: whether that is another answer than the
    one kept. One that did not come leaves what was kept, and one that tells no version leaves none."""
    claude = shutil.which("claude")
    if claude is None:
        return False
    command, given = [claude, "-p", *STREAMS, *review.APART], json.dumps(ASKED).encode("utf-8") + b"\n"
    code, out = work.ask(command, machine.folders(where / review.RUNS_IN), SECONDS, given=given)
    listed = _listed(out) if code == 0 else None
    now = {name: version for name, version in (listed or {}).items() if version}
    if listed is None or now == known():
        return False
    machine.write_whole(root() / FILE, json.dumps(now, sort_keys=True) + "\n")
    return True


def known() -> dict:
    """The version of each short name as last kept: none where the file is gone or in no form."""
    try:
        held = claims.strict(claims.plain_bytes(machine.home(), root() / FILE, FILE_BYTES).decode("utf-8"))
    except (OSError, ValueError, RecursionError, claims.NotPlain, claims.TooLarge):
        return {}
    return {name: said for name, said in held.items() if _version(said)} if isinstance(held, dict) else {}


def _listed(out: bytes) -> Optional[dict]:
    """By each short name of the answer, the whole id it means, '' where it tells none; None where no list came."""
    for line in out.decode("utf-8", "replace").splitlines():
        try:
            models = json.loads(line)["response"]["response"]["models"]
            return {each["value"]: _version(each.get("resolvedModel")) for each in models if _short(each["value"])}
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return None


def _short(name) -> bool:
    return isinstance(name, str) and name.isalpha() and router.OWN.fullmatch(name) is not None


def _version(said) -> str:
    """A model's whole id, on one line and of a length to show; '' for anything else."""
    return said if isinstance(said, str) and 0 < len(said) <= 128 and claims.shows(said) else ""
