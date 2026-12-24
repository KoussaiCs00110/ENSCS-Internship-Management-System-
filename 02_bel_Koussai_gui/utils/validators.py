"""Form value parsing with friendly messages."""
from datetime import date


def parse_date(value):
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError:
        raise ValueError("Dates must be in YYYY-MM-DD format (for example 2026-09-01).")


def parse_int(value, label="Value"):
    try:
        return int(str(value).strip())
    except ValueError:
        raise ValueError(f"{label} must be a whole number.")


def parse_score(value):
    try:
        number = float(str(value).strip().replace(",", "."))
    except ValueError:
        raise ValueError("Score must be a number between 0 and 20.")
    if number < 0 or number > 20:
        raise ValueError("Score must be between 0 and 20.")
    return number
