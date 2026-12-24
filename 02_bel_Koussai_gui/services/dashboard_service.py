from app.ui_dashboard import load_dashboard_queries
from integration import database_adapter as db


def _count(sql):
    row = db.fetch_one(sql)
    return int(next(iter(row.values()))) if row else 0


def _pick(row, *keys):
    for key in keys:
        if key in row:
            return row[key]
    return ""


def _recent_row(row):
    """Map a recent-applications row, accepting the documented aliases."""
    values = list(row.values())

    def get(keys, index):
        value = _pick(row, *keys)
        if value == "" and index < len(values):
            return values[index]
        return value

    return {
        "student": get(("student", "student_name", "full_name"), 0),
        "offer": get(("offer", "offer_title", "title"), 1),
        "company": get(("company", "company_name", "name"), 2),
        "applied_date": get(("applied_date", "applied", "date"), 3),
        "status": get(("status",), 4),
    }


def get_dashboard():
    queries = load_dashboard_queries()

    closing_row = db.fetch_one(
        "SELECT COUNT(*) AS total FROM offers "
        "WHERE status = 'OPEN' AND end_date <= CURRENT_DATE + INTERVAL '14 days'"
    )
    recent_rows = db.fetch_all(queries["Recent Applications"])

    return {
        "students": _count(queries["Total Students"]),
        "companies": _count(queries["Total Companies"]),
        "active_offers": _count(queries["Active Offers"]),
        "pending_applications": _count(queries["Pending Applications"]),
        "ongoing_internships": _count(queries["Ongoing Internships"]),
        "closing_soon": int(closing_row["total"]) if closing_row else 0,
        "recent": [_recent_row(row) for row in recent_rows[:5]],
    }
