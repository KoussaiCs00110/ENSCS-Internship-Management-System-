"""Tiny display/cleanup helpers."""


def clean(value):
    """Trim text; blank optional text becomes NULL for the database."""
    if value is None:
        return None
    value = str(value).strip()
    return value or None


def text(value, default="—"):
    if value is None or value == "":
        return default
    return str(value)


def format_date(value):
    if value is None or value == "":
        return "—"
    if hasattr(value, "strftime"):
        return value.strftime("%b %d, %Y").replace(" 0", " ")
    return str(value)
