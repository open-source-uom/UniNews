"""Turn the date text found on sites into one sortable format.

Output is "YYYY-MM-DD HH:MM:SS". Dates with a timezone are converted to UTC;
dates without one are kept as written.
"""

import re
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

from uninews.text import fold

SORTABLE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Start of each month name, lowercase and without accents.
# Greek prefixes match both "Σεπτέμβριος" and "Σεπτεμβρίου".
MONTH_PREFIXES = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    "ιαν": 1, "φεβ": 2, "μαρ": 3, "απρ": 4, "μαι": 5, "ιουν": 6,
    "ιουλ": 7, "αυγ": 8, "σεπ": 9, "οκτ": 10, "νοε": 11, "δεκ": 12,
}

# e.g. 06/10/2025
NUMERIC_DATE = re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b")
# e.g. 10 Σεπτεμβρίου, 2026
DAY_MONTH_YEAR = re.compile(r"\b(\d{1,2})\s+([^\W\d_]{3,})\.?,?\s+(\d{4})\b")
# e.g. September 10, 2026
MONTH_DAY_YEAR = re.compile(r"\b([^\W\d_]{3,})\.?\s+(\d{1,2}),?\s+(\d{4})\b")
TIME = re.compile(r"\b(\d{1,2}):(\d{2})(?::(\d{2}))?\b")


def compile_date_format(date_format: str) -> re.Pattern[str]:
    """Compile a source's "date_format", or raise ValueError saying what is wrong with it.

    It is a regular expression with the named groups "day", "month" and "year",
    all numbers, and optionally "hour", "minute" and "second".
    """
    pattern: re.Pattern[str]
    missing: list[str]

    if not isinstance(date_format, str):
        raise ValueError("'date_format' must be a string")  # noqa: TRY004

    try:
        pattern = re.compile(date_format)
    except re.error as error:
        raise ValueError(f"'date_format' is not a valid regular expression: {error}") from error

    missing = [name for name in ("day", "month", "year") if name not in pattern.groupindex]

    if missing:
        raise ValueError(f"'date_format' has no group named {', '.join(missing)}")

    return pattern


def parse_date(text: str | None, date_format: re.Pattern[str] | None = None) -> str | None:
    """Return a sortable date string, or None if the text isn't recognised.

    With a date_format (see compile_date_format), only that format is tried:
    guessing could silently swap day and month.
    """
    parsed: datetime | None

    text = (text or "").strip()

    if not text:
        return None

    if date_format is not None:
        parsed = _parse_custom(text, date_format)

        if parsed is None:
            return None
        else:
            return to_sortable(parsed)

    for parser in (_parse_iso, _parse_rfc822, _parse_numeric, _parse_words):
        parsed = parser(text)

        if parsed is not None:
            return to_sortable(parsed)

    return None


def now_sortable() -> str:
    return to_sortable(datetime.now(UTC))


def to_sortable(value: datetime) -> str:
    if value.tzinfo is not None:
        value = value.astimezone(UTC).replace(tzinfo=None)
    return value.strftime(SORTABLE_FORMAT)


def _parse_custom(text: str, pattern: re.Pattern[str]) -> datetime | None:
    """Read a date with a source's own pattern, or return None if it doesn't fit."""
    parts: dict[str, str | None]
    match = pattern.search(text)

    if not match:
        return None

    parts = match.groupdict()

    try:
        return datetime(  # noqa: DTZ001
            int(parts["year"]),
            int(parts["month"]),
            int(parts["day"]),
            int(parts.get("hour") or 0),
            int(parts.get("minute") or 0),
            int(parts.get("second") or 0),
        )
    except (TypeError, ValueError):
        return None


def _parse_iso(text: str) -> datetime | None:
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return None


def _parse_rfc822(text: str) -> datetime | None:
    try:
        return parsedate_to_datetime(text)
    except (TypeError, ValueError, IndexError):
        return None


def _parse_numeric(text: str) -> datetime | None:
    match = NUMERIC_DATE.search(text)

    if not match:
        return None

    day, month, year = (int(group) for group in match.groups())
    return _build(year, month, day, text)


def _parse_words(text: str) -> datetime | None:
    folded = fold(text)

    match = DAY_MONTH_YEAR.search(folded)
    if match:
        day, month_name, year = match.groups()
    else:
        match = MONTH_DAY_YEAR.search(folded)
        if not match:
            return None
        month_name, day, year = match.groups()

    month = _month_number(month_name)

    if month is None:
        return None

    return _build(int(year), month, int(day), text)


def _month_number(name: str) -> int | None:
    for prefix, number in MONTH_PREFIXES.items():
        if name.startswith(prefix):
            return number
    return None


def _build(year: int, month: int, day: int, text: str) -> datetime | None:
    hour = minute = second = 0
    time_match = TIME.search(text)

    if time_match:
        hour, minute = int(time_match[1]), int(time_match[2])
        second = int(time_match[3] or 0)

    try:
        # Naive on purpose: sites give local dates with no timezone.
        return datetime(year, month, day, hour, minute, second)  # noqa: DTZ001
    except ValueError:
        return None
