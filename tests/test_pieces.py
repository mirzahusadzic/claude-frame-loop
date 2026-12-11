"""A frame of pieces, version 2 of the frame file: flat work at the root, each piece a row put with no other, the rows
put with it read with it, and each command naming the piece it checks. A file of version 1, of a release before 0.3,
is left out with one sentence, and a part's frame file is not read. A piece is built from a ledger, checked as any
proposal is, approved whole, and written into a root of pieces alone."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import os
import re
import unittest
from pathlib import Path
from unittest import mock

from scene import (
    Scene,
    alert,
    by_command,
    by_paths,
    claim,
    declared,
    entry,
    frame,
    lay,
    on_item,
    shown,
    texts,
    under,
)

from frameloop import approval, claims, hooks, ledger, machine, reading, words, work
from frameloop import piece as piece_
from frameloop import proposal as writer

ROOT_FOLDER = Path(__file__).resolve().parent.parent
LABELS = ROOT_FOLDER / "hooks" / "band" / "labels.ts"  # where the band's propose tool says what it takes

P = "Notes are listed in the order they were added."
R = "A note added twice is listed twice."
S = "An empty list prints nothing."
ROOT = ".frame/frame.json"
OLDER = ROOT_FOLDER / "tests" / "older"  # a frame file of each earlier form the tool wrote
V2 = 2  # a frame of pieces says so by its version, as the file holds it
CHECK = {"words": "The list tests pass.", "command": "python3 -m unittest test_list", "piece": P}
UNTOUCHED = {"words": "The vendored code is untouched.", "untouched": ["vendor/*"]}
E = "Counts are kept for a year."


def pieces(held=None, holds=None):
    """A frame of pieces at the root: the piece P with R and S put with it, its check, and a path rule."""
    held = [claim(P), claim(R, narrows=under("", P)), claim(S, narrows=under("", P))] if held is None else held
    return {**frame("", held, holds=[CHECK, UNTOUCHED] if holds is None else holds), "version": V2, "found": []}


def left(field, expect, value, names=()):
    return words.unformed_file(ROOT, claims.Unformed(field, expect, value, names))


def loaded(test, held):
    scene = Scene(test)
    scene.write(ROOT, held if isinstance(held, str) else json.dumps(held))
    return claims.load(scene.project)


class PiecesTests(unittest.TestCase):
    def test_a_legacy_address_holds_a_path_whose_lines_were_not_followed_as_its_object(self):
        row = claim(P)
        with mock.patch.object(work, "trees", return_value={}):
            found = piece_.legacy_address(
                Path("project"),
                Path("machine"),
                "tree",
                "",
                {"words": P, "rows": [row]},
                ["list.py"],
                {"other.py": [claims.claim_id("", P)], "list.py": work.UNREAD},
            )
        cid = claims.claim_id("", P)
        rows = [[cid, claims.step_digest(row)]]
        self.assertEqual(found, claims.digest("piece", "", cid, rows, [["list.py", None]]))

    def test_a_frame_of_pieces_at_the_root_is_taken_whole(self):
        tree = loaded(self, pieces())
        self.assertEqual(tree.faults, {})
        self.assertEqual(tree.frames[""], pieces())

    def test_a_frame_with_the_null_split_and_empty_open_the_builds_before_the_release_wrote_is_read_without_them(self):
        bare = {**frame("", [claim(P, owner="parts")]), "found": []}
        tree = loaded(self, {**bare, "split": None, "open": []})
        self.assertEqual((tree.faults, tree.frames[""]), ({}, bare))
        for kept, named in (({"split": {"parts": []}}, "split"), ({"split": None, "open": None}, "open")):
            with self.subTest(kept=kept):  # what those builds never wrote there stays, and the form names it
                tree = loaded(self, {**bare, **kept})
                self.assertEqual(list(tree.frames), [])
                self.assertIn(f"extra keys: {named}", tree.faults[""])

    def test_each_earlier_form_the_tool_wrote_is_read_mended_or_left_out_with_its_way_on(self):
        def project(form):
            scene = Scene(self)
            for path in sorted((OLDER / form).rglob("*")):
                if path.is_file():
                    scene.write(path.relative_to(OLDER / form).as_posix(), path.read_text("utf-8"))
            return scene

        more = one(E, check={"words": "The year tests pass.", "command": CHECK["command"]})
        older = project("frame-loop-0.2.1")  # kept in .frame-loop/, which this release never reads
        self.assertEqual((claims.load(older.project).frames, claims.load(older.project).faults), ({}, {}))
        self.assertEqual(older.picked(piece(), "--ticked", "0")["written"], [str(older.project / ROOT)])
        main = project("main")  # the pushed main's version 1: left out, and kept beside the plan its approval writes
        self.assertEqual(claims.load(main.project).faults, {"": words.fault(words.EARLIER_RELEASE, ROOT)})
        self.assertTrue(claims.earlier(claims.load(main.project)).endswith(words.EARLIER_RELEASE))  # what it is, last
        self.assertEqual(main.picked(piece(), "--ticked", "0")["written"], [str(main.project / ROOT)])
        built = project("build-2026-12-01")  # the build of 1 December: read, and mended by the next approval
        self.assertEqual(claims.load(built.project).faults, {})
        self.assertEqual(built.picked(more, "--ticked", "0")["written"], [str(built.project / ROOT)])
        written = json.loads((built.project / ROOT).read_text("utf-8"))
        self.assertNotIn("split", written)
        self.assertNotIn("open", written)
        self.assertEqual([each["words"] for each in written["claims"]], [P, E])

    def test_a_frame_that_holds_a_split_is_left_out_and_its_fault_names_it(self):
        parts = {"parts": ["limits"], "holes": [], "contracts": [], "examined": {"carried": True, "marks": []}}
        tree = loaded(self, {**frame("", [claim(P, owner="parts")]), "split": parts, "found": []})
        self.assertEqual(list(tree.frames), [])
        self.assertIn("split", tree.faults[""])  # no key of a frame of no release yet: named among what it held

    def test_a_parts_frame_file_is_not_read(self):
        scene = Scene(self)
        scene.frame(pieces())
        scene.write(".frame/limits/frame.json", json.dumps({**frame("limits", [claim(R)]), "version": 1}))
        scene.write(".frame/web/frame.json", "{")
        tree = claims.load(scene.project)
        self.assertEqual((sorted(tree.frames), tree.faults), ([""], {}))
        self.assertEqual(claims.frame_files(scene.project), [scene.project / ROOT])

    def test_each_way_a_frame_of_pieces_does_not_hang_together_is_named(self):
        with_r = {**CHECK, "piece": R}
        cases = {
            "a row put with a row of another place": (
                pieces([claim(P), claim(R, narrows=under("limits", P))]),
                left("claims[1].narrows.place", "piece-place", "limits"),
            ),
            "a row put with words, not a row": (
                pieces([claim(P), claim(R, narrows=P)]),
                left("claims[1].narrows", "keys", P, (("place", "words"), ())),
            ),
            "a row put with words on two lines": (
                pieces([claim(P), claim(R, narrows=under("", "Notes are\nlisted."))]),
                left("claims[1].narrows.words", "line", "Notes are\nlisted."),
            ),
            "a row put with words no row has": (
                pieces([claim(P), claim(R, narrows=under("", S))]),
                words.fault(words.PUT_WITH_NONE, ROOT, words=R, piece=S),
            ),
            "a row put with a row that is put with another": (
                pieces([claim(P), claim(R, narrows=under("", P)), claim(S, narrows=under("", R))]),
                words.fault(words.PUT_WITH_NONE, ROOT, words=S, piece=R),
            ),
            "a command that names no row": (
                pieces(holds=[{**CHECK, "piece": "No row has these words."}]),
                words.fault(words.CHECK_WITH_NONE, ROOT, words=CHECK["words"], piece="No row has these words."),
            ),
            "a command that names a row put with a piece": (
                pieces(holds=[with_r]),
                words.fault(words.CHECK_WITH_NONE, ROOT, words=CHECK["words"], piece=R),
            ),
            "a command that names no piece at all": (
                pieces(holds=[{"words": CHECK["words"], "command": CHECK["command"]}]),
                left("holds[0]", "piece-hold", {"words": CHECK["words"], "command": CHECK["command"]}),
            ),
            "a path rule that names a piece": (
                pieces(holds=[{**UNTOUCHED, "piece": P}]),
                left("holds[0]", "piece-hold", {**UNTOUCHED, "piece": P}),
            ),
            "a piece named on two lines": (
                pieces(holds=[{**CHECK, "piece": "Notes are\nlisted."}]),
                left("holds[0].piece", "line", "Notes are\nlisted."),
            ),
        }
        for case, (held, said) in cases.items():
            with self.subTest(case=case):
                tree = loaded(self, held)
                self.assertEqual(tree.faults, {"": said})
                self.assertEqual(tree.frames, {})

    def test_a_file_of_version_1_is_left_out_as_a_frame_of_a_release_before_0_3(self):
        command = {"words": CHECK["words"], "command": CHECK["command"]}
        said = words.fault(words.EARLIER_RELEASE, ROOT)
        cases = {
            "a root of rows": frame("", [claim(P), claim(R)]),
            "a row put with a row of the root": frame("", [claim(P), claim(R, narrows=under("", P))]),
            "a command of its place": frame("", [claim(P)], holds=[command]),
            "out of its form beside": {"version": 1, "rows": []},
        }
        for case, held in cases.items():
            with self.subTest(case=case):
                tree = loaded(self, {**held, "version": 1})
                self.assertEqual((tree.frames, tree.faults), ({}, {"": said}))
        held = {**frame("", [claim(P)]), "version": True}  # no number, though Python takes it for 1
        self.assertEqual(loaded(self, held).faults, {"": left("version", "version", True)})

    def test_the_tick_of_a_row_of_pieces_names_its_version(self):
        held = pieces([claim(P)], holds=[])
        flat = {**frame("", [claim(P)]), "version": 1}
        ticks = set(claims.ticks("", held))
        self.assertTrue(approval.claim_is_persons(ticks, "", held, held["claims"][0]))
        self.assertFalse(approval.claim_is_persons(ticks, "", flat, held["claims"][0]))


def piece(rule=True):
    """The ledger of the piece P: R and S put with it, its check, and with `rule` a path rule of the root; nothing
    any of it rests on is declared, so each row is asked as extra."""
    items = [
        entry("R", R),
        entry("S", S),
        entry("C", CHECK["words"], check=by_command("Run the list tests.", CHECK["command"])),
        *(
            [entry("U", UNTOUCHED["words"], check=by_paths("Nothing under vendor.", UNTOUCHED["untouched"]))]
            if rule
            else []
        ),
    ]
    return lay(items, [(P, ["R", "S", "C"])])


def one(said, ident="Y", check=None, rest="Each count is kept with its day."):
    """The ledger of a piece of these words: one row put with it, or one command where `check` is its command."""
    if check is not None:
        return lay([entry(ident, check["words"], check=by_command("Run it.", check["command"]))], [(said, [ident])])
    return lay([entry(ident, rest)], [(said, [ident])])


def bare(holds):
    """The holds of a frame of pieces, less the labels each keeps from its item and its plan."""
    return [{key: value for key, value in hold.items() if key not in ("ledger", "plan")} for hold in holds]


def row_id(scene, said, place=""):
    frame = claims.load(scene.project).frames[place]
    row = next(each for each in frame["claims"] if each["words"] == said)
    return claims.row_id(place, row)


def handle_for(scene, said, place=""):
    return reading.handles(claims.load(scene.project))[(place, row_id(scene, said, place))]


def fault(field, expect, value, names=()):
    return words.unformed(claims.Unformed(field, expect, value, names))


class PieceProposalTests(unittest.TestCase):
    def test_propose_builds_a_piece_from_its_ledger_and_keeps_it(self):
        scene = Scene(self)
        said = scene.propose(piece())
        self.assertEqual(said["faults"], [])
        kept = json.loads((scene.where / machine.PROPOSALS / f"{said['id']}.json").read_text("utf-8"))
        self.assertEqual(kept, {**ledger.proposal_of(piece()), "id": said["id"]})
        self.assertEqual([each["words"] for each in kept["items"]], [P])  # one row a piece: its parts under it
        self.assertEqual([part["words"] for part in kept["items"][0]["ledger"]["parts"]], [R, S])
        self.assertEqual(kept["items"][0]["step"]["lines"], [R, S])
        self.assertEqual(bare(kept["holds"]), [CHECK, UNTOUCHED])

    def test_a_piece_not_built_by_its_ledger_is_kept_nowhere(self):
        built = ledger.proposal_of(piece())
        written = {key: built[key] for key in writer.KEYS}
        keys = (writer.KEYS + writer.PIECE_KEYS, ("id",))
        fewer, other = (
            [{**built["items"][0], "predicts": "open"}],
            [{**built["holds"][0], "command": "exit 0"}, *built["holds"][1:]],
        )
        cases = {
            "written by the session, with no ledger": (written, fault(words.PROPOSAL_ITSELF, "keys", written, keys)),
            "at a part": ({**built, "place": "limits"}, fault("place", "piece-root", "limits")),
            "rows its ledger does not build": ({**built, "items": fewer}, fault("items", "built", fewer)),
            "a command its ledger does not build": ({**built, "holds": other}, fault("holds", "built", other)),
            "found items its ledger did not find": ({**built, "found": [1]}, fault("found", "built", [1])),
            "a ledger out of its form": (
                {**built, "ledger": {**built["ledger"], "order": []}},
                fault("ledger.order", "order", []),
            ),
        }
        for case, (held, said) in cases.items():
            with self.subTest(case=case):
                scene = Scene(self)
                answer = scene.propose(held)
                self.assertEqual((answer["id"], answer["faults"]), (None, [said]))

    def test_one_approval_writes_a_piece_into_a_frame_of_pieces_and_ticks_all_of_it(self):
        scene = Scene(self)
        said = scene.picked(piece(), "--ticked", "0")
        self.assertEqual(said["written"], [str(scene.project / ROOT)], said)
        tree = claims.load(scene.project)
        self.assertEqual(tree.faults, {})
        held = tree.frames[""]
        self.assertEqual(held["version"], V2)
        self.assertEqual([each["words"] for each in held["claims"]], [P])
        self.assertEqual([part["words"] for part in held["claims"][0]["ledger"]["parts"]], [R, S])
        self.assertEqual(bare(held["holds"]), [CHECK, UNTOUCHED])
        self.assertEqual(approval.approved(scene.where), set(claims.ticks("", held)))
        self.assertNotEqual(scene.standing("", P, held["claims"][0].get("plan", "")).tension, "project")

    def test_a_part_proposed_on_nothing_asked_in_a_piece_that_rests_on_an_ask_is_asked_as_extra(self):
        scene = Scene(self)
        extra = "Each note also gets a colour."
        held = lay(
            [declared("UP1", E), entry("R", R, rests=[on_item("UP1")]), entry("X", extra)],
            [(P, ["R", "X"])],
        )
        built = next(each for each in ledger.proposal_of(held)["items"] if each["words"] == P)
        self.assertEqual(
            {part["words"]: part.get("ask") for part in built["ledger"]["parts"]}, {R: None, extra: words.LEDGER_EXTRA}
        )
        self.assertEqual(len(scene.picked(held, "--ticked", "0,1")["written"]), 1)
        path = scene.project / ROOT
        frame = json.loads(path.read_text("utf-8"))
        own = next(each for each in frame["claims"] if each["words"] == P)
        self.assertTrue(all("ask" not in part for part in own["ledger"]["parts"]))  # the picker's alone
        for ask, faulted in (("Keep it?", False), ("Keep\nit?", True)):  # one another hand wrote in the file
            with self.subTest(ask=ask):
                own["ledger"]["parts"][1]["ask"] = ask
                path.write_text(json.dumps(frame), "utf-8")
                self.assertEqual("" in claims.load(scene.project).faults, faulted)

    def test_the_frame_check_counts_each_id_once_however_many_the_frame_holds(self):
        class Counted(str):  # an id that counts each comparison made with it
            asked = 0

            def __eq__(self, other):
                Counted.asked += 1
                return str.__eq__(self, other)

            __hash__ = str.__hash__

        def compared(n):  # n items, each resting on the one before: how often their ids are compared
            found = [
                {"id": Counted(f"I{k}"), "words": f"Item {k}.", "rests": [{"kind": "item", "id": Counted(f"I{k - 1}")}]}
                for k in range(1, n + 1)
            ]
            found[0]["rests"] = []
            Counted.asked = 0
            self.assertIsNone(claims._unpieced({"claims": [], "holds": [], "found": found}))
            return Counted.asked

        small, large = compared(300), compared(600)
        self.assertLessEqual(large, 2 * small + 10, (small, large))  # as the frame grows, never as its square
        found = [{"id": f"I{k}", "words": f"Item {k}.", "rests": []} for k in range(3)]
        twice = [*found, {**found[1], "words": "Another."}]
        self.assertEqual(
            claims._unpieced({"claims": [], "holds": [], "found": twice}), (words.LEDGER_ID_TWICE, {"id": "I1"})
        )

    def test_a_piece_ticked_in_part_writes_nothing(self):
        scene = Scene(self)
        held = lay([declared("UP1", E), entry("R", R, rests=[on_item("UP1")])], [(P, ["R"])])  # a row above, a piece
        for given in ("0", "1", "0,0,1"):  # in part, or one item named twice beside the whole
            with self.subTest(given=given):
                self.assertEqual(
                    scene.picked(held, "--ticked", given), {"written": [], "approved": 0, "said": words.PIECE_WHOLE}
                )
                self.assertFalse((scene.project / ".frame").exists())

    def test_a_piece_asks_no_model_before_approval_its_step_made_by_code_from_its_ledger(self):
        scene = Scene(self)
        ident = scene.propose(piece())["id"]
        machine.set_switch(scene.where, True)
        scene.hook("UserPromptSubmit", prompt="On.")
        self.assertNotIn("examined", scene.by_hand("show", ident)[1])  # nothing asked, and nothing kept beside it
        self.assertEqual(scene.calls("gadfly"), [])  # neither the maker nor a reader was asked
        code, said = scene.approving(ident, "--ticked", "0")  # the check on, and nothing waited for
        self.assertEqual(code, 0, said)
        held = claims.load(scene.project).frames[""]["claims"][0]
        self.assertEqual(
            held["step"],
            {
                "maker": ledger.MAKER,
                "lines": [R, S],
                "reversal": {
                    "words": words.NOT_SO.format(words=P),
                    "lines": [words.NOT_SO.format(words=R), words.NOT_SO.format(words=S)],
                },
            },
        )

    def test_a_piece_goes_into_a_root_of_pieces_and_never_over_a_frame_of_a_release_before_0_3(self):
        scene = Scene(self)
        ident = scene.propose(piece())["id"]  # kept while the root holds nothing
        earlier = json.dumps({**frame("", [claim(E)]), "version": 1}, indent=1)
        scene.write(ROOT, earlier)
        said = words.fault(words.EARLIER_RELEASE, ROOT)
        self.assertIn(said, hooks.frame_told(scene.project).splitlines())  # left out, and told so
        answer = scene.approving(ident, "--ticked", "0")[1]
        self.assertEqual(answer["said"].splitlines()[-1], words.kept_aside(".frame/" + claims.EARLIER_ASIDE))
        kept = scene.project / ".frame" / claims.EARLIER_ASIDE
        self.assertEqual(kept.read_text("utf-8"), earlier)  # never written over: kept beside the plan
        self.assertEqual(claims.load(scene.project).faults, {})
        other = Scene(self)
        other.picked(piece(), "--ticked", "0")
        more = one(E, check={"words": "The year tests pass.", "command": CHECK["command"]})
        self.assertEqual(other.picked(more, "--ticked", "0")["written"], [str(other.project / ROOT)])
        held = claims.load(other.project).frames[""]
        self.assertEqual([each["words"] for each in held["claims"]], [P, E])
        self.assertEqual(len(held["holds"]), 3)

    def test_the_ticks_file_keeps_a_command_that_names_its_piece_at_the_root_alone(self):
        cases = {
            "at the root": ({"": {"claims": [P], "holds": [CHECK, UNTOUCHED]}}, None),
            "with its labels": ({"": {"claims": [P], "holds": ledger.proposal_of(piece())["holds"]}}, None),
            "with its labels at a part": (
                {"limits": {"claims": [P], "holds": ledger.proposal_of(piece())["holds"]}},
                "unformed",
            ),
            "at a part": ({"limits": {"claims": [P], "holds": [CHECK]}}, "unformed"),
            "a path rule that names a piece": ({"": {"claims": [P], "holds": [{**UNTOUCHED, "piece": P}]}}, "unformed"),
        }
        for case, (sets, said) in cases.items():
            with self.subTest(case=case):
                read = approval.parse(approval.text_of({"a-tick"}, sets))
                self.assertEqual(read.fault, said)
                self.assertEqual(read.ticks, {"a-tick"} if said is None else set())

    def test_each_piece_keeps_its_own_command_where_two_word_theirs_alike(self):
        scene = Scene(self)
        same = {"words": "The clock tests pass.", "command": "python3 -m unittest test_clock"}
        scene.picked(one(P, "C1", same), "--ticked", "0")
        scene.picked(one(E, "C2", same), "--ticked", "0")
        held = claims.load(scene.project).frames[""]["holds"]
        self.assertEqual(bare(held), [{**same, "piece": P}, {**same, "piece": E}])
        self.assertTrue(all(claims.hold_tick("", hold) in approval.approved(scene.where) for hold in held))
        again = {**same, "command": "python3 -m unittest -v test_clock"}
        reframed = lay(
            [entry("C1", again["words"], check=by_command("Run it.", again["command"]))],
            [(P, ["C1"])],
            reason={"words": "Run it verbosely.", "about": P},
        )
        scene.picked(reframed, "--ticked", "0")  # its own, approved anew in its plan
        self.assertEqual(
            bare(claims.load(scene.project).frames[""]["holds"]), [{**same, "piece": E}, {**again, "piece": P}]
        )

    def test_the_band_counts_as_read_the_parts_a_pieces_done_reads(self):
        source = (ROOT_FOLDER / "hooks" / "band" / "frameloop.ts").read_text("utf-8")
        found = re.search(r"read: \[([^\]]*)\]\.includes\(str\(obj\(part\.check\)\.how\)\)", source)
        self.assertIsNotNone(found)  # each piece's row counts the parts its check reads, as `reading.cost` does
        self.assertEqual(re.findall(r"'(\w+)'", found.group(1)), list(ledger.READ))

    def test_the_bands_propose_tool_asks_for_a_ledger_and_no_piece_as_the_session_wrote_it(self):
        schema = LABELS.read_text("utf-8").split("export const SCHEMA", 1)[1]
        self.assertIsNone(re.search(r"\n    kind: \{", schema))  # no kind: a piece is built, never sent
        said = re.sub(r"'\s*\+\s*'", "", schema.split("    order: {", 1)[1].split("\n    reason:", 1)[0])
        for phrase in (
            "the order of work",
            "in words of its own that no item and no other step has",  # never an item's words, as the form holds
            "never an activity",  # a claim its work makes so, which the readers can hold true or not
            "the ids of the items it carries",
            "every item to work, each once",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, said)


def approved(test):
    """A scene with the piece P approved at its root, P its one row with a handle."""
    scene = Scene(test)
    scene.picked(piece(), "--ticked", "0")
    scene.hook("UserPromptSubmit", prompt="I approved the plan.")  # the band's own submit, as an approval ends
    return scene, handle_for(scene, P)


class DeclaredTests(unittest.TestCase):
    def test_each_handle_is_the_shortest_prefix_no_other_id_shares_found_in_one_pass(self):
        class Counted(str):  # an id that counts each comparison made with it
            asked = 0

            def startswith(self, *given):
                Counted.asked += 1
                return str.startswith(self, *given)

            def __ne__(self, other):
                Counted.asked += 1
                return str.__ne__(self, other)

            def __lt__(self, other):
                Counted.asked += 1
                return str.__lt__(self, other)

        made = claims.claim_id

        def compared(n):  # the handles of n pieces: how often their ids are compared
            rows = [{"words": f"Notes keep order {k}.", "owner": "work", "narrows": None} for k in range(n)]
            Counted.asked = 0
            with mock.patch.object(claims, "claim_id", lambda place, said: Counted(made(place, said))):
                found = reading.handles(claims.Tree(frames={"": {"claims": rows}}))
            return found, Counted.asked

        found, small = compared(200)
        _, large = compared(400)
        self.assertLessEqual(large, 3 * small, (small, large))  # near the frame's size, never its square
        ids = sorted(cid for _, cid in found)
        for (_, cid), handle in found.items():  # the fewest digits, at least six, that no other id begins with
            self.assertEqual(
                len(handle), max(6, *(len(os.path.commonprefix([cid, other])) + 1 for other in ids if other != cid))
            )

    def test_only_a_piece_has_a_handle_and_a_row_of_it_declares_the_piece(self):
        scene, handle = approved(self)
        self.assertEqual(list(reading.handles(claims.load(scene.project))), [("", row_id(scene, P))])
        for name in (handle, "added twice", "listed"):  # its handle, a part's words, the piece's own words
            with self.subTest(name=name):
                out = scene.shell(f": frame-loop carries {name}", call=f"carries-{name}")
                self.assertEqual(texts(out)[0], words.carries_noted("", P))
        rows = [row for row in machine.logged(scene.where) if row.get("event") == "carries"]
        self.assertEqual({row["claim"] for row in rows}, {row_id(scene, P)})

    def test_the_approval_of_a_piece_says_the_plan_and_the_next_prompt_tells_how_to_declare_it(self):
        scene = Scene(self)
        said = scene.picked(piece(), "--ticked", "0")["said"]
        handle = handle_for(scene, P)
        # in the person's voice: the plan in one count, and their one row, an extra; the path rule is no check
        self.assertEqual(said, words.plan_approved([(1, True, P)], 1))
        self.assertEqual(said.splitlines()[1], words.PLAN_EXTRA.format(n=1, words=P))
        self.assertIn("1 task and 1 command", said)
        self.assertNotIn(handle, said)  # the handle is the session's, told at the prompt the sentence makes
        self.assertEqual([line for line in said.splitlines() if R in line or S in line], [])
        out = scene.hook("UserPromptSubmit", prompt=said)
        told = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn(words.handles_now([(P, handle)]), told)  # each handle told to the session
        self.assertNotIn(words.HANDLES_PIECES, out.get("systemMessage", ""))  # and never to the person
        self.assertIn(words.HANDLE_LINE.format(handle=handle, words=P), told.splitlines())

    def test_done_names_a_piece_and_is_kept_with_its_turn_in_the_chain(self):
        scene, handle = approved(self)
        told = []

        def work_done():
            scene.write("list.py", "notes = sorted(notes, key=added)\n")
            scene.shell(f": frame-loop carries {handle}", call="carries")
            told.append(texts(scene.shell(f": frame-loop done {handle}", call="done"))[0])

        scene.turn(work_done)
        self.assertEqual(told, [words.done_noted(P)])
        last = work.chain(scene.project, scene.where).snaps[-1]
        self.assertEqual((last.kind, last.carries, last.done), ("turn", (row_id(scene, P),), (row_id(scene, P),)))
        scene.turn(lambda: (scene.write("list.py", "more\n"), scene.shell(f": frame-loop carries {handle}", call="c2")))
        last = work.chain(scene.project, scene.where).snaps[-1]
        self.assertEqual(last.done, ())
        subject = json.loads(scene.snapped("log", "-1", "--format=%s", last.commit))
        self.assertNotIn("done", subject)  # a turn that declares no piece done is committed as before

    def test_done_names_nothing_but_a_piece(self):
        scene, _ = approved(self)
        out = scene.shell(": frame-loop done 0123456789", call="done-none")
        self.assertEqual(texts(out)[0], words.carries_unknown("0123456789", scene.project.name))
        self.assertNotIn("systemMessage", out)  # a marker's answer is the session's alone, never the person's
        self.assertEqual([row for row in machine.logged(scene.where) if row.get("event") == "done"], [])
        scene.picked(one(E), "--ticked", "0")
        out = scene.shell(": frame-loop done are", call="done-two")  # in the words of both pieces: it names neither
        told = out["hookSpecificOutput"]["additionalContext"].splitlines()[0]  # the session's, before what changed
        self.assertEqual(told, words.carries_ambiguous("are", sorted([P, E])))

    def test_a_turn_that_changes_a_root_of_pieces_and_declares_no_piece_is_flagged(self):
        scene, handle = approved(self)
        said = scene.turn(lambda: scene.write("list.py", "notes = sorted(notes)\n"))
        outside = words.outside_plan(1)
        self.assertIn(outside, said.splitlines()[1:])  # a line after the turn's, as the band's alert
        self.assertEqual(machine.live(scene.where, scene.session).get("alert"), outside)
        self.assertNotIn("carries", words.OUTSIDE_PLAN)  # the fact for the person; the step is the session's
        told = "\n".join(texts(scene.hook("UserPromptSubmit", prompt="Next.")))
        self.assertIn(words.UNDECLARED_HOW, told)  # told the session alone, at its next prompt
        said = scene.turn(
            lambda: (scene.shell(f": frame-loop carries {handle}", call="c"), scene.write("list.py", "again\n"))
        )
        self.assertNotIn(outside, said)
        self.assertNotEqual(machine.live(scene.where, scene.session).get("alert"), outside)

    def test_work_outside_the_plan_stays_told_when_a_piece_carried_later_leaves_its_lines(self):
        scene, handle = approved(self)
        scene.hook("UserPromptSubmit", prompt="Add a flag.")
        scene.write("flag.py", "utc = True\n")  # no piece carried: its lines are no piece's
        said = shown(scene.hook("Stop", stop_hook_active=False))
        self.assertIn(alert(words.outside_plan(1)), said.splitlines())  # under the block's head
        self.assertEqual(machine.live(scene.where, scene.session)["flags"]["unplanned"], 1)
        scene.hook("UserPromptSubmit", prompt="Declare it.")
        scene.shell(f": frame-loop carries {handle}", call="c1")  # the next piece carried takes none of them
        scene.shell(f": frame-loop done {handle}", call="d1")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(machine.live(scene.where, scene.session)["flags"]["unplanned"], 1)  # still no piece's

    def test_work_outside_the_plan_is_told_no_more_once_a_piece_deletes_its_file(self):
        scene, handle = approved(self)
        scene.hook("UserPromptSubmit", prompt="Add a flag.")
        scene.write("flag.py", "utc = True\n")  # no piece carried: outside the plan
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(machine.live(scene.where, scene.session)["flags"]["unplanned"], 1)
        scene.hook("UserPromptSubmit", prompt="Take it out.")
        scene.shell(f": frame-loop carries {handle}", call="c1")
        (scene.project / "flag.py").unlink()  # the piece's own work deletes it: no line of it is left anywhere
        scene.shell(f": frame-loop done {handle}", call="d1")
        scene.hook("Stop", stop_hook_active=False)
        self.assertEqual(machine.live(scene.where, scene.session)["flags"]["unplanned"], 0)
        last = [row for row in machine.logged(scene.where) if row.get("event") == "turn"][-1]
        self.assertNotIn("flag.py", (last.get("outside") or {}).get("paths", []))

    def test_work_outside_the_plan_stays_told_until_declared_work_changes_it_or_a_plan_comes_after_it(self):
        scene, handle = approved(self)
        outside = words.outside_plan(1)  # the band's alert
        held = alert(outside)  # as the person's block holds it, under its head

        def person(**more) -> tuple:  # what the person reads of the turn's end, and the band's count of it after
            said = shown(scene.hook("Stop", **{"stop_hook_active": False, **more}))
            return said, machine.live(scene.where, scene.session)["flags"]["unplanned"]

        scene.hook("UserPromptSubmit", prompt="Add a flag.")
        scene.write("flag.py", "utc = True\n")  # no piece declared: outside the plan
        said, counted = person()
        self.assertIn(held, said.splitlines())
        self.assertEqual(counted, 1)
        scene.shell(f": frame-loop done {handle}", call="d1")  # gone on: a piece declared, that file untouched
        said, counted = person(stop_hook_active=True)
        self.assertIn(held, said.splitlines())  # still told in the block
        self.assertEqual(counted, 1)  # and on the band at rest
        self.assertNotEqual(machine.live(scene.where, scene.session).get("alert"), outside)  # no alert: a count
        scene.hook("UserPromptSubmit", prompt="Go on.")
        said, counted = person()  # a later turn that changes nothing
        self.assertEqual(said, "")  # nothing checked and nothing told for the first time: no row in the transcript
        self.assertEqual(counted, 1)  # the band still counts it
        scene.hook("UserPromptSubmit", prompt="Declare it.")
        scene.shell(f": frame-loop carries {handle}", call="c1")
        scene.write("flag.py", "utc = False\n")  # changed while a piece is declared: covered
        scene.shell(f": frame-loop done {handle}", call="d1")  # its done ends the carry
        said, counted = person()
        self.assertNotIn(held, said)
        self.assertEqual(counted, 0)
        scene.hook("UserPromptSubmit", prompt="Another flag.")
        scene.write("zone.py", "zone = 1\n")
        _, counted = person()
        self.assertEqual(counted, 1)
        scene.picked(one(E), "--ticked", "0")  # a plan approved after it
        scene.hook("UserPromptSubmit", prompt="Built.")
        _, counted = person()
        self.assertEqual(counted, 0)

    def test_a_change_before_the_turns_prompt_is_not_the_turns_and_is_said_as_what_it_is(self):
        scene, handle = approved(self)
        scene.turn(
            lambda: (
                scene.shell(f": frame-loop carries {handle}", call="carries"),
                scene.write("clock.py", "tick = 1\n"),
                scene.shell(f": frame-loop done {handle}", call="done"),
            )
        )
        scene.write("clock.py", "tick = 2\n")  # by the person's own hand, between two turns
        said = scene.turn(lambda: None)  # a turn that changes nothing
        self.assertIn(words.outside_plan(1), said.splitlines()[1:])  # no piece's: outside the plan, not checked
        self.assertIn(words.piece_reopened(P, ["clock.py"]), said)  # its files were touched: open again all the same
        scene.write("before.py", "x = 1\n")
        said = scene.turn(lambda: scene.write("during.py", "y = 1\n"))  # its own change, and one before it
        self.assertIn(words.outside_plan(3), said.splitlines())  # counted as one, with the file still outside the plan

    def test_a_turn_sent_on_after_its_end_counts_only_what_changed_since_that_end(self):
        scene, handle = approved(self)
        scene.turn(
            lambda: (
                scene.write("list.py", "notes = sorted(notes)\n"),
                scene.shell(f": frame-loop carries {handle}", call="carries"),
                scene.shell(f": frame-loop done {handle}", call="done"),
            )
        )
        said = scene.ended(stop_hook_active=True)  # the same turn, gone on with no prompt, and no change since
        self.assertNotIn(words.OUTSIDE_PLAN.split("{")[0], said)
        # told once, and its alert stands with no prompt since, as a turn's end keeps the one a turn's end set
        self.assertEqual(machine.live(scene.where, scene.session).get("alert"), words.outside_plan(1))
        scene.write("list.py", "notes = sorted(notes, reverse=True)\n")  # the same turn goes on and changes it
        said = scene.ended(stop_hook_active=True)
        self.assertIn(words.outside_plan(1), said.splitlines())

    def test_a_turns_end_with_no_prompt_in_the_chain_takes_the_whole_change_as_its_own(self):
        scene, _ = approved(self)
        scene.turn(lambda: None)  # a turn's end of this session, which the next one reads from
        scene.session = "another-session"  # a session whose prompt the chain does not hold
        scene.write("clock.py", "tick = 1\n")
        said = scene.ended().splitlines()
        self.assertIn(words.outside_plan(1), said)  # the whole change its own: one file, counted once


if __name__ == "__main__":
    unittest.main()
