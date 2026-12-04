import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, DataTable, FormDialog, confirm, page_header
from backend import sample_data as data

FIELDS = [("Supplier name", "entry"), ("Contact person", "entry"), ("Phone", "entry"),
          ("Email", "entry"), ("City", "entry")]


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
        self.table = DataTable(left.body, ["Supplier", "Contact", "Phone", "City"], [3, 2, 2, 2], on_select=self.show_details)
        self.table.pack(fill="both", expand=True, padx=16, pady=16)

        # ---- details panel
        right = Card(main)
        right.grid(row=0, column=1, sticky="nsew", padx=6)
        ctk.CTkLabel(right.body, text="Supplier details", font=F_HEADING, text_color=TEXT).pack(anchor="w", padx=20, pady=(16, 10))
        self.avatar = ctk.CTkLabel(right.body, text="?", width=72, height=72, corner_radius=36,
                                   fg_color=PRIMARY_SOFT, text_color=PRIMARY, font=(FONT, 28, "bold"))
        self.avatar.pack(pady=6)
        self.detail = {}
        for key in ("Name", "Contact", "Phone", "Email", "City"):
            ctk.CTkLabel(right.body, text=key, font=F_SMALL, text_color=MUTED, anchor="w").pack(fill="x", padx=22, pady=(10, 0))
            lbl = ctk.CTkLabel(right.body, text="—", font=F_BOLD, text_color=TEXT, anchor="w", wraplength=190)
            lbl.pack(fill="x", padx=22)
            self.detail[key] = lbl
        self.refresh()

    def refresh(self):
        q = self.search.get().lower()
        self.table.set_rows([(n, c, p, city) for n, p, e, city, c in data.get_suppliers() if q in n.lower()])

    def show_details(self, row):
        name, contact, phone, city = row
        s = next(x for x in data.get_suppliers() if x[0] == name)
        self.avatar.configure(text=name[0])
        for key, value in zip(("Name", "Contact", "Phone", "Email", "City"), (s[0], s[4], s[1], s[2], s[3])):
            self.detail[key].configure(text=value)

    def add(self):
        def save(d):
            data.add_supplier([d["Supplier name"], d["Phone"], d["Email"], d["City"], d["Contact person"]])
            self.refresh()
            self.app.toast("Supplier added successfully")
        FormDialog(self, "Add Supplier", FIELDS, save)

    def edit(self):
        if not self.table.selected:
            return self.app.toast("Select a supplier first", "warn")
        old = next(x for x in data.get_suppliers() if x[0] == self.table.selected[0])

        def save(d):
            data.update_supplier(old[0], [d["Supplier name"], d["Phone"], d["Email"], d["City"], d["Contact person"]])
            self.refresh()
            self.app.toast("Supplier updated")
        FormDialog(self, "Edit Supplier", FIELDS, save,
                   {"Supplier name": old[0], "Contact person": old[4], "Phone": old[1], "Email": old[2], "City": old[3]})

    def delete(self):
        if not self.table.selected:
            return self.app.toast("Select a supplier first", "warn")
        name = self.table.selected[0]
        confirm(self, f"Delete supplier “{name}”?",
                lambda: (data.delete_supplier(name), self.refresh(), self.app.toast("Supplier deleted", "danger")))
