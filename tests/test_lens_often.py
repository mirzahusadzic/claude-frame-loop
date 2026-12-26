"""How often a lens's own reviewer is asked: at every version of a step, as ever, or once a step where the person says
so beside it; kept with that reviewer, and lenses share a call only where they are asked alike."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import json
import unittest

from reviewed import KEEPS, ends, planned, work
from routed import MODEL, Router
from scene import Scene

from frameloop import lens, machine, router, words

FIRST, SECOND, THIRD = lens.OFFERED
NAMED = router.Named(MODEL, "high")
ONCE, EVERY = lens.Terms(once=True), lens.Terms()
WHO = f"{MODEL} at high"


class OftenChosenTests(unittest.TestCase):
    """What the person's own hand keeps of how often a lens is asked."""

    def kept(self, scene):
        choices, terms = machine.arranged(scene.where)
        return choices.get(FIRST), terms.get(FIRST, EVERY)

    def test_once_is_said_beside_the_reviewer_and_kept_with_it(self):
        scene = Scene(self)
        code, said = scene.by_hand("reviewer", FIRST, MODEL, "high", "once")
        self.assertEqual((code, said["reviewer"], said["once"]), (0, NAMED._asdict(), True))
        self.assertTrue(
            said["said"].startswith(f"frame-loop: reviewer · {FIRST} · {WHO} · once per step · code sent to ")
        )
        self.assertEqual(self.kept(scene), (NAMED, ONCE))
        self.assertEqual(scene.by_hand("reviewer", SECOND, "sonnet")[0], 0)
        self.assertEqual(self.kept(scene), (NAMED, ONCE))  # as it was, while another is chosen
        code, said = scene.by_hand("reviewer", FIRST, MODEL, "high")  # said again without it: every version
        self.assertEqual((said["once"], self.kept(scene)), (False, (NAMED, EVERY)))

    def test_the_session_s_own_model_may_be_asked_once_too(self):
        scene = Scene(self)
        self.assertEqual(scene.by_hand("reviewer", FIRST, "session", "once")[0], 0)
        self.assertEqual(self.kept(scene), (None, ONCE))
        self.assertIn(FIRST, machine.reviewers(scene.where))

    def test_a_lens_given_back_to_scope_is_asked_as_scope_is(self):
        scene = Scene(self)
        scene.by_hand("reviewer", FIRST, MODEL, "high", "once")
        self.assertEqual(scene.by_hand("reviewer", FIRST, "scope")[0], 0)
        self.assertEqual(machine.arranged(scene.where), ({router.ROLE: router.DEFAULT}, {}))

    def test_only_a_lens_with_a_reviewer_of_its_own_takes_it(self):
        scene = Scene(self)
        for said in (
            [MODEL, "once"],
            ["session", "once"],
            [FIRST, "scope", "once"],
            [FIRST, "once"],
            [FIRST, "once", MODEL],
        ):
            with self.subTest(said=said):
                self.assertEqual(scene.by_hand("reviewer", *said), (2, words.usage()))
        self.assertEqual(machine.arranged(scene.where), ({router.ROLE: router.DEFAULT}, {}))

    def test_the_settings_are_given_how_often_each_lens_is_asked(self):
        scene = Scene(self)
        scene.by_hand("reviewer", SECOND, "sonnet", "low", "once")
        _, said = scene.by_hand("reviewer")
        given = [(each["name"], each["once"], each["who"]) for each in said["lenses"]]
        self.assertEqual(given[1:3], [(FIRST, False, "same as Scope"), (SECOND, True, "sonnet at low · once per step")])
        self.assertEqual(said["often"], {"asked": "frequency", "every": "every revision", "once": "once per step"})


class OftenSharedTests(unittest.TestCase):
    """Which lenses go in one call."""

    def test_lenses_of_one_reviewer_share_a_call_only_where_they_are_asked_as_often(self):
        choices = {router.ROLE: router.DEFAULT, FIRST: NAMED, SECOND: NAMED, THIRD: NAMED}
        alike = lens.apart(lens.OFFERED, choices, {FIRST: ONCE, SECOND: ONCE, THIRD: ONCE})
        self.assertEqual(alike, ((lens.Own(NAMED, ONCE), (FIRST, SECOND, THIRD)),))
        apart = lens.apart(lens.OFFERED, choices, {SECOND: ONCE})
        self.assertEqual(apart, ((lens.Own(NAMED, EVERY), (FIRST, THIRD)), (lens.Own(NAMED, ONCE), (SECOND,))))

    def test_one_asked_once_never_goes_in_the_call_of_the_rows(self):
        choices = {router.ROLE: NAMED, FIRST: NAMED, SECOND: NAMED}
        self.assertEqual(lens.apart((FIRST, SECOND), choices, {FIRST: ONCE}), ((lens.Own(NAMED, ONCE), (FIRST,)),))
        self.assertEqual(lens.apart((FIRST, SECOND), choices), ())  # with no such choice, as before: with the rows

    def test_the_picker_is_told_how_often_beside_who(self):
        scene = Scene(self)
        machine.set_reviewer(scene.where, NAMED, name=FIRST, terms=ONCE)
        own = lens.own(*machine.arranged(scene.where))
        self.assertEqual(words.reviewer_offered(*own[FIRST]).split(" · ")[:2], [WHO, "once per step"])


class OftenAskedTests(unittest.TestCase):
    """What leaves where nobody chose otherwise."""

    def test_with_no_such_choice_each_version_of_a_step_is_asked_as_before(self):
        scene = planned(self)
        machine.set_lenses(scene.where, scene.framed()["claims"][0]["plan"], (lens.SCOPE, FIRST), ())
        machine.set_reviewer(scene.where, NAMED, name=FIRST)
        kept = json.loads((scene.where / machine.REVIEWER).read_text("utf-8"))
        self.assertEqual(kept[FIRST], NAMED._asdict())  # the very text a choice was kept as before
        stand_in = Router(self, "yes")
        for text in ("notes = []\n", "notes = [1]\n"):
            work(scene, KEEPS, text)
            ends(scene)
        self.assertEqual(len(stand_in.asked), 2)


if __name__ == "__main__":
    unittest.main()
