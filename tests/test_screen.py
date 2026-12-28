"""What is sent: each kind of secret is found, what only looks like one is not, a stretch that holds one is cut whole
and the rest of the change kept, and a change with one left is refused. Each key is built from pieces, so this
file holds none whole."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import random
import string
import subprocess
import sys
import unittest
from pathlib import Path

from test_footprint import work_on
from test_judged import judging

from frameloop import screen, words

BODY = "a1B2c3D4e5F6g7H8i9J0" + "k1L2m3N4o5P6q7R8s9T0"
KEY = "AKIA" + "ABCDEFGHIJKLMNOP"
GITLAB = "glpat-" + "0123456789abcdefghij"
NPM = "npm_" + "0123456789abcdefghijklmnopqrstuvwxyz"
DIGITALOCEAN = "dop_v1_" + "0123456789abcdef" * 4
SHOPIFY = "shpat_" + "0123456789abcdef" * 2
TWILIO = "SK" + "0123456789abcdef" * 2
HEX = "abcdef1234567890" * 2 + "abcd"
SYMBOL_LADEN = "xK9#" + "mQ2$" + "vL8@" + "nP4!" + "wR6&" + "tY3*" + "zA7b" + "C5dE1f"
NEW_FORMS = (
    ("token", GITLAB, "api-key"),
    ("token", NPM, "api-key"),
    ("token", DIGITALOCEAN, "assigned-key"),
    ("token", SHOPIFY, "api-key"),
    ("token", TWILIO, "api-key"),
    ("api_key", HEX, "assigned-key"),
    ("api_key", SYMBOL_LADEN, "assigned-key"),
)


class KindTests(unittest.TestCase):
    def test_each_is_found_as_a_secret(self):
        for line, kind in (
            ("key = '" + "sk-" + "ant-" + BODY + "'", "api-key"),
            ("id = '" + KEY + "'", "aws-key"),
            ("key = '" + "AI" + "za" + BODY[:35] + "'", "google-key"),
            ("stripe = '" + "sk_" + "live_" + BODY[:24] + "'", "stripe-key"),
            ("stripe = '" + "rk_" + "live_" + BODY[:24] + "'", "stripe-key"),
            ("jwt = '" + "ey" + "J" + BODY[:20] + "." + "ey" + "J" + BODY[:20] + "." + BODY[:20] + "'", "web-token"),
            ("token = '" + "gh" + "p_" + BODY[:36] + "'", "github-token"),
            ("token = '" + "xo" + "xb-" + BODY[:20] + "'", "slack-token"),
            ("-----BEGIN " + "RSA PRIVATE KEY-----", "private-key"),
            ("-----BEGIN " + "PGP PRIVATE KEY BLOCK-----", "private-key"),
            ("API" + "_KEY=" + BODY[:36], "assigned-key"),
            ("export STRIPE" + "_KEY='" + BODY[:40] + "'", "assigned-key"),
            ("api" + 'Key = "' + BODY[:36] + '"', "assigned-key"),
            ('"api' + 'Key": "' + BODY[:36] + '"', "assigned-key"),
            ("heroku_api" + "_key=4f3a9b2c-1d7e-4a8b-9c3d-" + "2e1f0a9b8c7d", "assigned-key"),
            ("public string Client" + 'Key = "' + BODY[:36] + '";', "assigned-key"),
            ("client" + '_secret = "' + BODY + '"', "assigned-key"),
            ('"client' + 'Secret": "' + BODY + '"', "assigned-key"),
            ("access" + '_token = "' + BODY + '"', "assigned-key"),
            ("auth" + 'Token = "' + BODY + '"', "assigned-key"),
            ("to" + 'ken = "' + BODY + '"', "assigned-key"),
            ("pass" + 'word = "' + BODY + '"', "assigned-key"),
            ("DB_PASS" + "WORD=" + BODY, "assigned-key"),
            ("pass" + "wd: " + BODY, "assigned-key"),
        ):
            with self.subTest(kind=kind, line=line[:24]):
                self.assertEqual(screen.secret_in(line), kind)
                self.assertIn(kind, words.SECRETS)

    def test_the_other_half_of_an_aws_credential_is_a_secret(self):
        for line in (
            "aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
            'AWS_SECRET_ACCESS_KEY="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"',
            '"SecretAccessKey": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"',
            "aws-secret-access-key=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
        ):
            self.assertEqual(screen.secret_in(line), "aws-secret")
        self.assertEqual(screen.secret_in('"SessionToken": "' + "A" * 200 + '"'), "aws-session")
        self.assertIsNone(screen.secret_in("session_token = get_token()"))

    def test_what_only_looks_like_one_is_not(self):
        for line in (
            "SORT_KEY = lambda row: row.name",
            "CACHE_KEY=settings.cache_key_for_this_request_please",
            "key = os.environ['API_KEY']",
            "skip = 'sk_live_'",
            "header = 'eyJhbGciOi'",
            'primary_key = "orders_2024_partition_by_customer_id"',
            'sortKey = "ordersPartitionByCustomerId2024v"',
            'PartitionKey = "OrdersByCustomerIdAndRegion2024"',
            "monkey = '" + BODY + "'",
            "secretary = '" + BODY + "'",
            "tokens = '" + BODY + "'",
            "session_token = get_token()",
            "csrf_token = request.form['csrf_token']",
            "password = os.environ['PASSWORD']",
            "token = hashlib.sha256(data).hexdigest()",
            'next_page_token = "orders_2024_partition_by_customer_id"',
            'key: "orders/2024/partition-by-customer",',  # a file's place in a store of files, which is called its key
            'S3_KEY = "uploads/2023/images/profile-pictures/user12.png"',
        ):
            with self.subTest(line=line):
                self.assertIsNone(screen.secret_in(line))

    def test_a_value_counts_as_a_key_from_twenty_characters_on(self):
        for value in (BODY, HEX, SYMBOL_LADEN):
            for name in ("to" + "ken", "client" + "_secret", "DB_PASS" + "WORD", "api" + "Key"):
                with self.subTest(name=name, value=value[:8]):
                    self.assertEqual(screen.secret_in(f'{name} = "{value[:20]}"'), "assigned-key")
                    self.assertIsNone(screen.secret_in(f'{name} = "{value[:19]}"'))

    def test_an_ordinary_value_of_that_length_is_still_sent(self):
        for line in (
            'cache_key = "orders_2024_by_customer"',
            'key: "users/2024/by-country",',
            'key = "users/123/avatar-large.png"',
            'S3_KEY = "logs/app/2024/01/errors.txt"',
            "sort_key = 'created_at_then_id_2'",
            'sessionKey = "chatSummaryVersion2"',
            "key = settings.cache_key_for_page_2",
            "token = tokens_by_name[number_of_token_2]",
            "password = read_password_from_file(2)",
            f'description = "{BODY[:24]}"',
            f"commit = '{HEX[:20]}'",
        ):
            with self.subTest(line=line):
                self.assertIsNone(screen.secret_in(line))

    def test_a_random_key_rarely_reads_as_a_name(self):
        drawn = random.Random(11)
        for alphabet in (string.ascii_letters + string.digits, "0123456789abcdef"):
            keys = ["".join(drawn.choice(alphabet) for _ in range(40)) for _ in range(500)]
            keys = [k for k in keys if any(c.isdigit() for c in k)]
            for name in ("Client" + "Key", "client" + "_secret", "access" + "Token"):
                passed = [k for k in keys if screen.secret_in(f'{name} = "{k}"') is None]
                self.assertLessEqual(len(passed), len(keys) // 100, (name, passed[:3]))

    def test_a_short_random_key_rarely_reads_as_a_name(self):
        drawn = random.Random(12)
        for alphabet, most in ((string.ascii_lowercase, 0), (string.ascii_letters, 40), ("abcdef", 0)):
            keys = ["".join(drawn.choice(alphabet + string.digits) for _ in range(20)) for _ in range(1000)]
            passed = [k for k in keys if any(c.isdigit() for c in k) and screen.secret_in(f'token = "{k}"') is None]
            with self.subTest(alphabet=alphabet):
                self.assertLessEqual(len(passed), most, passed[:3])

    def test_a_long_run_of_letters_or_digits_is_searched_at_once(self):
        """Each was tried in every way it can be split, without end, so a check of a step that held one never ended."""
        texts = [f'key = "{(run * 4000)[:4000]}1/="' for run in ("ordinary", "0", "1a", "1ab", "aB1", "a_", "ab/")]
        code = "import json, sys; from frameloop import screen; print(*map(screen.secret_in, json.load(sys.stdin)))"
        given, top = json.dumps(texts), Path(screen.__file__).parents[1]
        done = subprocess.run(  # a child, as nothing else can end a search that hangs
            [sys.executable, "-c", code], cwd=top, input=given, capture_output=True, encoding="utf-8", timeout=20
        )
        self.assertEqual((done.stdout.split(), done.stderr), (["assigned-key"] * len(texts), ""))


class CutTests(unittest.TestCase):
    DIFF = (
        "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1,2 +1,2 @@\n-old = 1\n+new = 2\n"
        "diff --git a/t.py b/t.py\n--- a/t.py\n+++ b/t.py\n@@ -4,3 +4,2 @@\n ctx\n-KEY = '{key}'\n"
        "-SECRET = 'beside it'\n@@ -20 +19 @@\n-x = 3\n+x = 4\n"
    )

    def test_the_stretch_that_holds_a_secret_is_cut_whole_and_the_rest_is_kept(self):
        sent, cut = screen.cut(self.DIFF.format(key=KEY))
        self.assertEqual(cut, "aws-key")
        self.assertNotIn(KEY, sent)
        self.assertNotIn("beside it", sent, "the lines beside the secret go with it")
        self.assertIn("+new = 2", sent)
        self.assertIn("+x = 4", sent, "another stretch of the same file is still sent")

    def test_a_change_with_nothing_but_the_secret_or_none_left_to_cut_is_refused_whole(self):
        only = "--- a/x\n+++ b/x\n@@ -0,0 +1 @@\n+KEY = '" + KEY + "'\n"
        bare = "diff --git a/t.py b/t.py\n-KEY = '" + KEY + "'\n"
        header = "diff --git a/" + KEY + ".py b/" + KEY + ".py\n@@ -1 +1 @@\n-a\n+b\n"
        for diff in (only, bare, header, "no diff at all, but " + KEY):
            with self.subTest(diff=diff[:30]):
                self.assertEqual(screen.cut(diff), (None, "aws-key"))

    def test_a_change_with_no_secret_is_sent_as_it_is(self):
        diff = self.DIFF.format(key="a plain value")
        self.assertEqual(screen.cut(diff), (diff, None))
        self.assertEqual(screen.cut("no diff at all"), ("no diff at all", None))


class EdgeTests(unittest.TestCase):
    """The screen at its edges, as it stands: it goes by known forms, and the trust page names each one it does not
    catch."""

    def test_a_secret_in_a_files_name_is_caught_and_the_change_refused(self):
        self.assertEqual(screen.secret_in("notes/" + KEY + ".py"), "aws-key")
        diff = "diff --git a/" + KEY + ".py b/" + KEY + ".py\n@@ -1 +1 @@\n-a\n+b\n"
        self.assertEqual(screen.cut(diff), (None, "aws-key"))

    def test_a_secret_split_across_two_lines_is_not_caught(self):
        diff = "--- a/x\n+++ b/x\n@@ -0,0 +1,2 @@\n+head = '" + KEY[:8] + "'\n+tail = '" + KEY[8:] + "'\n"
        self.assertIsNone(screen.secret_in(diff))  # no known form whole on any line: sent as it is
        self.assertEqual(screen.cut(diff), (diff, None))

    def test_a_url_encoded_secret_is_not_caught(self):
        encoded = "".join(f"%{ord(c):02X}" for c in KEY)
        self.assertIsNone(screen.secret_in("url = 'https://example.com/?k=" + encoded + "'"))

    def test_a_secret_in_a_form_no_pattern_knows_is_not_caught(self):
        for line in ("password = 'hunter2-correct-horse'", "auth = 'tok_" + "live_" + BODY[:30] + "'"):
            with self.subTest(line=line[:20]):
                self.assertIsNone(screen.secret_in(line))


class NewFormTests(unittest.TestCase):
    def test_each_provider_token_is_found_bare_and_under_a_key(self):
        for name, value, kind in NEW_FORMS[:5]:
            with self.subTest(name=name, value=value[:12]):
                self.assertEqual(screen.secret_in(value), "api-key")
                self.assertEqual(screen.secret_in(f"{name} = '{value}'"), kind)
        for line in (
            "token = 'https://example.com/callback?state=0123456789abcdef'",
            'token = "user@example.com?state=0123456789abcdef"',
            'password = "correct-horse-battery-staple-42"',
        ):
            with self.subTest(ordinary=line[:20]):
                self.assertIsNone(screen.secret_in(line))

    def test_a_quoted_hex_or_symbol_laden_value_under_a_key_is_found(self):
        for name, value, kind in NEW_FORMS[5:]:
            with self.subTest(name=name):
                self.assertEqual(screen.secret_in(f'{name} = "{value}"'), kind)
        for line in (
            'api_key = "abcdef1234567890"',
            'note = "' + HEX + '"',
            "token = 'https://example.com/callback?state=0123456789abcdef'",
            'password = "correct-horse-battery-staple-42"',
        ):
            with self.subTest(ordinary=line[:20]):
                self.assertIsNone(screen.secret_in(line))

    def test_each_new_form_cuts_its_stretch_and_keeps_the_rest(self):
        for name, value, kind in NEW_FORMS:
            with self.subTest(name=name, value=value[:12]):
                diff = (
                    "diff --git a/settings.py b/settings.py\n--- a/settings.py\n+++ b/settings.py\n"
                    "@@ -1 +1 @@\n-old = 1\n+new = 2\n"
                    f"@@ -40 +40 @@\n-old = 3\n+{name} = '{value}'\n"
                )
                sent, cut = screen.cut(diff)
                self.assertEqual(cut, kind)
                self.assertNotIn(value, sent)
                self.assertIn("+new = 2", sent)


class SentTests(unittest.TestCase):
    def test_no_new_form_reaches_the_review_and_the_change_beside_each_does(self):
        lines = [f"VALUE_{n} = {n}\n" for n in range(40)]
        files = {f"settings_{n}.py": (f"{name} = '{value}'\n", n) for n, (name, value, _) in enumerate(NEW_FORMS)}
        scene, handle = judging(self, stood={path: "".join(lines) for path in files})
        changed = {
            path: "".join([lines[0], held, *lines[2:35], f"SAFE_{n} = 2\n", *lines[36:]])
            for path, (held, n) in files.items()
        }
        work_on(scene, changed, f"carries {handle}", f"done {handle}")
        (call,) = scene.calls()
        for n, (_, value, kind) in enumerate(NEW_FORMS):
            with self.subTest(value=value[:12]):
                self.assertNotIn(value, call["stdin"])
                self.assertIn(f"SAFE_{n} = 2", call["stdin"])
                self.assertIn(words.SECRETS.get(kind, kind), words.SECRETS.values())


if __name__ == "__main__":
    unittest.main()
