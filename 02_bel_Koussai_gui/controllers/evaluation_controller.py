from services import evaluation_service


def list_evaluations(search=""):
    return evaluation_service.list_evaluations(search)


def list_evaluable_internships():
    return evaluation_service.list_evaluable_internships()


def create_evaluation(data):
    return evaluation_service.create_evaluation(
        data["internship_id"], data["supervisor_name"], data["score"], data["comments"]
    )


def update_evaluation(internship_id, data):
    return evaluation_service.update_evaluation(
        internship_id, data["supervisor_name"], data["score"], data["comments"]
    )


def delete_evaluation(internship_id):
    return evaluation_service.delete_evaluation(internship_id)
