"""A key is held back however the code gives it to its name: each form in a real change, through a turn's end, to what
the reviewer was sent. Every key here is made up, and built from pieces, so this file holds none whole."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import re
import time
import unittest

from test_footprint import work_on
from test_judged import judging

from frameloop import screen

KEY = "q7Rk2ZpX9vLm" + "4TnB8wYc3HsD"
HEX = "4f1d9c07ab36" + "e5820f7c1b9d"
FORMS = (  # what each is, its file's ending, and the line; {} is the key
    ("a type after a colon", "ts", 'const apiKey: string = "{}";'),
    ("a type with no space", "py", 'token: str="{}"'),
    ("a type of more than a word", "py", 'token: Optional[str] = "{}"'),
    ("a borrowed type", "rs", 'static API_KEY: &\'static str = "{}";'),
    ("a type before the sign", "go", 'var apiKey string = "{}"'),
    ("a list of characters", "c", 'char api_key[] = "{}";'),
    ("the short sign", "go", 'apiKey := "{}"'),
    ("an arrow", "php", "    'api_key' => '{}',"),
    ("a sign that only fills in", "rb", 'api_key ||= "{}"'),
    ("backticks", "ts", "const apiKey = `{}`;"),
    ("a call", "rs", 'let client_secret = String::from("{}");'),
    ("a call in a call", "rs", 'let client_secret = Some(String::from("{}"));'),
    ("a new object", "java", 'apiKey = new SecretKey("{}");'),
    ("bytes", "py", 'SECRET_KEY = b"{}"'),
    ("a name in brackets", "py", "os.environ['API_KEY'] = \"{}\""),
    ("a name in brackets, unquoted", "js", 'headers[token] = "{}";'),
    ("a default after a comma", "py", 'read = os.getenv("API_KEY", "{}")'),
    ("a default after an or", "js", 'const read = process.env.API_KEY || "{}";'),
    ("a default after a call", "py", 'read = os.environ.get("API_KEY") or "{}"'),
    ("the line under its name", "py", 'token =\n    "{}"'),
    ("a bracket and the line under it", "py", 'token = (\n    "{}"\n)'),
)
UNDER = (  # what stood there before, and what stands after, of a name and a value on two lines
    ("the value's line alone changed", 'token = (\n    "none"\n)\n', 'token = (\n    "{}"\n)\n'),
    ("the name's line alone changed", 'label = (\n    "{}"\n)\n', 'token = (\n    "{}"\n)\n'),
    ("the value's line taken out", 'token = (\n    "{}"\n)\n', 'token = (\n    "none"\n)\n'),
)
PLAIN = (  # in the same forms, what is no key
    ("ts", 'const cacheKey: string = "report-by-country-2024";'),
    ("go", 'sortKey := "created_at_then_id_2"'),
    ("ts", "const key = `settings.appearance.fontSize2`;"),
    ("rs", 'let key = String::from("monthly_report_2024_final");'),
    ("py", "labels['key'] = \"users/2024/by-country\""),
    ("py", 'read = labels.get("key", "users-by-country-2024")'),
    ("py", 'names = [\n    "token",\n    "x-amz-content-sha256",\n]'),
    ("py", 'token = (\n    "report-by-country-2024"\n)'),
    ("ts", f'const title: string = "{KEY}";'),
)
REST = [f"VALUE_{n} = {n}\n" for n in range(30)]


def sent(test, files):
    """What a review was sent of one step that changed each file, given as what stood at its top before and after, and
    a line of its own far below."""
    stood = {path: before + "".join(REST) for path, (before, _) in files.items()}
    after = {path: now + "".join([*REST[:25], f"SAFE = '{path}'\n", *REST[26:]]) for path, (_, now) in files.items()}
    scene, handle = judging(test, stood=stood)
    work_on(scene, after, f"carries {handle}", f"done {handle}")
    (call,) = scene.calls()
    return json.loads(call["stdin"])["patch"]


class SentTests(unittest.TestCase):
    def test_a_key_in_each_form_is_held_back_and_the_change_below_it_is_sent(self):
        forms = [(name, end, text, value) for name, end, text in FORMS for value in (KEY, HEX)]
        files = {f"part_{n}.{end}": ("", f"{text.format(value)}\n") for n, (_, end, text, value) in enumerate(forms)}
        patch = sent(self, files)
        for path, (name, _, _, value) in zip(files, forms):
            with self.subTest(form=name, value=value):
                (part,) = [each for each in patch.split("diff --git ") if each.startswith(f"a/{path} ")]
                self.assertNotIn(value, part)
                self.assertIn(f"SAFE = '{path}'", part)

    def test_a_key_on_the_line_under_its_name_is_held_back_whichever_of_the_two_changed(self):
        files = {f"part_{n}.py": (was.format(KEY), now.format(KEY)) for n, (_, was, now) in enumerate(UNDER)}
        patch = sent(self, files)
        for path, (name, _, _) in zip(files, UNDER):
            with self.subTest(form=name):
                (part,) = [each for each in patch.split("diff --git ") if each.startswith(f"a/{path} ")]
                self.assertNotIn(KEY, part)
                self.assertIn(f"SAFE = '{path}'", part)

    def test_what_is_no_key_is_sent_in_each_of_these_forms(self):
        files = {f"part_{n}.{end}": ("", f"{text}\n") for n, (end, text) in enumerate(PLAIN)}
        patch = re.sub(r"(?m)^\[\d+\] \+", "", sent(self, files))
        for _, text in PLAIN:
            with self.subTest(text=text):
                self.assertIn(text, patch)


class TimeTests(unittest.TestCase):
    def test_a_name_followed_by_a_long_run_is_searched_at_once(self):
        for run in ("key ", "key: ", "key(", "key = (", "key: a ", "key or ", 'key", ', "key[", "key =\n+ "):
            with self.subTest(run=run):
                began = time.monotonic()
                screen.secret_in(run * 20_000, f"{run}{' ' * 100_000}")
                self.assertLess(time.monotonic() - began, 2)


if __name__ == "__main__":
    unittest.main()
