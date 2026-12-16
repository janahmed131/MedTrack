from datetime import datetime
from datetime import date
import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, DataTable, Dialog, page_header
from services import data_service as data
#GUI2


class SalesPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.cart = {}                         # medicine_id -> [name, qty, unit price]
        page_header(self, "New Sale", "Pick medicines, fill the cart and print the invoice")

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=24, pady=(0, 26))
        main.grid_columnconfigure(0, weight=1, uniform="s")
        main.grid_columnconfigure(1, weight=1, uniform="s")
        main.grid_rowconfigure(0, weight=1)

        # ---- left: medicine selection
        left = Card(main)
        left.grid(row=0, column=0, sticky="nsew", padx=6)
        ctk.CTkLabel(left.body, text="Medicines", font=F_HEADING, text_color=TEXT).pack(anchor="w", padx=20, pady=(16, 8))
        self.search = TextEntry(left.body, "🔍  Search medicine…", width=300)
        self.search.pack(anchor="w", padx=20)
        self.search.bind("<KeyRelease>", lambda e: self.refresh_medicines())
        self.medicines = DataTable(left.body, ["Medicine", "Price", "Stock"], [3, 1, 1])
        self.medicines.pack(fill="both", expand=True, padx=16, pady=12)
        add = ctk.CTkFrame(left.body, fg_color="transparent")
        add.pack(fill="x", padx=20, pady=(0, 18))
        ctk.CTkLabel(add, text="Qty", font=F_BOLD, text_color=TEXT).pack(side="left")
        self.qty = TextEntry(add, width=80)
        self.qty.insert(0, "1")
        self.qty.pack(side="left", padx=10)
        Btn(add, "Add to Cart", self.add_to_cart, width=140).pack(side="left")

        # ---- right: cart
        right = Card(main)
        right.grid(row=0, column=1, sticky="nsew", padx=6)
        top = ctk.CTkFrame(right.body, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(top, text="🛒  Shopping Cart", font=F_HEADING, text_color=TEXT).pack(side="left")
        Btn(top, "Remove", self.remove_item, kind="danger", width=90).pack(side="right")
        Btn(top, "Update qty", self.update_qty, kind="info", width=110).pack(side="right", padx=8)
        self.cart_table = DataTable(right.body, ["Medicine", "Qty", "Price", "Total"], [3, 1, 1, 2])
        self.cart_table.pack(fill="both", expand=True, padx=16)
        foot = ctk.CTkFrame(right.body, fg_color=PRIMARY_SOFT, corner_radius=12)
        foot.pack(fill="x", padx=18, pady=16)
        ctk.CTkLabel(foot, text="Total", font=F_BODY, text_color=MUTED).pack(side="left", padx=18, pady=14)
        Btn(foot, "Complete Sale", self.complete, width=160).pack(side="right", padx=14)
        self.total = ctk.CTkLabel(foot, text="0 EGP", font=(FONT, 24, "bold"), text_color=TEXT)
        self.total.pack(side="right", padx=14)
        self.refresh_medicines()
        self.refresh_cart()

    # ---------- left side
    def refresh_medicines(self):
        q, rows, ids, today = self.search.get().lower(), [], [], date.today().isoformat()
        for mid, name, _, price, stock, _, expiry in data.get_medicines():
            if q not in name.lower():
                continue
            shown = ("Expired", "danger") if expiry < today else ("Out", "danger") if stock == 0 else stock
            rows.append((name, f"{price:g} EGP", shown))
            ids.append(mid)
        self.medicines.set_rows(rows, ids)

    def _qty(self):
        try:
            q = int(self.qty.get())
            assert q > 0
            return q
        except (ValueError, AssertionError):
            self.app.toast("Quantity must be a positive whole number", "danger")

    def add_to_cart(self):
        mid = self.medicines.selected_id
        if mid is None:
            return self.app.toast("Select a medicine first", "warn")
        qty = self._qty()
        if not qty:
            return
        med = next(m for m in data.get_medicines() if m[0] == mid)
        wanted = self.cart.get(mid, [med[1], 0, med[3]])[1] + qty
        ok, msg = data.check_availability(mid, wanted)          # Backend/inventory_backend.py (stock + expiry check)
        if not ok:
            return self.app.toast(msg, "danger")
        self.cart[mid] = [med[1], wanted, med[3]]
        self.refresh_cart()

    # ---------- cart
    def refresh_cart(self):
        self.cart_table.set_rows([(n, q, f"{p:g}", f"{q * p:,.0f} EGP") for n, q, p in self.cart.values()],
                                 ids=list(self.cart))
        self.total.configure(text=f"{sum(q * p for _, q, p in self.cart.values()):,.0f} EGP")

    def remove_item(self):
        if self.cart_table.selected_id is None:
            return self.app.toast("Select a cart item first", "warn")
        self.cart.pop(self.cart_table.selected_id, None)
        self.refresh_cart()

    def update_qty(self):
        mid = self.cart_table.selected_id
        if mid is None:
            return self.app.toast("Select a cart item first", "warn")
        qty = self._qty()
        if not qty:
            return
        ok, msg = data.check_availability(mid, qty)
        if not ok:
            return self.app.toast(msg, "danger")
        self.cart[mid][1] = qty
        self.refresh_cart()

    def complete(self):
        if not self.cart:
            return self.app.toast("The cart is empty", "warn")
        ok, result = data.save_sale(self.app.user["user_id"],
                                    [(mid, q, p) for mid, (_, q, p) in self.cart.items()])   # Backend/sales_backend.py
        if not ok:
            return self.app.toast(result, "danger")
        items = [(n, q, q * p) for n, q, p in self.cart.values()]
        self.show_invoice(data.invoice_no(result), items)
        self.cart = {}
        self.refresh_cart()
        self.refresh_medicines()
        self.app.toast(f"Sale {data.invoice_no(result)} completed")

    # ---------- invoice preview
    def show_invoice(self, number, items):
        d = Dialog(self, "Invoice")
        lines = ["      MEDTRACK PHARMACY", "=" * 34,
                 f"Invoice: {number}", datetime.now().strftime("Date:    %d/%m/%Y  %H:%M"),
                 f"Cashier: {self.app.user['username']}", "-" * 34]
        for name, qty, total in items:
            lines.append(f"{name[:18]:<18} x{qty:<3}{total:>8,.0f}")
        lines += ["-" * 34, f"{'TOTAL':<22}{sum(i[2] for i in items):>8,.0f} EGP", "=" * 34, "   Thank you. Get well soon!"]
        box = ctk.CTkTextbox(d.content, width=340, height=270, font=("Courier New", 13), fg_color=BG,
                             text_color=TEXT, corner_radius=10)
        box.pack()
        box.insert("1.0", "\n".join(lines))
        box.configure(state="disabled")
        row = ctk.CTkFrame(d.content, fg_color="transparent")
        row.pack(pady=(14, 0))
        Btn(row, "Print", lambda: self.app.toast("Sent to printer (demo)", "info"), width=110).pack(side="left", padx=6)
        Btn(row, "Close", d.destroy, kind="secondary", width=110).pack(side="left", padx=6)
        d.show()
