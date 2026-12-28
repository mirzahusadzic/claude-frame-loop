"""The pages a person reads and the repository guide, held to their layout: the README's
order, each page's lead and rules, every local link, the limits on a paragraph and a bullet, and the facts a reader
must not be told wrong."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

from frameloop import proposal, router
from frameloop import words as told_words

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
MADE = {"docs/told.md"}  # made by scripts/told.py, never by hand
# Pages not yet brought to the layout: each left this set as it was rewritten, and it is to stay empty.
PENDING: set = set()
# Pages that still hold their promises as numbered headings, each to leave this set as it is reworked into the house
# form: a promise a bold line, its number in its anchor alone. It is to stay empty.
NUMBERED: set = set()
SECTIONS = [
    "How it works",
    "Install",
    "Switch it on",
    "Who reviews",
    "What leaves your computer, and what it cannot promise",
    "Status",
    "Develop",
    "Cite",
]
SENTENCES, BULLET_SENTENCES, WORDS = 3, 2, 40
LONGEST_RUN = 10  # bullets in a row on any page; a longer run is split under #### parts
LONGEST_SENTENCE = 30  # words of one sentence on a page for people, where about 25 are asked


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def pages() -> list[Path]:
    return [ROOT / "README.md", *sorted(DOCS.glob("*.md"))]


def guides() -> list[Path]:
    """The pages for maintainers, held to the same limits as the pages for people."""
    return [ROOT / "AGENTS.md"]


def held() -> list[Path]:
    return [page for page in [*pages(), *guides()] if relative(page) not in MADE | PENDING]


def without_code(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def without_html(text: str) -> str:
    return re.sub(r"<p\b.*?</p>", "", text, flags=re.S)


def links(text: str) -> list[str]:
    return re.findall(r"(?<!!)\[[^]]+\]\(([^)]+)\)", without_code(text))


def slug(text: str) -> str:
    text = re.sub(r"`([^`]*)`", r"\1", text.strip().lower())
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s+", "-", text)


def headings(path: Path) -> set[str]:
    """Every anchor of a page: each heading by its slug, and each `<a id>` a promise keeps its number in."""
    found = []
    for line in without_code(path.read_text("utf-8")).splitlines():
        held_ = re.match(r"^#{1,6}\s+(.+)$", line)
        if held_:
            found.append(slug(held_.group(1)))
        found += re.findall(r'<a id="([\w-]+)"></a>', line)
    return set(found)


def plain(text: str) -> str:
    """A piece of prose as it is read: code and quoted sentences of the tool as one word each, links as their words."""
    text = re.sub(r"<a id=[^>]*></a>", "", text)
    text = re.sub(r"`[^`]*`", "code", text)
    text = re.sub(r"«[^»]*»", "quoted", text)
    return re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", text)


def sentences(text: str) -> list[str]:
    """Each sentence of a piece of prose, its bold label apart. One may begin with the tool's name or a code span."""
    read = re.sub(r"\*+", "", plain(text)).strip()
    return [each for each in re.split(r"(?<=[.!?])\)?\s+(?=[A-Z(]|frame-loop\b|code\b|quoted\b)", read) if each]


def sentence_count(text: str) -> int:
    return len(re.findall(r"[.!?](?=\s|$)", plain(text)))


def prose_units(path: Path) -> list[tuple[str, str]]:
    """Each paragraph and each bullet of a page, as (kind, text); headings, tables, rules, code and HTML left out."""
    text = without_html(without_code(path.read_text("utf-8")))
    found = []
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block or block.startswith(("#", "|", "---", "[![", "![")):
            continue
        current: list[str] = []
        for line in block.splitlines():
            if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", line):
                if current:
                    found.append(("paragraph", "\n".join(current)))
                    current = []
                found.append(("bullet", re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line)))
            elif found and found[-1][0] == "bullet" and not current and line.startswith(" "):
                found[-1] = ("bullet", f"{found[-1][1]} {line.strip()}")  # a bullet's wrapped line is the bullet's
            else:
                current.append(line)
        if current:
            found.append(("paragraph", "\n".join(current)))
    return found


class PagesTests(unittest.TestCase):
    def test_no_page_for_people_numbers_a_promise_as_a_heading_or_names_an_items_id(self):
        for page in pages():
            if relative(page) in MADE:
                continue
            text = without_code(page.read_text("utf-8"))
            with self.subTest(page=relative(page)):  # an item's id, as UP1, is the agent's: a person never sees one
                self.assertEqual(re.findall(r"(?<![%\w])[A-Z]{1,3}\d+\b", text), [])
                if relative(page) not in NUMBERED:
                    self.assertEqual(re.findall(r"^#+ n\d+\.", text, re.M), [])

    def test_the_readme_footer_maps_every_page_a_person_reads(self):
        readme = (ROOT / "README.md").read_text("utf-8")
        footer = readme.rstrip().split("\n\n")[-1]
        named = set(links(footer))
        wanted = {relative(page) for page in DOCS.glob("*.md") if relative(page) not in PENDING}
        self.assertEqual(
            named, wanted | {"AGENTS.md", "CONTRIBUTING.md", "SECURITY.md", "LICENSE"}
        )  # whole, as Crossings
        for target in named:
            self.assertTrue((ROOT / target).is_file(), target)

    def test_every_relative_link_points_at_a_file_and_heading_that_exists(self):
        for page in [*pages(), *guides()]:
            for target in links(page.read_text("utf-8")):
                if re.match(r"^[a-z]+:", target):
                    continue
                path, _, anchor = target.partition("#")
                found = page if not path else (page.parent / unquote(path)).resolve()
                with self.subTest(page=relative(page), target=target):
                    self.assertTrue(found.is_file())
                    if anchor:
                        self.assertIn(anchor, headings(found))

    def test_a_paragraph_holds_three_sentences_a_bullet_two_and_a_sentence_forty_words(self):
        for page in held():
            for kind, words in prose_units(page):
                with self.subTest(page=relative(page), words=words[:70]):
                    self.assertLessEqual(sentence_count(words), SENTENCES if kind == "paragraph" else BULLET_SENTENCES)
                    for sentence in sentences(words):
                        self.assertLessEqual(len(sentence.split()), WORDS, sentence[:70])

    def test_the_readme_is_laid_out_as_the_rules_say(self):
        readme = (ROOT / "README.md").read_text("utf-8")
        self.assertTrue(readme.startswith('# <img src="assets/icon.svg"'))
        self.assertTrue((ROOT / "assets" / "icon.svg").is_file())
        self.assertEqual(re.findall(r"^### (.+)$", readme, re.M), SECTIONS)
        self.assertNotIn("```mermaid", readme)
        badges = re.findall(r"^\[?!\[([^\]]+)\]", readme.split("\n\n", 2)[1], re.M)
        self.assertEqual(len(badges), 8, badges)  # CI, DOI, paper, licence, plugin, Python, platforms and status
        bullets = re.findall(r"^- \*\*[^*]+\.\*\* ", readme.split("\n---\n", 1)[0], re.M)
        self.assertTrue(4 <= len(bullets) <= 8, bullets)

    def test_each_page_has_its_title_its_lead_and_a_rule_before_every_section(self):
        for page in held():
            text = page.read_text("utf-8")
            with self.subTest(page=relative(page)):
                self.assertTrue(text.startswith("# "))
                if page.name != "README.md":
                    lead = text.split("\n---\n", 1)[0].split("\n\n", 2)[1]
                    self.assertLessEqual(sentence_count(lead), SENTENCES)
                lines = without_code(text).splitlines()
                for n, line in enumerate(lines):
                    if line.startswith("### "):
                        before = [each for each in lines[:n] if each.strip()]
                        self.assertEqual(before[-1], "---", line)
                        after = next(each for each in lines[n + 1 :] if each.strip())
                        self.assertFalse(after.startswith(("#", "|", "-", "```")), f"{line} opens with no lead")

    def test_the_loop_chart_is_in_the_house_style(self):
        check = (DOCS / "checking.md").read_text("utf-8")
        self.assertEqual(check.count("```mermaid"), 1)
        chart = check.split("```mermaid\n", 1)[1].split("\n```", 1)[0]
        for line in (
            "    layout: elk",
            "    look: neo",
            "        wrappingWidth: 220",
            "        padding: 20",
            "    themeCSS: >-",
        ):
            self.assertIn(line, chart)
        nodes = re.findall(r'^\s*(\w+)\["<b>[^<]+</b><br/>', chart, re.M)
        self.assertTrue(2 <= len(nodes) <= 9, nodes)
        self.assertEqual(len(nodes), len(re.findall(r'^\s*\w+\["', chart, re.M)))  # every node a title and a detail
        self.assertIn("-.->", chart)  # the optional path is dashed
        self.assertRegex(chart, r"classDef \w+ fill:#[0-9a-f]{8}")  # translucent fills by role
        for source in ("cmds", "read"):  # what did not hold goes back from each step that judges it
            self.assertRegex(chart, rf"\n\s*{source} -\.[^\n]*\.-> back\n")
        caption = check.split("\n```", 2)[2].lstrip().splitlines()[0]
        self.assertRegex(caption, r'^<p align="center"><em>[^<]+</em></p>$')  # centred, as the README's figure is

    def test_no_page_promises_more_of_secrets_than_the_screen_holds(self):
        for page in held():  # the screen goes by known forms: no page says that nothing secret leaves
            with self.subTest(page=relative(page)):
                self.assertNotRegex(page.read_text("utf-8"), r"(?i)nothing secret leaves")
        trust = (DOCS / "trust.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("**What looks like a secret is cut out before anything leaves.**", trust)
        self.assertIn("a password under 20 characters, or a secret under a name it does not know, is not", trust)

    def test_the_pages_say_who_reviews_where_it_goes_and_what_a_person_may_set(self):
        trust = (DOCS / "trust.md").read_text("utf-8").replace("\n  ", " ").replace("\n", " ")
        setup = (DOCS / "setup.md").read_text("utf-8").replace("\n  ", " ").replace("\n", " ")
        check = (DOCS / "checking.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("**The review goes to Anthropic, unless you name a model of your router's.**", trust)
        self.assertIn("your code then reaches a company other than Anthropic", trust)  # said plainly, not implied
        self.assertIn("frame-loop checks neither", trust)  # whether a router's provider trains on it
        self.assertIn("So the same change may reach both companies", trust)
        self.assertIn("follows your plan and your privacy settings there, which frame-loop neither sets nor", trust)
        self.assertIn("Your rows and the change both reach each model asked", trust)  # said, as earlier pages denied it
        self.assertIn("by Opus on your own sign-in or by a reviewer you name", check)
        self.assertEqual(router.DEFAULT, ("opus", "medium"))
        self.assertIn("Until you choose, Opus reviews each finished piece at medium effort", setup)
        self.assertIn("The one connection it opens itself is to a [model router]", setup)
        for page in held():  # who reviewed before a person could choose
            text = page.read_text("utf-8").replace("\n  ", " ")
            with self.subTest(page=relative(page)):
                self.assertNotRegex(
                    text, r"(?i)by your session's own model|no setting names another|no connection of its own"
                )
        self.assertIn("the reviews kept are held against the work as it now stands", setup)
        self.assertIn("frame-loop reads no other variable as a setting", setup)
        for page in held():  # nothing of the earlier check is left to set up, and none promises that nothing trains
            text = page.read_text("utf-8")
            with self.subTest(page=relative(page)):
                self.assertNotRegex(text, r"(?i)gadfly|FRAME_LOOP_(?:READER|POINTING|TIER|TRAINING_OK)|muse-spark")
                self.assertNotRegex(text, r"(?i)trains? on nothing|never trains?\b|nothing trains")

    def test_the_pages_say_what_a_pass_means_on_each_road_and_what_a_command_may_do(self):
        rows = (DOCS / "proposing.md").read_text("utf-8")
        check = (DOCS / "checking.md").read_text("utf-8")
        readme = (ROOT / "README.md").read_text("utf-8")
        for page, text in (("rows", rows), ("check", check)):
            with self.subTest(page=page):
                self.assertIn("Nothing ran the software", text)
                self.assertIn("a reviewer can be wrong", text)
                self.assertIn("ran here and ended well", text)
                self.assertIn("must be true of the software as it runs", text)
        self.assertIn("on your machine as you at the turn's end that declares its piece done", rows)  # not every turn
        self.assertIn("It can do whatever you can.", rows)
        self.assertIn("nothing ran the software", readme)
        self.assertRegex(readme, r"ran here and ended\s+well")

    def test_the_pages_name_only_scripts_that_are_there(self):
        for page in held():
            for script in re.findall(r"python3 (scripts/[\w.-]+\.py)", page.read_text("utf-8")):
                with self.subTest(page=relative(page), script=script):
                    self.assertTrue((ROOT / script).is_file())

    def test_the_guide_names_only_files_and_names_that_are_there(self):
        """Each `module.name` and each path the guide gives, so a part that goes takes its entries with it."""
        import importlib

        guide = (ROOT / "AGENTS.md").read_text("utf-8")
        modules = {path.stem for path in (ROOT / "frameloop").glob("*.py")} - {"__main__"}
        named = set(re.findall(r"`([a-z]+)\.(?!py\b|ts\b|lock\b)(\w+)", guide))
        self.assertGreater(len(named), 300)
        for module, name in sorted(each for each in named if each[0] in modules):
            with self.subTest(name=f"{module}.{name}"):
                self.assertTrue(hasattr(importlib.import_module(f"frameloop.{module}"), name))
        for path in sorted(set(re.findall(r"`((?:tests|scripts|hooks|frameloop|docs|contract)/[\w./-]+)`", guide))):
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).exists())

    def test_a_line_of_the_tool_a_page_quotes_is_one_the_tool_says(self):
        """Each «frame-loop: …» a page for people quotes is a sentence of `docs/told.md`, with what the tool fills in
        given or left as an ellipsis, so a page never shows a line the tool no longer says."""
        told = [line.strip() for line in (DOCS / "told.md").read_text("utf-8").splitlines() if "frame-loop: " in line]
        parts = [re.split(r"\{[^}]*\}", line) for line in told]
        # a sentence with words of its own beyond the shape, as «frame-loop: {thing}: {reason}» would match any line
        said = [".+".join(map(re.escape, each)) for each in parts if len(re.findall(r"[a-z]{2,}", "".join(each))) > 3]
        for page in [page for page in pages() if relative(page) not in MADE | PENDING]:
            text = re.sub(r"\s+", " ", page.read_text("utf-8"))
            for quoted in re.findall(r"«(frame-loop: [^»]*)»", text):
                with self.subTest(page=relative(page), quoted=quoted):
                    self.assertTrue(any(re.fullmatch(pattern, quoted) for pattern in said), quoted)

    def test_the_pages_say_what_guards_your_word_as_far_as_the_code_keeps_it(self):
        trust = (DOCS / "trust.md").read_text("utf-8").replace("\n", " ")
        self.assertIn("any call of any session in this project is still out", trust)  # the watch is the project's
        self.assertIn("cannot stop a program running as you from writing as you", trust)
        for verb in ("approve", "switch", "filters"):
            self.assertIn("refused · a Bash call is out", told_words.during_call(verb, "Bash"))

    def test_the_pages_tell_what_never_reaches_the_reviewer_and_what_a_piece_with_no_line_holds(self):
        trust = (DOCS / "trust.md").read_text("utf-8").replace("\n  ", " ")
        check = (DOCS / "checking.md").read_text("utf-8").replace("\n  ", " ")
        working = (DOCS / "working.md").read_text("utf-8").replace("\n", " ")
        part = trust.split("- **What it is never sent.**", 1)[1].split("\n- ", 1)[0]
        for kept in ("Tests", "documents", "made by a program", "files git hides", "holding keys", "a row you closed"):
            self.assertIn(kept, part)  # review._sent, and the rows the person closed
        self.assertIn("Comments in that code are sent too", check)
        self.assertIn("A piece that owns no line", working)  # piece.own_paths: its turns' files whole

    def test_the_pages_keep_the_two_roads_on_their_own_evidence(self):
        rows = (DOCS / "proposing.md").read_text("utf-8")
        check = (DOCS / "checking.md").read_text("utf-8")
        self.assertIn("Only the first road goes through the reviewer.", rows)
        self.assertIn("Nothing ran the software", rows)
        self.assertIn("ran here and ended well", rows)
        self.assertIn("It sees both what changed and the rows the change is held to", check.replace("\n", " "))
        self.assertIn("Your rows", (DOCS / "trust.md").read_text("utf-8"))

    def test_the_pages_say_the_check_off_still_snapshots_through_git(self):
        privacy = (DOCS / "trust.md").read_text("utf-8")
        settings = (DOCS / "setup.md").read_text("utf-8")
        readme = (ROOT / "README.md").read_text("utf-8")
        self.assertIn("still run through git with the check off", privacy)
        self.assertIn("runs as you", privacy)
        self.assertRegex(readme, r"So does a Git\s+filter you trust, with the check off too")
        self.assertIn("calls no model", privacy)
        self.assertIn("nothing is sent to a model", privacy)
        self.assertIn("Git filters still run at each snapshot", settings)

    def test_the_pages_tell_a_broken_watch_the_secrets_and_who_checks_as_the_tool_does(self):
        trust = (DOCS / "trust.md").read_text("utf-8").replace("\n  ", " ")
        check = (DOCS / "checking.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("stand as frame-loop last kept them", trust)  # words.WATCH_CHANGED, beside WATCH_LOST
        self.assertIn("they count for nothing until you tick and switch again", trust)
        self.assertIn("Stripe secret keys", trust)  # as words.SECRET_STRIPE names the kind
        lead = check.split("### Who does what", 1)[1].split("\n- ", 1)[0]
        for label in re.findall(r"^- \*\*([^*]+?)\.\*\*", check.split("### Who does what", 1)[1], re.M)[:3]:
            self.assertIn(label.lower(), lead.lower())  # the lead names the parts its bullets tell
        for page in pages():
            with self.subTest(page=relative(page)):
                self.assertNotRegex(page.read_text("utf-8"), r"after the turn's says")  # the turn's line, said whole

    def test_the_proposing_page_says_which_message_gets_a_plan_and_what_work_without_one_is(self):
        rows = (DOCS / "proposing.md").read_text("utf-8").replace("\n  ", " ")
        part = rows.split("#### Whether a message gets a plan", 1)[1].split("\n#### ", 1)[0]
        self.assertIn("is the agent's to judge", part)
        for case in ("With no plan yet", "With a plan approved", "While a plan waits", "If you wanted a plan"):
            self.assertIn(case, part)

    def test_the_proposing_page_says_finished_plans_leave_and_a_new_plan_starts_fresh(self):
        rows = (DOCS / "proposing.md").read_text("utf-8").replace("\n  ", " ")
        part = rows.split("#### A new request over an earlier plan", 1)[1].split("\n#### ", 1)[0]
        self.assertIn("joins the plans before it in the same frame", part)  # proposal._written adds to the root
        self.assertIn("A new plan starts fresh", part)  # claims.claim_id covers the plan
        done = rows.split("#### When a plan is finished", 1)[1].split("\n#### ", 1)[0]
        self.assertIn("A finished plan is retired whole", done)  # proposal._composed retires it beside the frame
        self.assertIn("The next approval, of a close too, retires it", done)
        self.assertIn("Finished, it stays closed", done)  # finish.taken: how it stood, whatever its work is now
        again = rows.split("#### A plan laid out again", 1)[1].split("\n#### ", 1)[0]
        self.assertIn("Rows it no longer lays out under a task it lays out again are kept", again)  # proposal._omitted

    def test_the_proposing_page_says_a_reason_alone_closes_named_tasks(self):
        rows = (DOCS / "proposing.md").read_text("utf-8").replace("\n  ", " ")
        part = rows.split("### When the check finds a mismatch", 1)[1]
        self.assertIn("Closed from the reason alone", part)  # proposal.closing reads the frame
        self.assertIn("with no items", part)
        self.assertIn("writes only those closed by you", part)  # proposal._closed_frame moves no other row
        self.assertIn("reframes it, which lays its rows out anew", part)  # a ledger with items keeps its road

    def test_the_trust_page_says_frame_is_the_persons_to_commit_and_holds_no_tick(self):
        trust = (DOCS / "trust.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("frame-loop writes no ignore rule for `.frame/`", trust)
        self.assertIn("never your ticks", trust)
        for path in (ROOT / "frameloop").glob("*.py"):  # and the code writes none
            self.assertNotRegex(path.read_text("utf-8"), r"write\w*\([^)\n]*gitignore", path.name)

    def test_the_setup_page_says_the_claude_command_is_claude_code_run_apart(self):
        setup = (DOCS / "setup.md").read_text("utf-8").replace("\n", " ")
        self.assertIn("The `claude` command is Claude Code's own", setup)  # one program, not two
        self.assertIn("Claude Code run once more, apart from your session", setup)

    def test_the_setup_page_says_who_pays_for_a_check_and_how_many_calls_it_makes(self):
        from frameloop import review

        setup = (DOCS / "setup.md").read_text("utf-8").replace("\n  ", " ")
        part = setup.split("#### What a check costs", 1)[1].split("\n#### ", 1)[0]
        self.assertIn("one model call for each finished piece that changed code", part)
        self.assertIn("count against your sign-in", part)  # through the person's own claude
        self.assertIn("**Two calls at most for one model.**", part)
        self.assertIn("router's account where you picked one of its models", part)
        self.assertEqual(review.TRIES, 2)

    def test_the_pages_tell_not_reviewed_a_split_and_accepting_a_step_as_the_tool_does(self):
        from frameloop import review

        check = (DOCS / "checking.md").read_text("utf-8").replace("\n  ", " ").replace("\n", " ")
        rows = (DOCS / "proposing.md").read_text("utf-8").replace("\n  ", " ").replace("\n", " ")
        band = (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8")
        self.assertIn("**A piece not reviewed is yours to settle.** It is never said to pass", check)
        self.assertIn(f"{review.LIMIT_BYTES // 1024} KB", check)
        part = rows.split("#### A piece too large to review", 1)[1].split("---", 1)[0]
        self.assertIn(f"{review.LIMIT_BYTES // 1024} KB", part)
        self.assertIn(f"«{told_words.ACCEPT_ASK}»", part)  # each question as the picker asks it
        asked = re.search(r"splitStep: '([^']+)'", band).group(1)
        self.assertIn(f"«{asked.replace('{words}', '…')}»", part)

    def test_the_setup_page_says_a_change_of_a_setting_waits_for_claude_code_to_start_again(self):
        from frameloop import history

        setup = (DOCS / "setup.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("start Claude Code again after you change it", setup)  # hooks/run.sh passes what it inherited
        self.assertIn(f"The variable `{history.RECOIL_SETTING}`", setup)

    def test_the_readme_says_which_page_tells_which_step_and_claims_no_map(self):
        readme = (ROOT / "README.md").read_text("utf-8")
        body = readme.rsplit("\n---\n", 1)[0].replace("\n", " ")  # the footer, after the last rule, left out
        self.assertIn("[Proposing](docs/proposing.md) tells steps 1 and 2", body)
        self.assertIn("[working](docs/working.md) step 3", body)
        self.assertIn("[checking](docs/checking.md) step 4", body)
        self.assertIn("[the words](docs/words.md)", body)  # named in the body, not in the footer alone
        self.assertNotIn("maps every promise", readme)  # the guide's map is the guide's to tell

    def test_every_promise_of_a_page_is_mapped_by_the_guide_or_named_not_yet_justified(self):
        guide = (ROOT / "AGENTS.md").read_text("utf-8")
        unjustified = guide.split("### Not yet justified", 1)[1]
        for page in pages():
            if relative(page) in MADE:
                continue
            for promise in re.findall(r'<a id="(n\d+)"></a>', page.read_text("utf-8")):
                with self.subTest(page=relative(page), promise=promise):
                    target = f"{relative(page)}#{promise})"
                    self.assertTrue(target in guide or f"#{promise}" in unjustified, target)

    def test_a_plan_kept_while_one_is_open_waits_behind_it_but_one_about_the_same_plan(self):
        from frameloop import proposal

        rows = (DOCS / "proposing.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("A plan kept while another is open waits behind it", rows)
        self.assertIn("Only a plan about the same thing takes a place", rows)  # as tests/node/keeps.spec.ts holds
        # what a kind is about is told apart in the picker: a plan, a close and a take-on are the kinds here,
        # and what the picker asks by itself, which stands behind each of them
        self.assertEqual(proposal.KINDS, ("piece", "close", "take", "settle"))

    def test_a_plan_first_is_said_as_asked_of_the_agent_never_as_held(self):
        readme = (ROOT / "README.md").read_text("utf-8").replace("\n  ", " ").replace("\n", " ")
        rows = (DOCS / "proposing.md").read_text("utf-8").replace("\n", " ")
        for page, text in (("readme", readme), ("proposing", rows)):
            with self.subTest(page=page):  # nothing stops work with no plan: the agent is asked, and work then is told
                self.assertNotRegex(text, r"(?i)before any work|a plan before any|Before any work starts")
        self.assertIn("The agent is asked to restate your request as a plan before it works", readme)
        self.assertIn("nothing stops work done with no plan", rows)

    def test_what_rests_on_the_agents_own_labels_is_said_so(self):
        rows = (DOCS / "proposing.md").read_text("utf-8").replace("\n  ", " ")
        check = (DOCS / "checking.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("nothing the agent marks as its own becomes a task of yours", rows)  # provenance is its label
        self.assertIn("Something you asked for that no work here serves is a row of its own", rows)
        self.assertIn("what your words mean is the agent's reading", rows)  # the code knows the message, not its sense
        self.assertNotIn("Nothing you said is dropped quietly", rows)
        self.assertNotIn("No model writes a row", check)  # the agent's own items give a row its words

    def test_not_run_again_is_said_of_the_same_content_of_a_pieces_files(self):
        for name in ("checking.md", "proposing.md"):  # at the same address a sibling's work may still run them again
            text = (DOCS / name).read_text("utf-8").replace("\n  ", " ")
            with self.subTest(page=name):
                self.assertNotRegex(text, r"at the same content(?! of its files)")

    def test_the_trust_page_says_who_sets_the_word_what_is_watched_and_what_the_fence_cannot_promise(self):
        trust = (DOCS / "trust.md").read_text("utf-8").replace("\n  ", " ")
        readme = (ROOT / "README.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("`/frame-loop on` or `off` set your word", trust)  # the band's look writes the copies back
        self.assertIn("the records of its checks and reviews", trust)  # machine.watched
        self.assertNotIn("never speaks to it as an instruction", trust)
        self.assertIn("What frame-loop cannot promise:", readme)
        self.assertIn("no test can show that a model always keeps to that", " ".join(trust.split()))

    def test_a_summary_of_a_promise_drops_its_absolute_word_and_links_to_it(self):
        readme = (ROOT / "README.md").read_text("utf-8").replace("\n  ", " ")
        setup = (DOCS / "setup.md").read_text("utf-8").replace("\n  ", " ")
        check = (DOCS / "checking.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("(docs/checking.md#n22)", readme)
        self.assertIn("(docs/trust.md#n31)", readme)
        self.assertNotIn("Every other hand told", readme)
        self.assertNotIn("puts back any write", setup)
        self.assertIn("is the project's and does not run (see [trust](trust.md#n30))", check)

    def test_what_another_program_does_is_said_as_what_frame_loop_asks_or_sets(self):
        readme = (ROOT / "README.md").read_text("utf-8").replace("\n", " ")
        setup = (DOCS / "setup.md").read_text("utf-8").replace("\n  ", " ").replace("\n", " ")
        trust = (DOCS / "trust.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("Zenodo resolves the paper's DOI", readme)  # Zenodo's, not ours
        self.assertIn("run with flags that load none of your", setup)  # what Claude Code does with them is its own
        self.assertIn("run with flags that load none of your", trust)

    def test_how_to_read_a_row_is_said_as_what_the_agent_is_asked(self):
        rows = (DOCS / "proposing.md").read_text("utf-8")
        part = rows.split("#### How to read a row", 1)[1].split("\n---", 1)[0].replace("\n  ", " ")
        self.assertIn("The agent is asked for each, nothing holds it to them", part.replace("\n", " "))
        self.assertNotRegex(part, r"\bnever\b")  # guidance, which no code holds

    def test_the_page_of_words_tells_each_word_a_plan_is_made_of(self):
        told = re.findall(r"^- \*\*([^*]+?)\.\*\*", (DOCS / "words.md").read_text("utf-8"), re.M)
        for word in ("A plan", "A row", "A task", "A piece", "A part", "Asked at the end", "A check", "A contract"):
            self.assertIn(word, told)
        self.assertIn("The sieve", told)  # what a request is sorted on
        words_page = (DOCS / "words.md").read_text("utf-8").replace("\n  ", " ")
        self.assertIn("they are part of what you tick", words_page)  # claims.claim_tick digests the row's labels
        self.assertNotIn("decide nothing", words_page + (ROOT / "AGENTS.md").read_text("utf-8"))
        rows = (DOCS / "proposing.md").read_text("utf-8")
        check = (DOCS / "checking.md").read_text("utf-8").replace("\n  ", " ")
        # the page of words holds no rule of its own: each it tells stands on the page it links to
        self.assertIn("You settle it by one yes or no, once all else of the plan is settled", rows)
        self.assertIn("where it fails, the pieces across it are open again until it holds", check)

    def test_the_band_is_only_the_line_above_the_prompt(self):
        for page in pages():
            if relative(page) in MADE:
                continue
            text = page.read_text("utf-8").replace("\n  ", " ")
            with self.subTest(page=relative(page)):  # what keeps the person's word is frame-loop, never the band
                self.assertNotRegex(text, r"(?i)\bband\b(?:'s)? (?:keeps|puts|look\b|cannot)|no band runs")

    def test_the_reviewer_is_the_model_and_no_page_speaks_of_the_check_before(self):
        for page in pages():
            if relative(page) in MADE:
                continue
            with self.subTest(page=relative(page)):
                gone = r"(?i)\bthe readers?\b|\breadings\b|\bthe writer\b(?! of your)"
                self.assertNotRegex(page.read_text("utf-8"), gone)

    def test_claim_never_reaches_a_page_for_people(self):
        for page in pages():
            if relative(page) in MADE:
                continue
            with self.subTest(page=relative(page)):  # a row, its words or its question, as the guide holds
                self.assertNotRegex(without_code(page.read_text("utf-8")), r"(?i)\bclaims?\b")

    def test_an_account_is_the_changes_and_the_persons_is_their_user_account(self):
        for page in pages():
            if relative(page) in MADE:
                continue
            with self.subTest(page=relative(page)):
                self.assertNotRegex(page.read_text("utf-8").replace("\n  ", " "), r"\byour (?:whole )?account\b")

    def test_the_pages_say_where_a_filters_command_comes_from(self):
        privacy = (DOCS / "trust.md").read_text("utf-8")
        guide = (ROOT / "AGENTS.md").read_text("utf-8")
        for page, text in (("privacy", privacy), ("guide", guide)):
            with self.subTest(page=page):
                self.assertIn("local, global and system configuration", text)
                self.assertIn(".gitattributes", text)
        self.assertIn("not from the `.gitattributes` file alone", privacy)
        self.assertIn("does not stop a filter from running", privacy)
        self.assertIn("keeps your index, files and `.git` untouched", privacy)

    def test_the_pages_say_a_command_runs_unsandboxed_and_what_may_survive(self):
        rows = (DOCS / "proposing.md").read_text("utf-8")
        check = (DOCS / "checking.md").read_text("utf-8")
        readme = (ROOT / "README.md").read_text("utf-8")
        guide = (ROOT / "AGENTS.md").read_text("utf-8")
        for page, text in (("rows", rows), ("check", check), ("readme", readme)):
            with self.subTest(page=page):
                self.assertIn("from the top of the project", text)
                self.assertIn("with no sandbox around it", text)
        for page, text in (("rows", rows), ("check", check)):
            with self.subTest(page=page):
                self.assertIn("stops it with its group as best it can", text)
                self.assertIn("may keep running", text)
        self.assertIn("with your environment and permissions", rows)
        self.assertIn("A hold's command", guide)

    def test_the_guide_and_the_alert_say_filters_need_the_persons_trust(self):
        guide = (ROOT / "AGENTS.md").read_text("utf-8")
        self.assertIn("a snapshot refuses before `git add`", guide)
        self.assertIn("`hooks/hand.sh filters on`", guide)
        self.assertIn("installPath", guide)
        self.assertIn("hooks/hand.sh filters on", told_words.FILTERS_UNTRUSTED)  # the person meets the how in the alert
        self.assertIn("claude plugin list --json", told_words.FILTERS_UNTRUSTED)

    def test_no_page_tells_a_thing_about_one_person_or_names_them_he(self):
        for page in held():
            text = without_code(page.read_text("utf-8"))
            with self.subTest(page=relative(page)):
                self.assertNotRegex(text, r"(?i)the person is colou?r.?blind")
                self.assertNotRegex(text, r"\b(?:he|his|him)\b")

    def test_no_page_names_a_folder_of_the_home_but_the_tools_own(self):
        for page in held():
            with self.subTest(page=relative(page)):
                self.assertNotRegex(without_code(page.read_text("utf-8")), r"~/(?!\.frame\b)")

    def test_no_record_of_a_run_is_kept_among_the_pages(self):
        """What a run showed or left open goes into a release's notes, never into a page of the repository."""
        self.assertFalse((ROOT / "tests" / "real").exists())
        self.assertFalse(list(DOCS.glob("real-run*.md")))
        self.assertFalse([page for page in DOCS.glob("*.md") if re.search(r"release|notes|changelog", page.stem, re.I)])
        self.assertIn("never as a file in `docs/`", (ROOT / "AGENTS.md").read_text("utf-8"))  # a release's notes

    def test_the_guide_splits_a_long_run_of_bullets_under_parts(self):
        run = 0
        for line in [*without_code((ROOT / "AGENTS.md").read_text("utf-8")).splitlines(), "#"]:
            if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", line):
                run += 1
            elif line.strip():
                self.assertLessEqual(run, LONGEST_RUN, line)
                run = 0

    def test_a_release_is_named_by_one_version_wherever_it_is_named(self):
        """The version stands in the manifest, in the citation file and on the README's status badge: whichever of
        them a reader meets says the same."""
        version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text("utf-8"))["version"]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        cited = re.findall(r"^version: (\S+)$", (ROOT / "CITATION.cff").read_text("utf-8"), re.M)
        self.assertEqual(cited, [version])
        badges = re.findall(
            r"!\[([^\]]*)\]\(https://img\.shields\.io/badge/status-([^)]*)\)",
            (ROOT / "README.md").read_text("utf-8"),
        )
        self.assertEqual(len(badges), 1)
        named, drawn = badges[0]
        self.assertIn(named, (f"beta {version}", f"pre-release beta {version}"))  # after its release, and before
        self.assertEqual(drawn, named.replace("-", "--").replace(" ", "%20") + "-e5a50a")

    def test_the_checking_page_tells_that_another_sessions_command_runs_on(self):
        page = " ".join((ROOT / "docs" / "checking.md").read_text("utf-8").split())
        part = page[page.index("#### While a check runs") : page.index("#### At rest")]
        for said in ("Another session's commands run on", "is not stopped", "run at the next turn's end"):
            self.assertIn(said, part)

    def test_the_checking_page_tells_of_a_turn_that_ends_during_a_review_and_of_a_check_that_was_cut(self):
        page = " ".join((ROOT / "docs" / "checking.md").read_text("utf-8").split())
        part = page[page.index("#### While a check runs") : page.index("#### At rest")]
        for said in (
            "**A turn that ends while the one before it is reviewed.** Its commands run and its work is saved at once",
            "Its own review comes after the earlier one, and you read both reports in that order.",
            "tells of each file changed outside a task that the cut check never told",
        ):
            self.assertIn(said, part)

    def test_the_pages_tell_what_a_split_leaves_to_be_read(self):
        page = " ".join((DOCS / "proposing.md").read_text("utf-8").split())
        part = page.split("#### What a split leaves to be read", 1)[1].split(" --- ", 1)[0]
        for said in (
            "its task stays open while any line it put in or took out was read by no review",
            "«180 lines of a split step, read by no review · north.py:1-90»",
            "It undoes those edits and makes them again under the smaller pieces",
            "A line you or another piece wrote is none of them",
            "A smaller piece that only commands check is never reviewed, here either.",
            "Where that code needs none, close the task as it stands",
        ):
            self.assertIn(said, part)
        checking = " ".join((DOCS / "checking.md").read_text("utf-8").split())
        self.assertIn("its task also waits until a review read that piece's code", checking)

    def test_the_working_page_tells_what_becomes_of_a_turn_its_session_never_finished(self):
        page = " ".join((DOCS / "working.md").read_text("utf-8").split())
        part = page.split("#### A session that ends in mid-turn", 1)[1].split(" --- ", 1)[0]
        for said in (
            "closed, cleared or killed while the agent is still at work on a piece",
            "What the agent changed in that turn counts for the piece it was working on.",
            "**Settled with your next message,** in whichever session you send it, or as another session's turn ends.",
            "Nothing is run or reviewed at that moment",
            "has its commands run and its rows reviewed at the next turn's end",
            "**What you change after it ended** counts for no piece",
            "counts as ended once its process is surely gone",
            "Where that cannot be told, as on another computer, it counts as still at work.",
            "a file written again after its last recorded act counts for no piece",
        ):
            with self.subTest(said):
                self.assertIn(said, part)

    def test_no_page_claims_windows_while_the_pipeline_runs_on_none(self):
        """A system is claimed only once a run on it has passed: while the pipeline holds no Windows job, no page says
        frame-loop runs on Windows, and saying how a part of it behaves there is no claim."""
        pipeline = (ROOT / ".github" / "workflows" / "ci.yml").read_text("utf-8")
        if re.search(r"windows-", pipeline):
            return
        claim = re.compile(r"(?i)\b(?:runs?|works?) on Windows\b|\bon Windows through Git Bash\b")
        for page in pages():
            with self.subTest(page=page.name):
                self.assertEqual(claim.findall(page.read_text("utf-8")), [])

    def test_the_proposing_page_tells_what_becomes_of_a_change_while_an_ok_is_written(self):
        page = " ".join((DOCS / "proposing.md").read_text("utf-8").split())
        part = page.split("#### An OK that waits", 1)[1].split("####", 1)[0]
        for said in (
            "**A No or words sent while the OK is being written** wait for that write to end too",
            "are your change if nothing was written",
            "the No is never sent, your words follow the approval as an ordinary message",
            "and what you had not sent yet moves to the prompt",
            "**While a line is open under a row,** a kept OK is not tried again",
            "Once you close it with nothing sent, the OK is tried again within about two seconds",
        ):
            with self.subTest(said=said):
                self.assertIn(said, part)
        self.assertIn("const WAIT_AGAIN_MS = 2000", (ROOT / "hooks" / "band.tsx").read_text("utf-8"))

    def test_the_proposing_page_tells_what_becomes_of_an_ok_with_no_answer_in_time(self):
        page = " ".join((DOCS / "proposing.md").read_text("utf-8").split())
        part = page.split("#### An OK with no answer", 1)[1].split("####", 1)[0]
        for said in (
            "Your OK has one minute to be written, and after that it can never be written later",
            "looks up what was saved and never guesses",
            "OK keeps showing «writing…»",
            "The agent is told that you approved the plan, as after any OK. A No you sent meanwhile is not sent",
            "Your No or your words go to the agent as your change",
            "**Not known after 30 more seconds.** The agent is told just that, and to build nothing toward the plan",
            "whole and with that note, while a No still waits",
            "**Known after all.** The agent is told the result then, once",
            "is closed only once it is known that nothing was written",
            "OK stays at «writing…» for the rest of that session",
        ):
            with self.subTest(said=said):
                self.assertIn(said, part)
        self.assertIn(f"«{told_words.UNWRITTEN_IN_TIME.partition(' · ')[2]}»", part)
        band = (ROOT / "hooks" / "band.tsx").read_text("utf-8")
        for said in ("const OK_MS = 60000", "const UNSURE_MS = 30000"):
            self.assertIn(said, band)
        self.assertEqual(proposal.OK_SECONDS, 60)


class RuleTests(unittest.TestCase):
    """The writing rules of the guide's Docs section, held on each page for people as they are read, not as wrapped."""

    PAGES = [page for page in pages() if relative(page) not in MADE | PENDING]

    def test_no_sentence_for_people_is_over_thirty_words(self):
        for page in self.PAGES:
            for _, text in prose_units(page):
                if " · " in text and page.name == "README.md":
                    continue  # its footer, a row of links
                for sentence in sentences(text):
                    with self.subTest(page=relative(page), sentence=sentence[:60]):
                        self.assertLessEqual(len(sentence.split()), LONGEST_SENTENCE)

    def test_no_page_for_people_runs_more_than_ten_bullets(self):
        for page in self.PAGES:
            run = 0
            for line in [*without_code(page.read_text("utf-8")).splitlines(), "#"]:
                if re.match(r"^(?:[-*+]|\d+[.)])\s+", line):
                    run += 1
                elif line.strip() and not line.startswith(" "):
                    with self.subTest(page=relative(page), before=line[:60]):
                        self.assertLessEqual(run, LONGEST_RUN)
                    run = 0

    def test_each_heading_is_followed_by_a_sentence(self):
        for page in self.PAGES:
            for heading, after in re.findall(r"^#{3,4} (.+)\n+(.*)$", without_code(page.read_text("utf-8")), re.M):
                with self.subTest(page=relative(page), heading=heading):
                    self.assertNotRegex(after, r"^(?:#|\||[-*+] |\d+[.)] |```|<p)")

    def test_each_table_is_drawn_as_one(self):
        for page in held():  # a blank line between two rows ends a table, and the rest is drawn as text
            for table in re.findall(r"(?:^\|.*\n+)+", without_code(page.read_text("utf-8")), re.M):
                rows = table.rstrip("\n").split("\n")
                with self.subTest(page=relative(page), table=rows[0][:60]):
                    self.assertNotIn("", rows)
                    self.assertRegex(rows[1], r"^\|(?: :?-+:? \|)+$")

    def test_no_page_for_people_links_twice_to_one_place(self):
        for page in self.PAGES:
            text = page.read_text("utf-8")
            body = text.rsplit("\n---\n", 1)[0] if page.name == "README.md" else text  # its footer repeats the body's
            for target in set(links(body)):
                with self.subTest(page=relative(page), target=target):
                    self.assertEqual(links(body).count(target), 1)


class ShortTests(unittest.TestCase):
    """The README is the short way in: what it leaves out stands on the page that tells it whole."""

    README = (ROOT / "README.md").read_text("utf-8")
    # what the README told once and tells no more, by the page that holds it, in that page's own words
    LEFT = (
        ("docs/proposing.md", "Files changed while it waits"),
        ("docs/trust.md", "is kept on your machine by all it says"),
        ("docs/checking.md", "What is retired to `.frame/retired/` is kept but never read"),
        ("docs/working.md", "declared done"),
        ("docs/words.md", "**The band.** The one line above the prompt"),
        ("docs/words.md", "**The picker.**"),
        ("docs/setup.md", "Git filters still run at each snapshot"),
        ("docs/trust.md", "still run through git with the check off"),
        ("docs/checking.md", "stops it with its group as best it can"),
        ("docs/checking.md", "its group may keep running"),
        ("docs/limits.md", "as split across lines or encoded, is not recognised"),
        ("docs/trust.md", "no test can show that a model always keeps to that"),
        ("docs/trust.md", "cuts out whole the stretch of a change that holds one"),
        ("docs/proposing.md", "is never read, and never written over"),
        ("docs/limits.md", "The reviewer can pass a row the work misses or fail one it meets"),
        ("AGENTS.md", "python3 tests/run.py reverse"),
        ("AGENTS.md", "claude plugin validate . --strict --profile directory"),
        ("AGENTS.md", "under Node 22.18 or later"),
        ("AGENTS.md", "python3 scripts/told.py > docs/told.md"),
        ("AGENTS.md", "sh scripts/coverage.sh"),
        ("AGENTS.md", "held to `fail_under = 100`"),
        ("AGENTS.md", "no network and no model"),
    )

    def opening(self) -> str:
        """What stands between the recording's caption and the first rule."""
        return self.README.split("\n---\n", 1)[0].rsplit("</p>", 1)[1].strip()

    def test_the_readme_is_short(self):
        read = re.sub(r"\[?!\[[^]]*\]\([^)]*\)(?:\]\([^)]*\))?", "", self.README)  # its badges
        read = re.sub(r"\]\([^)]*\)", "]", re.sub(r"<[^>]+>", "", read))  # its pictures, and where a link leads
        self.assertLessEqual(len(read.split()), 1300)

    def test_the_readme_opens_with_one_paragraph_and_five_short_bullets(self):
        lead, bullets = self.opening().split("\n\n", 1)
        self.assertFalse(lead.startswith("- "))
        self.assertLessEqual(sentence_count(lead), SENTENCES)
        said = re.split(r"\n(?=- )", bullets)
        self.assertEqual(len(said), 5, said)
        for bullet in said:
            with self.subTest(bullet=bullet[:40]):
                self.assertRegex(bullet, r"^- \*\*[^*]+\.\*\* ")
                self.assertNotIn("\n\n", bullet)
                self.assertEqual(sentence_count(re.sub(r"^- \*\*[^*]+\.\*\* ", "", bullet)), 1)

    def test_the_proposing_page_tells_what_an_n_and_a_drop_do_while_an_ok_is_written(self):
        page = " ".join((DOCS / "proposing.md").read_text("utf-8").split())
        part = page.split("#### An OK that waits", 1)[1].split("####", 1)[0]
        for said in (
            "press `n` right after OK, while the picker still says «writing…»",
            "a plan already written by then, which stays approved",
            "The plan is closed if nothing was written, and else the agent is told that it is approved",
            "by then your OK may have gone through",
        ):
            with self.subTest(said=said):
                self.assertIn(said, part)
        self.assertIn("writing: 'writing…'", (ROOT / "hooks" / "band" / "labels.ts").read_text("utf-8"))

    def test_the_work_page_tells_what_a_step_with_no_lines_reads(self):
        page = " ".join((DOCS / "working.md").read_text("utf-8").split())
        (told,) = re.findall(r"- \*\*A piece that owns no line\*\*.*?(?= - \*\*)", page)
        self.assertIn("«not reviewed · no lines changed»", told)
        self.assertIn("command", told)  # the way to show work that lies outside the repository

    def test_the_readme_keeps_what_is_sent_and_the_three_main_limits(self):
        part = self.README.split("\n### What leaves your computer, and what it cannot promise\n", 1)[1]
        sent, promised = part.split("\n---\n", 1)[0].replace("\n  ", " ").replace("\n", " ").split("cannot promise:", 1)
        for said in ("With the check off, nothing is sent to a model", "its words, its rows and its changed code"):
            self.assertIn(said, sent)
        self.assertIn("your own `claude` command", sent)
        self.assertIn("(docs/trust.md#what-leaves-your-machine)", sent)
        self.assertEqual(len(re.findall(r"- \*\*", promised)), 3)
        for said in ("can be wrong", "with no sandbox around it", "(docs/trust.md#n31), not a wall"):
            self.assertIn(said, promised)

    def test_what_left_the_readme_stands_on_another_page(self):
        for page, said in self.LEFT:
            with self.subTest(page=page, said=said):
                self.assertIn(said, " ".join((ROOT / page).read_text("utf-8").split()))
        for said in ("reverse", "Node 22.18", "`.frame/retired/`", "split across lines", "in this order"):
            with self.subTest(left=said):
                self.assertNotIn(said, self.README)


if __name__ == "__main__":
    unittest.main()
