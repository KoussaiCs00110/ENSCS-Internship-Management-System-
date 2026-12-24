"""Logged-in administrator session."""


class Session:
    def __init__(self):
        self.admin = None

    def login(self, admin):
        self.admin = admin

    def logout(self):
        self.admin = None
