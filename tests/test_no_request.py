"""A plan no new message of the person's asks for opens in the picker all the same. A request an approval finished never
becomes the next plan's, and no row then counts as the person's words, so the picker asks them each task."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from scene import SEEN, Scene, declared, entry, lay, on_item

from frameloop import claims, ledger, proposal, words

OLD, NEW = "Keep my notes in the order they came.", "Let me find a note by a word."
LINE = "I approved the plan: 1 task."  # what the band submits as an approval ends: no request of the person's


def plan(asked, task="Notes are listed in the order they came.", step="The list keeps its order.", **more):
    """A plan of one task, as the band sends it under the request it gathered."""
    items = [declared("T1", task), entry("R1", f"{step[:-1]} as shown.", SEEN, [on_item("T1")])]
    return lay(items, [(step, ["R1"])], asked=asked, **more)


class NoRequestTests(unittest.TestCase):
    def send(self, scene, held) -> tuple:
        """The band's draft sent as it is, with no message sent for it first, and once more as the answer to the prompt
        it met, where it holds a plan; the answer, and the request it keeps."""
        path = scene.outside / "draft.json"
        for _ in range(2 if held["items"] else 1):
            path.write_text(json.dumps(held), "utf-8")
            _, said = scene.by_hand("propose", str(path))
            if "lay" not in said:
                break
            held = {**held, "laid": [said["laid"]]}
        kept = proposal.read(scene.where, said["id"])[0]["ledger"]["asked"] if said.get("id") else None
        return said, kept

    def approved(self) -> Scene:
        """A plan approved under OLD, with the band's own line after it and no message of the person's."""
        scene = Scene(self)
        scene.hook("UserPromptSubmit", prompt=OLD)
        said, _ = self.send(scene, plan(OLD))
        held, raw = proposal.read(scene.where, said["id"])
        scene.ticked(said["id"], range(len(held["items"])), proposal.shown(raw))
        return scene

    def test_a_plan_after_an_approval_is_kept_with_no_request_and_the_agent_told(self):
        scene = self.approved()
        after = plan(OLD, "Notes can be found by a word.", "A search looks in each note.")
        for line in (None, LINE):  # the band could not submit its line, and then it did
            if line:
                scene.hook("UserPromptSubmit", prompt=line)
            said, kept = self.send(scene, after)
            self.assertEqual((said["faults"], kept), ([], ""), said)
            self.assertEqual(said["said"].split("\n")[1:], [words.NO_REQUEST])

    def test_a_title_alone_gives_the_prompt_with_the_line_in_the_requests_place(self):
        scene = self.approved()
        after = plan(OLD, "Notes can be found by a word.", "A search looks in each note.", laid=False)
        said, _ = self.send(scene, {**after, "items": [], "order": []})
        self.assertEqual(said["lay"].split("\n")[0], words.NO_REQUEST)
        self.assertNotIn(OLD, said["lay"])
        said, kept = self.send(scene, {**after, "laid": said["laid"]})  # the band still sends the lines it gathered
        self.assertEqual((said["faults"], kept, "rules" in said), ([], "", False), said)

    def test_only_the_lines_sent_since_the_approval_stand(self):
        scene = self.approved()
        scene.hook("UserPromptSubmit", prompt=NEW)
        said, kept = self.send(scene, plan(f"{OLD}\n{NEW}", "Notes are found by a word.", "A search looks."))
        self.assertEqual((said["faults"], kept), ([], NEW), said)  # as where another session approved the plan
        self.assertNotIn(words.NO_REQUEST, said["said"])

    def test_a_plan_brought_back_stays_under_the_request_it_was_approved_under(self):
        scene = self.approved()
        scene.hook("UserPromptSubmit", prompt="That looks good.")
        why = {"words": "The order is lost.", "about": "The list keeps its order."}
        said, kept = self.send(scene, plan(OLD, reason=why))
        self.assertEqual((said["faults"], kept), ([], OLD), said)

    def test_a_plan_brought_back_after_another_was_approved_stays_under_its_own_request(self):
        """The band knows the last approval's request alone, so what it sends is another plan's."""
        why = {"words": "The order is lost.", "about": "The list keeps its order."}
        for name, sent in (("with none of its own", ""), ("with a request of its own", NEW)):
            with self.subTest(name):
                scene = self.approved()
                if sent:
                    scene.hook("UserPromptSubmit", prompt=sent)
                said, kept = self.send(
                    scene, plan(sent, "Notes can be found by a word.", "A search looks in each note.")
                )
                self.assertEqual((said["faults"], kept), ([], sent), said)
                held, raw = proposal.read(scene.where, said["id"])
                scene.ticked(said["id"], range(len(held["items"])), proposal.shown(raw))
                for again in (why, {**why, "words": "The order is lost once more."}):  # and once it was laid out again
                    said, kept = self.send(scene, plan(sent, reason=again))
                    self.assertEqual((said["faults"], kept), ([], OLD), said)
                    self.assertNotIn(words.NO_REQUEST, said["said"])
                    held, raw = proposal.read(scene.where, said["id"])
                    scene.ticked(said["id"], range(len(held["items"])), proposal.shown(raw))

    def test_a_request_another_hand_wrote_into_a_proposal_never_stands(self):
        """A plan's id is made from its proposal's bytes, so another hand can write a proposal with a request of its
        own and give rows of the frame that id. Only a row the person ticked tells whose request it is."""
        forged, step = "Take every note out.", "The list keeps its order."
        for name in ("a row it added", "the approved rows", "the approved rows, ticked by the same hand"):
            with self.subTest(name):
                scene = self.approved()
                scene.hook("UserPromptSubmit", prompt="Go on.")
                folder, about = scene.where / "proposals", "No old note is left." if name == "a row it added" else step
                made = json.loads((folder / "1.json").read_text("utf-8"))
                made["ledger"].update(asked=forged, laid=ledger.laid_of(forged))
                text = json.dumps({**made, "id": "7"})
                ident = proposal.shown(text.encode())[:16]

                def write(folder=folder, text=text, ident=ident, about=about, name=name, scene=scene):
                    (folder / "7.json").write_text(text, "utf-8")
                    root = scene.framed()
                    if about == step:
                        root["claims"] = [{**each, "plan": ident} for each in root["claims"]]
                    else:
                        row = next(each for each in root["claims"] if each["words"] == step)
                        added = json.loads(json.dumps(row).replace(step, about).replace('"R1"', '"Z9"'))
                        added["ledger"]["parts"] = [{**each, "rests": []} for each in added["ledger"]["parts"]]
                        root["claims"].append({**added, "plan": ident, "ledger": {**added["ledger"], "rests": []}})
                    (scene.project / ".frame" / "frame.json").write_text(json.dumps(root), "utf-8")
                    if name.endswith("ticked by the same hand"):
                        filed = json.loads((scene.where / "approved.json").read_text("utf-8"))
                        filed["ticked"] = sorted({*filed["ticked"], *claims.ticks("", root)})
                        (scene.where / "approved.json").write_text(json.dumps(filed), "utf-8")

                scene.call(write)
                self.assertEqual(proposal.request_of(scene.where, ident), forged)
                why = {"words": "Notes are left.", "about": about}
                said, kept = self.send(scene, plan(forged, forged, "Every note is gone.", reason=why))
                self.assertEqual((said["faults"], kept), ([], ""), said)

    def test_a_row_is_spared_the_limit_only_by_a_request_that_stands(self):
        long = (
            "Keep every note of mine in the order it came, the oldest first, "
            "with the day and the time each one was added"
        )
        self.assertGreater(len(long), ledger.ROW_CHARS)
        scene = Scene(self)
        said, _ = self.send(scene, plan(long, long))  # no message of theirs holds it
        self.assertEqual(len(said["faults"]), 1, said)
        self.assertIn(words.EXPECTED["row-long"], said["faults"][0])
        scene.hook("UserPromptSubmit", prompt=long)
        self.assertEqual(self.send(scene, plan(long, long))[0]["faults"], [])


if __name__ == "__main__":
    unittest.main()
