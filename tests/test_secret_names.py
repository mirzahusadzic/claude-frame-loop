"""Ordinary code names are no secrets: a long name holding task, mask or a segment sk, in any common case, passes the
screen, while a key of those forms, with the digits a random body holds, is still found."""

import pinned_home  # isort: skip  # noqa: F401  (first: the pin)

import unittest

from frameloop import screen

NAMES = (
    "task-scheduler-for-every-long-running-queue",
    "mask-every-long-command-output-before-it-is-shown",
    "task_test_runner_for_the_whole_long_suite_of_cases",
    "mask_live_preview_for_the_long_running_editor_pane",
    "TaskMaskRegistryForEveryLongRunningJobQueue",
    "TASK_MASK_LIMIT_FOR_EVERY_LONG_RUNNING_QUEUE",
    "desk-sk-assessment-with-long-identifier-names",
    "with-sk-learn-pipeline-for-long-running-tasks",
    "sk-learn-pipeline-for-the-long-running-task-queue",
    "MASK_KEY = compute_mask_key_for_every_long_buffer_v2",
    "task_key = 'task_key_for_the_long_running_job_number_2'",
)
BODY = "a1B2c3D4e5F6g7H8i9J0" + "k1L2m3N4o5P6q7R8s9T0"


class NameTests(unittest.TestCase):
    def test_long_names_holding_task_or_mask_pass_the_screen(self):
        for name in NAMES:
            with self.subTest(name=name):
                self.assertIsNone(screen.secret_in(name))
                self.assertIsNone(screen.secret_in(f"from tasks import {name}\n"))

    def test_a_key_of_those_forms_is_still_found(self):
        for line in (
            "key = '" + "sk-" + BODY + "'",
            "sk-" + "proj-" + BODY + "_" + BODY,
            "with-" + "sk-" + BODY,
            "sk-" + "ant-" + "api03-" + BODY,
        ):
            with self.subTest(line=line[:16]):
                self.assertEqual(screen.secret_in(line), "api-key")

    def test_a_key_with_no_digit_is_not_caught(self):  # as the trust page names it
        self.assertIsNone(screen.secret_in("sk-" + "abcdefghijKLMNOPQRSTuvwxyzABCDEFGHIJ"))


if __name__ == "__main__":
    unittest.main()
