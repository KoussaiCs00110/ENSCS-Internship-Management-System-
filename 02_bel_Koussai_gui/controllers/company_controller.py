from services import company_service


def list_companies(search=""):
    return company_service.list_companies(search)


def create_company(data):
    return company_service.create_company(
        data["name"], data["sector"], data["phone"], data["email"], data["address"]
    )


def update_company(company_id, data):
    return company_service.update_company(
        company_id, data["name"], data["sector"], data["phone"], data["email"], data["address"]
    )


def delete_company(company_id):
    return company_service.delete_company(company_id)
