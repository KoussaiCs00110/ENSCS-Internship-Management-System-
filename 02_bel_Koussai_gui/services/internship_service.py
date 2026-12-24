from integration import database_adapter as db


def list_internships(search=""):
    like = f"%{search}%"
    return db.fetch_all(
        """SELECT i.internship_id, i.student_id, i.offer_id, i.status,
                  i.start_date, i.end_date,
                  s.full_name AS student_name,
                  o.title AS offer_title,
                  c.name AS company_name
           FROM internships i
           JOIN students s ON s.student_id = i.student_id
           JOIN offers o ON o.offer_id = i.offer_id
           JOIN companies c ON c.company_id = o.company_id
           WHERE s.full_name ILIKE %s
              OR o.title ILIKE %s
              OR c.name ILIKE %s
              OR i.status ILIKE %s
           ORDER BY i.internship_id DESC""",
        (like, like, like, like),
    )


def update_internship_status(internship_id, status):
    return db.execute_returning(
        "UPDATE internships SET status = %s WHERE internship_id = %s RETURNING *",
        (status, internship_id),
    )


def delete_internship(internship_id):
    return db.execute("DELETE FROM internships WHERE internship_id = %s", (internship_id,))
