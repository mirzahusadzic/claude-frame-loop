"""A plan another tool approved is taken on only as the picker showed it. Where its rows, checks or states changed
since, OK writes and ticks nothing, and the plan is kept anew as it stands, for the picker to show in its place."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from test_elsewhere import ELSEWHERE, approved_there, ordered, taken

from frameloop import approval, claims, hooks, words


def shown_plan(test) -> tuple:
    """A scene whose picker shows a plan another tool approved: the plan, what propose kept, and what show gave."""
    scene = ordered(test)
    plan = approved_there(test, scene)
    return scene, plan, *taken(scene)


def rewritten(scene, change) -> None:
    """The frame file as another hand leaves it, `change` made to it."""
    held = scene.framed()
    change(held)
    (scene.project / claims.file_of("")).write_text(claims.canonical(held), "utf-8")


def pressed(scene, ident, shown) -> tuple:
    """The person's OK over what the picker showed."""
    ticked = ",".join(str(n) for n in range(len(shown["proposal"]["items"])))
    return scene.by_hand("approve", ident, "--ticked", ticked, "--shown", shown["shown"])


def command_changed(held, plan) -> None:
    next(each for each in held["holds"] if claims.plan_of(each) == plan and "command" in each)["command"] = "false"


def row_added(held, plan) -> None:
    row = next(each for each in held["claims"] if claims.plan_of(each) == plan and each["words"] == ELSEWHERE)
    held["claims"].append({**row, "words": "One row more.", "ledger": {**row["ledger"], "id": "X9"}})


def task_closed(held, plan) -> None:
    row = next(each for each in held["claims"] if claims.plan_of(each) == plan and each["words"] == ELSEWHERE)
    row.update(state="rest", ground="not needed", whose="person")


class TakenOverTests(unittest.TestCase):
    def test_a_plan_changed_since_it_was_shown_is_shown_again_and_nothing_of_it_ticked(self):
        scene, plan, kept, shown = shown_plan(self)
        for change in (command_changed, row_added, task_closed):  # each over what the picker showed after the last
            with self.subTest(change=change.__name__):
                rewritten(scene, lambda held, change=change: change(held, plan))
                before, ticks = scene.framed(), approval.read(scene.where).ticks
                code, answer = pressed(scene, kept["id"], shown)
                self.assertEqual(code, 1, answer)
                self.assertEqual((scene.framed(), approval.read(scene.where).ticks), (before, ticks))
                kept, shown = answer, scene.by_hand("show", answer["id"])[1]  # what the band shows in its place
                mine = claims.only(before, plan)
                self.assertEqual(
                    [each["words"] for each in shown["proposal"]["items"]], [each["words"] for each in mine["claims"]]
                )
                self.assertEqual(
                    [each.get("command") for each in shown["proposal"]["holds"]],
                    [each.get("command") for each in mine["holds"]],
                )
        code, answer = pressed(scene, kept["id"], shown)  # the plan as it is shown now
        self.assertEqual((code, hooks.see(scene.project).apart), (0, ()), answer)

    def test_a_plan_gone_since_it_was_shown_is_refused_with_why(self):
        scene, plan, kept, shown = shown_plan(self)

        def gone(held):
            for key in ("claims", "holds"):
                held[key] = [each for each in held[key] if claims.plan_of(each) != plan]

        rewritten(scene, gone)
        code, answer = pressed(scene, kept["id"], shown)
        self.assertEqual((code, answer.get("id"), answer["said"]), (1, None, words.AMEND_STALE))


if __name__ == "__main__":
    unittest.main()
