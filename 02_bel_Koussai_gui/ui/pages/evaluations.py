import customtkinter as ctk
from tkinter import messagebox

from controllers import evaluation_controller
from ui.components.dialogs import FormDialog
from ui.components.page import Page

COLUMNS = [
    ("Intern #", "internship_id", 85, 0),
    ("Student", "student_name", 150, 2),
    ("Offer", "offer_title", 140, 2),
    ("Supervisor", "supervisor_name", 150, 2),
    ("Score", "score", 60, 0),
    ("Date", "eval_date", 95, 0),
    ("Comments", "comments", 180, 2),
]

EDIT_FIELDS = [
    {"key": "supervisor_name", "label": "Supervisor name", "required": True,
     "placeholder": "e.g. Dr. Benali"},
    {"key": "score", "label": "Score (0 - 20)", "type": "score", "required": True,
     "placeholder": "e.g. 15.5"},
    {"key": "comments", "label": "Comments", "type": "text"},
]


class EvaluationsPage(Page):
    def _build(self):
        self.build_toolbar("+ New Evaluation", self._add)
        self.build_table(COLUMNS)

    def refresh(self):
        try:
            rows = evaluation_controller.list_evaluations(self.search_text)
        except Exception as err:
            messagebox.showerror("Database error", str(err), parent=self.winfo_toplevel())
            rows = []
        self._set_rows(rows, "evaluation(s)")

    def _add(self):
        top = self.winfo_toplevel()
        try:
            internships = evaluation_controller.list_evaluable_internships()
        except Exception as err:
            messagebox.showerror("Database error", str(err), parent=top)
            return
        if not internships:
            messagebox.showinfo(
                "No eligible internships",
                "There are no non-cancelled internships without an evaluation yet.",
                parent=top,
            )
            return

        choices = [
            (f"#{i['internship_id']} {i['student_name']} — {i['offer_title']} ({i['company_name']})",
             i["internship_id"])
            for i in internships
        ]
        fields = [
            {"key": "internship_id", "label": "Internship", "type": "choice",
             "choices": choices, "required": True},
        ] + EDIT_FIELDS
        FormDialog(self, "New Evaluation", fields, self._create)

    def _create(self, values):
        evaluation_controller.create_evaluation(values)
        self.refresh()

    def _edit(self, row):
        initial = {
            "supervisor_name": row.get("supervisor_name") or "",
            "score": str(row.get("score")) if row.get("score") is not None else "",
            "comments": row.get("comments") or "",
        }
        FormDialog(
            self, "Edit Evaluation", EDIT_FIELDS,
            lambda values: self._update(row["internship_id"], values),
            initial=initial,
        )

    def _update(self, internship_id, values):
        evaluation_controller.update_evaluation(internship_id, values)
        self.refresh()

    def _delete(self, row):
        if not messagebox.askyesno(
            "Delete evaluation", "Delete this evaluation?",
            parent=self.winfo_toplevel(),
        ):
            return
        try:
            evaluation_controller.delete_evaluation(row["internship_id"])
        except Exception as err:
            messagebox.showerror("Could not delete", str(err), parent=self.winfo_toplevel())
            return
        self.refresh()
