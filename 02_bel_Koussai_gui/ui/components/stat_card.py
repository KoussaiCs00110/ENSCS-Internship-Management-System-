import customtkinter as ctk

from app.config import COLORS
from ui.styles import fonts


class StatCard(ctk.CTkFrame):
    """Dashboard KPI card (title, big number, small caption)."""

    def __init__(self, parent, title, value, subtitle, subtitle_color):
        super().__init__(
            parent, height=104, fg_color=COLORS["surface"], corner_radius=12,
            border_width=1, border_color=COLORS["border"],
        )
        self.grid_propagate(False)
        self.pack_propagate(False)

        ctk.CTkLabel(
            self, text=title.upper(), font=fonts.font(11, "bold"),
            text_color=COLORS["text_muted"], anchor="w",
        ).place(x=18, y=13)
        self.value_label = ctk.CTkLabel(
            self, text=str(value), font=fonts.font(28, "bold"),
            text_color=COLORS["text"], anchor="w",
        )
        self.value_label.place(x=18, y=32)
        self.sub_label = ctk.CTkLabel(
            self, text=subtitle, font=fonts.font(12),
            text_color=subtitle_color, anchor="w",
        )
        self.sub_label.place(x=18, y=70)

    def update_values(self, value, subtitle, subtitle_color):
        self.value_label.configure(text=str(value))
        self.sub_label.configure(text=subtitle, text_color=subtitle_color)
