"""What the pages and the guide name, held to the code: each number with its unit, each key of the picker, each command,
each file the tool keeps and each recipe. A number a page tells that no line here holds to the code fails too, so none
is written from memory and none stays as the code moves on."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import unittest

from test_pages import ROOT, held, relative, without_code

from frameloop import (
    approval,
    claims,
    hold,
    hooks,
    ledger,
    lens,
    limits,
    machine,
    proposal,
    recipes,
    review,
    router,
    screen,
    watch,
    words,
    work,
)

KB, MIB = 1024, 1 << 20
WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen".split()
WORDS += "seventeen eighteen nineteen twenty".split()
UNITS = "s|seconds?|minutes?|hours?|KB|KiB|MiB|bytes?|characters?|messages?|lines|plans|calls|tokens?|columns|times"
# A bound a page tells: a figure or its word with a unit, a word of its own between the two at most.
BOUND = re.compile(rf"\b(\d[\d,]*|{'|'.join(WORDS[2:])}) (?:\w+ )?(?:{UNITS})\b")
# What a page says in general, or a rule for people that no line of the code holds.
FREE = {
    "docs/proposing.md": ("words over two lines", "with no command or one over two lines"),
    "AGENTS.md": ("at most 72 characters", "More than two plans", "it has three lines of context"),
}
# What an earlier release's check left in the machine folder, which the guide tells and no code names any more.
EARLIER = {"stood.json", "cache-rates.json", "withhold.json"}


def written(name: str) -> str:
    return (ROOT / name).read_text("utf-8")


def prose(name: str) -> str:
    """A page as one line of prose: its code and the sentences it quotes left out, as those give examples."""
    text = re.sub(r"`[^`]*`|«[^»]*»|\"[^\"\n]*\"", "…", without_code(written(name)))
    return re.sub(r"\s+", " ", text.replace("**", ""))


def spans(name: str) -> set[str]:
    return {re.sub(r"\s+", " ", each) for each in re.findall(r"`([^`]+)`", without_code(written(name)))}


def band(name: str, constant: str) -> int:
    """A number the band's code gives a name."""
    said = re.search(rf"^(?:export )?const {constant} = ([\d_]+)\b", written(f"hooks/{name}"), re.M)
    return int(said.group(1).replace("_", ""))


def events() -> dict:
    return json.loads(written("hooks/hooks.json"))["hooks"]


def limit(event: str) -> int:
    return events()[event][0]["hooks"][0]["timeout"]


def shortest() -> int:
    """How long a password's value is before the screen knows it for one."""
    value = "q7Zx9Kp2Lm4Vt8Rw3Ny6Bd1Hs5Jc0GfUa" * 2
    return next(n for n in range(1, 60) if screen.secret_in(f'password = "{value[:n]}"'))


def commanded() -> list[str]:
    """The seconds the `propose` tool tells for one command of a plan, and for all of them together."""
    return re.findall(r"within (\d+)", re.search(r"command: \{.*?\}", written("hooks/band/labels.ts"), re.S).group(0))


def share(n: int) -> str:
    return {4: "a quarter"}[n]


def facts() -> dict:
    """Each number a page tells, in the page's own words around it, made from the code."""
    stop, whole = hooks.STOP_SECONDS, limit("Stop")
    row = re.search(r"all of them fit one row of (\d+) columns", written("tests/node/view.spec.ts")).group(1)
    handed = int(re.search(r"^const HANDED_ON = (\d+)$", written("tests/node/told.spec.ts"), re.M).group(1))
    most = review.LIMIT_BYTES // KB
    each, together = commanded()
    closing, folded = WORDS[band("band/line.ts", "CLOSING_SECONDS")], WORDS[ledger.PASTE_LINES]
    newest, size = WORDS[band("band/frameloop.ts", "REQUEST_LINES")], band("band/frameloop.ts", "REQUEST_BYTES") // KB
    return {
        "README.md": [],
        "docs/checking.md": [
            f"{stop} seconds, to fit the {whole} Claude Code gives a hook",
            f"an answer that takes over {WORDS[router.CALL_SECONDS // 60]} minutes",
            f"only past {words.SENTENCE_CHARS} characters",
            f"commands that end within {each} seconds, and within {together} for all of a plan together",
            f"Its code change is over {most} KB",
            f"A code change over {most} KB is not sent",
            f"dim, for {closing} seconds",
            f"bounded by the {stop} seconds it has",
            f"less {hold.RESERVE:.0f} seconds for each one still to come",
            f"at least {hold.RESERVE:.0f} seconds more than it had",
            *(["for up to an hour"] if watch.CALL_SECONDS == 3600 else []),
        ],
        "docs/limits.md": [
            f"{most} KB of code a piece",
            f"{stop} seconds a turn's end",
            f"gives a turn's end {stop} seconds, to fit the {whole} Claude Code gives",
            f"up to all of those {stop} seconds",
        ],
        "docs/proposing.md": [
            f"More than {WORDS[proposal.OPEN_PLANS]} plans",
            f"A plan past {WORDS[proposal.OPEN_PLANS]} open ones never reaches your picker",
            f"Your newest {newest} messages or {size} KB",
            f"A message of more than {folded} lines",
            f"at most {most} KB of a piece's code change",
            f"A file over {work.TEXT_BYTES // MIB} MB is named whole",
            f"tried again within about {WORDS[band('band.tsx', 'WAIT_AGAIN_MS') // 1000]} seconds",
            f"Not known after {band('band.tsx', 'UNSURE_MS') // 1000} more seconds",
            *(["in the first second after a plan opens"] if band("band.tsx", "SEEN_MS") == 1000 else []),
        ],
        "docs/setup.md": [
            f"one token for every {WORDS[limits.BYTES_A_TOKEN]} bytes",
            f"on your sign-in {limits.CLAUDE_CODE:,} more",
            f"up to {WORDS[limits.ANSWERS - 1]} more, so on your sign-in each of the {WORDS[limits.ANSWERS]} gets "
            f"{share(limits.ANSWERS)} of it",
            f"takes at most {router.OUTPUT_TOKENS:,} tokens where you pick no limit",
            f"at most {recipes.CAPPED.reads:,} input tokens and {recipes.CAPPED.writes:,} output tokens",
            "Two calls at most for one model",
            f"gives no answer within {WORDS[band('band.tsx', 'DOOR_MS') // 1000]} seconds",
            "it has two calls as well",
        ],
        "docs/trust.md": [
            f"where its code is over {most} KB",
            f"a password under {shortest()} characters",
            f"a value of {shortest()} characters or more that holds a digit",
            f"told the last {work.TAIL_LINES} lines of a command that failed",
            f"cannot be had within {WORDS[machine.LOCK_SECONDS]} seconds",
            f"waits longer, up to {'a minute' if machine.PATIENT_SECONDS == 60 else machine.PATIENT_SECONDS}",
        ],
        "docs/words.md": [],
        "docs/working.md": [f"larger than {work.TEXT_BYTES // MIB} MiB"],
        "AGENTS.md": [
            f"lines at {re.search(r'line-length = (.*)', written('ruff.toml')).group(1)}",
            f"is within {each} seconds for each command, and within {together} for all of a plan together",
            f"Past {machine.LOG_BYTES // MIB} MiB it keeps its last {machine.LOG_TAIL // MIB} MiB",
            f"one for every {WORDS[limits.BYTES_A_TOKEN]} bytes of the whole request",
            f"they fit one row of {row} columns",
            f"the first {handed:,} characters of a tool's description",
            f"waited for until {review.SPARE_SECONDS} s before it",
            f"the last {review.SPARE_SECONDS} s are for git",
            *(f"…, {seconds} s |" for seconds in sorted({limit(each) for each in events()})),
        ],
    }


class NumberTests(unittest.TestCase):
    def test_each_number_a_page_tells_is_the_one_in_the_code(self):
        for name, said in facts().items():
            text = prose(name)
            for each in said:
                with self.subTest(page=name, said=each):
                    self.assertIn(each, text)

    def test_no_page_tells_a_bound_that_nothing_here_holds_to_the_code(self):
        known = facts()
        for page in held():
            name = relative(page)
            text = prose(name)
            for each in (*known[name], *FREE.get(name, ())):
                text = text.replace(each, "…")
            with self.subTest(page=name):
                self.assertEqual([text[max(0, m.start() - 40) : m.end() + 20] for m in BOUND.finditer(text)], [])

    def test_each_hook_has_the_time_the_guide_gives_it(self):
        told = {}
        for cell, seconds in re.findall(r"^\| ((?:`\w+`(?:, )?)+), (\d+) s \|", written("AGENTS.md"), re.M):
            told.update(dict.fromkeys(re.findall(r"\w+", cell), int(seconds)))
        self.assertEqual(told, {event: limit(event) for event in events()})


class SecretTests(unittest.TestCase):
    """What the trust page says of the keys held back, each form it names tried on the screen."""

    KEY = "q7Zx9Kp2Lm4Vt8" + "Rw3Ny6Bd1Hs5"
    HELD = {
        "after `=`": 'api_key = "{}"',
        "`:`": "apiKey: '{}'",
        "`:=`": 'apiKey := "{}"',
        "`=>`": "'api_key' => '{}'",
        "or a type, as in `apiKey: string =`": 'const apiKey: string = "{}"',
        "in backticks": "apiKey = `{}`",
        "in a call as `String::from(…)`": 'client_secret = String::from("{}")',
        "on the line under its name": '@@ -1 +1,2 @@\n+token =\n+    "{}"\n',
        "in brackets, as in `environ['API_KEY'] =`": "environ['API_KEY'] = \"{}\"",
        "before a default, as in `getenv('API_KEY', …)`": "getenv('API_KEY', '{}')",
    }
    SENT = {
        "under a name it does not know": 'credential = "{}"',
        "keys in web addresses": "https://user:{}@example.com",
        "or bearer headers": "'Authorization': 'Bearer {}'",
        "split across lines": "token = 'q7Zx9Kp2Lm4Vt8' +\n  'Rw3Ny6Bd1Hs5'",
        "percent-encoded": "token%3D{}",
        "reads as a name or a path made of words": "key = 'reports/by-country-2024'",
    }

    def test_each_form_the_trust_page_names_is_held_back_or_sent_as_it_says(self):
        trust = re.sub(r"\s+", " ", written("docs/trust.md"))
        for forms, held_back in ((self.HELD, True), (self.SENT, False)):
            for said, line in forms.items():
                with self.subTest(said=said):
                    self.assertIn(said, trust)
                    self.assertEqual(screen.secret_in(line.format(self.KEY)) is not None, held_back)

    def test_the_trust_page_names_each_file_held_back_by_its_name(self):
        named = spans("docs/trust.md")
        for name in sorted(review.KEYS | {*review.KEY_ENDINGS, ".env"}):
            with self.subTest(name=name):
                self.assertTrue(review._keyed(f"src/{name}"))
                self.assertIn(name, named)


class AskTests(unittest.TestCase):
    def test_each_question_the_table_lists_is_one_the_tool_asks(self):
        told = re.sub(r"\s+", " ", written("docs/told.md"))
        (rows,) = re.findall(r"^\| It asks \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", written("docs/proposing.md"), re.M)
        asked = re.findall(r"^\| «([^»]+)»", rows, re.M)
        self.assertTrue(asked)
        for said in asked:
            with self.subTest(said=said):
                self.assertIn(re.sub(r"\d+", "{n}", said.removesuffix(" OK?")), told)  # the picker adds it


class KeyTests(unittest.TestCase):
    def table(self) -> set[str]:
        (rows,) = re.findall(r"^\| Key \| Does \|\n\|[-| ]+\|\n((?:\|.*\n)+)", written("docs/proposing.md"), re.M)
        return set(re.findall(r"`([^`]+)`", "".join(row.split("|")[1] for row in rows.splitlines())))

    def test_the_picker_s_keys_are_the_ones_the_page_lists_and_the_help_too(self):
        source = written("hooks/band/picker.ts")
        letters = set(re.findall(r"(\w): \{ type:", re.search(r"^const KEYS\b.*$", source, re.M).group()))
        first, last = re.search(r"/\^\[(\d)-(\d)\]\$/\.test\(k\)", source).groups()
        host = {"enter", "esc", "tab", "pgup", "pgdn"}  # the host's own, which the band takes as they come
        self.assertEqual(self.table(), {*letters, first, last, "space", *host})
        labels = written("hooks/band/labels.ts")
        listed = re.search(r"^  help: \[\n(.*?)^  \],", labels, re.M | re.S).group(1)
        for key in {*letters, *host, "space"}:
            with self.subTest(key=key):
                self.assertRegex(listed, rf"'(?:[^']*, |\w+ )?{key}\b[^']*  ")
        groups = re.search(r"^  groups: \{(.*)\}", labels, re.M).group(1)
        self.assertEqual(int(last), len(re.findall(r"\w+: '", groups)))


class CommandTests(unittest.TestCase):
    def test_each_word_after_the_command_is_one_it_takes_and_each_it_takes_is_told(self):
        taken = set(re.findall(r"^    '/frame-loop ?(\w*)  ", written("hooks/band/labels.ts"), re.M))
        self.assertGreater(len(taken), 4)
        told = set()
        for page in held():
            for each in spans(relative(page)):
                if re.match(r"/frame-loop(?: |$)", each):
                    told.add(re.sub(r" (<name>|record)$", "", each.partition(" ")[2]))
        self.assertEqual(told, taken)

    def test_each_verb_of_the_command_line_a_page_names_is_one_it_takes_and_the_guide_tells_each(self):
        taken = set(re.findall(r"(?:hand\.sh |\| )([a-z]+)", words.USAGE)) - {"off", "session"}
        for page in held():
            for each in spans(relative(page)):
                verb = re.match(r"hooks/hand\.sh ([a-z]+)", each)
                if verb:
                    with self.subTest(page=relative(page), said=each):
                        self.assertIn(verb.group(1), taken)
        contract = written("AGENTS.md").partition("#### The band's contract")[2].partition("\n#### ")[0]
        rows = re.findall(r"^\| (`.*?) \| ", contract, re.M)
        told = {verb for row in rows for verb in re.findall(r"`([a-z]+)", row)}
        bands = {"stop", "drawn", "approved", "models"}  # the band's alone, which the usage does not offer
        self.assertEqual(told - bands, taken - bands)
        self.assertLessEqual(bands, told)

    def test_each_file_a_command_of_a_page_runs_is_there(self):
        for page in [*held(), ROOT / "CONTRIBUTING.md", ROOT / "contract" / "README.md"]:
            for block in re.findall(r"```sh\n(.*?)```", page.read_text("utf-8"), re.S):
                for path in re.findall(
                    r"(?<![\w/<>.])((?:tests|scripts|hooks|docs|contract)/[\w./-]+)(?=[\s']|$)", block
                ):
                    with self.subTest(page=relative(page), path=path):
                        self.assertTrue((ROOT / path).exists() or "_<name>" in block)


class FileTests(unittest.TestCase):
    def test_the_guide_tells_each_file_the_tool_keeps_and_no_other(self):
        kept = {
            *machine.WATCHED,
            machine.READINGS_DIR,
            machine.REVIEWS,
            machine.RETIRED,
            machine.JOURNAL,
            machine.INDEX,
        }
        kept |= {machine.HISTORY, machine.ADDRESSES, machine.BEHIND, machine.WAITING, "watch.json", "watch.lock"}
        kept |= {machine.READING_LOCK, machine.MARK_LOCK, machine.COMMANDS_LOCK}
        table = written("AGENTS.md").partition("#### Formats kept on disk")[2].partition("\n- **")[0]
        cells = "".join(row.split("|")[1] for row in table.splitlines() if row.startswith("| "))
        told = {name.split("/")[0] for name in re.findall(r"`([^`]+)`", cells)}
        self.assertEqual(kept - told, set())

    def test_each_file_a_page_names_is_one_the_code_names(self):
        code = "".join(path.read_text("utf-8") for path in sorted((ROOT / "frameloop").glob("*.py")))
        shared = {path.name for path in (ROOT / "contract").rglob("*.json")}
        for page in held():
            for each in spans(relative(page)):
                name = re.fullmatch(r"(?:[\w.~-]*/)*([\w.-]+\.json(?:l)?)", each)
                if name and not (ROOT / each).exists() and name.group(1) not in shared | EARLIER:
                    with self.subTest(page=relative(page), file=each):
                        self.assertIn(name.group(1), code)

    def test_the_folders_told_are_the_tool_s_own(self):
        trust, proposing = spans("docs/trust.md"), spans("docs/proposing.md")
        self.assertIn(f"~/{'/'.join(machine.MACHINE)}/", trust)
        self.assertIn(f"{claims.FRAME}/{claims.RETIRED}/", trust & proposing)
        self.assertIn(f"{claims.FRAME}/{claims.EARLIER_ASIDE}", proposing)
        self.assertIn(approval.FILE, trust)


class ChoiceTests(unittest.TestCase):
    def test_the_recipes_and_the_lenses_the_pages_list_are_the_ones_offered(self):
        setup, checking = written("docs/setup.md"), written("docs/checking.md")
        (rows,) = re.findall(r"^\| Recipe \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", setup, re.M)
        named = [words.RECIPES[each][0] for each in recipes.RECIPES]
        self.assertEqual([row.split("|")[1].strip() for row in rows.splitlines()], named)
        (rows,) = re.findall(r"^\| Lens \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", checking, re.M)
        told = [row.split("|")[1].strip().lower() for row in rows.splitlines()]
        self.assertEqual([each for each in told if each != lens.SCOPE], list(lens.OFFERED))

    def test_the_reviewer_the_page_says_reviews_until_another_is_chosen_is_the_default(self):
        model, effort = router.DEFAULT
        said = f"Until you choose, {model.capitalize()} reviews each finished piece at {effort} effort"
        self.assertIn(said, prose("docs/setup.md"))


class WaysTests(unittest.TestCase):
    """The two ways to review, each by one name on every page: what each needs, who gets the code, and who pays."""

    WAYS = ("Your Claude sign-in", "Your router")

    def part(self, name: str, heading: str) -> str:
        """What stands under a heading, up to the next one as high or the rule."""
        level = heading.split(" ", 1)[0]
        (said,) = re.findall(
            rf"^{re.escape(heading)}\n(.*?)(?=^#{{1,{len(level)}}} |^---$|\Z)", written(name), re.M | re.S
        )
        return said

    def line(self, text: str) -> str:
        return re.sub(r"\s+", " ", text.replace("**", ""))

    def table(self, text: str) -> dict:
        """Its rows by their first cell; the head's is empty."""
        rows = [[cell.strip() for cell in row.strip("|").split("|")] for row in re.findall(r"^\|.*\|$", text, re.M)]
        return {row[0]: tuple(row[1:]) for row in rows if not set(row[0]) & {"-"}}

    def sides(self, text: str) -> dict:
        """The table of the two ways, held to what the code gives each."""
        rows = self.table(text)
        self.assertEqual(rows[""], self.WAYS)
        for model in router.OFFERED:
            self.assertIn(model.capitalize(), rows["Who can review"][0])
        self.assertTrue(rows["Needs"][0].startswith("nothing more"))
        self.assertEqual(rows["Your code goes to"][0], "Anthropic")
        self.assertEqual(rows["Who is billed"], ("your Claude sign-in", "your router's account"))
        return rows

    def test_the_readme_sets_the_two_ways_side_by_side(self):
        said = self.part("README.md", "### Who reviews")
        self.sides(said)
        self.assertIn("You can use both at once", self.line(said))

    def test_the_readme_says_claude_alone_is_enough(self):
        lead = self.line(self.part("README.md", "### Who reviews")).strip()
        self.assertTrue(lead.startswith("Claude alone is enough"), lead[:60])
        self.assertIn("A router is optional", lead)

    def test_api_credits_can_pay_beside_a_subscription(self):
        readme = self.line(self.part("README.md", "### Who reviews"))
        self.assertIn("the reviews run on your API account and leave your subscription's usage alone", readme)
        setup = self.line(self.part("docs/setup.md", "#### Beside a Claude subscription"))
        self.assertIn(f"`{router.CLAUDE}claude-opus-", setup)  # the names the router sends on by the person's own key
        self.assertIn("your sign-in reviews in its place, and that call counts against your subscription", setup)

    def test_setup_says_where_openais_models_go(self):
        setup = self.line(self.part("docs/setup.md", "#### Beside a Claude subscription"))
        self.assertRegex("openrouter/openai/gpt-6.3-astra", recipes.ASTRA.form)  # their names, as a router gives them
        self.assertIn("Their names start with `openrouter/openai/`", setup)
        self.assertIn("where your router has an OpenAI API key, the review goes to OpenAI itself, on that key", setup)
        self.assertIn("Without one it runs on your OpenRouter account", setup)

    def test_setup_says_when_a_review_moves_to_openrouter(self):
        setup = self.line(self.part("docs/setup.md", "#### Beside a Claude subscription"))
        self.assertIn("your router sends the review to OpenRouter instead, paid from your OpenRouter account", setup)
        self.assertIn(f"A review by an `{router.CLAUDE}` model never moves, nor does a lens asked once per step", setup)
        name, stays = "openrouter/openai/gpt-6.3-astra", {"X-Codex-Router-Fallback": "none"}
        self.assertNotIn("X-Codex-Router-Fallback", router.headers({"model": name}, "token"))
        for given in ({"model": name, "once": True}, {"model": f"{router.CLAUDE}claude-opus-5-6"}):
            self.assertLessEqual(stays.items(), router.headers(given, "token").items())

    def test_setup_tells_both_ways_before_anything_else(self):
        part = self.part("docs/setup.md", "### Who reviews")
        rows = self.sides(part.split("\n#### ", 1)[0])
        self.assertEqual((rows["Recipes"][0], rows["A limit on cost"][0]), ("none", "no"))
        order = ["Your Claude sign-in", "A model router", "Beside a Claude subscription", "In the settings pane"]
        order += ["A reviewer for each lens", "How often, and at what limits", "Recipes", "What a check costs"]
        self.assertEqual(re.findall(r"^#### (.+)$", part, re.M), order)

    def test_setup_says_each_recipe_needs_a_router(self):
        self.assertTrue(all(each["needs"] for each in recipes.offered([])))  # with nothing served, none can be picked
        said = self.line(self.part("docs/setup.md", "#### Recipes")).strip()
        self.assertIn("Every recipe needs a router", said.split("|", 1)[0])

    def test_the_words_page_names_each_way(self):
        said = self.line(written("docs/words.md"))
        for way in self.WAYS:
            self.assertIn(f"- {way}. ", said)


class RecipeTests(unittest.TestCase):
    """What setup says a recipe changes, beside who reviews what, which its table tells."""

    def setUp(self):
        (part,) = re.findall(r"^#### Recipes\n(.*?)^####", written("docs/setup.md"), re.M | re.S)
        self.said = re.sub(r"\s+", " ", part.replace("**", ""))

    def test_setup_says_where_every_other_lens_goes(self):
        self.assertIn(f"Every lens a recipe does not name goes back to «{words.REVIEWERS['scope']}»", self.said)
        self.assertIn("A reviewer or a limit you gave it is gone once you save", self.said)

    def test_setup_gives_the_limits_a_recipe_sets(self):
        limited = {name: [use for use in uses.values() if use.terms.usd] for name, uses in recipes.RECIPES.items()}
        self.assertEqual([name for name, uses in limited.items() if uses], ["release"])
        self.assertEqual({use.terms for use in limited["release"]}, {recipes.CAPPED})
        (who,) = {use.who.word for use in limited["release"]}
        reads, writes, usd = recipes.CAPPED.reads, recipes.CAPPED.writes, recipes.CAPPED.usd
        call = (
            f"{who} gets at most {reads:,} input tokens and {writes:,} output tokens for a call, and ${usd} for a plan"
        )
        self.assertIn(call, self.said)

    def test_setup_says_how_hard_each_model_of_a_recipe_thinks(self):
        hard = {}
        for use in (use for uses in recipes.RECIPES.values() for use in uses.values()):
            family = isinstance(use.who, recipes.Family)
            who, effort = (use.who.word, use.effort) if family else (use.who.model.capitalize(), use.who.effort)
            hard.setdefault(who, set()).add(effort)
        self.assertEqual(hard, {"Astra": {"medium"}, "Opus": {"medium"}, "Flash": {None}})
        self.assertIn("Astra and Opus review at medium effort, and Flash at «model default»", self.said)


if __name__ == "__main__":
    unittest.main()
