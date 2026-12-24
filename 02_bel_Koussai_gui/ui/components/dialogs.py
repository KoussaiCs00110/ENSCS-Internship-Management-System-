import customtkinter as ctk
from tkinter import messagebox

from app.config import COLORS
from ui.components import form_fields
from ui.styles import fonts, theme
from utils import validators


class FormDialog(ctk.CTkToplevel):
    """Modal create/edit form.

    Each field is a dict:
      key      - result dictionary key
      label    - field caption
      type     - entry | text | choice | date | int | score
      required - show * and block empty values
      choices  - [(label, value), ...] for type="choice"
      placeholder - hint text for entries
    """

    def __init__(self, parent, title, fields, on_submit, initial=None, submit_text="Save"):
        super().__init__(parent)
        self.title(title)
        self.fields = fields
        self.on_submit = on_submit
        self.initial = initial or {}
        self.widgets = {}
        self.mapping = {}

        self.configure(fg_color=COLORS["background"])
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())

        body = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                            border_width=1, border_color=COLORS["border"])
        body.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(body, text=title, font=fonts.font(18, "bold"),
                     text_color=COLORS["text"], anchor="w").pack(fill="x", padx=22, pady=(18, 4))

        form = ctk.CTkFrame(body, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=22, pady=(0, 4))

        for field in fields:
            ftype = field.get("type", "entry")
            caption = field["label"] + (" *" if field.get("required") else "")
            form_fields.label(form, caption).pack(fill="x", pady=(8, 4))

            if ftype == "text":
                control = form_fields.textbox(form, self.initial.get(field["key"], ""))
                control.pack(fill="x")
            elif ftype == "choice":
                choices = field.get("choices") or [("", "")]
                labels = [str(label) for label, _ in choices]
                self.mapping[field["key"]] = {str(label): value for label, value in choices}
                current = self.initial.get(field["key"])
                current_label = next(
                    (label for label, value in choices if value == current), None
                )
                control = form_fields.combo(form, labels, current_label)
                control.pack(fill="x")
            else:
                control = form_fields.entry(
                    form, field.get("placeholder", ""), self.initial.get(field["key"], "")
                )
                control.pack(fill="x")
            self.widgets[field["key"]] = (ftype, control)

        buttons = ctk.CTkFrame(body, fg_color="transparent")
        buttons.pack(fill="x", padx=22, pady=(10, 18))
        ctk.CTkButton(buttons, text="Cancel", width=100, command=self.destroy,
                      font=fonts.font(13), **theme.SECONDARY_BUTTON_STYLE).pack(side="right")
        ctk.CTkButton(buttons, text=submit_text, width=120, command=self._submit,
                      font=fonts.font(13, "bold"), **theme.PRIMARY_BUTTON_STYLE).pack(side="right", padx=(0, 10))

        width = 520
        self.update_idletasks()
        height = max(self.winfo_reqheight(), 210)
        top = parent.winfo_toplevel()
        x = top.winfo_rootx() + (top.winfo_width() - width) // 2
        y = top.winfo_rooty() + (top.winfo_height() - height) // 2
        self.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")

        self.bind("<Escape>", lambda _e: self.destroy())
        self.after(80, self._grab)

    def _grab(self):
        if not self.winfo_exists():
            return
        try:
            self.grab_set()
            self.focus_force()
        except Exception:
            self.after(80, self._grab)

    def _submit(self):
        values = {}
        for field in self.fields:
            key = field["key"]
            ftype, control = self.widgets[key]
            if ftype == "text":
                raw = control.get("1.0", "end").strip()
            elif ftype == "choice":
                raw = self.mapping[key].get(control.get())
            else:
                raw = control.get().strip()

            if field.get("required") and (raw is None or (isinstance(raw, str) and raw == "")):
                messagebox.showwarning(
                    "Missing field", f"{field['label']} is required.", parent=self
                )
                return
            try:
                if ftype == "date" and raw:
                    raw = validators.parse_date(raw)
                elif ftype == "int" and raw != "":
                    raw = validators.parse_int(raw, field["label"])
                elif ftype == "score" and raw != "":
                    raw = validators.parse_score(raw)
            except ValueError as err:
                messagebox.showerror("Invalid input", str(err), parent=self)
                return
            values[key] = raw

        try:
            self.on_submit(values)
        except Exception as err:
            messagebox.showerror("Could not save", str(err), parent=self)
            return
        self.destroy()
