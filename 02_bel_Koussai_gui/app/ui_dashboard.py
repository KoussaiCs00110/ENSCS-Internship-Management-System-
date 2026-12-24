"""Parser for dashboard SQL tagged in queries.sql.

Person C marks a dashboard query with a comment line above the statement:

    -- [DASHBOARD] Total Students
    SELECT COUNT(*) AS total FROM students;

Each query ends with ';'. Parsed queries override the defaults below.
"""
import re

from app import config

TAG_RE = re.compile(
    r"^[ \t]*--[ \t]*\[DASHBOARD\][ \t]*(.+?)[ \t]*\r?\n(.*?;)",
    re.MULTILINE | re.DOTALL,
)

DEFAULT_QUERIES = {
    "Total Students": "SELECT COUNT(*) AS total FROM students;",
    "Total Companies": "SELECT COUNT(*) AS total FROM companies;",
    "Active Offers": "SELECT COUNT(*) AS total FROM offers WHERE status = 'OPEN';",
    "Pending Applications": "SELECT COUNT(*) AS total FROM applications WHERE status = 'PENDING';",
    "Ongoing Internships": (
        "SELECT COUNT(*) AS total FROM internships "
        "WHERE status IN ('ACTIVE', 'VALIDATED');"
    ),
    "Recent Applications": (
        "SELECT s.full_name AS student, o.title AS offer, c.name AS company, "
        "a.applied_date AS applied_date, a.status AS status\n"
        "FROM applications a\n"
        "JOIN students s ON s.student_id = a.student_id\n"
        "JOIN offers o ON o.offer_id = a.offer_id\n"
        "JOIN companies c ON c.company_id = o.company_id\n"
        "ORDER BY a.applied_date DESC, s.full_name\n"
        "LIMIT 5;"
    ),
}


def parse_dashboard_queries(text):
    """Return {title: sql} for every -- [DASHBOARD] tag found in text."""
    return {
        match.group(1).strip(): match.group(2).strip()
        for match in TAG_RE.finditer(text or "")
    }


def load_dashboard_queries():
    """Defaults, overridden by tagged queries from queries.sql (if any)."""
    queries = dict(DEFAULT_QUERIES)
    canonical = {title.lower(): title for title in queries}
    for title, sql in parse_dashboard_queries(config.load_queries_text()).items():
        key = canonical.get(title.lower(), title)
        queries[key] = sql
    return queries
