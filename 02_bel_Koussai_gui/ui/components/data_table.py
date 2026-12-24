import customtkinter as ctk

from app.config import COLORS
from ui.styles import colors, fonts
from utils import helpers


class DataTable(ctk.CTkFrame):
    """Scrollable table panel shared by every CRUD page.

    columns: list of tuples (title, key, minsize, weight)
    """

    def __init__(self, parent, columns, on_edit=None, on_delete=None, badge_keys=()):
        super().__init__(
            parent, fg_color=COLORS["surface"], corner_radius=12,
            border_width=1, border_color=COLORS["border"],
        )
        self.columns = columns
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.badge_keys = set(badge_keys)
        self.has_actions = on_edit is not None or on_delete is not None

        self.scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["surface"], corner_radius=12,
            scrollbar_fg_color=COLORS["surface"],
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["purple_dim"],
        )
        self.scroll.pack(fill="both", expand=True, padx=2, pady=2)

        self.header = ctk.CTkFrame(self.scroll, fg_color="transparent", height=40)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self._setup_columns(self.header)
        for index, (title, _key, _minsize, _weight) in enumerate(columns):
            ctk.CTkLabel(
                self.header, text=title.upper(), font=fonts.font(11, "bold"),
                text_color=COLORS["text_muted"], anchor="w",
            ).grid(row=0, column=index, sticky="w", padx=(16, 8))
        ctk.CTkFrame(self.header, height=1, fg_color=COLORS["border"]).place(
            relx=0, rely=1.0, relwidth=1.0, anchor="sw"
        )

        self.body = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.body.pack(fill="x", expand=True)

    def _setup_columns(self, frame):
        for index, (_title, _key, minsize, weight) in enumerate(self.columns):
            frame.grid_columnconfigure(index, minsize=minsize, weight=weight)
        frame.grid_rowconfigure(0, weight=1)
        if self.has_actions:
            frame.grid_columnconfigure(len(self.columns), minsize=130, weight=0)

    def set_rows(self, rows):
        for child in self.body.winfo_children():
            child.destroy()

        if not rows:
            ctk.CTkLabel(
                self.body, text="No records found.", font=fonts.font(13),
                text_color=COLORS["text_muted"],
            ).pack(anchor="w", padx=16, pady=24)
            return

        for row_index, row in enumerate(rows):
            row_frame = ctk.CTkFrame(self.body, fg_color="transparent", height=46)
            row_frame.pack(fill="x")
            row_frame.pack_propagate(False)
            self._setup_columns(row_frame)

            for index, (_title, key, _minsize, _weight) in enumerate(self.columns):
                value = row.get(key)
                if key in self.badge_keys:
                    fg, bg = colors.badge_style(value)
                    ctk.CTkLabel(
                        row_frame, text=str(value or "").title(), font=fonts.font(12),
                        text_color=fg, fg_color=bg, corner_radius=11, height=22, width=84,
                    ).grid(row=0, column=index, sticky="w", padx=(16, 8))
                else:
                    display = helpers.text(value)
                    if hasattr(value, "isoformat"):
                        display = value.isoformat()
                    if len(display) > 38:
                        display = display[:37] + "…"
                    ctk.CTkLabel(
                        row_frame, text=display, font=fonts.font(13),
                        text_color=COLORS["text"], anchor="w",
                    ).grid(row=0, column=index, sticky="w", padx=(16, 8))

            if self.has_actions:
                actions = ctk.CTkFrame(row_frame, fg_color="transparent")
                actions.grid(row=0, column=len(self.columns), sticky="w", padx=(8, 8))
                if self.on_edit:
                    ctk.CTkButton(
                        actions, text="Edit", width=46, height=26, corner_radius=6,
                        fg_color="transparent", hover_color=COLORS["surface2"],
                        text_color=COLORS["purple_light"], font=fonts.font(12),
                        command=lambda item=row: self.on_edit(item),
                    ).pack(side="left")
                if self.on_delete:
                    ctk.CTkButton(
                        actions, text="Delete", width=54, height=26, corner_radius=6,
                        fg_color="transparent", hover_color=COLORS["surface2"],
                        text_color=COLORS["danger"], font=fonts.font(12),
                        command=lambda item=row: self.on_delete(item),
                    ).pack(side="left")

            if row_index < len(rows) - 1:
                ctk.CTkFrame(row_frame, height=1, fg_color=COLORS["border"]).place(
                    relx=0, rely=1.0, relwidth=1.0, anchor="sw"
                )
