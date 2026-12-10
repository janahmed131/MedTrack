import customtkinter as ctk

from gui.theme import *
from gui.components import Card, Btn, TextEntry, page_header
from services import data_service as data


class AddPharmacistPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app

        page_header(
            self,
            "Add Pharmacist",
            "Create a login account for a new pharmacist",
        )

        card = Card(self)
        card.pack(anchor="n", padx=30, pady=18)

        form = ctk.CTkFrame(card.body, fg_color="transparent")
        form.pack(fill="both", padx=34, pady=28)

        ctk.CTkLabel(
            form, text="Username", font=F_BOLD, text_color=TEXT
        ).pack(anchor="w")
        self.username = TextEntry(form, "Enter username", width=340)
        self.username.pack(fill="x", pady=(4, 14))

        ctk.CTkLabel(
            form, text="Password", font=F_BOLD, text_color=TEXT
        ).pack(anchor="w")
        self.password = TextEntry(
            form, "Create a password", width=340, show="•"
        )
        self.password.pack(fill="x", pady=(4, 14))

        ctk.CTkLabel(
            form, text="Confirm password", font=F_BOLD, text_color=TEXT
        ).pack(anchor="w")
        self.confirm_password = TextEntry(
            form, "Re-enter the password", width=340, show="•"
        )
        self.confirm_password.pack(fill="x", pady=(4, 14))

        self.error = ctk.CTkLabel(
            form, text="", font=F_SMALL, text_color=DANGER
        )
        self.error.pack(anchor="w", pady=(0, 8))

        Btn(
            form, "Add Pharmacist", self.submit, width=340
        ).pack(fill="x")

    def submit(self):
        username = self.username.get().strip()
        password = self.password.get()
        confirm_password = self.confirm_password.get()

        if not username or not password or not confirm_password:
            self.error.configure(text="Please fill in all fields")
            return

        if password != confirm_password:
            self.error.configure(text="Passwords do not match")
            return

        ok, message = data.add_pharmacist(username, password)

        if not ok:
            self.error.configure(text=message)
            return

        self.username.delete(0, "end")
        self.password.delete(0, "end")
        self.confirm_password.delete(0, "end")
        self.error.configure(text="")
        self.app.toast(message)