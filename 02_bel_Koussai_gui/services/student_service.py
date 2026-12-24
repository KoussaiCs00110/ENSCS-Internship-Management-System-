from integration import database_adapter as db


def list_students(search=""):
    like = f"%{search}%"
    return db.fetch_all(
        """SELECT * FROM students
           WHERE full_name ILIKE %s OR email ILIKE %s OR program ILIKE %s
           ORDER BY student_id""",
        (like, like, like),
    )


def create_student(full_name, email, program, year):
    return db.execute_returning(
        """INSERT INTO students (full_name, email, program, year)
           VALUES (%s, %s, %s, %s)
           RETURNING *""",
        (full_name, email, program, year),
    )


def update_student(student_id, full_name, email, program, year):
    return db.execute_returning(
        """UPDATE students
           SET full_name = %s, email = %s, program = %s, year = %s
           WHERE student_id = %s
           RETURNING *""",
        (full_name, email, program, year, student_id),
    )


def delete_student(student_id):
    return db.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
