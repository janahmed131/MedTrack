import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, Dropdown, DataTable, FormDialog, confirm, page_header
from backend import sample_data as data

FIELDS = [("Medicine name", "entry"), ("Category", "combo", data.CATEGORIES),
          ("Manufacturer", "entry"), ("Selling price", "entry"), ("Minimum stock", "entry")]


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
        self.category = Dropdown(bar, ["All categories"] + data.CATEGORIES, lambda v: self.refresh())
        self.category.pack(side="left", padx=10)
        Btn(bar, "＋ Add Medicine", self.add, width=150).pack(side="right")
        Btn(bar, "Edit", self.edit, kind="info", width=90).pack(side="right", padx=8)
        Btn(bar, "Delete", self.delete, kind="danger", width=90).pack(side="right")

        card = Card(self)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 26))
        self.table = DataTable(card.body, ["Medicine", "Category", "Manufacturer", "Price", "Stock", "Status"],
                               [3, 2, 2, 2, 1, 2])
        self.table.pack(fill="both", expand=True, padx=16, pady=16)
        self.refresh()

    def refresh(self):
        q, cat, rows = self.search.get().lower(), self.category.get(), []
        for name, c, maker, price, stock, minimum in data.get_medicines():
            if q and q not in name.lower():
                continue
            if cat != "All categories" and c != cat:
                continue
            rows.append((name, c, maker, f"{price:g} EGP", stock, data.stock_status(stock, minimum)))
        self.table.set_rows(rows)

    # ---------- actions (later: replace data.* with real backend calls)
    def add(self):
        def save(d):
            try:
                row = [d["Medicine name"], d["Category"], d["Manufacturer"],
                       float(d["Selling price"]), 0, int(d["Minimum stock"])]
            except ValueError:
                return "Price and minimum stock must be numbers"
            data.add_medicine(row)
            self.refresh()
            self.app.toast("Medicine added successfully")
        FormDialog(self, "Add Medicine", FIELDS, save)

    def edit(self):
        if not self.table.selected:
            return self.app.toast("Select a medicine first", "warn")
        old = next(m for m in data.get_medicines() if m[0] == self.table.selected[0])

        def save(d):
            try:
                row = [d["Medicine name"], d["Category"], d["Manufacturer"],
                       float(d["Selling price"]), old[4], int(d["Minimum stock"])]
            except ValueError:
                return "Price and minimum stock must be numbers"
            data.update_medicine(old[0], row)
            self.refresh()
            self.app.toast("Medicine updated")
        values = {"Medicine name": old[0], "Category": old[1], "Manufacturer": old[2],
                  "Selling price": f"{old[3]:g}", "Minimum stock": old[5]}
        FormDialog(self, "Edit Medicine", FIELDS, save, values)

    def delete(self):
        if not self.table.selected:
            return self.app.toast("Select a medicine first", "warn")
        name = self.table.selected[0]
        confirm(self, f"Delete “{name}” from the catalog?",
                lambda: (data.delete_medicine(name), self.refresh(), self.app.toast("Medicine deleted", "danger")))
