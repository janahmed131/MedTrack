import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, Dropdown, DataTable, info_dialog, page_header
from backend import sample_data as data


class InventoryPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        page_header(self, "Inventory", "Stock quantities, batches and expiry dates")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30, pady=(0, 12))
        self.search = TextEntry(bar, "🔍  Search medicine…", width=240)
        self.search.pack(side="left")
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        refresh = lambda v: self.refresh()
        self.category = Dropdown(bar, ["All categories"] + data.CATEGORIES, refresh, width=160)
        self.stock = Dropdown(bar, ["All stock", "In stock", "Low stock", "Out of stock"], refresh, width=140)
        self.expiry = Dropdown(bar, ["All expiry", "Valid", "Near expiry", "Expired"], refresh, width=140)
        for w in (self.category, self.stock, self.expiry):
            w.pack(side="left", padx=(10, 0))
        Btn(bar, "View Batch Details", self.details, kind="info", width=170).pack(side="right")

        card = Card(self)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 26))
        self.table = DataTable(card.body, ["Medicine", "Batch", "Category", "Qty", "Expiry", "Days left", "Stock", "Expiry status"],
                               [3, 1, 2, 1, 2, 1, 2, 2])
        self.table.pack(fill="both", expand=True, padx=16, pady=16)
        self.refresh()

    def refresh(self):
        minimum = {m[0]: m[5] for m in data.get_medicines()}
        q, rows = self.search.get().lower(), []
        for name, batch, cat, qty, expiry, days in data.get_inventory():
            stock = data.stock_status(qty, minimum.get(name, 0))
            exp = data.expiry_status(days)
            if q and q not in name.lower():
                continue
            if self.category.get() not in ("All categories", cat):
                continue
            if self.stock.get() not in ("All stock", stock[0]):
                continue
            if self.expiry.get() not in ("All expiry", exp[0]):
                continue
            rows.append((name, batch, cat, qty, expiry.strftime("%d/%m/%Y"),
                         days if days >= 0 else f"{-days}d ago", stock, exp))
        self.table.set_rows(rows)

    def details(self):
        if not self.table.selected:
            return self.app.toast("Select a batch first", "warn")
        name, batch, cat, qty, expiry, days = self.table.selected[:6]
        info_dialog(self, "Batch details", [("Medicine", name), ("Batch number", batch), ("Category", cat),
                                            ("Quantity", qty), ("Expiry date", expiry), ("Days left", days)])
