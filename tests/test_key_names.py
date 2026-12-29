"""A file named for the keys in it never reaches the reviewer, whatever stands in it, and code with such a word in its
name does; and the newer forms of a provider's keys are cut out of what goes. Every key here is made up, and built from
pieces, so this file holds none whole."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from test_footprint import work_on
from test_judged import judging

from frameloop import review, screen

HELD = (  # by what kind of name each is held back
    ("what a tool keeps a sign-in in", (".npmrc", ".pypirc", ".git-credentials", ".netrc", "web/.htpasswd", ".pgpass")),
    ("a private key", ("id_rsa", "deploy/id_ed25519", "id_ecdsa", "site.key", "AuthKey_12.p8", "server.PEM", "me.ppk")),
    ("a cluster's sign-in", ("kubeconfig", ".kube/config")),
    ("what a program is started with", (".env", ".env.local", "deploy/prod.env")),
    ("a word of its name", ("secrets.yml", "credentials.json", "client_secret_12.json", "k8s/db-secret.yaml")),
    ("its folder's name", ("config/secrets/mail.toml", "credentials/app")),
    ("Terraform's values and state", ("prod.tfvars", "prod.auto.tfvars.json", "terraform.tfstate")),
)
SENT = (
    "credentials.py",
    "src/secrets/store.rs",
    "secret_store.ts",
    "secretary.json",
    "id_rsa.py",
    "npmrc.js",
    "keys.json",
)


class NameTests(unittest.TestCase):
    def test_a_file_named_for_the_keys_in_it_is_held_back(self):
        for kind, paths in HELD:
            for path in paths:
                with self.subTest(kind=kind, path=path):
                    self.assertTrue(review._keyed(path))

    def test_code_and_data_with_no_such_word_are_sent(self):
        for path in SENT:
            with self.subTest(path=path):
                self.assertFalse(review._keyed(path))

    def test_what_stands_in_one_never_reaches_the_reviewer_and_the_person_reads_its_name(self):
        scene, handle = judging(self)
        held = {".npmrc": "mark = one\n", "conf/secrets.yml": "mark: two\n", "prod.tfvars": 'mark = "three"\n'}
        code = {"credentials.py": "def read(path):\n    return open(path).read()\n"}

        def change():
            scene.shell(f": frame-loop carries {handle}", call="carries")
            for path, text in {**held, **code}.items():
                scene.write(path, text)
            scene.shell(f": frame-loop done {handle}", call="done")

        block = scene.person(change)
        (call,) = scene.calls()
        self.assertIn("+def read(path):", json.loads(call["stdin"])["patch"])
        self.assertNotIn("mark", call["stdin"])
        for path in held:
            with self.subTest(path=path):
                self.assertNotIn(path, call["stdin"])
                self.assertIn(path, block)


class FormTests(unittest.TestCase):
    KEYS = (
        ("aws-key", "ASIA" + "Q7RK2ZPX9VLM4TNB"),
        ("aws-key", "AKIA" + "Q7RK2ZPX9VLM4TNB"),
        ("slack-token", "xapp-" + "1-A04T7QK2Z-6120984417" + "-4f1d9c07ab36e5820f7c"),
        ("slack-token", "xoxb-" + "madeupwithnodigit"),
        ("slack-token", "xoxe-" + "1-4f1d9c07ab36e5820f7c"),
        *(("api-key", f"shp{kind}_" + "4f1d9c07ab36e582" * 2) for kind in ("at", "ca", "pa", "ss")),
    )
    PLAIN = (
        "ASIAN_MARKETS_2024_Q4",
        "xapp-shell-of-the-app",
        "shpss_theme",
        "shop_4f1d9c07ab36e5824f1d9c07ab36e582",
        "ASIA/TOKYO",
    )

    def test_each_newer_form_counts_as_a_secret(self):
        for kind, key in self.KEYS:
            with self.subTest(key=key[:6]):
                self.assertEqual(screen.secret_in(f'read("{key}")'), kind)

    def test_what_only_begins_so_is_none(self):
        for said in self.PLAIN:
            with self.subTest(said=said):
                self.assertIsNone(screen.secret_in(f'read("{said}")'))

    def test_none_of_them_goes_out_and_the_line_beside_it_does(self):
        scene, handle = judging(self, stood={"list.py": "".join(f"LINE_{n} = {n}\n" for n in range(40))})
        lines = [f"LINE_{n} = {n}\n" for n in range(40)]
        for n, (_, key) in enumerate(self.KEYS):
            lines[n * 4] = f'read("{key}")\n'
        lines[38] = "SAFE = 1\n"
        work_on(scene, {"list.py": "".join(lines)}, f"carries {handle}", f"done {handle}")
        (call,) = scene.calls()
        self.assertIn("+SAFE = 1", json.loads(call["stdin"])["patch"])
        for _, key in self.KEYS:
            with self.subTest(key=key[:6]):
                self.assertNotIn(key, call["stdin"])


if __name__ == "__main__":
    unittest.main()
