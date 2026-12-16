import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Badge, DataTable, page_header
from services import data_service as data
#GUI2


class AlertsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        page_header(self, "Alerts", "Low-stock medicines and expiry warnings")

        legend = ctk.CTkFrame(self, fg_color="transparent")
        legend.pack(fill="x", padx=30, pady=(0, 10))
        for text, kind in (("Expired / Out of stock", "danger"), ("Near expiry / Low stock", "warn"), ("Normal", "ok")):
            Badge(legend, text, kind).pack(side="left", padx=(0, 8))

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=24, pady=(0, 26))
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure((0, 1), weight=1, uniform="r")

        # ---- low stock   (Backend/inventory_backend.get_low_stock_medicines)
        low = Card(main)
        low.grid(row=0, column=0, sticky="nsew", padx=6, pady=(0, 8))
        ctk.CTkLabel(low.body, text="Low-stock medicines", font=F_HEADING, text_color=TEXT).pack(anchor="w", padx=20, pady=(14, 6))
        t1 = DataTable(low.body, ["Medicine", "Current stock", "Minimum stock", "Status"], [3, 2, 2, 2])
        t1.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        t1.set_rows([(name, qty, minimum, data.stock_status(qty, minimum)) for _, name, qty, minimum in data.get_low_stock()])

        # ---- expiry: every medicine, closest expiry first
        exp = Card(main)
        exp.grid(row=1, column=0, sticky="nsew", padx=6, pady=(8, 0))
        ctk.CTkLabel(exp.body, text="Expiry watch", font=F_HEADING, text_color=TEXT).pack(anchor="w", padx=20, pady=(14, 6))
        t2 = DataTable(exp.body, ["Medicine", "Expiry date", "Days remaining", "Status"], [3, 2, 2, 2])
        t2.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        t2.set_rows([(name, expiry.strftime("%d/%m/%Y"), days if days >= 0 else "—", data.expiry_status(days))
                     for _, name, _, _, _, expiry, days in sorted(data.get_inventory(), key=lambda r: r[6])])
