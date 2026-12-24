import customtkinter as ctk
from tkinter import messagebox

from controllers import application_controller, offer_controller, student_controller
from ui.components.dialogs import FormDialog
from ui.components.page import Page

COLUMNS = [
    ("Student", "student_name", 170, 2),
    ("Offer", "offer_title", 160, 2),
    ("Company", "company_name", 140, 2),
    ("Applied", "applied_date", 95, 0),
    ("Status", "status", 105, 0),
]

STATUS_CHOICES = [
    ("Pending", "PENDING"),
    ("Accepted", "ACCEPTED"),
    ("Rejected", "REJECTED"),
    ("Withdrawn", "WITHDRAWN"),
]


class ApplicationsPage(Page):
    def _build(self):
        self.build_toolbar("+ New Application", self._add)
        self.build_table(COLUMNS, badge_keys=("status",))

    def refresh(self):
        try:
            rows = application_controller.list_applications(self.search_text)
        except Exception as err:
            messagebox.showerror("Database error", str(err), parent=self.winfo_toplevel())
            rows = []
        self._set_rows(rows, "application(s)")

    def _add(self):
        top = self.winfo_toplevel()
        try:
            students = student_controller.list_students("")
            offers = offer_controller.list_open_offers()
        except Exception as err:
            messagebox.showerror("Database error", str(err), parent=top)
            return
        if not students:
            messagebox.showwarning("No students", "Add a student first.", parent=top)
            return
        if not offers:
            messagebox.showwarning("No open offers", "There are no OPEN offers to apply to.", parent=top)
            return

        student_choices = [(f"{s['full_name']} ({s['email']})", s["student_id"]) for s in students]
        offer_choices = [
            (f"#{o['offer_id']} {o['title']} — {o['company_name']} ({o['remaining_places']} left)",
             o["offer_id"])
            for o in offers
        ]
        fields = [
            {"key": "student_id", "label": "Student", "type": "choice",
             "choices": student_choices, "required": True},
            {"key": "offer_id", "label": "Offer", "type": "choice",
             "choices": offer_choices, "required": True},
            {"key": "motivation", "label": "Motivation", "type": "text"},
        ]
        FormDialog(self, "New Application", fields, self._create)

    def _create(self, values):
        application_controller.create_application(values)
        self.refresh()

    def _edit(self, row):
        if row["status"] != "PENDING":
            messagebox.showinfo(
                "Application locked",
                "Only PENDING applications can change status.",
                parent=self.winfo_toplevel(),
            )
            return
        fields = [{
            "key": "status", "label": "Status", "type": "choice",
            "choices": STATUS_CHOICES, "required": True,
        }]
        FormDialog(
            self, "Update Application Status", fields,
            lambda values: self._update_status(row, values),
            initial={"status": row["status"]},
        )

    def _update_status(self, row, values):
        application_controller.update_status(row["student_id"], row["offer_id"], values["status"])
        self.refresh()

    def _delete(self, row):
        if not messagebox.askyesno(
            "Delete application",
            f"Delete application of {row['student_name']} for '{row['offer_title']}'?",
            parent=self.winfo_toplevel(),
        ):
            return
        try:
            application_controller.delete_application(row["student_id"], row["offer_id"])
        except Exception as err:
            messagebox.showerror("Could not delete", str(err), parent=self.winfo_toplevel())
            return
        self.refresh()
