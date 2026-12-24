import customtkinter as ctk
from tkinter import messagebox

from controllers import student_controller
from ui.components.dialogs import FormDialog
from ui.components.page import Page

COLUMNS = [
    ("ID", "student_id", 60, 0),
    ("Full name", "full_name", 180, 2),
    ("Email", "email", 230, 2),
    ("Program", "program", 170, 2),
    ("Year", "year", 70, 0),
]

FIELDS = [
    {"key": "full_name", "label": "Full name", "required": True, "placeholder": "e.g. Amira Haddad"},
    {"key": "email", "label": "Email", "required": True, "placeholder": "name@enscs.edu.dz"},
    {"key": "program", "label": "Program", "required": True, "placeholder": "e.g. Computer Science"},
    {"key": "year", "label": "Year (1-5)", "type": "int", "required": True, "placeholder": "1"},
]


class StudentsPage(Page):
    def _build(self):
        self.build_toolbar("+ New Student", self._add)
        self.build_table(COLUMNS)

    def refresh(self):
        try:
            rows = student_controller.list_students(self.search_text)
        except Exception as err:
            messagebox.showerror("Database error", str(err), parent=self.winfo_toplevel())
            rows = []
        self._set_rows(rows, "student(s)")

    def _add(self):
        FormDialog(self, "New Student", FIELDS, self._create)

    def _create(self, values):
        student_controller.create_student(values)
        self.refresh()

    def _edit(self, row):
        initial = {key: row.get(key) for key in ("full_name", "email", "program", "year")}
        FormDialog(
            self, "Edit Student", FIELDS,
            lambda values: self._update(row["student_id"], values),
            initial=initial,
        )

    def _update(self, student_id, values):
        student_controller.update_student(student_id, values)
        self.refresh()

    def _delete(self, row):
        if not messagebox.askyesno(
            "Delete student", f"Delete {row['full_name']}?",
            parent=self.winfo_toplevel(),
        ):
            return
        try:
            student_controller.delete_student(row["student_id"])
        except Exception as err:
            messagebox.showerror("Could not delete", str(err), parent=self.winfo_toplevel())
            return
        self.refresh()
