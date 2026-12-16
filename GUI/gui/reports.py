import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.patches import Patch
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from gui.theme import *
from gui.components import Card, StatCard, Dropdown, DataTable, page_header
from services import data_service as data
#GUI2

# Each tab matches a function of Backend/reports_backend.py (see data_service.py)
ADMIN_REPORTS = ["Sales", "Purchases", "Top Selling", "Low Stock", "Expiry", "Inventory"]
STAFF_REPORTS = ["Low Stock", "Expiry", "Inventory"]       # Pharmacists: no financial reports

PALETTE = ["#2F6FD6", "#1D4A94", "#5B9BEA", "#9BC1F3", "#3B5C94", "#C3D8F8", "#4F7FC4", "#7FB0F0"]   # blue shades
RED, AMBER, GREEN, GREY, EXPIRED = "#D95F68", "#E0A030", "#4DAF7C", "#A9B8CC", "#8E2A3A"


class ReportsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        page_header(self, "Reports", "Sales, purchases, stock and expiry at a glance")
        self.build_totals()
        reports = ADMIN_REPORTS if app.is_admin() else STAFF_REPORTS
        seg = ctk.CTkSegmentedButton(self, values=reports, command=self.show, height=38, font=F_BOLD,
                                     selected_color=PRIMARY, selected_hover_color=PRIMARY_HOVER,
                                     unselected_color=CARD, unselected_hover_color=ROW_HOVER,
                                     text_color=TEXT, fg_color=CARD)
        seg.pack(anchor="w", padx=30, pady=(0, 12))
        seg.set(reports[0])
        card = Card(self)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 26))
        self.summary = ctk.CTkFrame(card.body, fg_color="transparent")
        self.summary.pack(fill="x", padx=20, pady=(16, 0))
        self.chart_area = ctk.CTkFrame(card.body, fg_color="transparent")
        self.chart_area.pack(fill="both", expand=True, padx=12, pady=12)
        self.show(reports[0])

    # ================================================== overview cards
    def build_totals(self):
        """reports_backend: get_total_sales, get_total_purchases, get_sales_count, get_purchases_count."""
        icons = {"Total Sales": ("💰", "info", " EGP"), "Total Purchases": ("🧾", "warn", " EGP"),
                 "Sales Count": ("🛒", "primary", ""), "Purchases Count": ("📦", "ok", "")}
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=(0, 12))
        for i, (title, value) in enumerate(data.get_report_totals().items()):
            icon, kind, suffix = icons[title]
            row.grid_columnconfigure(i, weight=1, uniform="tot")
            StatCard(row, title, value, icon, kind, suffix).grid(row=0, column=i, sticky="ew", padx=6)

    # ================================================== choose what to show
    def show(self, name):
        for w in self.summary.winfo_children() + self.chart_area.winfo_children():
            w.destroy()
        if name == "Low Stock":
            self.show_low_stock()
        elif name == "Expiry":
            self.show_expiry()
        elif name == "Inventory":
            self.show_inventory()
        else:                                            # Sales / Purchases / Top Selling
            self.show_chart_report(name)

    def tiles(self, items):
        """Row of small summary tiles above the chart: items = [(title, value), ...]."""
        for w in self.summary.winfo_children():
            w.destroy()
        for title, value in items:
            tile = ctk.CTkFrame(self.summary, fg_color=PRIMARY_SOFT, corner_radius=12)
            tile.pack(side="left", padx=(0, 10))
            ctk.CTkLabel(tile, text=title, font=F_SMALL, text_color=MUTED).pack(anchor="w", padx=16, pady=(8, 0))
            ctk.CTkLabel(tile, text=value, font=F_BOLD, text_color=TEXT).pack(anchor="w", padx=16, pady=(0, 8))

    def split_area(self):
        """Chart on the left, table on the right. Returns (left_frame, right_frame)."""
        area = self.chart_area
        area.grid_columnconfigure(0, weight=5, uniform="split")
        area.grid_columnconfigure(1, weight=4, uniform="split")
        area.grid_rowconfigure(0, weight=1)
        left = ctk.CTkFrame(area, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew")
        right = ctk.CTkFrame(area, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        return left, right

    def draw(self, parent, fig):
        """Embeds a Matplotlib figure inside the window."""
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # ================================================== Sales / Purchases / Top Selling
    def show_chart_report(self, name):
        labels, values, unit = data.get_report(name)
        best = labels[values.index(max(values))]
        if name == "Top Selling":                                   # get_best_selling_medicines
            self.tiles([("Units sold (top 5)", f"{sum(values):,}"),
                        ("Average", f"{sum(values) / len(values):,.0f} units"), ("Best seller", best)])
        else:                                                       # get_total_sales / get_total_purchases
            self.tiles([("Total", f"{sum(values):,.0f} {unit}"),
                        ("Average per active day", f"{sum(values) / len(values):,.0f} {unit}"), ("Best day", best)])
        self.draw(self.chart_area, self.make_chart(name, labels, values, unit))

    # ================================================== Low Stock  (get_low_stock_report)
    def show_low_stock(self):
        rows = data.get_low_stock_report()
        self.tiles([("Low-stock items", str(len(rows))),
                    ("Out of stock", str(sum(1 for r in rows if r[2] == 0))),
                    ("Most urgent", rows[0][0] if rows else "—")])
        left, right = self.split_area()
        self.draw(left, self.make_low_stock_chart(rows))
        ctk.CTkLabel(right, text="Medicines at or below minimum stock", font=F_BOLD, text_color=TEXT).pack(anchor="w", pady=(0, 6))
        table = DataTable(right, ["Medicine", "Category", "Qty", "Min", "Status"], [4, 3, 1, 1, 3])
        table.pack(fill="both", expand=True)
        table.set_rows([(name, cat, qty, minimum, status) for name, cat, qty, minimum, status in rows])

    # ================================================== Expiry  (get_expired_report + get_expiring_report)
    @staticmethod
    def days_text(left):
        return left if left >= 0 else f"{-left}d ago"

    def show_expiry(self):
        left, right = self.split_area()
        self.exp_chart = ctk.CTkFrame(left, fg_color="transparent")
        self.exp_chart.pack(fill="both", expand=True)
        bar = ctk.CTkFrame(right, fg_color="transparent")
        bar.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(bar, text="Expired + expiring within", font=F_BOLD, text_color=TEXT).pack(side="left")
        Dropdown(bar, ["30 days", "60 days", "90 days"], self.load_expiry, width=110).pack(side="left", padx=8)
        self.exp_table = DataTable(right, ["Medicine", "Qty", "Expiry", "Days", "Status"], [4, 1, 2, 1, 3])
        self.exp_table.pack(fill="both", expand=True)
        self.load_expiry("30 days")

    def load_expiry(self, choice):
        days = int(choice.split()[0])
        rows = data.get_expiry_overview(days)                  # expired first, then the soonest to expire
        expired = [r for r in rows if r[4] < 0]
        self.tiles([("Expired", str(len(expired))), ("Expiring soon", str(len(rows) - len(expired))),
                    ("Units affected", f"{sum(r[2] for r in rows):,}"),
                    ("Most urgent", rows[0][0] if rows else "—")])
        for w in self.exp_chart.winfo_children():
            w.destroy()
        self.draw(self.exp_chart, self.make_expiring_chart(rows, days))
        self.exp_table.set_rows([(name, qty, expiry, self.days_text(left), status)
                                 for name, _, qty, expiry, left, status in rows])

    # ================================================== Inventory  (get_inventory_reports)
    def show_inventory(self):
        labels, values, unit = data.get_report("Inventory")
        self.tiles([("Total stock", f"{sum(values):,} {unit}"), ("Average per category", f"{sum(values) / len(values):,.0f} {unit}"),
                    ("Largest category", labels[values.index(max(values))])])
        left, right = self.split_area()
        self.draw(left, self.make_chart("Inventory", labels, values, unit))

        ctk.CTkLabel(right, text="Low-stock medicines", font=F_BOLD, text_color=TEXT).pack(anchor="w", pady=(0, 4))
        self.low_table = DataTable(right, ["Medicine", "Qty", "Min", "Status"], [4, 1, 1, 3])
        self.low_table.body.configure(height=110)
        self.low_table.pack(fill="x")
        bar = ctk.CTkFrame(right, fg_color="transparent")
        bar.pack(fill="x", pady=(12, 4))
        ctk.CTkLabel(bar, text="Expired + expiring within", font=F_BOLD, text_color=TEXT).pack(side="left")
        Dropdown(bar, ["30 days", "60 days", "90 days"], self.load_inventory_report, width=110).pack(side="left", padx=8)
        self.inv_exp_table = DataTable(right, ["Medicine", "Qty", "Expiry", "Status"], [4, 1, 2, 3])
        self.inv_exp_table.body.configure(height=110)
        self.inv_exp_table.pack(fill="x")
        self.load_inventory_report("30 days")

    def load_inventory_report(self, choice):
        report = data.get_inventory_report(int(choice.split()[0]))
        if report["error"]:
            self.app.toast(report["error"], "danger")
        self.low_table.set_rows([(name, qty, minimum, status) for name, _, qty, minimum, status in report["low_stock"]])
        expiry_rows = sorted(report["expired"] + report["expiring"], key=lambda row: row[4])
        self.inv_exp_table.set_rows([(name, qty, expiry, status) for name, _, qty, expiry, _, status in expiry_rows])

    # ================================================== charts
    def base_figure(self):
        """A figure styled for the current light/dark theme. Returns fig, ax, text colour, background, grid colour."""
        dark = ctk.get_appearance_mode() == "Dark"
        bg, fg, grid = ("#1B2638", "#E3EAF4", "#2E3E57") if dark else ("#FFFFFF", "#1D2D44", "#E6EDF6")
        fig = Figure(figsize=(8, 4), dpi=100, facecolor=bg)
        ax = fig.add_subplot(111, facecolor=bg)
        ax.tick_params(colors=fg)
        for side in ("top", "right", "left", "bottom"):
            ax.spines[side].set_visible(False)
        return fig, ax, fg, bg, grid

    @staticmethod
    def empty_chart(fig, ax, fg, message):
        ax.text(0.5, 0.5, message, ha="center", va="center", color=fg, fontsize=13, transform=ax.transAxes)
        ax.set_xticks([])
        ax.set_yticks([])
        fig.tight_layout()
        return fig

    def make_chart(self, name, labels, values, unit):
        fig, ax, fg, bg, grid = self.base_figure()
        xs = list(range(len(labels)))
        step = max(1, len(labels) // 8)                          # show about 8 labels when there are many days
        if name == "Inventory":                                   # donut chart
            wedges, _, percents = ax.pie(values, labels=labels, colors=PALETTE, startangle=90, textprops={"color": fg},
                                         wedgeprops={"width": 0.45, "edgecolor": bg}, autopct="%1.0f%%", pctdistance=0.78)
            for wedge, pct in zip(wedges, percents):              # white text on dark slices, navy on light ones
                r, g, b = wedge.get_facecolor()[:3]
                pct.set_color("white" if 0.299 * r + 0.587 * g + 0.114 * b < 0.6 else "#1D2D44")
            ax.set_title("Stock by category", color=fg, fontsize=13, pad=12)
        elif name == "Top Selling":                               # horizontal bars
            bars = ax.barh(labels[::-1], values[::-1], color=PALETTE[0], height=0.55)
            ax.bar_label(bars, color=fg, padding=4)
            ax.set_title("Top-selling medicines (units)", color=fg, fontsize=13, pad=12)
        elif name == "Sales":                                     # whole sales history, one line
            ax.plot(xs, values, color=PALETTE[1], linewidth=2.5, marker="o", markersize=4)
            ax.fill_between(xs, values, color=PALETTE[1], alpha=0.12)
            ax.set_xticks(xs[::step])
            ax.set_xticklabels(labels[::step], fontsize=9)
            ax.set_title("Sales over time (EGP)", color=fg, fontsize=13, pad=12)
            ax.grid(axis="y", color=grid)
        else:                                                     # Purchases: whole history, bars
            bars = ax.bar(xs, values, color=PALETTE[2], width=0.55)
            if len(xs) <= 14:
                ax.bar_label(bars, fmt="%.0f", color=fg, padding=4, fontsize=9)
            ax.set_xticks(xs[::step])
            ax.set_xticklabels(labels[::step], fontsize=9)
            ax.set_title("Purchases over time (EGP)", color=fg, fontsize=13, pad=12)
            ax.grid(axis="y", color=grid)
            ax.set_axisbelow(True)
        fig.tight_layout()
        return fig

    def make_low_stock_chart(self, rows):
        """Current stock vs minimum stock for every low-stock medicine (red = out of stock)."""
        fig, ax, fg, bg, grid = self.base_figure()
        if not rows:
            return self.empty_chart(fig, ax, fg, "No low-stock medicines")
        names = [r[0][:22] for r in rows][::-1]                   # reversed: most urgent ends up on top
        qty = [r[2] for r in rows][::-1]
        minimum = [r[3] for r in rows][::-1]
        y = list(range(len(rows)))
        ax.barh([i + 0.2 for i in y], minimum, height=0.36, color=GREY)
        bars = ax.barh([i - 0.2 for i in y], qty, height=0.36, color=[RED if q == 0 else AMBER for q in qty])
        ax.bar_label(bars, color=fg, padding=3, fontsize=9)
        ax.set_yticks(y)
        ax.set_yticklabels(names, color=fg, fontsize=9)
        ax.grid(axis="x", color=grid)
        ax.set_axisbelow(True)
        ax.set_title("Low stock: current quantity vs minimum", color=fg, fontsize=13, pad=12)
        ax.legend(handles=[Patch(color=RED, label="Out of stock"), Patch(color=AMBER, label="Low stock"),
                           Patch(color=GREY, label="Minimum required")],
                  frameon=False, labelcolor=fg, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3, fontsize=9)
        fig.tight_layout()
        return fig

    def make_expiring_chart(self, rows, days):
        """
        Days until expiry for every expired / expiring medicine.
        Bars to the LEFT of the "today" line are already expired.
        Colours: dark red = expired, red = 7 days or less, amber = 30 days or less, green = more.
        """
        fig, ax, fg, bg, grid = self.base_figure()
        if not rows:
            return self.empty_chart(fig, ax, fg, f"Nothing expired or expiring in the next {days} days")
        rows = rows[::-1]                                         # most urgent ends up on top
        left = [r[4] for r in rows]
        colors = [EXPIRED if d < 0 else RED if d <= 7 else AMBER if d <= 30 else GREEN for d in left]
        y = list(range(len(rows)))
        ax.barh(y, left, color=colors, height=0.55)
        low, high = min(0, min(left)), max(days, max(left))
        span = high - low
        for i, (d, r) in enumerate(zip(left, rows)):
            if d < 0:                                             # expired: write the text right of the today line
                ax.text(span * 0.02, i, f"expired {-d} days ago  ·  {r[2]} units", va="center", color=fg, fontsize=9)
            else:
                ax.text(d + span * 0.015, i, f"{d} days  ·  {r[2]} units", va="center", color=fg, fontsize=9)
        ax.axvline(0, color=fg, linewidth=1)                      # "today"
        ax.set_yticks(y)
        ax.set_yticklabels([r[0][:22] for r in rows], color=fg, fontsize=9)
        ax.set_xlim(low - span * 0.05, high * 1.7)                # room for the labels
        ax.grid(axis="x", color=grid)
        ax.set_axisbelow(True)
        ax.set_title(f"Days until expiry  (expired + next {days} days)", color=fg, fontsize=13, pad=12)
        ax.set_xlabel("days from today  (left of the line = already expired)", color=fg, fontsize=9)
        ax.legend(handles=[Patch(color=EXPIRED, label="Expired"), Patch(color=RED, label="7 days or less"),
                           Patch(color=AMBER, label="8 to 30 days"), Patch(color=GREEN, label="over 30 days")],
                  frameon=False, labelcolor=fg, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=4, fontsize=9)
        fig.tight_layout()
        return fig
