import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from gui.theme import *
from gui.components import Card, page_header
from services import data_service as data

REPORTS = ["Daily Sales", "Monthly Sales", "Purchases", "Top Selling", "Inventory"]
PALETTE = ["#2A9D8F", "#4A86C5", "#E0A030", "#D1707A", "#8E7CC3", "#6BBF8A"]


class ReportsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        page_header(self, "Reports", "Sales, purchases and inventory at a glance")
        # pharmacists only see the inventory report (no financial data)
        reports = REPORTS if app.is_admin() else ["Inventory"]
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
        
    def show(self, name):
        labels, values, unit = data.get_report(name)
        for w in self.summary.winfo_children() + self.chart_area.winfo_children():
            w.destroy()
        # small summary tiles
        for title, val in (("Total", f"{sum(values):,} {unit}"), ("Average", f"{sum(values) / len(values):,.0f} {unit}"),
                           ("Best", f"{labels[values.index(max(values))]}")):
            tile = ctk.CTkFrame(self.summary, fg_color=PRIMARY_SOFT, corner_radius=12)
            tile.pack(side="left", padx=(0, 10))
            ctk.CTkLabel(tile, text=title, font=F_SMALL, text_color=MUTED).pack(anchor="w", padx=16, pady=(8, 0))
            ctk.CTkLabel(tile, text=val, font=F_BOLD, text_color=TEXT).pack(anchor="w", padx=16, pady=(0, 8))
        # chart embedded inside the window
        fig = self.make_chart(name, labels, values, unit)
        canvas = FigureCanvasTkAgg(fig, master=self.chart_area)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def make_chart(self, name, labels, values, unit):
        dark = ctk.get_appearance_mode() == "Dark"
        bg, fg, grid = ("#243033", "#E4EDEB", "#3A4B4F") if dark else ("#FFFFFF", "#22353A", "#E6EEEC")
        fig = Figure(figsize=(8, 4), dpi=100, facecolor=bg)
        ax = fig.add_subplot(111, facecolor=bg)
        ax.tick_params(colors=fg)
        for side in ("top", "right", "left", "bottom"):
            ax.spines[side].set_visible(False)
        if name == "Inventory":                                   # pie / donut chart
            ax.pie(values, labels=labels, colors=PALETTE, startangle=90, textprops={"color": fg},
                   wedgeprops={"width": 0.45, "edgecolor": bg}, autopct="%1.0f%%", pctdistance=0.78)
            ax.set_title("Stock by category", color=fg, fontsize=13, pad=12)
        elif name == "Top Selling":                               # horizontal bars
            bars = ax.barh(labels[::-1], values[::-1], color=PALETTE[0], height=0.55)
            ax.bar_label(bars, color=fg, padding=4)
            ax.set_title("Top-selling medicines (units)", color=fg, fontsize=13, pad=12)
        elif name == "Monthly Sales":                             # line chart
            ax.plot(labels, values, color=PALETTE[1], linewidth=3, marker="o")
            ax.fill_between(labels, values, color=PALETTE[1], alpha=0.12)
            ax.set_title("Monthly sales (EGP)", color=fg, fontsize=13, pad=12)
            ax.grid(axis="y", color=grid)
        else:                                                     # vertical bars
            bars = ax.bar(labels, values, color=PALETTE[0] if name == "Daily Sales" else PALETTE[2], width=0.55)
            ax.bar_label(bars, color=fg, padding=4, fontsize=9)
            ax.set_title(f"{name} (EGP)", color=fg, fontsize=13, pad=12)
            ax.grid(axis="y", color=grid)
            ax.set_axisbelow(True)
        fig.tight_layout()
        return fig
