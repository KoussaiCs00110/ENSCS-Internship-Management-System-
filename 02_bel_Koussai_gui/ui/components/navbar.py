import customtkinter as ctk

from app.config import COLORS
from ui.components.search_bar import SearchBar
from ui.styles import fonts, theme


class Navbar(ctk.CTkFrame):
    """Topbar: page title, search box and the global '+ New Offer' button."""

    def __init__(self, parent, on_search, on_new_offer):
        super().__init__(parent, height=68, fg_color=COLORS["background"], corner_radius=0)
        self.pack_propagate(False)

        self.title_label = ctk.CTkLabel(
            self, text="Dashboard", font=fonts.font(19, "bold"),
            text_color=COLORS["text"], anchor="w",
        )
        self.title_label.place(x=28, y=20)

        ctk.CTkButton(
            self, text="+ New Offer", width=190, height=34, corner_radius=8,
            fg_color=COLORS["purple"], hover_color=theme.PURPLE_HOVER,
            text_color="#ffffff", font=fonts.font(13, "bold"),
            command=on_new_offer,
        ).place(relx=1.0, x=-32, y=25, anchor="ne")

        self.search = SearchBar(self, on_change=on_search, width=220)
        self.search.place(relx=1.0, x=-240, y=25, anchor="ne")

        ctk.CTkFrame(self, height=1, fg_color=COLORS["border"]).place(
            relx=0, rely=1.0, relwidth=1.0, anchor="sw"
        )

    def set_title(self, title):
        self.title_label.configure(text=title)

    def clear_search(self):
        self.search.clear()
