"""Turning long publisher and source names into short display labels."""


UNIVERSITY_INITIALS = {
    #Full university names with their acronyms
    "University of Macedonia": "UOM",
    "Democritus University of Thrace": "DUTH",
    "Aristotle University of Thessaloniki": "AUTH",
    "University of Western Macedonia": "UOWM",
    "MIT": "MIT"
}

def initialism(name: str) -> str:
    """"University of Western Macedonia" -> "UoWM" (as the sources name themselves)."""
    return UNIVERSITY_INITIALS[name]


def initials(name: str) -> str:
    """Letters for the card's image box: "University of Macedonia" -> "UM"."""
    words = [word for word in name.split() if word[:1].isupper()] or name.split()

    if not words:
        return "UN"

    if len(words) == 1:
        return words[0][:3].upper()

    return "".join(word[0] for word in words[:3]).upper()


def shorten_source(source: str, publisher: str) -> str:
    """Drop the publisher's own prefix from a source name.

    Next to "University of Western Macedonia", "UoWM Midwifery" reads as
    "Midwifery": the publisher is already shown.
    """
    prefix = initialism(publisher)

    if prefix and source.startswith(f"{prefix} "):
        return source[len(prefix) + 1:]

    return source
