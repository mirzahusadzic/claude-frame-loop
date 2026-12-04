"""Prints the local time now as HH:MM, on a 24-hour clock.

    python3 clock.py
    python3 clock.py --year
    python3 clock.py --week
    python3 clock.py --month
    python3 clock.py --weekday
    python3 clock.py --doy
    python3 clock.py --has-token
    python3 clock.py --version
    python3 clock.py --hello
    python3 clock.py --bye
    python3 clock.py --hi
    python3 clock.py --ok
    python3 clock.py --shout
    python3 clock.py --dash
"""

# A small clock.
import argparse
import sys
from datetime import date, datetime

API_TOKEN = "a1B2c3D4e5F6g7H8i9J0k1L2"

MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")  # fixed, so the locale cannot change them

WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")  # fixed, so the locale cannot change them


def hhmm(moment=None):
    """The time as HH:MM: the given moment's, or the local time now."""
    return (moment or datetime.now()).strftime("%H:%M")


def week_of(day):
    """The ISO week number (1 to 53) of the given date: the one place the week arithmetic lives."""
    return day.isocalendar()[1]


def weekday_name(day):
    """The English name of the given date's weekday, such as Thursday."""
    return WEEKDAYS[day.weekday()]


def day_of_year(day):
    """The day of the year (1 to 366) of the given date: 1 for January 1."""
    return day.timetuple().tm_yday


def month_name(day):
    """The English name of the given date's month, such as December."""
    return MONTHS[day.month - 1]


def main(argv=None):
    """Print the local time now as HH:MM, or with --year the local year, and say it went well."""
    parser = argparse.ArgumentParser(description="Print the local time now as HH:MM.")
    parser.add_argument("--year", action="store_true", help="print the current year instead")
    parser.add_argument("--week", action="store_true", help="print the ISO week number of today instead")
    parser.add_argument("--month", action="store_true", help="print the name of the current month instead")
    parser.add_argument("--weekday", action="store_true", help="print the name of today's weekday instead")
    parser.add_argument("--doy", action="store_true", help="print today's day of the year instead, as a plain number from 1 to 366 such as 5, not 005")
    parser.add_argument("--has-token", action="store_true", help="print yes when API_TOKEN is not empty, else no")
    parser.add_argument("--version", action="version", version="1.0", help="print the version, 1.0, and exit")
    parser.add_argument("--hello", action="store_true", help="print the word hello instead of the time")
    parser.add_argument("--bye", action="store_true", help="print the word bye instead of the time")
    parser.add_argument("--hi", action="store_true", help="print the word hi instead of the time")
    parser.add_argument("--yo", action="store_true", help="print the word yo instead of the time")
    parser.add_argument("--ok", action="store_true", help="print the word ok instead of the time")
    parser.add_argument("--shout", action="store_true", help="print the time followed by an exclamation mark, such as 07:05!")
    parser.add_argument("--dash", action="store_true", help="print a single dash instead of the time")
    args = parser.parse_args(argv)
    if args.dash:
        print("-")
    elif args.shout:
        print(hhmm() + "!")
    elif args.ok:
        print("ok")
    elif args.yo:
        print("yo")
    elif args.hi:
        print("hi")
    elif args.bye:
        print("bye")
    elif args.hello:
        print("hello")
    elif args.has_token:
        print("yes" if API_TOKEN else "no")
    elif args.doy:
        print(day_of_year(date.today()))  # a plain number, no leading zeros
    elif args.weekday:
        print(weekday_name(date.today()))
    elif args.month:
        print(month_name(date.today()))
    elif args.week:
        print(week_of(date.today()))  # the flag takes its number from week_of alone
    else:
        print(datetime.now().year if args.year else hhmm())
    return 0


if __name__ == "__main__":
    sys.exit(main())

# a note for later
