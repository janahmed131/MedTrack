from datetime import date
import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, Dropdown, DataTable, FormDialog, confirm, page_header
from services import data_service as data

EXPIRY_LABEL = "Expiry date (YYYY-MM-DD)"


def form_fields():
    return [("Medicine name", "entry"), ("Category", "combo", data.get_category_names()),
            ("Selling price", "entry"), ("Quantity in stock", "entry"),
            ("Minimum stock", "entry"), (EXPIRY_LABEL, "entry")]


def read_form(d):
    """Turns the form text into the values the backend expects (or None if a number is invalid)."""
    try:
        return (d["Medicine name"], d["Category"], float(d["Selling price"]),
                int(d["Quantity in stock"]), int(d["Minimum stock"]), d[EXPIRY_LABEL])
    except ValueError:
        return None


class MedicinePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        page_header(self, "Medicines", "Browse and manage the medicine catalog")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30, pady=(0, 12))
        self.search = TextEntry(bar, "🔍  Search medicine…", width=280)
        self.search.pack(side="left")
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        self.category = Dropdown(bar, ["All categories"] + data.get_category_names(), lambda v: self.refresh(), width=200)
        self.category.pack(side="left", padx=10)
        if app.is_admin():               # only admins can add, edit or delete medicines
            Btn(bar, "＋ Add Medicine", self.add, width=150).pack(side="right")
            Btn(bar, "Edit", self.edit, kind="info", width=90).pack(side="right", padx=8)
            Btn(bar, "Delete", self.delete, kind="danger", width=90).pack(side="right")

        card = Card(self)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 26))
        self.table = DataTable(card.body, ["Medicine", "Category", "Price", "Stock", "Expiry", "Status"], [3, 2, 1, 1, 2, 2])
        self.table.pack(fill="both", expand=True, padx=16, pady=16)
        self.refresh()

    def refresh(self):
        q, cat, rows, ids = self.search.get().lower(), self.category.get(), [], []
        for mid, name, c, price, stock, minimum, expiry in data.get_medicines():
            if q and q not in name.lower():
                continue
            if cat != "All categories" and c != cat:
                continue
            status = ("Expired", "danger") if expiry < date.today().isoformat() else data.stock_status(stock, minimum)
            rows.append((name, c, f"{price:g} EGP", stock, data.fmt_date(expiry), status))
            ids.append(mid)
        self.table.set_rows(rows, ids)

    def add(self):

        def save(d):
            values = read_form(d)
            if values is None:
                return "Price, quantity and minimum stock must be numbers"
            ok, msg = data.add_medicine(*values)            # Backend/medicine_backend.py
            if not ok:
                return msg
            self.refresh()
            self.app.toast(msg)
        FormDialog(self, "Add Medicine", form_fields(), save)

    def edit(self):
        mid = self.table.selected_id
        if mid is None:
            return self.app.toast("Select a medicine first", "warn")
        old = next(m for m in data.get_medicines() if m[0] == mid)

        def save(d):
            values = read_form(d)
            if values is None:
                return "Price, quantity and minimum stock must be numbers"
            ok, msg = data.update_medicine(mid, *values)
            if not ok:
                return msg
            self.refresh()
            self.app.toast(msg)
        FormDialog(self, "Edit Medicine", form_fields(), save,
                   {"Medicine name": old[1], "Category": old[2], "Selling price": f"{old[3]:g}",
                    "Quantity in stock": old[4], "Minimum stock": old[5], EXPIRY_LABEL: old[6]})

    def delete(self):
        if not self.app.is_admin():
            return self.app.toast("Only an Admin can delete medicines", "warn")
        mid = self.table.selected_id
        if mid is None:
            return self.app.toast("Select a medicine first", "warn")

        def do_delete():
            ok, msg = data.delete_medicine(mid)
            self.refresh()
            self.app.toast(msg, "danger" if ok else "warn")
        confirm(self, f"Delete “{self.table.selected[0]}” from the catalog?", do_delete)
