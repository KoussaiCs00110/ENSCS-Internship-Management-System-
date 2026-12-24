import customtkinter as ctk
from tkinter import messagebox

from controllers import company_controller, offer_controller
from ui.components.dialogs import FormDialog
from ui.components.page import Page

COLUMNS = [
    ("ID", "offer_id", 50, 0),
    ("Title", "title", 160, 2),
    ("Company", "company_name", 140, 2),
    ("Location", "location", 100, 1),
    ("Start", "start_date", 90, 0),
    ("End", "end_date", 90, 0),
    ("Cap.", "capacity", 55, 0),
    ("Left", "remaining_places", 55, 0),
    ("Status", "status", 110, 0),
]

OFFER_FIELDS = [
    {"key": "title", "label": "Title", "required": True, "placeholder": "e.g. Backend Intern"},
    {"key": "description", "label": "Description", "type": "text"},
    {"key": "location", "label": "Location", "placeholder": "e.g. Algiers"},
    {"key": "start_date", "label": "Start date", "type": "date", "required": True, "placeholder": "YYYY-MM-DD"},
    {"key": "end_date", "label": "End date", "type": "date", "required": True, "placeholder": "YYYY-MM-DD"},
    {"key": "capacity", "label": "Capacity", "type": "int", "required": True, "placeholder": "e.g. 3"},
    {
        "key": "status", "label": "Status", "type": "choice",
        "choices": [("Open", "OPEN"), ("Closed", "CLOSED")],
    },
]


def open_offer_dialog(parent, offer=None, on_saved=None):
    """Open the create/edit offer form (also used by the topbar + New Offer button)."""
    top = parent.winfo_toplevel()
    try:
        companies = company_controller.list_companies("")
    except Exception as err:
        messagebox.showerror("Database error", str(err), parent=top)
        return
    choices = [(company["name"], company["company_id"]) for company in companies]

    if offer is None:
        if not choices:
            messagebox.showwarning(
                "No companies", "Add a company before creating an offer.", parent=top
            )
            return
        fields = [
            {"key": "company_id", "label": "Company", "type": "choice",
             "choices": choices, "required": True}
        ] + OFFER_FIELDS
        initial = {"status": "OPEN"}

        def submit(values):
            offer_controller.create_offer(values)
            if on_saved:
                on_saved()

        FormDialog(parent, "New Offer", fields, submit, initial=initial)
        return

    initial = {
        "title": offer["title"],
        "description": offer.get("description") or "",
        "location": offer.get("location") or "",
        "start_date": offer["start_date"].isoformat() if offer.get("start_date") else "",
        "end_date": offer["end_date"].isoformat() if offer.get("end_date") else "",
        "capacity": offer["capacity"],
        "status": offer["status"],
    }

    def submit(values):
        values["company_id"] = offer["company_id"]
        offer_controller.update_offer(offer["offer_id"], values)
        if on_saved:
            on_saved()

    FormDialog(parent, "Edit Offer", OFFER_FIELDS, submit, initial=initial)


class OffersPage(Page):
    def _build(self):
        self.build_toolbar("+ New Offer", self._add)
        self.build_table(COLUMNS, badge_keys=("status",))

    def refresh(self):
        try:
            rows = offer_controller.list_offers(self.search_text)
        except Exception as err:
            messagebox.showerror("Database error", str(err), parent=self.winfo_toplevel())
            rows = []
        self._set_rows(rows, "offer(s)")

    def _add(self):
        open_offer_dialog(self, on_saved=self.refresh)

    def _edit(self, row):
        open_offer_dialog(self, offer=row, on_saved=self.refresh)

    def _delete(self, row):
        if not messagebox.askyesno(
            "Delete offer", f"Delete offer '{row['title']}'?",
            parent=self.winfo_toplevel(),
        ):
            return
        try:
            offer_controller.delete_offer(row["offer_id"])
        except Exception as err:
            messagebox.showerror("Could not delete", str(err), parent=self.winfo_toplevel())
            return
        self.refresh()
