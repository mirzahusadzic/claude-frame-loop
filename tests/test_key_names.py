"""A file named for the keys in it never reaches the reviewer, whatever stands in it, and code with such a word in its
name does."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from test_judged import judging

from frameloop import review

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


if __name__ == "__main__":
    unittest.main()
