from services import application_service


def list_applications(search=""):
    return application_service.list_applications(search)


def create_application(data):
    return application_service.create_application(
        data["student_id"], data["offer_id"], data["motivation"]
    )


def update_status(student_id, offer_id, status):
    return application_service.update_application_status(student_id, offer_id, status)


def delete_application(student_id, offer_id):
    return application_service.delete_application(student_id, offer_id)
