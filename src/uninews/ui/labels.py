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
    """"Return the values of the dictionary"""
    try:
        return UNIVERSITY_INITIALS[name]
    except(KeyError):
        return 'UN'


def shorten_source(source: str, publisher: str) -> str:
    """Drop the publisher's own prefix from a source name.

    Next to "University of Western Macedonia", "UoWM Midwifery" reads as
    "Midwifery": the publisher is already shown.
    """
    prefix = initialism(publisher)

    if prefix and source.startswith(f"{prefix} "):
        return source[len(prefix) + 1:]

    return source
