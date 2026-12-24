from services import offer_service


def list_offers(search=""):
    return offer_service.list_offers(search)


def list_open_offers():
    return offer_service.list_open_offers()


def create_offer(data):
    return offer_service.create_offer(
        data["company_id"], data["title"], data["description"], data["location"],
        data["start_date"], data["end_date"], data["capacity"], data["status"]
    )


def update_offer(offer_id, data):
    return offer_service.update_offer(
        offer_id, data["company_id"], data["title"], data["description"], data["location"],
        data["start_date"], data["end_date"], data["capacity"], data["status"]
    )


def delete_offer(offer_id):
    return offer_service.delete_offer(offer_id)
