import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, DataTable, FormDialog, confirm, page_header
from services import data_service as data

FIELDS = [("Supplier name", "entry"), ("Phone (11 digits)", "entry"), ("Address", "entry")]


class SupplierPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        page_header(self, "Suppliers", "Companies you buy medicines from")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30, pady=(0, 12))
        self.search = TextEntry(bar, "🔍  Search supplier…", width=280)
        self.search.pack(side="left")
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        if app.is_admin():               # only admins can add, edit or delete suppliers
            Btn(bar, "＋ Add Supplier", self.add, width=150).pack(side="right")
            Btn(bar, "Edit", self.edit, kind="info", width=90).pack(side="right", padx=8)
            Btn(bar, "Delete", self.delete, kind="danger", width=90).pack(side="right")

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=24, pady=(0, 26))
        main.grid_columnconfigure(0, weight=3, uniform="s")
        main.grid_columnconfigure(1, weight=1, uniform="s")
        main.grid_rowconfigure(0, weight=1)

        left = Card(main)
        left.grid(row=0, column=0, sticky="nsew", padx=6)
        self.table = DataTable(left.body, ["Supplier", "Phone", "Address"], [3, 2, 4], on_select=self.show_details)
        self.table.pack(fill="both", expand=True, padx=16, pady=16)

        # ---- details panel
        right = Card(main)
        right.grid(row=0, column=1, sticky="nsew", padx=6)
        ctk.CTkLabel(right.body, text="Supplier details", font=F_HEADING, text_color=TEXT).pack(anchor="w", padx=20, pady=(16, 10))
        self.avatar = ctk.CTkLabel(right.body, text="?", width=72, height=72, corner_radius=36,
                                   fg_color=PRIMARY_SOFT, text_color=PRIMARY, font=(FONT, 28, "bold"))
        self.avatar.pack(pady=6)
        self.detail = {}
        for key in ("Name", "Phone", "Address"):
            ctk.CTkLabel(right.body, text=key, font=F_SMALL, text_color=MUTED, anchor="w").pack(fill="x", padx=22, pady=(10, 0))
            lbl = ctk.CTkLabel(right.body, text="—", font=F_BOLD, text_color=TEXT, anchor="w", wraplength=190, justify="left")
            lbl.pack(fill="x", padx=22)
            self.detail[key] = lbl
        self.refresh()

        
    def refresh(self):
        q, rows, ids = self.search.get().lower(), [], []
        for sid, name, phone, address in data.get_suppliers():
            if q in name.lower():
                rows.append((name, phone, address))
                ids.append(sid)
        self.table.set_rows(rows, ids)

    def show_details(self, row):
        name, phone, address = row
        self.avatar.configure(text=name[0])
        for key, value in zip(("Name", "Phone", "Address"), (name, phone, address or "—")):
            self.detail[key].configure(text=value)

    def add(self):
        def save(d):
            ok, msg = data.add_supplier(d["Supplier name"], d["Phone (11 digits)"], d["Address"])   # Backend/suppliers_backend.py
            if not ok:
                return msg
            self.refresh()
            self.app.toast(msg)
        FormDialog(self, "Add Supplier", FIELDS, save)

    def edit(self):
        sid = self.table.selected_id
        if sid is None:
            return self.app.toast("Select a supplier first", "warn")
        old = next(s for s in data.get_suppliers() if s[0] == sid)

        def save(d):
            ok, msg = data.update_supplier(sid, d["Supplier name"], d["Phone (11 digits)"], d["Address"])
            if not ok:
                return msg
            self.refresh()
            self.app.toast(msg)
        FormDialog(self, "Edit Supplier", FIELDS, save,
                   {"Supplier name": old[1], "Phone (11 digits)": old[2], "Address": old[3]})

    def delete(self):
        if not self.app.is_admin():
            return self.app.toast("Only an Admin can delete suppliers", "warn")
        sid = self.table.selected_id
        if sid is None:
            return self.app.toast("Select a supplier first", "warn")

        def do_delete():
            ok, msg = data.delete_supplier(sid)
            self.refresh()
            self.app.toast(msg, "danger" if ok else "warn")
        confirm(self, f"Delete supplier “{self.table.selected[0]}”?", do_delete)
