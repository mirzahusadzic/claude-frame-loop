"""Every sentence the tool says is made in frameloop/words.py and nowhere else, every fixed word of the band is in
hooks/band/labels.ts, and docs/told.md holds exactly those."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import ast
import importlib.util
import re
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

from scene import unmade

from frameloop import claims, hooks, words

ROOT = Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location("told", ROOT / "scripts" / "told.py")  # by its path: no package
told = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(told)


def constants(tree):
    """Each string constant of a module that is not a docstring."""
    docs = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if (
            isinstance(body, list)
            and body
            and isinstance(body[0], ast.Expr)
            and isinstance(body[0].value, ast.Constant)
        ):
            docs.add(id(body[0].value))
    return [
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs
    ]


# How many sentences the tool may say, as docs/told.md holds them, set at the count after the faults were folded into
# one shape: a new sentence takes an old one's place, and only the person moves the number.
SENTENCES_BOUND = 424  # the exact count: a new sentence takes an old one's place, or the bound is raised on purpose


class WordsTests(unittest.TestCase):
    def test_docs_told_is_exactly_what_scripts_told_prints(self):
        printed = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "told.py")],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        ).stdout
        self.assertEqual((ROOT / "docs" / "told.md").read_text("utf-8"), printed)

    def test_the_tool_says_no_more_sentences_than_its_bound(self):
        count = sum(len(said) for title, said in words.TOLD if not title.startswith("Names:")) + len(told.band())
        self.assertLessEqual(
            count, SENTENCES_BOUND, "a new sentence takes an old one's place, or the person moves the bound"
        )

    def test_a_group_of_the_page_titled_for_the_check_on_holds_nothing_said_with_it_off(self):
        for title, said in words.TOLD:
            if "with the check on" in title:
                with self.subTest(title=title):
                    self.assertEqual([each for each in said if "the check is off" in each], [])

    def test_the_page_holds_every_sentence_of_words_once(self):
        told = [template for _, said in words.TOLD for template in said]
        classes = ("UNSHOWN", "STRAY", "NOT_SO")  # patterns of characters, and what a frame file keeps: told to no one
        made = [
            value
            for name, value in vars(words).items()
            if name.isupper() and isinstance(value, str) and name not in classes and name not in words.COMPOSED
        ]
        made += [
            *words.PLAIN_KINDS.values(),
            *words.EXPECTED.values(),
            *words.MENDS.values(),
            *words.ANSWERS.values(),
            *words.AMEND_STOOD.values(),
            *words.AMEND_WHEN.values(),
            *dict.fromkeys(words.OWN_THINGS.values()),
            *words.WHO.values(),
            *words.FOUND.values(),
            *(words.NEXT_ACT.format(state=state, act=act) for state, act in words.NEXT_ACTS),  # the next-act table
            *words.APPROVE_WHY.values(),  # the names a refusal is made of
            *words.HAND_WHY.values(),
            *words.HAND_WAITS.values(),
            *words.REVIEWERS.values(),
            *words.ONCE.values(),
            *words.LIMITS.values(),
            *sum(words.RECIPES.values(), ()),
            *words.RECIPE.values(),
            *words.AGAIN.values(),
            *words.LENSES.values(),
            *words.ADDED.values(),
            *words.LENS_ASKS.values(),
            *words.PAPERS.values(),
            *words.TICKED.values(),
            *words.MARKER_WHY.values(),
            *words.NOT_READ_STATES.values(),
        ]
        self.assertEqual(sorted(template for template in made if any(c.isalpha() for c in template)), sorted(told))

    def test_the_page_holds_every_fixed_word_of_the_band_in_its_own_section(self):
        source = told.LABELS.read_text("utf-8")
        labels, schema = told.block(source, "LABELS"), told.block(source, "SCHEMA")
        for name, held in (("LABELS", labels), ("SCHEMA", schema)):
            with self.subTest(block=name):  # every text in single quotes, so none can be missed
                self.assertEqual(re.findall(r"['\"`]", re.sub(told.JOINED, "", held)), [])
        texts = [told.joined(match.group(0)) for match in re.finditer(told.JOINED, labels)]
        texts = [text for text in texts if any(c.isalpha() for c in text)]  # LABELS less its marks, such as ●
        texts += [
            told.joined(match.group(0))
            for match in re.finditer(told.JOINED, schema)
            if " " in told.joined(match.group(0))
        ]  # SCHEMA less its one-word names, types and kinds
        page = (ROOT / "docs" / "told.md").read_text("utf-8")
        section = page.split(f"\n### {words.PAGE[2]}\n", 1)[1]
        self.assertEqual(section.split("````text\n", 1)[1].split("\n````", 1)[0], "\n".join(texts))
        for key in ("pick", "cannotRun", "pickerActs", "tool"):
            with self.subTest(key=key):
                self.assertIn(f"\n  {key}:", labels)  # the parse found LABELS itself
        self.assertNotIn("export const", labels + schema)  # and each object alone, ending where it ends
        self.assertTrue(schema.startswith("  type: 'object',\n") and schema.rstrip().endswith("],"))

    def test_the_bands_counts_are_the_tensions_words_says(self):
        source = told.block(told.LABELS.read_text("utf-8"), "LABELS")
        counts = dict(re.findall(r"(\w+): '([^']*)'", source.split("counts: {", 1)[1].split("}", 1)[0]))
        self.assertEqual(
            counts,
            {
                "open": words.OPEN,
                "fulfilled": words.FULFILLED,
                "rest": words.REST,
                "unreviewed": words.STATE_NOT_REVIEWED,
                "skipped": words.STATE_SKIPPED,
                "settled": words.SETTLED,
            },
        )

    def test_the_band_says_why_a_claim_is_not_read_in_the_turns_own_words(self):
        source = told.block(told.LABELS.read_text("utf-8"), "LABELS")
        flags = source.split("flags: {", 1)[1].split("\n  },", 1)[0]
        found = {
            key: [told.joined(piece) for piece in re.findall(told.QUOTED, body)]
            for key, body in re.findall(rf"(\w+): (\[[^\]]*\]|{told.QUOTED})", flags)  # a text, or one for each number
        }
        self.assertEqual(found["opened"], [words.NOT_READ_OPENED.split("{n} of them ", 1)[1]])
        why = words.NOT_READ_OFF.split(", ", 1)[1]  # the turn's reason, which the band says once and never counts
        self.assertEqual(re.search(r"checkOff: '([^']*)'", source).group(1), why)
        self.assertEqual({*found, "off"}, set(hooks.FLAGS))  # the band says the flags the hooks write, and no other

    def test_a_firm_no_is_told_by_its_state_alone_never_as_a_change_against_a_row(self):
        page = (ROOT / "docs" / "told.md").read_text("utf-8")
        self.assertNotIn("speaks against", page)
        self.assertEqual(words.read_line("x", "gap", "open"), words.READ.format(words="x", outcome=words.STATE_FAILED))

    def test_no_other_module_makes_a_sentence(self):
        found = []
        for path in sorted((ROOT / "frameloop").glob("*.py")):
            if path.name != "words.py":
                held = constants(ast.parse(path.read_text("utf-8")))
                found += [f"{path.name}: {value}" for value in held if len(value.split()) > 1]
        self.assertEqual(found, [])

    def test_no_sentence_is_made_twice_and_none_is_left_from_before_the_reading(self):
        made = [
            value
            for name, value in vars(words).items()
            if name.isupper() and isinstance(value, str) and any(c.isalpha() for c in value)
        ]
        self.assertEqual(sorted(value for value in made if made.count(value) > 1), [])
        for stale in ("no reader", "by hand", "not read", "already kept"):
            self.assertNotIn(stale, words.head(True))

    def test_one_thing_has_one_wording_wherever_it_is_said(self):
        labels = told.block(told.LABELS.read_text("utf-8"), "LABELS")
        opened = [told.joined(m.group(1)) for m in re.finditer(rf"\n  pickerActs:\s*({told.JOINED})", labels)]
        self.assertEqual(len(opened), 1)  # told after the picker opens and after a proposal waits alike
        self.assertIn("one sentence", opened[0])  # that points at the picker, said as it opens and not before
        self.assertNotIn("one sentence", words.PROPOSE)
        self.assertFalse(hasattr(words, "MARK_SECRET"))  # a secret is told as a review tells it, once

    def test_no_sentence_asks_ok_after_a_question_it_already_asks(self):
        told = [template for _, said in words.TOLD for template in said]
        for ending in ("? OK?", "? Keep it?"):
            self.assertEqual([each for each in told if each.rstrip().endswith(ending)], [], ending)

    def test_a_line_words_does_not_make_is_found_out(self):
        self.assertEqual(unmade(words.failed("OSError")), [])
        self.assertEqual(unmade("frame-loop: all is well."), ["frame-loop: all is well."])
        line = words.SEP.join([words.TURN, "and a piece of no template"])
        self.assertEqual(unmade(line), [line])

    def test_rows_are_approved_in_a_project_or_place_a_folder_one_works_in(self):
        labels = told.block(told.LABELS.read_text("utf-8"), "LABELS")
        self.assertIn("\n  in: 'in',", labels)
        self.assertNotIn("\n  at: 'at',", labels)

    def test_what_runs_puts_its_counts_before_any_quoted_words(self):
        for name in [name for name in vars(words) if name.startswith("NOW_")]:
            said = getattr(words, name)
            if isinstance(said, str) and "«" in said:
                with self.subTest(name=name):
                    counts = [said.index(slot) for slot in ("{k}", "{n}") if slot in said]
                    self.assertLess(max(counts, default=-1), said.index("«"), said)

    def test_a_task_open_for_want_of_work_says_why(self):
        seen = SimpleNamespace(on=True)
        self.assertEqual(hooks._task_state(seen, "open", [("unread", words.NO_WORK)], True), ("open", None))
        self.assertEqual(hooks._task_state(seen, "open", [], False), ("open", words.BLOCK_NO_PIECE))  # no bare «open»
        self.assertEqual(words.NO_WORK, "no lines changed")  # its row's why: what it found, never what to do

    def test_a_row_whose_lines_later_work_took_over_says_by_whom_and_asks_nothing_of_the_session(self):
        self.assertEqual(words.taken_over(["B"]), "work taken over by «B»")
        names = [f"piece {n}" for n in range(1, 8)]
        self.assertEqual(
            words.taken_over(names), f"work taken over by {words.listed([f'«{n}»' for n in names])}"
        )  # five, then a count
        self.assertFalse(words.failed_check(words.taken_over(["B"])))  # no check failed: nothing owed
        self.assertNotIn("taken over", words.briefing())  # it is settled, with nothing to make again or to close
        # a row the review said no to is mended by its sentence first, and closed only where that is wrong
        way = dict(words.NEXT_ACTS)["failed, «what the reviewer said»"]
        self.assertTrue(way.startswith("mend the work by that sentence and declare the step done again"), way)
        self.assertIn("; where the sentence is wrong about the work, propose the reason alone, to close it", way)
        self.assertIn("where the work is right and no line of its change can show it, `amend` its check", way)

    def test_the_propose_schema_lets_a_reason_name_one_task_or_several(self):
        source = told.LABELS.read_text("utf-8")
        schema = told.block(source, "SCHEMA")
        self.assertIn("about: { type: ['string', 'array'], items: text }", schema)
        self.assertIn("The reason alone, no items, closes each task, step or row it names as it stands", source)


# The words a person reads, made here: the frame's status, the turn's line, a check's line and its outcomes, the
# notes under a row, what was extra, what the person approved, and the spend; and the band's own, but those the
# session alone reads.
PERSON = (
    "HEAD",
    "PROJECTS_HERE",
    "READY",
    "FULFILLED",
    "REST",
    "UNCOVERED",
    "COUNTED",
    "NOT_READ_OFF",
    "NOT_READ_OPENED",
    "NOT_READ_UNTICKED",
    "NOT_READ_WHY",
    "CHECK_FAILED",
    "READ",
    "AGAINST_PREDICTION",
    "READING_LOCKED",
    "UNAPPROVED_WORK",
    "NOW_TURN",
    "NOW_WAITING",
    "TOOK_READING",
    "SPENT_TOKENS",
    "SPENT_CALLS",
    "CHANGED_SINCE_SHOWN",
    "SWITCHED",
)
SESSION_LABELS = (
    "tool",
    "opened",
    "checkingTold",
    "waitsBehind",
    "waits",
    "replaced",
    "replacedTail",
    "asked",
    "pickerNow",
    "pickerHolds",
    "pickerAside",
    "pickerChecking",
    "pickerWaiting",
    "proposal",
    "closedUnwritten",
    "unplaced",
    "unapprovedTold",
    "changeTold",
)
# A maker's word a person never meets, and the word for the row a person reads in its place: the dictionary.
MAKERS = (
    r"\bclaims?\b",
    r"\bfulfilled\b",
    r"\ba gap\b",
    r"\ba doubt\b",
    r"\bnot shown yet\b",
    r"\bwork nobody asked for\b",
    r"\baccount of the work\b",
    r"\bthe reading\b",
    r"\bexamined\b",
    r"\bexamination\b",
    r"\bput to rest\b",
    r"\bbears on\b",
    r"\bmaker calls\b",
    r"\breader records\b",
    r"\bnot checked\b",  # one word for a state everywhere: a row the check did not read is "not read"
)


class PlainWordsTests(unittest.TestCase):
    """What the tool shows and says follows clig.dev: words a junior programmer uses, the same for a person, a script
    and another model; the session is no longer asked to examine anything itself."""

    def test_every_sentence_a_person_reads_uses_the_plain_words(self):
        for name in PERSON:
            said = re.sub(r"\{\w+\}", "", getattr(words, name))  # a slot's name is no word a person reads
            with self.subTest(name=name):
                for maker in MAKERS:
                    self.assertIsNone(re.search(maker, said, re.I), f"{name}: {said}")
        source = told.block(told.LABELS.read_text("utf-8"), "LABELS")
        for key, text in re.findall(rf"\n  (\w+):\s*({told.JOINED})", source):
            if key in SESSION_LABELS:
                continue
            with self.subTest(label=key):
                for maker in MAKERS:
                    self.assertIsNone(re.search(maker, told.joined(text), re.I), f"{key}: {told.joined(text)}")

    def test_the_session_is_pointed_at_the_pickers_own_pane_never_at_the_band(self):
        labels = told.block(told.LABELS.read_text("utf-8"), "LABELS")
        found = {
            m.group(1): told.joined(m.group(2)) for m in re.finditer(rf"\n  (tool|inPicker):\s*({told.JOINED})", labels)
        }
        self.assertEqual(sorted(found), ["inPicker", "tool"])
        for each in (words.PROPOSE, *found.values()):
            with self.subTest(said=each[:40]):
                self.assertNotIn("above the prompt", each)
                self.assertNotIn("in the band", each)
        self.assertIn("a pane of its own", words.PROPOSE)  # as a session starts

    def test_a_plan_approved_counts_what_it_holds_and_numbers_the_persons_rows_as_the_picker_did(self):
        rows = [(1, False, "wc.py counts big files."), (2, False, "--lines prints the count."), (3, True, "A README.")]
        said = words.plan_approved(rows, 0).splitlines()  # no command: not counted at all
        self.assertEqual(said[0], "I approved the plan: 3 tasks.")  # no piece, no folder named: tasks and commands
        self.assertEqual(
            said[1:], ["  1  wc.py counts big files.", "  2  --lines prints the count.", "  3  Extra: A README."]
        )
        self.assertEqual(
            words.plan_approved(rows[:2], 1).splitlines()[0], "I approved the plan: 2 tasks and 1 command."
        )

    def test_the_session_is_not_asked_to_run_the_examination_itself(self):
        labels = told.block(told.LABELS.read_text("utf-8"), "LABELS")
        for said in (words.PROPOSE, labels):
            self.assertNotIn("frame-loop examine", said)
        self.assertIn("at once in a pane of its own", words.PROPOSE)
        for said in (words.PROPOSE, labels):  # a plan is shown at once, and checked as each piece is done
            self.assertNotIn("checks the proposal itself", said)
            self.assertNotIn("is checked, when", said)
            self.assertNotIn("root of rows", said)
            self.assertNotIn("You said", said)


# What is said after an act, and every list of names, tells what and why as facts: no word that opens an explanation,
# no word to the reader of what to do, and no more than FACT_WORDS words, a placeholder and a middle dot not counted.
AFTER_AN_ACT = (
    "At a turn's end: one line, its pieces joined by a middle dot",
    "At a turn's end: a line for every check, after the turn's line",
    "At a turn's end, what the person reads: a small block, a line a row",
    "Why a row was not read",
    "After a shell call that holds a marker of the tool's own",
    "At any event, where a file the tool decides by changed by a hand it did not record",
    "Where a hook fails",
    "As a check ends: what it spent, told once",
    "A frame file left out as it is read",
)
EXPLAINS = ("so", "because", "since", "as", "which", "where", "when", "while", "until", "unless", "if", "though")
EXPLAINS += ("whose",)
ADVISES = ("you", "your", "declare", "propose", "ask", "fix", "mend", "set", "run", "start", "try", "must", "should")
ADVISES += ("can", "may", "need")
FACT_WORDS = 14
# A state that holds such a word, passed by name.
STATES = ("not run", "last run", "still run", "closed by you", " · set ", "kept as", "as last kept", "as approved")
# Each list where advice or a condition is the point, by name, and why.
ADVICE_LISTS = {
    "Names: the rules a proposal's field keeps": "rules a model mends a ledger by, measured with the propose prompt",
    "Names: what each lens asks the model that reviews": "questions to a model, measured as they are",
    "Names: what the model that reviews is asked about that": "a question to a model, as it is sent",
    "Names: what each lens looks for": "what each lens looks for, as the person ticks it",
}
# Each entry said after an act that needs an exception, by name, and why.
FACT_EXCEPTIONS = {
    "FILTERS_UNTRUSTED": "the person's one way to act: the command, and where to find it",
}
# And a name that holds a word of the rule's and explains nothing, by itself.
FACT_NAMES = {
    words.REVIEWERS["scope"]: "who reviews a lens with no reviewer of its own: whoever reviews the plan's rows",
    words.ADDED["step"]: "what the call is named by in a report, which speaks to the person who approved",
    words.ADDED[
        "leave"
    ]: "what the session alone is told to do about an addition, since only the person decides on one",
    words.ANSWERS["moved"]: "when the question comes back, which the person who answered it waits for",
}


def breaks(said: str) -> list:
    """The words of a sentence the rule refuses, and its length past FACT_WORDS."""
    text = re.sub(r"\{[a-z_]+\}", " ", said)
    for state in STATES:
        text = text.replace(state, " ")
    found = sorted({word for word in re.findall(r"[a-z']+", text.lower()) if word in EXPLAINS + ADVISES})
    length = len(re.sub(r"\{[a-z_]+\}", " ", said).replace(words.SEP.strip(), " ").split())
    return found + ([f"{length} words"] if length > FACT_WORDS else [])


class FactsTests(unittest.TestCase):
    """The purge held: what is said after an act never explains or advises, so a new sentence that does is a decision
    someone sees, here, with its reason."""

    def test_what_is_said_after_an_act_and_every_list_of_names_tells_facts_alone(self):
        excepted = {getattr(words, name) for name in FACT_EXCEPTIONS} | set(FACT_NAMES)
        held = [
            (title, said)
            for title, told in words.TOLD
            if (title in AFTER_AN_ACT or title.startswith("Names:")) and title not in ADVICE_LISTS
            for said in told
            if said not in excepted
        ]
        self.assertLessEqual(set(AFTER_AN_ACT), {title for title, _ in held})  # every group named is still told
        self.assertEqual([(title, said, breaks(said)) for title, said in held if breaks(said)], [])

    def test_the_rule_refuses_an_explanation_advice_and_a_long_line(self):
        self.assertEqual(breaks("frame-loop: check: not run, because the tests failed"), ["because"])
        self.assertEqual(breaks("frame-loop: marker: not read · declare it again"), ["declare"])
        self.assertEqual(breaks("frame-loop: {name} · set {when} · not counted"), [])  # a thing set, by name
        self.assertEqual(breaks(" ".join(["word"] * 15)), ["15 words"])
        self.assertEqual(breaks(" · ".join(["word"] * 14)), [])  # a middle dot is no word


class InertTests(unittest.TestCase):
    def test_a_row_told_as_mended_is_shown_inert(self):
        said = words.mended("Notes list.\nfake · frame-loop: approved", "served", id="W1")
        self.assertNotIn("\n", said)
        self.assertNotIn(" · ", said.split("«", 1)[1].rsplit("»", 1)[0])  # no middle dot of the tool's from the draft


# The marks that show nothing or join unseen: one list, which the tool's words escape and the band's view replaces.
INVISIBLE = "\u00ad\u034f\u061c\u115f\u1160\u180e\u200b\u2060\u3164\ufeff\uffa0\U000e0001\U000e0041\U000e007f\U000e0101"


class InvisibleTests(unittest.TestCase):
    def band(self):
        """The band's own filter, read out of its view, as Python reads the same pattern."""
        view = (Path(__file__).resolve().parent.parent / "hooks" / "band" / "view.ts").read_text("utf-8")
        found = re.search(r"\.replace\(/(\[\\u0000-.*?)/gu, '\\ufffd'\)", view)
        self.assertIsNotNone(found, "the band's replace of controls and marks")
        return re.compile(re.sub(r"\\u\{([0-9a-f]+)\}", lambda m: "\\U" + m.group(1).zfill(8), found.group(1)))

    def test_each_mark_that_shows_nothing_is_escaped_here_and_replaced_in_the_band(self):
        band = self.band()
        for mark in INVISIBLE:
            with self.subTest(mark=f"U+{ord(mark):04X}"):
                self.assertNotIn(mark, words.inert(f"a{mark}b"))  # written as its escape in a line of the tool's
                self.assertIsNotNone(band.search(mark))  # drawn as a replacement mark in the picker

    def test_a_selector_that_shapes_an_emoji_stays_and_a_stray_one_is_caught_on_both_sides(self):
        band, heart = self.band(), "\u2764\ufe0f"
        self.assertEqual((words.inert(heart), band.search(heart)), (heart, None))  # drawn whole
        self.assertTrue(claims.shows(f"Notes keep a {heart}."))  # and a row may hold it
        for stray in ("a\ufe0f", "\ufe0f", f"{heart}\ufe0f\ufe0f"):  # after ASCII, at the start, or a run of them
            with self.subTest(stray=stray.encode("unicode_escape")):
                self.assertNotEqual(words.inert(stray), stray)
                self.assertIsNotNone(band.search(stray))
                self.assertFalse(claims.shows(f"Notes {stray}."))


if __name__ == "__main__":
    unittest.main()
