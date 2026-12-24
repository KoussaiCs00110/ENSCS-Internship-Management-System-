from integration import database_adapter as db
from utils.helpers import clean


def list_applications(search=""):
    like = f"%{search}%"
    return db.fetch_all(
        """SELECT a.student_id, a.offer_id, a.motivation, a.status, a.applied_date,
                  s.full_name AS student_name,
                  o.title AS offer_title,
                  c.name AS company_name
           FROM applications a
           JOIN students s ON s.student_id = a.student_id
           JOIN offers o ON o.offer_id = a.offer_id
           JOIN companies c ON c.company_id = o.company_id
           WHERE s.full_name ILIKE %s
              OR o.title ILIKE %s
              OR c.name ILIKE %s
              OR a.status ILIKE %s
           ORDER BY a.applied_date DESC, s.full_name""",
        (like, like, like, like),
    )


def create_application(student_id, offer_id, motivation):
    return db.execute_returning(
        """INSERT INTO applications (student_id, offer_id, motivation, status)
           VALUES (%s, %s, %s, 'PENDING')
           RETURNING *""",
        (student_id, offer_id, clean(motivation)),
    )


def update_application_status(student_id, offer_id, status):
    return db.execute_returning(
        """UPDATE applications SET status = %s
           WHERE student_id = %s AND offer_id = %s
           RETURNING *""",
        (status, student_id, offer_id),
    )


def delete_application(student_id, offer_id):
    return db.execute(
        "DELETE FROM applications WHERE student_id = %s AND offer_id = %s",
        (student_id, offer_id),
    )
