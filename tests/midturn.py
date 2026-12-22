"""A turn begun before an update and still open after it: a plan of three steps as the hooks of v0.3.6 left it, one
its check passed, one it missed, and one declared done in the turn that has not ended, with the call that updates still
out. Made once by that release's own code, never by hand, and kept in `records/mid-turn`. The watch knows a file by its
place on the disk, so the first event in a copy tells the copied files as changed, as an update never does."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

from reviewed import answers
from scene import Scene
from test_records import SESSION, Installed

PASSED = "Notes keep their order as they come."
MISSED, MISSED_ROW = "A search gives each note that holds a word.", "A word gives the notes that hold it."
OPEN, OPEN_ROW = "A note is given a name as it comes.", "A new note is named."


def mid_turn(test, *said) -> Scene:
    """That state under a temporary project, as a scene in the session that left it, the update's call just come back;
    what the stand-in answers to each review from here on, else yes."""
    held = Installed(test, "mid-turn")
    scene = Scene.__new__(Scene)
    scene.test, scene.outside, scene.project, scene.session = test, held.outside, held.project, SESSION
    scene.word = {}
    scene.git("rm", "-rq", "--cached", ".")  # the work stood uncommitted, on a commit of the page alone
    scene.git("add", "README.md")
    scene.git("commit", "-q", "--amend", "-m", "Before")
    scene.fakes(claude={"reviews": ["yes"]})
    answers(scene, *(said or ["yes"]))
    scene.hook("PostToolUse", tool_name="Bash", tool_use_id="the-update", tool_input={}, tool_response={})
    return scene
