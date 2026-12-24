import customtkinter as ctk

from app import config
from ui.components.navbar import Navbar
from ui.components.sidebar import Sidebar
from ui.pages.applications import ApplicationsPage
from ui.pages.companies import CompaniesPage
from ui.pages.dashboard import DashboardPage
from ui.pages.evaluations import EvaluationsPage
from ui.pages.internships import InternshipsPage
from ui.pages.offers import OffersPage, open_offer_dialog
from ui.pages.students import StudentsPage

PAGES = {
    "Dashboard": DashboardPage,
    "Students": StudentsPage,
    "Companies": CompaniesPage,
    "Offers": OffersPage,
    "Applications": ApplicationsPage,
    "Internships": InternshipsPage,
    "Evaluations": EvaluationsPage,
}


class MainShell(ctk.CTkFrame):
    """Sidebar + topbar + page container shown after login."""

    def __init__(self, parent, session, on_logout):
        super().__init__(parent, fg_color=config.COLORS["background"], corner_radius=0)
        self.app = parent
        self.session = session
        self.on_logout = on_logout
        self.current_page = None
        self.current_name = None

        self.sidebar = Sidebar(
            self, admin=session.admin, on_navigate=self.navigate, on_logout=self._logout
        )
        self.sidebar.pack(side="left", fill="y")

        right = ctk.CTkFrame(self, fg_color=config.COLORS["background"], corner_radius=0)
        right.pack(side="left", fill="both", expand=True)

        self.navbar = Navbar(right, on_search=self.search, on_new_offer=self.new_offer)
        self.navbar.pack(side="top", fill="x")

        self.page_container = ctk.CTkFrame(
            right, fg_color=config.COLORS["background"], corner_radius=0
        )
        self.page_container.pack(side="top", fill="both", expand=True)

        self.navigate("Dashboard")

    def navigate(self, name):
        if name not in PAGES:
            return
        self.navbar.clear_search()
        self.navbar.set_title(name)
        self.sidebar.set_active(name)
        if self.current_page is not None:
            self.current_page.destroy()
        self.current_name = name
        self.current_page = PAGES[name](self.page_container, self)
        self.current_page.pack(fill="both", expand=True)

    def search(self, text):
        if self.current_page is not None:
            self.current_page.apply_search(text)

    def new_offer(self):
        open_offer_dialog(self, on_saved=lambda: self.navigate("Offers"))

    def _logout(self):
        # Defer so the sidebar button finishes its command before being destroyed.
        self.app.after(50, self.on_logout)
