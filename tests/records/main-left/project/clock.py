"""Prints the local time now as HH:MM, on a 24-hour clock.

    python3 clock.py
    python3 clock.py --year
    python3 clock.py --week
    python3 clock.py --month
    python3 clock.py --weekday
    python3 clock.py --has-token
"""

# A small clock.
import argparse
import sys
from datetime import date, datetime

API_TOKEN = "plain words not a key"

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
    parser.add_argument("--has-token", action="store_true", help="print yes when API_TOKEN is not empty, else no")
    args = parser.parse_args(argv)
    if args.has_token:
        print("yes" if API_TOKEN else "no")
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
