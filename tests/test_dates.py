"""Every date format seen on the configured sites so far."""

import pytest

from uninews.dates import compile_date_format, parse_date

MONTH_FIRST = compile_date_format(
    r"(?P<month>\d{1,2})/(?P<day>\d{1,2})/(?P<year>\d{4})"
    r"\s*-\s*(?P<hour>\d{1,2}):(?P<minute>\d{2})"
)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("2026-09-10 14:51:30", "2026-09-10 14:51:30"),                # UoM
        ("Wed, 09 Sep 2026 16:40:00 -0400", "2026-09-09 20:40:00"),    # MIT RSS, to UTC
        ("25 June 2026", "2026-06-25 00:00:00"),                       # UoWM English
        ("10 Σεπτεμβρίου, 2026", "2026-09-10 00:00:00"),               # Greek, comma
        ("10 Σεπτεμβρίου 2026", "2026-09-10 00:00:00"),                # Greek, no comma
        ("8 Ιουλίου, 2026", "2026-07-08 00:00:00"),
        ("12 Μαΐου 2026", "2026-05-12 00:00:00"),                      # diaeresis
        ("3 Ιουνίου 2026", "2026-06-03 00:00:00"),                     # June vs July
        ("06/10/2025", "2025-10-06 00:00:00"),                         # day first
        ("10.09.2026", "2026-09-10 00:00:00"),
        ("September 10, 2026", "2026-09-10 00:00:00"),
        ("10 Sep 2026 09:30", "2026-09-10 09:30:00"),
    ],
)
def test_known_formats(text, expected):
    assert parse_date(text) == expected


@pytest.mark.parametrize("text", [None, "", "-", "News", "31/02/2026", "Under Construction"])
def test_unrecognised_returns_none(text):
    assert parse_date(text) is None


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Πέμ, 11/19/2026 - 08:40", "2026-11-19 08:40:00"),
        ("Πέμ, 11/05/2026 - 08:40", "2026-11-05 08:40:00"),
        ("13/19/2026 - 08:40", None),
        ("19 November 2026", None),
    ],
)
def test_date_format(text, expected):
    """A date_format reads month-first dates and never falls back to guessing."""
    assert parse_date(text, MONTH_FIRST) == expected


def test_date_format_without_time():
    """The time groups are optional and default to midnight."""
    pattern = compile_date_format(r"(?P<year>\d{4})(?P<month>\d{2})(?P<day>\d{2})")

    assert parse_date("20261119", pattern) == "2026-11-19 00:00:00"


@pytest.mark.parametrize(
    "date_format, message",
    [
        (5, "must be a string"),
        ("(", "not a valid regular expression"),
        (r"(?P<day>\d+)/(?P<month>\d+)", "no group named year"),
    ],
)
def test_bad_date_format(date_format, message):
    """A date_format that cannot work is rejected with the reason."""
    with pytest.raises(ValueError, match=message):
        compile_date_format(date_format)


@pytest.mark.parametrize(
    "date_format, text, expected",
    [
        (
            (
                r"(?P<day>\d{1,2})\.(?P<month>\d{1,2})\.(?P<year>\d{4}) @ "
                r"(?P<hour>\d{1,2})\.(?P<minute>\d{2})"
            ),
            "Δευτέρα 7.3.2027 @ 9.05",
            "2027-03-07 09:05:00",
        ),
        (
            (
                r"(?P<year>\d{4})\|(?P<month>\d{2})\|(?P<day>\d{2}) "
                r"(?P<hour>\d{2}):(?P<minute>\d{2}):(?P<second>\d{2})"
            ),
            "Posted 2025|08|31 23:59:58",
            "2025-08-31 23:59:58",
        ),
        (
            r"(?P<day>\d{2})-(?P<month>\d{2})-(?P<year>\d{4})",
            "Ημερομηνία: 29-02-2028",
            "2028-02-29 00:00:00",
        ),
        (
            r"y=(?P<year>\d{4}) d=(?P<day>\d+) m=(?P<month>\d+)",
            "y=2024 d=15 m=12",
            "2024-12-15 00:00:00",
        ),
        (
            r"(?P<year>\d{4})年(?P<month>\d{1,2})月(?P<day>\d{1,2})日",
            "2026年4月9日",
            "2026-04-09 00:00:00",
        ),
    ],
)
def test_date_format_valid_inputs(date_format, text, expected):
    """Differently shaped date_formats each read their own kind of date."""
    pattern = compile_date_format(date_format)

    assert parse_date(text, pattern) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Παρ, 02/30/2027 - 10:00",
        "Τρί, 06/15/2027 - 25:00",
        "Τρί, 15/06/2027 - 10:00",
        "06-15-2027 - 10:00",
        "Coming soon",
    ],
)
def test_date_format_invalid_inputs(text):
    """Impossible or differently written dates are reported as unknown."""
    assert parse_date(text, MONTH_FIRST) is None
