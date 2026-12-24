from integration import database_adapter as db
from utils.helpers import clean


def list_evaluations(search=""):
    like = f"%{search}%"
    return db.fetch_all(
        """SELECT e.internship_id, e.supervisor_name, e.score, e.comments, e.eval_date,
                  s.full_name AS student_name,
                  o.title AS offer_title,
                  c.name AS company_name
           FROM evaluations e
           JOIN internships i ON i.internship_id = e.internship_id
           JOIN students s ON s.student_id = i.student_id
           JOIN offers o ON o.offer_id = i.offer_id
           JOIN companies c ON c.company_id = o.company_id
           WHERE s.full_name ILIKE %s
              OR o.title ILIKE %s
              OR c.name ILIKE %s
              OR e.supervisor_name ILIKE %s
           ORDER BY e.eval_date DESC, e.internship_id DESC""",
        (like, like, like, like),
    )


def list_evaluable_internships():
    """Non-cancelled internships that do not have an evaluation yet."""
    return db.fetch_all(
        """SELECT i.internship_id, i.status, s.full_name AS student_name,
                  o.title AS offer_title, c.name AS company_name
           FROM internships i
           JOIN students s ON s.student_id = i.student_id
           JOIN offers o ON o.offer_id = i.offer_id
           JOIN companies c ON c.company_id = o.company_id
           LEFT JOIN evaluations e ON e.internship_id = i.internship_id
           WHERE e.internship_id IS NULL AND i.status <> 'CANCELLED'
           ORDER BY i.internship_id"""
    )


def create_evaluation(internship_id, supervisor_name, score, comments):
    return db.execute_returning(
        """INSERT INTO evaluations (internship_id, supervisor_name, score, comments)
           VALUES (%s, %s, %s, %s)
           RETURNING *""",
        (internship_id, supervisor_name, score, clean(comments)),
    )


def update_evaluation(internship_id, supervisor_name, score, comments):
    return db.execute_returning(
        """UPDATE evaluations
           SET supervisor_name = %s, score = %s, comments = %s
           WHERE internship_id = %s
           RETURNING *""",
        (supervisor_name, score, clean(comments), internship_id),
    )


def delete_evaluation(internship_id):
    return db.execute("DELETE FROM evaluations WHERE internship_id = %s", (internship_id,))
