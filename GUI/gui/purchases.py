import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, Dropdown, DataTable, page_header
from backend import sample_data as data


class PurchasePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app, self.items = app, []
        page_header(self, "Purchases", "Buy stock from suppliers and review purchase history")

        tabs = ctk.CTkTabview(self, fg_color="transparent", segmented_button_selected_color=PRIMARY,
                              segmented_button_selected_hover_color=PRIMARY_HOVER,
                              segmented_button_unselected_color=CARD, segmented_button_unselected_hover_color=ROW_HOVER,
                              text_color=TEXT)
        tabs.pack(fill="both", expand=True, padx=22, pady=(0, 20))
        self.build_new(tabs.add("New Purchase"))
        self.build_history(tabs.add("History"))

    # ------------------------------------------------ new purchase (looks like an invoice)
    def build_new(self, tab):
        tab.grid_columnconfigure(0, weight=2, uniform="p")
        tab.grid_columnconfigure(1, weight=3, uniform="p")
        tab.grid_rowconfigure(0, weight=1)

        form = Card(tab)
        form.grid(row=0, column=0, sticky="nsew", padx=6, pady=4)
        f = ctk.CTkFrame(form.body, fg_color="transparent")
        f.pack(padx=22, pady=18, fill="x")
        ctk.CTkLabel(f, text="Add item", font=F_HEADING, text_color=TEXT).pack(anchor="w", pady=(0, 6))
        self.supplier = self._field(f, "Supplier", Dropdown(f, [s[0] for s in data.get_suppliers()], width=300))
        self.medicine = self._field(f, "Medicine", Dropdown(f, [m[0] for m in data.get_medicines()], width=300))
        self.qty = self._field(f, "Quantity", TextEntry(f, "e.g. 50", 300))
        self.price = self._field(f, "Purchase price (per unit)", TextEntry(f, "e.g. 42.5", 300))
        self.batch = self._field(f, "Batch number", TextEntry(f, "e.g. P205", 300))
        self.expiry = self._field(f, "Expiry date", TextEntry(f, "DD/MM/YYYY", 300))
        Btn(f, "＋ Add item", self.add_item, width=300).pack(pady=(16, 0))

        inv = Card(tab)
        inv.grid(row=0, column=1, sticky="nsew", padx=6, pady=4)
        top = ctk.CTkFrame(inv.body, fg_color="transparent")
        top.pack(fill="x", padx=22, pady=(18, 6))
        ctk.CTkLabel(top, text="PURCHASE INVOICE", font=F_HEADING, text_color=PRIMARY).pack(side="left")
        Btn(top, "Remove selected", self.remove_item, kind="secondary", width=140).pack(side="right")
        self.table = DataTable(inv.body, ["Medicine", "Batch", "Expiry", "Qty", "Price", "Total"], [3, 1, 2, 1, 1, 2])
        self.table.pack(fill="both", expand=True, padx=16)
        foot = ctk.CTkFrame(inv.body, fg_color=PRIMARY_SOFT, corner_radius=12)
        foot.pack(fill="x", padx=18, pady=16)
        ctk.CTkLabel(foot, text="Total cost", font=F_BODY, text_color=MUTED).pack(side="left", padx=18, pady=14)
        Btn(foot, "Complete Purchase", self.complete, width=190).pack(side="right", padx=14)
        self.total = ctk.CTkLabel(foot, text="0 EGP", font=(FONT, 22, "bold"), text_color=TEXT)
        self.total.pack(side="right", padx=14)
        self.refresh_items()

    @staticmethod
    def _field(parent, label, widget):
        ctk.CTkLabel(parent, text=label, font=F_BOLD, text_color=TEXT, anchor="w").pack(fill="x", pady=(10, 2))
        widget.pack(anchor="w")
        return widget

    def add_item(self):
        try:
            qty, price = int(self.qty.get()), float(self.price.get())
            assert qty > 0 and price > 0
        except (ValueError, AssertionError):
            return self.app.toast("Quantity and price must be positive numbers", "danger")
        if not self.batch.get().strip() or not self.expiry.get().strip():
            return self.app.toast("Enter batch number and expiry date", "warn")
        self.items.append((self.medicine.get(), self.batch.get().strip(), self.expiry.get().strip(),
                           qty, price, qty * price))
        for e in (self.qty, self.price, self.batch, self.expiry):
            e.delete(0, "end")
        self.refresh_items()

    def remove_item(self):
        if not self.table.selected:
            return self.app.toast("Select an item first", "warn")
        sel = self.table.selected
        self.items = [i for i in self.items if not (i[0] == sel[0] and i[1] == sel[1])]
        self.refresh_items()

    def refresh_items(self):
        self.table.set_rows([(n, b, e, q, f"{p:g}", f"{t:,.0f} EGP") for n, b, e, q, p, t in self.items])
        self.total.configure(text=f"{sum(i[5] for i in self.items):,.0f} EGP")

    def complete(self):
        if not self.items:
            return self.app.toast("Add at least one item", "warn")
        number = data.save_purchase(self.supplier.get(), self.items)
        self.items = []
        self.refresh_items()
        self.history.set_rows(self._history_rows())
        self.app.toast(f"Purchase {number} completed")

    # ------------------------------------------------ history
    def build_history(self, tab):
        card = Card(tab)
        card.pack(fill="both", expand=True, padx=6, pady=4)
        self.history = DataTable(card.body, ["Purchase", "Supplier", "Date", "Total"], [2, 3, 2, 2])
        self.history.pack(fill="both", expand=True, padx=16, pady=16)
        self.history.set_rows(self._history_rows())

    @staticmethod
    def _history_rows():
        return [(n, s, d, f"{t:,} EGP") for n, s, d, t in data.get_purchases()]
