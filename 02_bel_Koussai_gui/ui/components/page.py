import customtkinter as ctk

from app.config import COLORS
from ui.components.data_table import DataTable
from ui.styles import fonts, theme


class Page(ctk.CTkFrame):
    """Base page: toolbar (count + add button) and a data table."""

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color=COLORS["background"], corner_radius=0)
        self.shell = shell
        self.search_text = ""
        self.count_label = None
        self._build()
        self.refresh()

    def _build(self):
        pass

    def refresh(self):
        pass

    def apply_search(self, text):
        self.search_text = text
        self.refresh()

    def build_toolbar(self, button_text=None, command=None):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=28, pady=(24, 14))
        self.count_label = ctk.CTkLabel(
            bar, text="", font=fonts.font(12),
            text_color=COLORS["text_muted"], anchor="w",
        )
        self.count_label.pack(side="left")
        if button_text:
            ctk.CTkButton(
                bar, text=button_text, width=160,
                font=fonts.font(13, "bold"), command=command,
                **theme.PRIMARY_BUTTON_STYLE,
            ).pack(side="right")

    def build_table(self, columns, badge_keys=()):
        self.table = DataTable(
            self, columns, on_edit=self._edit, on_delete=self._delete,
            badge_keys=badge_keys,
        )
        self.table.pack(fill="both", expand=True, padx=28, pady=(0, 28))

    def _set_rows(self, rows, noun):
        self.table.set_rows(rows)
        if self.count_label is not None:
            self.count_label.configure(text=f"{len(rows)} {noun}")

    def _edit(self, row):
        pass

    def _delete(self, row):
        pass
