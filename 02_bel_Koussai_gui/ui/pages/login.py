import customtkinter as ctk
from tkinter import messagebox

from app.config import COLORS
from controllers import auth_controller
from ui.styles import fonts, theme


class LoginPage(ctk.CTkFrame):
    def __init__(self, parent, on_success):
        super().__init__(parent, fg_color=COLORS["background"], corner_radius=0)
        self.on_success = on_success

        card = ctk.CTkFrame(
            self, width=440, height=520, fg_color=COLORS["surface"],
            corner_radius=16, border_width=1, border_color=COLORS["border"],
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        ctk.CTkLabel(
            card, image=theme.logo_image(72), text="", width=72, height=72,
            fg_color="transparent",
        ).pack(pady=(28, 10))
        ctk.CTkLabel(
            card, text="InternHub", font=fonts.font(26, "bold"), text_color=COLORS["text"],
        ).pack()
        ctk.CTkLabel(
            card, text="ENSCS Internship Management System", font=fonts.font(13),
            text_color=COLORS["text_muted"],
        ).pack(pady=(4, 28))

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(fill="x", padx=40)

        ctk.CTkLabel(
            form, text="EMAIL", font=fonts.font(11, "bold"),
            text_color=COLORS["text_muted"], anchor="w",
        ).pack(fill="x")
        self.email = ctk.CTkEntry(
            form, placeholder_text="admin1@enscs.edu.dz", font=fonts.font(13), **theme.ENTRY_STYLE,
        )
        self.email.configure(height=40)
        self.email.pack(fill="x", pady=(6, 16))

        ctk.CTkLabel(
            form, text="PASSWORD", font=fonts.font(11, "bold"),
            text_color=COLORS["text_muted"], anchor="w",
        ).pack(fill="x")
        self.password = ctk.CTkEntry(
            form, placeholder_text="••••••••", show="•",
            font=fonts.font(13), **theme.ENTRY_STYLE,
        )
        self.password.configure(height=40)
        self.password.pack(fill="x", pady=(6, 26))

        self.button = ctk.CTkButton(
            form, text="Sign in", height=42, corner_radius=8,
            fg_color=COLORS["purple"], hover_color=theme.PURPLE_HOVER,
            text_color="#ffffff", font=fonts.font(14, "bold"), command=self._submit,
        )
        self.button.pack(fill="x")

        ctk.CTkLabel(
            card, text="Access is restricted to internship office administrators.",
            font=fonts.font(11), text_color=COLORS["text_muted"],
        ).pack(side="bottom", pady=24)

        self.email.bind("<Return>", lambda _e: self.password.focus_set())
        self.password.bind("<Return>", lambda _e: self._submit())

    def _submit(self):
        email = self.email.get().strip()
        password = self.password.get()
        if not email or not password:
            messagebox.showwarning(
                "Missing credentials", "Please enter your email and password.",
                parent=self.winfo_toplevel(),
            )
            return

        self.button.configure(state="disabled", text="Signing in…")
        self.update_idletasks()
        try:
            admin = auth_controller.login(email, password)
        except Exception as err:
            self.button.configure(state="normal", text="Sign in")
            messagebox.showerror("Connection error", str(err), parent=self.winfo_toplevel())
            return

        self.button.configure(state="normal", text="Sign in")
        if not admin:
            messagebox.showerror(
                "Login failed", "Invalid email or password.", parent=self.winfo_toplevel()
            )
            self.password.delete(0, "end")
            self.password.focus_set()
            return
        self.on_success(admin)
