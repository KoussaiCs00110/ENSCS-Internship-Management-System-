from services import student_service


def list_students(search=""):
    return student_service.list_students(search)


def create_student(data):
    return student_service.create_student(
        data["full_name"], data["email"], data["program"], data["year"]
    )


def update_student(student_id, data):
    return student_service.update_student(
        student_id, data["full_name"], data["email"], data["program"], data["year"]
    )


def delete_student(student_id):
    return student_service.delete_student(student_id)
