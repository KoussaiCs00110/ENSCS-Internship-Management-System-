import customtkinter as ctk
from tkinter import messagebox

from controllers import company_controller
from ui.components.dialogs import FormDialog
from ui.components.page import Page

COLUMNS = [
    ("ID", "company_id", 55, 0),
    ("Name", "name", 170, 2),
    ("Sector", "sector", 150, 2),
    ("Phone", "phone", 120, 1),
    ("Email", "email", 190, 2),
    ("Address", "address", 190, 2),
]

FIELDS = [
    {"key": "name", "label": "Company name", "required": True, "placeholder": "e.g. Sonatrach"},
    {"key": "sector", "label": "Sector", "placeholder": "e.g. Telecommunications"},
    {"key": "phone", "label": "Phone", "placeholder": "e.g. 021 00 00 00"},
    {"key": "email", "label": "Email", "placeholder": "contact@company.dz"},
    {"key": "address", "label": "Address", "placeholder": "City, Country"},
]


class CompaniesPage(Page):
    def _build(self):
        self.build_toolbar("+ New Company", self._add)
        self.build_table(COLUMNS)

    def refresh(self):
        try:
            rows = company_controller.list_companies(self.search_text)
        except Exception as err:
            messagebox.showerror("Database error", str(err), parent=self.winfo_toplevel())
            rows = []
        self._set_rows(rows, "company(ies)")

    def _add(self):
        FormDialog(self, "New Company", FIELDS, self._create)

    def _create(self, values):
        company_controller.create_company(values)
        self.refresh()

    def _edit(self, row):
        initial = {key: row.get(key) for key in ("name", "sector", "phone", "email", "address")}
        FormDialog(
            self, "Edit Company", FIELDS,
            lambda values: self._update(row["company_id"], values),
            initial=initial,
        )

    def _update(self, company_id, values):
        company_controller.update_company(company_id, values)
        self.refresh()

    def _delete(self, row):
        if not messagebox.askyesno(
            "Delete company", f"Delete {row['name']}?",
            parent=self.winfo_toplevel(),
        ):
            return
        try:
            company_controller.delete_company(row["company_id"])
        except Exception as err:
            messagebox.showerror("Could not delete", str(err), parent=self.winfo_toplevel())
            return
        self.refresh()
