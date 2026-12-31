"""A request is searched for secrets as its texts were written, not as they are sent: harmless code is reviewed, and a
real key is still held back, quoted or not. Each key is built from pieces, so this file holds none whole."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import KEEPS, LISTED, SORTED, answers, ends, planned, states, told, work

from frameloop import review, screen, words

BODY = "a1B2c3D4e5F6g7H8i9J0" + "k1L2m3N4o5P6q7R8"
# Lines of code no line of which looks like a secret, and which hold one once the sign for a line's end joins them.
HARMLESS = "first = sorted(notes, key=aB.cD.xY.zQ.aB.cD.xY.zQ.aB.cD.xYq)\ny1 = 2\n"
WHOLE = [("yes", ""), ("yes", "")]


def request(text, task="Notes stay in order.", rows=("A note goes last.",)):
    lines = "".join(f"+{line}\n" for line in text.splitlines())
    patch = f"diff --git a/keep.py b/keep.py\n--- a/keep.py\n+++ b/keep.py\n@@ -0,0 +1 @@\n{lines}"
    return review.request(task, list(rows), review.numbered(patch)[0])


class WrittenTests(unittest.TestCase):
    def test_code_that_only_looks_like_a_secret_once_sent_is_reviewed(self):
        scene = planned(self)
        self.assertIsNotNone(screen.secret_in(request(HARMLESS)["prompt"]))  # as it is sent
        answers(scene, told(*WHOLE))
        work(scene, KEEPS, HARMLESS)
        _, block = ends(scene)
        (call,) = scene.calls()
        self.assertIn("aB.cD.xYq", call["stdin"])
        self.assertEqual(states(scene)[KEEPS], "fulfilled")
        self.assertNotIn("not reviewed", block)

    def test_a_quoted_key_in_the_words_of_a_step_keeps_the_request_back(self):
        """Its quotes are written another way once sent, which hid it."""
        said = json.dumps({"api" + "Key": BODY})
        sent = request("notes = []\n", task=f"The page reads {said}.")
        self.assertIsNone(screen.secret_in(sent["prompt"]))  # as it is sent
        self.assertEqual(review._secret(sent), "assigned-key")
        for held in (request("notes = []\n", rows=["A note goes last.", said]), request(f"held = {said}\n")):
            self.assertEqual(review._secret(held), "assigned-key")

    def test_a_real_key_without_quotes_is_still_held_back(self):
        """As YAML, a shell and a Dockerfile write one."""
        for line in (f"api_key: {BODY}", f"export API_TOKEN={BODY}", f"ENV SECRET_KEY {BODY}".replace("KEY ", "KEY=")):
            with self.subTest(line=line.replace(BODY, "…")):
                self.assertEqual(review._secret(request(f"{line}\nnotes = []\n")), "assigned-key")
                scene = planned(self)
                answers(scene, told(*WHOLE))
                far = "".join(f"n{n} = {n}\n" for n in range(20))
                work(scene, KEEPS, f"{far}{line}\n")
                ends(scene)
                self.assertFalse([call for call in scene.calls() if BODY in call["stdin"]])

    def test_a_step_whose_words_hold_a_key_is_told_not_reviewed(self):
        said = "Notes keep their order, by the to" + f"ken={BODY}."
        scene = planned(self, steps=[(said, {SORTED: "T1", LISTED: "T1"})])
        work(scene, said, "notes = []\n")
        _, block = ends(scene)
        self.assertEqual(scene.calls(), [])
        self.assertIn(words.secret("assigned-key"), block)


if __name__ == "__main__":
    unittest.main()
