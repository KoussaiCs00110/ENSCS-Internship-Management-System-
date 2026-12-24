import customtkinter as ctk
from tkinter import messagebox

from controllers import internship_controller
from ui.components.dialogs import FormDialog
from ui.components.page import Page

COLUMNS = [
    ("ID", "internship_id", 55, 0),
    ("Student", "student_name", 170, 2),
    ("Offer", "offer_title", 160, 2),
    ("Company", "company_name", 140, 2),
    ("Start", "start_date", 95, 0),
    ("End", "end_date", 95, 0),
    ("Status", "status", 110, 0),
]

TRANSITIONS = {
    "ACTIVE": ["ACTIVE", "VALIDATED", "CANCELLED"],
    "VALIDATED": ["VALIDATED", "COMPLETED", "CANCELLED"],
    "COMPLETED": ["COMPLETED"],
    "CANCELLED": ["CANCELLED"],
}


class InternshipsPage(Page):
    def _build(self):
        self.build_toolbar()
        self.build_table(COLUMNS, badge_keys=("status",))

    def refresh(self):
        try:
            rows = internship_controller.list_internships(self.search_text)
        except Exception as err:
            messagebox.showerror("Database error", str(err), parent=self.winfo_toplevel())
            rows = []
        self.table.set_rows(rows)
        self.count_label.configure(
            text=f"{len(rows)} internship(s) — created automatically when an application is accepted"
        )

    def _edit(self, row):
        top = self.winfo_toplevel()
        allowed = TRANSITIONS.get(row["status"], [row["status"]])
        if len(allowed) == 1:
            messagebox.showinfo(
                "Internship locked",
                f"This internship is {row['status']} and can no longer change status.",
                parent=top,
            )
            return
        fields = [{
            "key": "status", "label": "Status", "type": "choice",
            "choices": [(status.title(), status) for status in allowed],
            "required": True,
        }]
        FormDialog(
            self, "Update Internship Status", fields,
            lambda values: self._update_status(row, values),
            initial={"status": row["status"]},
        )

    def _update_status(self, row, values):
        internship_controller.update_status(row["internship_id"], values["status"])
        self.refresh()

    def _delete(self, row):
        if not messagebox.askyesno(
            "Delete internship",
            "Delete this internship and its evaluation (if any)?",
            parent=self.winfo_toplevel(),
        ):
            return
        try:
            internship_controller.delete_internship(row["internship_id"])
        except Exception as err:
            messagebox.showerror("Could not delete", str(err), parent=self.winfo_toplevel())
            return
        self.refresh()
