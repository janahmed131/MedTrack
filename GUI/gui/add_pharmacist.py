import customtkinter as ctk

from gui.theme import *
from gui.components import Card, Btn, TextEntry, page_header
from services import data_service as data


class AddPharmacistPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app  # Reference to main application

        # Page title and description
        page_header(
            self,
            "Add Pharmacist",
            "Create a login account for a new pharmacist",
        )

        # Card containing the registration form
        card = Card(self)
        card.pack(anchor="n", padx=30, pady=18)

        form = ctk.CTkFrame(card.body, fg_color="transparent")
        form.pack(fill="both", padx=34, pady=28)

        # Username input
        ctk.CTkLabel(
            form, text="Username", font=F_BOLD, text_color=TEXT
        ).pack(anchor="w")
        self.username = TextEntry(form, "Enter username", width=340)
        self.username.pack(fill="x", pady=(4, 14))

        # Password input (hidden)
        ctk.CTkLabel(
            form, text="Password", font=F_BOLD, text_color=TEXT
        ).pack(anchor="w")
        self.password = TextEntry(
            form, "Create a password", width=340, show="•"
        )
        self.password.pack(fill="x", pady=(4, 14))

        # Confirm password to prevent typing mistakes
        ctk.CTkLabel(
            form, text="Confirm password", font=F_BOLD, text_color=TEXT
        ).pack(anchor="w")
        self.confirm_password = TextEntry(
            form, "Re-enter the password", width=340, show="•"
        )
        self.confirm_password.pack(fill="x", pady=(4, 14))

        # Error message display
        self.error = ctk.CTkLabel(
            form, text="", font=F_SMALL, text_color=DANGER
        )
        self.error.pack(anchor="w", pady=(0, 8))

        # Submit button
        Btn(
            form, "Add Pharmacist", self.submit, width=340
        ).pack(fill="x")

    def submit(self):
        # Get input values; strip removes extra spaces from username
        username = self.username.get().strip()
        password = self.password.get()
        confirm_password = self.confirm_password.get()

        # Validate that all fields are filled
        if not username or not password or not confirm_password:
            self.error.configure(text="Please fill in all fields")
            return  # Stop if any field is empty

        # Check that both passwords match
        if password != confirm_password:
            self.error.configure(text="Passwords do not match")
            return

        # Send data to backend to create pharmacist account
        ok, message = data.add_pharmacist(username, password)

        if not ok:
            self.error.configure(text=message)  # Display backend error
            return

        # Clear fields after successful registration
        self.username.delete(0, "end")
        self.password.delete(0, "end")
        self.confirm_password.delete(0, "end")
        self.error.configure(text="")

        # Show success notification through main app
        self.app.toast(message)