import customtkinter as ctk
from tkinter import messagebox

from app.config import COLORS
from controllers import dashboard_controller
from ui.components.page import Page
from ui.components.stat_card import StatCard
from ui.styles import colors, fonts
from utils import helpers

COLUMNS = [
    ("STUDENT", "student", 232, 1),
    ("OFFER", "offer", 240, 1),
    ("COMPANY", "company", 220, 1),
    ("APPLIED", "applied_date", 180, 1),
    ("STATUS", "status", 232, 1),
]


class DashboardPage(Page):
    def _build(self):
        self.recent = []

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.pack(fill="x", padx=28, pady=(40, 24))
        for index, width in enumerate((216, 216, 216, 236, 212)):
            cards.grid_columnconfigure(index, weight=width, minsize=width)

        self.students_card = StatCard(cards, "Students", 0, "Registered students", COLORS["text_muted"])
        self.companies_card = StatCard(cards, "Companies", 0, "Partner companies", COLORS["text_muted"])
        self.offers_card = StatCard(cards, "Active Offers", 0, "0 closing soon", COLORS["text_muted"])
        self.pending_card = StatCard(
            cards, "Pending Applications", 0, "Awaiting review", COLORS["warning"]
        )
        self.internships_card = StatCard(
            cards, "Ongoing Internships", 0, "On track", COLORS["success"]
        )

        stat_cards = [
            self.students_card, self.companies_card, self.offers_card,
            self.pending_card, self.internships_card,
        ]
        for index, card in enumerate(stat_cards):
            if index == 0:
                padx = (0, 6)
            elif index == len(stat_cards) - 1:
                padx = (6, 0)
            else:
                padx = (6, 6)
            card.grid(row=0, column=index, sticky="ew", padx=padx)

        panel = ctk.CTkFrame(
            self, fg_color=COLORS["surface"], corner_radius=12,
            border_width=1, border_color=COLORS["border"], height=320,
        )
        panel.pack(fill="x", padx=28, pady=(0, 28))
        panel.pack_propagate(False)

        header = ctk.CTkFrame(panel, fg_color="transparent", height=46)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(
            header, text="Recent Applications", font=fonts.font(14, "bold"),
            text_color=COLORS["text"], anchor="w",
        ).place(x=20, rely=0.5, anchor="w")
        ctk.CTkButton(
            header, text="View all", width=70, height=28, corner_radius=6,
            fg_color="transparent", hover_color=COLORS["surface2"],
            text_color=COLORS["purple_light"], font=fonts.font(13),
            command=lambda: self.shell.navigate("Applications"),
        ).place(relx=1.0, x=-20, rely=0.5, anchor="e")
        ctk.CTkFrame(header, height=1, fg_color=COLORS["border"]).place(
            relx=0, rely=1.0, relwidth=1.0, anchor="sw"
        )

        table = ctk.CTkFrame(panel, fg_color="transparent")
        table.pack(fill="both", expand=True, padx=20)
        for index, (_title, _key, minsize, weight) in enumerate(COLUMNS):
            table.grid_columnconfigure(index, minsize=minsize, weight=weight)

        col_header = ctk.CTkFrame(table, fg_color="transparent", height=36)
        col_header.grid(row=0, column=0, columnspan=len(COLUMNS), sticky="ew")
        col_header.grid_propagate(False)
        self._configure_columns(col_header)
        for index, (title, _key, _minsize, _weight) in enumerate(COLUMNS):
            ctk.CTkLabel(
                col_header, text=title, font=fonts.font(11, "bold"),
                text_color=COLORS["text_muted"], anchor="w",
            ).grid(row=0, column=index, sticky="w")
        ctk.CTkFrame(col_header, height=1, fg_color=COLORS["border"]).place(
            relx=0, rely=1.0, relwidth=1.0, anchor="sw"
        )

        self.rows_frame = ctk.CTkFrame(table, fg_color="transparent")
        self.rows_frame.grid(row=1, column=0, columnspan=len(COLUMNS), sticky="ew")

    @staticmethod
    def _configure_columns(frame):
        for index, (_title, _key, minsize, weight) in enumerate(COLUMNS):
            frame.grid_columnconfigure(index, minsize=minsize, weight=weight)
        frame.grid_rowconfigure(0, weight=1)

    def refresh(self):
        try:
            data = dashboard_controller.get_dashboard()
        except Exception as err:
            messagebox.showerror("Database error", str(err), parent=self.winfo_toplevel())
            return

        self.students_card.update_values(
            data["students"], "Registered students", COLORS["text_muted"]
        )
        self.companies_card.update_values(
            data["companies"], "Partner companies", COLORS["text_muted"]
        )
        self.offers_card.update_values(
            data["active_offers"], f"{data['closing_soon']} closing soon", COLORS["text_muted"]
        )
        self.pending_card.update_values(
            data["pending_applications"], "Awaiting review", COLORS["warning"]
        )
        self.internships_card.update_values(
            data["ongoing_internships"], "On track", COLORS["success"]
        )
        self.recent = data["recent"]
        self._render_recent()

    def apply_search(self, text):
        self.search_text = text
        self._render_recent()

    def _render_recent(self):
        for child in self.rows_frame.winfo_children():
            child.destroy()

        query = self.search_text.lower().strip()
        rows = self.recent
        if query:
            rows = [
                row for row in rows
                if query in " ".join(
                    str(row.get(key, "")) for key in ("student", "offer", "company", "status")
                ).lower()
            ]

        if not rows:
            ctk.CTkLabel(
                self.rows_frame, text="No recent applications.", font=fonts.font(13),
                text_color=COLORS["text_muted"], anchor="w",
            ).pack(fill="x", pady=16)
            return

        for index, row in enumerate(rows):
            row_frame = ctk.CTkFrame(self.rows_frame, fg_color="transparent", height=46)
            row_frame.pack(fill="x")
            row_frame.pack_propagate(False)
            self._configure_columns(row_frame)

            for col, key in enumerate(("student", "offer", "company", "applied_date", "status")):
                if key == "status":
                    fg, bg = colors.badge_style(row["status"])
                    ctk.CTkLabel(
                        row_frame, text=str(row["status"] or "").title(), font=fonts.font(12),
                        text_color=fg, fg_color=bg, corner_radius=11, height=22, width=78,
                    ).grid(row=0, column=col, sticky="w")
                else:
                    value = (
                        helpers.format_date(row[key]) if key == "applied_date"
                        else helpers.text(row.get(key))
                    )
                    ctk.CTkLabel(
                        row_frame, text=value, font=fonts.font(13),
                        text_color=COLORS["text"], anchor="w",
                    ).grid(row=0, column=col, sticky="w")

            if index < len(rows) - 1:
                ctk.CTkFrame(row_frame, height=1, fg_color=COLORS["border"]).place(
                    relx=0, rely=1.0, relwidth=1.0, anchor="sw"
                )
