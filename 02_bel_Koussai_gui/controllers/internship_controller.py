from services import internship_service


def list_internships(search=""):
    return internship_service.list_internships(search)


def update_status(internship_id, status):
    return internship_service.update_internship_status(internship_id, status)


def delete_internship(internship_id):
    return internship_service.delete_internship(internship_id)
