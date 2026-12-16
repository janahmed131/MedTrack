import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, Dropdown, DataTable, info_dialog, page_header
from services import data_service as data
#GUI2

class InventoryPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        page_header(self, "Inventory", "Stock quantities and expiry dates")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30, pady=(0, 12))
        self.search = TextEntry(bar, "🔍  Search medicine…", width=240)
        self.search.pack(side="left")
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        refresh = lambda v: self.refresh()
        self.category = Dropdown(bar, ["All categories"] + data.get_category_names(), refresh, width=180)
        self.stock = Dropdown(bar, ["All stock", "In stock", "Low stock", "Out of stock"], refresh, width=140)
        self.expiry = Dropdown(bar, ["All expiry", "Valid", "Near expiry", "Expired"], refresh, width=140)
        for w in (self.category, self.stock, self.expiry):
            w.pack(side="left", padx=(10, 0))
        Btn(bar, "View Details", self.details, kind="info", width=140).pack(side="right")

        card = Card(self)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 26))
        self.table = DataTable(card.body, ["Medicine", "Category", "Qty", "Min", "Expiry", "Days left", "Stock", "Expiry status"],
                               [3, 2, 1, 1, 2, 1, 2, 2])
        self.table.pack(fill="both", expand=True, padx=16, pady=16)
        self.refresh()

    def refresh(self):
        q, rows, ids = self.search.get().lower(), [], []
        for mid, name, cat, qty, minimum, expiry, days in data.get_inventory():
            stock, exp = data.stock_status(qty, minimum), data.expiry_status(days)
            if q and q not in name.lower():
                continue
            if self.category.get() not in ("All categories", cat):
                continue
            if self.stock.get() not in ("All stock", stock[0]):
                continue
            if self.expiry.get() not in ("All expiry", exp[0]):
                continue
            rows.append((name, cat, qty, minimum, expiry.strftime("%d/%m/%Y"),
                         days if days >= 0 else f"{-days}d ago", stock, exp))
            ids.append(mid)
        self.table.set_rows(rows, ids)

    def details(self):
        if self.table.selected_id is None:
            return self.app.toast("Select a medicine first", "warn")
        name, cat, qty, minimum, expiry, days = self.table.selected[:6]
        info_dialog(self, "Medicine details", [("Medicine", name), ("Category", cat), ("Quantity", qty),
                                               ("Minimum stock", minimum), ("Expiry date", expiry), ("Days left", days)])
