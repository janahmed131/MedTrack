import customtkinter as ctk
from gui.theme import *
from gui.components import Card, StatCard, DataTable, Badge, page_header
from backend import sample_data as data


class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        page_header(self, "Dashboard", "Overview of today's pharmacy activity")
        s = data.get_dashboard_stats()

        # ---- statistic cards
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=24)
        stats = [("Medicines", s["medicines"], "💊", "primary", ""),
                 ("Today's Sales", s["today_sales"], "💰", "info", " EGP"),
                 ("Low Stock", s["low_stock"], "📉", "warn", ""),
                 ("Near Expiry", s["near_expiry"], "⏳", "danger", "")]
        for i, (title, value, icon, kind, suffix) in enumerate(stats):
            row.grid_columnconfigure(i, weight=1, uniform="stat")
            StatCard(row, title, value, icon, kind, suffix).grid(row=0, column=i, sticky="ew", padx=6)

        # ---- recent sales + alerts
        lower = ctk.CTkFrame(self, fg_color="transparent")
        lower.pack(fill="both", expand=True, padx=24, pady=(18, 24))
        lower.grid_columnconfigure(0, weight=3, uniform="low")
        lower.grid_columnconfigure(1, weight=2, uniform="low")
        lower.grid_rowconfigure(0, weight=1)

        sales = Card(lower)
        sales.grid(row=0, column=0, sticky="nsew", padx=6)
        ctk.CTkLabel(sales.body, text="Recent Sales", font=F_HEADING, text_color=TEXT).pack(anchor="w", padx=20, pady=(16, 8))
        table = DataTable(sales.body, ["Invoice", "Date", "Total"], [2, 2, 2])
        table.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        table.set_rows([(inv, d, f"{t:,} EGP") for inv, d, t in data.get_recent_sales()])

        alerts = Card(lower)
        alerts.grid(row=0, column=1, sticky="nsew", padx=6)
        ctk.CTkLabel(alerts.body, text="Stock Alerts", font=F_HEADING, text_color=TEXT).pack(anchor="w", padx=20, pady=(16, 8))
        for text, label, kind in self.collect_alerts()[:7]:
            line = ctk.CTkFrame(alerts.body, fg_color="transparent")
            line.pack(fill="x", padx=20, pady=4)
            ctk.CTkLabel(line, text=text, font=F_BODY, text_color=TEXT).pack(side="left")
            Badge(line, label, kind).pack(side="right")

    @staticmethod
    def collect_alerts():
        out = []
        for name, _, _, _, stock, minimum in data.get_medicines():
            label, kind = data.stock_status(stock, minimum)
            if kind != "ok":
                out.append((name, label, kind))
        for name, batch, _, _, _, days in data.get_inventory():
            label, kind = data.expiry_status(days)
            if kind != "ok":
                out.append((f"{name} ({batch})", label, kind))
        return out
