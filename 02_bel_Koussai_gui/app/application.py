import customtkinter as ctk
from PIL import Image, ImageTk

from app import config
from app.navigation import MainShell
from app.session import Session
from ui.pages.login import LoginPage
from ui.styles import theme


class Application(ctk.CTk):
    def __init__(self):
        super().__init__()
        theme.apply_theme()
        self.title(config.APP_NAME)
        self.geometry(config.GEOMETRY)
        self.minsize(1024, 680)
        self.configure(fg_color=config.COLORS["background"])
        try:
            self._icon = ImageTk.PhotoImage(Image.open(theme.LOGO_PATH).resize((64, 64)))
            self.iconphoto(True, self._icon)
        except OSError:
            pass

        self.session = Session()
        self.shell = None
        self.login_page = None
        self.show_login()

    def show_login(self):
        if self.shell is not None:
            self.shell.destroy()
            self.shell = None
        self.session.logout()
        self.login_page = LoginPage(self, on_success=self._on_login)
        self.login_page.pack(fill="both", expand=True)

    def _on_login(self, admin):
        self.session.login(admin)
        if self.login_page is not None:
            self.login_page.destroy()
            self.login_page = None
        self.shell = MainShell(self, self.session, on_logout=self.show_login)
        self.shell.pack(fill="both", expand=True)
