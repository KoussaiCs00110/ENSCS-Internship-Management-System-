from services import auth_service


def login(email, password):
    return auth_service.authenticate(email, password)
