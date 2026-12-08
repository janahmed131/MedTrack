import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, Dropdown, DataTable, page_header
from services import data_service as data


class PurchasePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app, self.items = app, []            # items: [(medicine_id, name, qty, unit_cost)]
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

        self.supplier_ids = {name: sid for sid, name, _, _ in data.get_suppliers()}
        self.medicine_ids = {name: mid for mid, name, *_ in data.get_medicines()}

        form = Card(tab)
        form.grid(row=0, column=0, sticky="nsew", padx=6, pady=4)
        f = ctk.CTkFrame(form.body, fg_color="transparent")
        f.pack(padx=22, pady=18, fill="x")
        ctk.CTkLabel(f, text="Add item", font=F_HEADING, text_color=TEXT).pack(anchor="w", pady=(0, 6))
        self.supplier = self._field(f, "Supplier", Dropdown(f, list(self.supplier_ids) or ["—"], width=300))
        self.supplier.configure(command=lambda v: self.update_supplier_label())
        self.medicine = self._field(f, "Medicine", Dropdown(f, list(self.medicine_ids) or ["—"], width=300))
        self.qty = self._field(f, "Quantity", TextEntry(f, "e.g. 50", 300))
        self.cost = self._field(f, "Purchase price (per unit)", TextEntry(f, "e.g. 42.5", 300))
        Btn(f, "＋ Add item", self.add_item, width=300).pack(pady=(16, 0))

        inv = Card(tab)
        inv.grid(row=0, column=1, sticky="nsew", padx=6, pady=4)
        top = ctk.CTkFrame(inv.body, fg_color="transparent")
        top.pack(fill="x", padx=22, pady=(18, 6))
        ctk.CTkLabel(top, text="PURCHASE INVOICE", font=F_HEADING, text_color=PRIMARY).pack(side="left")
        Btn(top, "Remove selected", self.remove_item, kind="secondary", width=140).pack(side="right")
        self.supplier_label = ctk.CTkLabel(inv.body, text="", font=F_BODY, text_color=MUTED, anchor="w")
        self.supplier_label.pack(fill="x", padx=22, pady=(0, 6))
        self.table = DataTable(inv.body, ["Medicine", "Qty", "Unit cost", "Total"], [4, 1, 2, 2])
        self.table.pack(fill="both", expand=True, padx=16)
        foot = ctk.CTkFrame(inv.body, fg_color=PRIMARY_SOFT, corner_radius=12)
        foot.pack(fill="x", padx=18, pady=16)
        ctk.CTkLabel(foot, text="Total cost", font=F_BODY, text_color=MUTED).pack(side="left", padx=18, pady=14)
        Btn(foot, "Complete Purchase", self.complete, width=190).pack(side="right", padx=14)
        self.total = ctk.CTkLabel(foot, text="0 EGP", font=(FONT, 22, "bold"), text_color=TEXT)
        self.total.pack(side="right", padx=14)
        self.update_supplier_label()
        self.refresh_items()

    @staticmethod
    def _field(parent, label, widget):
        ctk.CTkLabel(parent, text=label, font=F_BOLD, text_color=TEXT, anchor="w").pack(fill="x", pady=(10, 2))
        widget.pack(anchor="w")
        return widget

    def update_supplier_label(self):
        self.supplier_label.configure(text=f"Supplier:  {self.supplier.get()}")

    def add_item(self):
        try:
            qty, cost = int(self.qty.get()), float(self.cost.get())
            assert qty > 0 and cost >= 0
        except (ValueError, AssertionError):
            return self.app.toast("Quantity must be a whole number and price a positive number", "danger")
        name = self.medicine.get()
        self.items.append((self.medicine_ids[name], name, qty, cost))
        self.qty.delete(0, "end")
        self.cost.delete(0, "end")
        self.refresh_items()

    def remove_item(self):
        if self.table.selected_id is None:
            return self.app.toast("Select an item first", "warn")
        del self.items[self.table.selected_id]           # selected_id = position in the list
        self.refresh_items()

    def refresh_items(self):
        self.table.set_rows([(n, q, f"{c:g}", f"{q * c:,.0f} EGP") for _, n, q, c in self.items],
                            ids=list(range(len(self.items))))
        self.total.configure(text=f"{sum(q * c for _, _, q, c in self.items):,.0f} EGP")

    def complete(self):
        if not self.items:
            return self.app.toast("Add at least one item", "warn")
        supplier_id = self.supplier_ids[self.supplier.get()]
        ok, result = data.save_purchase(supplier_id, self.app.user["user_id"],
                                        [(m, q, c) for m, _, q, c in self.items])      # Backend/purchases_backend.py
        if not ok:
            return self.app.toast(result, "danger")
        self.items = []
        self.refresh_items()
        self.history.set_rows(self._history_rows())
        self.app.toast(f"Purchase {data.purchase_no(result)} completed - stock updated")

    # ------------------------------------------------ history
    def build_history(self, tab):
        card = Card(tab)
        card.pack(fill="both", expand=True, padx=6, pady=4)
        self.history = DataTable(card.body, ["Purchase", "Supplier", "Date", "Total"], [2, 3, 2, 2])
        self.history.pack(fill="both", expand=True, padx=16, pady=16)
        self.history.set_rows(self._history_rows())

    @staticmethod
    def _history_rows():
        return [(no, supplier, day, f"{total:,} EGP") for no, supplier, day, total in data.get_purchases()]
