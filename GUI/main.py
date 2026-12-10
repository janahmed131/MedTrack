"""
MedTrack - Pharmacy Management System
Run with:   python GUI/main.py     (login with an account from the Users table, e.g. Judy / Judy@123)
"""
import customtkinter as ctk

from services import data_service as data
data.ensure_database()                    # creates data/medtrack.db if it does not exist yet

from gui.theme import *
from gui.components import logo_image, toast as show_toast
from gui.login import LoginPage
from gui.dashboard import DashboardPage
from gui.medicines import MedicinePage
from gui.inventory import InventoryPage
from gui.suppliers import SupplierPage
from gui.purchases import PurchasePage
from gui.sales import SalesPage
from gui.alerts import AlertsPage
from gui.reports import ReportsPage
from gui.add_pharmacist import AddPharmacistPage

ctk.set_appearance_mode("light")          # "light" or "dark" (the sidebar switch changes it)

# (menu text, icon, page class). To add a new screen: create a page and add one line here.
NAV = [("Dashboard", "🏠", DashboardPage), ("Medicines", "💊", MedicinePage),
       ("Inventory", "📦", InventoryPage), ("Suppliers", "🚚", SupplierPage),
       ("Purchases", "🧾", PurchasePage), ("Sales", "💰", SalesPage),
       ("Alerts", "🔔", AlertsPage), ("Reports", "📊", ReportsPage),
       ("Add Pharmacist", "👩‍⚕️", AddPharmacistPage)]


ADMIN_ONLY = {"Purchases", "Add Pharmacist"}               # screens hidden from Pharmacist accounts


class MedTrackApp(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BG)
        self.title("MedTrack – Pharmacy Management")
        self.geometry("1280x780")
        self.minsize(1120, 700)
        self.shell, self.page, self.current, self.nav_buttons = None, None, None, {}
        self.user = None                              # logged-in user: {"user_id", "username", "role"}
        self.show_login()
        self.fade_in()

    # ------------------------------------------------ effects / helpers
    def fade_in(self, alpha=0.0):
        """Window fades in when the app starts."""
        try:
            self.attributes("-alpha", min(alpha, 1.0))
            if alpha < 1.0:
                self.after(20, self.fade_in, alpha + 0.1)
        except Exception:
            pass

    def toast(self, message, kind="ok"):
        show_toast(self, message, kind)

    def is_admin(self):
        return data.is_admin(self.user)

    def visible_nav(self):
        """Menu items this user may see (Pharmacists do not get Purchases)."""
        return [item for item in NAV if self.is_admin() or item[0] not in ADMIN_ONLY]

    # ------------------------------------------------ login <-> main shell
    def show_login(self):
        if self.shell:
            self.shell.destroy()
            self.shell = None
        self.user, self.page = None, None
        self.login = LoginPage(self, self.start_session)
        self.login.pack(fill="both", expand=True)

    def start_session(self, user):
        self.user = user
        self.login.destroy()
        self.shell = ctk.CTkFrame(self, fg_color="transparent")
        self.shell.pack(fill="both", expand=True)
        self.build_sidebar()
        self.content = ctk.CTkFrame(self.shell, fg_color="transparent")
        self.content.pack(side="left", fill="both", expand=True)
        self.goto("Dashboard")

    # ------------------------------------------------ sidebar
    def build_sidebar(self):
        side = ctk.CTkFrame(self.shell, fg_color=SIDEBAR, corner_radius=0, width=250)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        brand = ctk.CTkFrame(side, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(26, 22))
        ctk.CTkLabel(brand, image=logo_image(44), text="").pack(side="left")
        names = ctk.CTkFrame(brand, fg_color="transparent")
        names.pack(side="left", padx=12)
        ctk.CTkLabel(names, text="MedTrack", font=(FONT, 20, "bold"), text_color="white").pack(anchor="w")
        ctk.CTkLabel(names, text="Pharmacy Management", font=(FONT, 10), text_color=SIDEBAR_TEXT).pack(anchor="w")

        ctk.CTkLabel(side, text="MENU", font=(FONT, 10, "bold"), text_color="#7FA9A6").pack(anchor="w", padx=26, pady=(0, 6))
        self.nav_buttons = {}
        for name, icon, _ in self.visible_nav():
            b = ctk.CTkButton(side, text=f"  {icon}   {name}", anchor="w", height=44, corner_radius=10,
                              fg_color="transparent", hover_color=SIDEBAR_HOVER, text_color=SIDEBAR_TEXT,
                              font=F_BODY, command=lambda n=name: self.goto(n))
            b.pack(fill="x", padx=14, pady=2)
            self.nav_buttons[name] = b

        # bottom area: theme switch, user, logout
        ctk.CTkButton(side, text="  ⏻   Logout", anchor="w", height=44, corner_radius=10, fg_color="transparent",
                      hover_color="#7A3A40", text_color="#FFB8BC", font=F_BODY,
                      command=self.show_login).pack(side="bottom", fill="x", padx=14, pady=(2, 18))
        user = ctk.CTkFrame(side, fg_color=SIDEBAR_HOVER, corner_radius=12)
        user.pack(side="bottom", fill="x", padx=14, pady=6)
        ctk.CTkLabel(user, text=f"👤  {self.user['username']}", font=F_BOLD, text_color="white").pack(padx=14, pady=(10, 0), anchor="w")
        ctk.CTkLabel(user, text=f"      {self.user['role']}", font=F_SMALL, text_color=SIDEBAR_TEXT).pack(padx=14, pady=(0, 10), anchor="w")
        self.theme_switch = ctk.CTkSwitch(side, text="Dark mode", command=self.toggle_theme, font=F_SMALL,
                                          text_color=SIDEBAR_TEXT, progress_color=PRIMARY)
        self.theme_switch.pack(side="bottom", anchor="w", padx=24, pady=10)
        if ctk.get_appearance_mode() == "Dark":
            self.theme_switch.select()

    def toggle_theme(self):
        ctk.set_appearance_mode("dark" if self.theme_switch.get() else "light")
        self.goto(self.current)                      # redraw page (charts need a refresh)

    # ------------------------------------------------ page navigation (one window, many frames)
    def goto(self, name):
        if self.page:
            self.page.destroy()
        page_class = next(cls for n, _, cls in NAV if n == name)
        self.page = page_class(self.content, self)
        self.page.pack(fill="both", expand=True)
        self.current = name
        for n, button in self.nav_buttons.items():   # highlight the active menu item
            active = n == name
            button.configure(fg_color=PRIMARY if active else "transparent",
                             text_color="white" if active else SIDEBAR_TEXT,
                             font=F_BOLD if active else F_BODY)


if __name__ == "__main__":
    MedTrackApp().mainloop()
