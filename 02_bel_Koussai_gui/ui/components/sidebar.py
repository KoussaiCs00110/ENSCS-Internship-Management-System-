import tkinter as tk

import customtkinter as ctk

from app.config import COLORS
from ui.styles import fonts, theme

NAV_ITEMS = [
    "Dashboard",
    "Students",
    "Companies",
    "Offers",
    "Applications",
    "Internships",
    "Evaluations",
]


class Sidebar(ctk.CTkFrame):
    """Fixed 240px sidebar matching the InternHub mock-up."""

    def __init__(self, parent, admin, on_navigate, on_logout):
        super().__init__(parent, width=240, fg_color=COLORS["surface"], corner_radius=0)
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.items = {}

        ctk.CTkLabel(
            self, image=theme.logo_image(32), text="", width=32, height=32,
            fg_color="transparent",
        ).place(x=24, y=24)
        ctk.CTkLabel(
            self, text="InternHub", font=fonts.font(16, "bold"),
            text_color=COLORS["text"], anchor="w",
        ).place(x=66, y=27)

        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", padx=16, pady=(76, 0))

        for name in NAV_ITEMS:
            row = ctk.CTkFrame(nav, height=38, corner_radius=8, fg_color="transparent")
            row.pack(fill="x", pady=(0, 10))
            row.pack_propagate(False)

            bar = ctk.CTkFrame(row, width=2, height=38, corner_radius=0, fg_color=COLORS["purple"])
            canvas = tk.Canvas(
                row, width=16, height=16, highlightthickness=0, bd=0, bg=COLORS["surface"],
            )
            canvas.place(x=12, y=11)
            oval = canvas.create_oval(2, 2, 14, 14, outline=COLORS["text_muted"], width=2)
            label = ctk.CTkLabel(
                row, text=name, font=fonts.font(14),
                text_color=COLORS["text_muted"], anchor="w",
            )
            label.place(x=40, rely=0.5, anchor="w")

            self.items[name] = (row, bar, canvas, oval, label)
            for widget in (row, canvas, label):
                widget.bind("<Button-1>", lambda _event, n=name: self.on_navigate(n))

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=16, pady=(0, 20))
        ctk.CTkFrame(footer, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=(0, 14))

        account = ctk.CTkFrame(footer, fg_color="transparent")
        account.pack(fill="x")
        ctk.CTkLabel(account, text="", width=30, height=30, corner_radius=15,
                     fg_color=COLORS["purple_dim"]).pack(side="left")

        info = ctk.CTkFrame(account, fg_color="transparent")
        info.pack(side="left", padx=(10, 0), fill="x", expand=True)
        ctk.CTkLabel(
            info, text=(admin or {}).get("full_name") or "Admin",
            font=fonts.font(13, "bold"), text_color=COLORS["text"], anchor="w",
        ).pack(fill="x")
        ctk.CTkLabel(
            info, text=(admin or {}).get("email") or "",
            font=fonts.font(11), text_color=COLORS["text_muted"], anchor="w",
        ).pack(fill="x")

        ctk.CTkButton(
            account, text="Log out", width=52, height=26, corner_radius=6,
            fg_color="transparent", hover_color=COLORS["surface2"],
            text_color=COLORS["purple_light"], font=fonts.font(11), command=on_logout,
        ).pack(side="right")

        # Right border line (1px) like the SVG sidebar stroke.
        ctk.CTkFrame(self, width=1, fg_color=COLORS["border"]).place(
            relx=1.0, y=0, relheight=1.0, anchor="ne"
        )

    def set_active(self, active_name):
        for name, (row, bar, canvas, oval, label) in self.items.items():
            active = name == active_name
            color = COLORS["surface2"] if active else COLORS["surface"]
            row.configure(fg_color=color)
            canvas.configure(bg=color)
            canvas.itemconfigure(
                oval, outline=COLORS["text"] if active else COLORS["text_muted"]
            )
            label.configure(
                text_color=COLORS["text"] if active else COLORS["text_muted"],
                font=fonts.font(14, "bold" if active else "normal"),
            )
            if active:
                bar.place(x=0, y=0)
            else:
                bar.place_forget()
