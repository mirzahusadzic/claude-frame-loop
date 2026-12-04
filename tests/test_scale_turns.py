"""What one session's machine folder does over more turns than the watch keeps entries for: the files that grow, and
the bounds already kept."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest
from pathlib import Path

from scene import Scene, shop

from frameloop import claims, machine, watch, work

# A turn makes at least two entries of the watch's chain, its prompt's and its end's, and today one for each of their
# own writes besides: so this many turns pass watch.KEEP even at two a turn, its bound is what keeps the chain, and the
# test says so below.
TURNS = watch.KEEP // 2 + 16


def sized(folder: Path) -> dict[str, int]:
    """Every plain file under a folder, by its path from it, without the lock files whose size is not a record."""
    try:
        return {
            path.relative_to(folder).as_posix(): path.stat().st_size
            for path in folder.rglob("*")
            if path.is_file() and not path.name.endswith(".lock")
        }
    except OSError:
        return {}


class FootprintTests(unittest.TestCase):
    def test_turns_past_the_watch_s_keep_leave_the_watch_and_log_bounded_and_say_what_else_grows(self):
        scene = shop(Scene(self), on=False)
        at_once = sized(scene.where)
        first_turn = None
        first_objects = []
        for turn in range(TURNS):
            scene.turn(lambda: None)
            if turn == 0:
                first_turn = sized(scene.where)
                first_objects = [path for path in (scene.where / work.OBJECTS).rglob("*") if path.is_file()]

        found = sized(scene.where)
        held = claims.strict((scene.where / watch.WATCH).read_text("utf-8"))
        log = scene.where / machine.LOG
        live = scene.where / machine.LIVE / f"{scene.session}.json"
        session = machine._session_file(scene.session)
        objects = [path for path in (scene.where / work.OBJECTS).rglob("*") if path.is_file()]
        # The first turn made the first commit, and every later turn made exactly two more.
        self.assertGreaterEqual(len(objects), 1)
        object_files = len(objects) - len(first_objects)
        self.assertEqual(object_files, 2 * (TURNS - 1))
        self.assertEqual(found.get("approved.json"), at_once.get("approved.json"))
        self.assertEqual(found.get("switch"), at_once.get("switch"))
        self.assertEqual(found.get("snapshots"), first_turn.get("snapshots"))
        self.assertEqual(found.get("starts.json"), first_turn.get("starts.json"))
        # What the code bounds: the watch's chain and row digest list, its file size, and the log's size. The chain
        # made more entries than it keeps, so its bound held it.
        made = max(int(n) for n in held["chain"])
        self.assertGreater(made, watch.KEEP, "the chain never passed its keep: more TURNS")
        self.assertLessEqual(len(held["chain"]), watch.KEEP)
        self.assertLessEqual(len(held["rows"]), watch.ROWS)
        self.assertLessEqual((scene.where / watch.WATCH).stat().st_size, watch.WATCH_BYTES)
        self.assertLessEqual(log.stat().st_size, machine.LOG_BYTES)
        self.assertLessEqual(live.stat().st_size, machine.RECORD_BYTES)
        self.assertLessEqual(session.stat().st_size, 1 << 16)
        self.assertFalse((scene.where / machine.READINGS_DIR).exists())
        self.assertFalse((scene.where / machine.ACCOUNTS).exists())
        self.assertFalse((scene.where / "runs").exists())

        log_growth = log.stat().st_size - self._size(at_once, machine.LOG)
        object_growth = sum(path.stat().st_size for path in objects) - sum(
            path.stat().st_size for path in first_objects
        )
        watch_growth = found["watch.json"] - self._size(at_once, "watch.json")
        print(
            f"{TURNS} turns: "
            f"log {log_growth} bytes ({log_growth / TURNS:.1f}/turn), "
            f"objects +{object_files} files, {object_growth} bytes "
            f"({object_growth / (TURNS - 1):.1f}/turn after the first), "
            f"watch {watch_growth} bytes ({watch_growth / TURNS:.1f}/turn), "
            f"watch chain={len(held['chain'])}, rows={len(held['rows'])}, "
            f"files={len(found)}"
        )

    @staticmethod
    def _size(found: dict[str, int], name: str) -> int:
        return found.get(name, 0)


if __name__ == "__main__":
    unittest.main()
