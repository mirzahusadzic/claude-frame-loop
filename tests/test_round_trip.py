"""The shared frame cases passed through another client as well, where one is installed: FRAME_CONTRACT_CLIENT names
its command, as `<client> contract`, which takes `check <file>` or `canon <file>` after it. Each frame must be taken
or refused alike by both, with the same words where every client says them, and cross both ways byte for byte. With no
client named, it skips with a notice, so it binds only where both are installed."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scene import ROOT
from test_contract import NAMED, said_as, shared_cases

from frameloop import claims

CLIENT = "FRAME_CONTRACT_CLIENT"
NOTICE = f"{CLIENT} is unset: the round trip with another client is skipped"


def frames():
    """Each frame to cross, by name: the shared cases, and this checkout's own frame where it has one, which stays on
    this machine as every real frame does."""
    for name, data, _, _ in shared_cases():
        yield name, data
    own = ROOT / claims.file_of("")
    if own.is_file():
        yield "this checkout's frame", own.read_bytes()


def ask(client: list, verb: str, file: Path) -> tuple:
    """The other client's answer to `check` or `canon` on a file: its exit and its output's bytes."""
    done = subprocess.run([*client, verb, str(file)], capture_output=True, timeout=60)
    return done.returncode, done.stdout


class RoundTripTests(unittest.TestCase):
    def test_frames_cross_both_clients_unchanged(self):
        client = os.environ.get(CLIENT, "").split()
        if not client:
            print(NOTICE, file=sys.stderr)
            self.skipTest(NOTICE)
        kept = tempfile.TemporaryDirectory()
        self.addCleanup(kept.cleanup)
        folder = Path(kept.name)
        for name, data in frames():
            with self.subTest(frame=name):
                file = folder / "frame.json"
                file.write_bytes(data)
                ours = claims.contract_fault(data)
                code, said = ask(client, "check", file)
                theirs = json.loads(said)
                self.assertEqual((code, theirs["ok"]), (0 if ours is None else 1, ours is None), said)
                if ours is not None and any(said_as(template).fullmatch(ours) for template in NAMED):
                    self.assertEqual(theirs["fault"], ours)
                if len(data) > claims.FRAME_BYTES:  # read no further, so no text is written back
                    self.assertEqual(ask(client, "canon", file), (1, b""))
                if ours is None:
                    text = claims.rewritten(claims.strict(data.decode("utf-8"))).encode("utf-8")
                    self.assertEqual(ask(client, "canon", file), (0, text))  # theirs written back as ours
                    file.write_bytes(text)
                    code, back = ask(client, "canon", file)
                    self.assertEqual((code, back), (0, text))  # ours taken by them as it is
                    self.assertIsNone(claims.contract_fault(back))  # and theirs by us, written back byte for byte
                    self.assertEqual(claims.rewritten(claims.strict(back.decode("utf-8"))).encode("utf-8"), back)

    def test_it_skips_with_a_notice_where_no_client_is_named(self):
        test = RoundTripTests("test_frames_cross_both_clients_unchanged")
        result, told = unittest.TestResult(), io.StringIO()
        with mock.patch.dict(os.environ, {CLIENT: ""}), contextlib.redirect_stderr(told):
            test.run(result)
        self.assertEqual(result.skipped, [(test, NOTICE)])
        self.assertEqual(told.getvalue(), NOTICE + "\n")


if __name__ == "__main__":
    unittest.main()
