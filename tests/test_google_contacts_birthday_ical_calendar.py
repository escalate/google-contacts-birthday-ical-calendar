from datetime import date

import pytest
from click.testing import CliRunner

from cli import cli
from google_contacts_birthday_ical_calendar.convert_csv_to_ical import (
    convert_csv_to_ical,
)


@pytest.fixture
def example_csv_file():
    csv_file = "tests/fixtures/example.csv"
    with open(csv_file, "r", newline="") as f:
        return f.readlines()


@pytest.fixture
def example_ical_file():
    today = date.today().strftime("%Y%m%d")
    ical = (
        "BEGIN:VCALENDAR\r\n"
        "VERSION:2.0\r\n"
        "PRODID:-//My calendar//Google Contacts Birthday Calendar//\r\n"
        "BEGIN:VEVENT\r\n"
        "SUMMARY:John Doe hat Geburtstag\r\n"
        "DTSTART;VALUE=DATE:19870907\r\n"
        "DTEND;VALUE=DATE:19870908\r\n"
        f"DTSTAMP;VALUE=DATE:{today}\r\n"
        "RRULE:FREQ=YEARLY\r\n"
        "TRANSP:TRANSPARENT\r\n"
        "END:VEVENT\r\n"
        "BEGIN:VEVENT\r\n"
        "SUMMARY:Max Mustermann hat Geburtstag\r\n"
        "DTSTART;VALUE=DATE:19001225\r\n"
        "DTEND;VALUE=DATE:19001226\r\n"
        f"DTSTAMP;VALUE=DATE:{today}\r\n"
        "RRULE:FREQ=YEARLY\r\n"
        "TRANSP:TRANSPARENT\r\n"
        "END:VEVENT\r\n"
        "END:VCALENDAR\r\n"
    )
    return ical


@pytest.fixture()
def cli_runner():
    return CliRunner()


def test_convert_csv_to_ical(example_csv_file, example_ical_file):
    actual_ical_calendar = convert_csv_to_ical(example_csv_file)
    print(actual_ical_calendar)

    assert actual_ical_calendar.decode("utf-8") == example_ical_file


def test_yearless_leap_day_and_invalid_dates():
    rows = [
        "First Name,Last Name,Birthday\n",
        "Leap,Day,--02-29\n",
        "Invalid,Day,--02-30\n",
        "Regular,Day,1987-09-07\n",
        "Another,Leap, --02-29\n",
    ]
    calendar = convert_csv_to_ical(rows).decode("utf-8")
    assert calendar.count("DTSTART;VALUE=DATE:20000229") == 2
    assert calendar.count("DTEND;VALUE=DATE:20000301") == 2
    assert calendar.count("DTSTART;VALUE=DATE:19870907") == 1
    assert "Invalid Day" not in calendar


def test_cli_no_parameter(cli_runner):
    actual = cli_runner.invoke(cli, [])
    assert actual.exit_code == 2
    assert "Usage: cli [OPTIONS] CSVFILE ICALFILE" in actual.output
    assert "Error: Missing argument 'CSVFILE'" in actual.output


def test_cli_help(cli_runner):
    actual = cli_runner.invoke(cli, ["--help"])
    assert actual.exit_code == 0
    assert "Usage: cli [OPTIONS] CSVFILE ICALFILE" in actual.output


def test_cli_mandatory_parameter(cli_runner):
    actual = cli_runner.invoke(
        cli, ["tests/fixtures/example.csv", "tests/fixtures/example.ical"]
    )
    assert actual.exit_code == 0
    assert "" in actual.output
    assert actual.exit_code == 0
    assert "" in actual.output
