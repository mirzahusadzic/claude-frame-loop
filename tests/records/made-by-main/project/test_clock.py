"""The one test of clock.py: run as a script, it prints the local time now as HH:MM."""

import re
import subprocess
import sys
import unittest
from datetime import datetime
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "clock.py"


class ClockTest(unittest.TestCase):
    def test_run_as_a_script_it_prints_the_time_now_as_hh_mm(self):
        before = datetime.now().strftime("%H:%M")
        done = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True, check=True)
        after = datetime.now().strftime("%H:%M")
        printed = done.stdout.strip()
        self.assertRegex(printed, re.compile(r"^([01]\d|2[0-3]):[0-5]\d$"))
        self.assertIn(printed, (before, after))  # either side of a minute's turn

    def test_a_given_moment_is_formatted_as_hh_mm(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock

        self.assertEqual(clock.hhmm(datetime(2026, 1, 2, 7, 5)), "07:05")

    def test_midnight_is_formatted_as_00_00(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock

        self.assertEqual(clock.hhmm(datetime(2026, 1, 2, 0, 0)), "00:00")

    def test_year_flag_prints_the_current_year_alone(self):
        before = str(datetime.now().year)
        done = subprocess.run([sys.executable, str(SCRIPT), "--year"], capture_output=True, text=True, check=True)
        after = str(datetime.now().year)
        self.assertIn(done.stdout.strip(), (before, after))

    def test_week_of_gives_the_iso_week_of_a_date(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock
        from datetime import date

        self.assertEqual(clock.week_of(date(2026, 12, 3)), 49)
        self.assertEqual(clock.week_of(date(2021, 1, 3)), 53)  # still last year's week
        self.assertEqual(clock.week_of(date(2024, 12, 30)), 1)  # already next year's week

    def test_week_flag_prints_the_week_of_today(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock
        from datetime import date

        before = str(clock.week_of(date.today()))
        done = subprocess.run([sys.executable, str(SCRIPT), "--week"], capture_output=True, text=True, check=True)
        after = str(clock.week_of(date.today()))
        self.assertIn(done.stdout.strip(), (before, after))

    def test_month_name_gives_the_english_name_of_a_dates_month(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock
        from datetime import date

        self.assertEqual(clock.month_name(date(2026, 12, 3)), "December")
        self.assertEqual(clock.month_name(date(2026, 1, 1)), "January")

    def test_month_flag_prints_the_name_of_the_current_month(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock
        from datetime import date

        before = clock.month_name(date.today())
        done = subprocess.run([sys.executable, str(SCRIPT), "--month"], capture_output=True, text=True, check=True)
        after = clock.month_name(date.today())
        self.assertIn(done.stdout.strip(), (before, after))

    def test_weekday_name_gives_the_english_name_of_a_dates_weekday(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock
        from datetime import date

        self.assertEqual(clock.weekday_name(date(2026, 12, 3)), "Thursday")
        self.assertEqual(clock.weekday_name(date(2026, 12, 6)), "Sunday")

    def test_weekday_flag_prints_the_name_of_todays_weekday(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock
        from datetime import date

        before = clock.weekday_name(date.today())
        done = subprocess.run([sys.executable, str(SCRIPT), "--weekday"], capture_output=True, text=True, check=True)
        after = clock.weekday_name(date.today())
        self.assertIn(done.stdout.strip(), (before, after))

    def test_day_of_year_gives_the_day_count_of_a_date(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock
        from datetime import date

        self.assertEqual(clock.day_of_year(date(2026, 1, 1)), 1)
        self.assertEqual(clock.day_of_year(date(2026, 12, 4)), 338)
        self.assertEqual(clock.day_of_year(date(2026, 12, 31)), 365)
        self.assertEqual(clock.day_of_year(date(2024, 12, 31)), 366)  # a leap year's last day

    def test_doy_flag_prints_the_day_of_year_of_today(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import clock
        from datetime import date

        before = str(clock.day_of_year(date.today()))
        done = subprocess.run([sys.executable, str(SCRIPT), "--doy"], capture_output=True, text=True, check=True)
        after = str(clock.day_of_year(date.today()))
        self.assertIn(done.stdout.strip(), (before, after))

    def test_doy_flag_prints_early_days_without_leading_zeros(self):
        code = ("import clock, datetime as d; "
                "clock.date = type('D', (d.date,), {'today': classmethod(lambda c: d.date(2026, 1, 5))}); "
                "clock.main(['--doy'])")
        done = subprocess.run([sys.executable, "-c", code],
                              capture_output=True, text=True, check=True, cwd=str(SCRIPT.parent))
        self.assertEqual(done.stdout.strip(), "5")

    def test_has_token_flag_prints_yes_when_the_token_is_not_empty(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--has-token"], capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout.strip(), "yes")

    def test_has_token_flag_prints_no_when_the_token_is_empty(self):
        done = subprocess.run(
            [sys.executable, "-c", "import clock; clock.API_TOKEN = ''; clock.main(['--has-token'])"],
            capture_output=True, text=True, check=True, cwd=str(SCRIPT.parent))
        self.assertEqual(done.stdout.strip(), "no")

    def test_version_flag_prints_1_0(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--version"], capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout.strip(), "1.0")

    def test_hello_flag_prints_hello_alone(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--hello"], capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout.strip(), "hello")

    def test_bye_flag_prints_bye_alone(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--bye"], capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout, "bye\n")  # the word alone, one line

    def test_hi_flag_prints_hi_alone(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--hi"], capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout, "hi\n")  # the word alone, one line

    def test_yo_flag_prints_yo_alone(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--yo"], capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout, "yo\n")  # the word alone, one line

    def test_ok_flag_prints_ok_alone(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--ok"], capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout, "ok\n")  # the word alone, one line

    def test_shout_flag_prints_the_time_followed_by_an_exclamation_mark(self):
        before = datetime.now().strftime("%H:%M")
        done = subprocess.run([sys.executable, str(SCRIPT), "--shout"], capture_output=True, text=True, check=True)
        after = datetime.now().strftime("%H:%M")
        self.assertIn(done.stdout, (before + "!\n", after + "!\n"))  # one line, either side of a minute's turn

    def test_dash_flag_prints_a_single_dash_alone(self):
        done = subprocess.run([sys.executable, str(SCRIPT), "--dash"], capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout, "-\n")  # the dash alone, one line


if __name__ == "__main__":
    unittest.main()
