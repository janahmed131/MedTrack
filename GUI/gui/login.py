import customtkinter as ctk
from gui.theme import *
from gui.components import Card, Btn, TextEntry, logo_image
from services import data_service as data


class LoginPage(ctk.CTkFrame):
    def __init__(self, parent, on_login):
        super().__init__(parent, fg_color=BG)
        self.on_login = on_login  # Callback after successful login

        # Left panel: branding and system features
        left = ctk.CTkFrame(self, fg_color=SIDEBAR, corner_radius=0, width=520)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)  # Keep fixed width

        box = ctk.CTkFrame(left, fg_color="transparent")
        box.place(relx=0.5, rely=0.5, anchor="center")  # Center content

        ctk.CTkLabel(box, image=logo_image(110), text="").pack()
        ctk.CTkLabel(box, text="MedTrack", font=(FONT, 40, "bold"), text_color="white").pack(pady=(14, 0))
        ctk.CTkLabel(box, text="Pharmacy Management System", font=(FONT, 16),
                     text_color=SIDEBAR_TEXT).pack(pady=(2, 28))

        # Display system features
        for line in ("✔  Medicine & batch tracking", "✔  Low-stock and expiry alerts",
                     "✔  Fast sales and invoices", "✔  Clear reports and charts"):
            ctk.CTkLabel(box, text=line, font=F_BODY, text_color=SIDEBAR_TEXT, anchor="w").pack(anchor="w", pady=3)

        # Right panel: login form
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True)

        card = Card(right)
        card.place(relx=0.5, rely=0.5, anchor="center")

        form = ctk.CTkFrame(card.body, fg_color="transparent")
        form.pack(padx=46, pady=40)

        ctk.CTkLabel(form, text="Welcome back", font=F_TITLE, text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(form, text="Sign in to continue", font=F_BODY, text_color=MUTED).pack(anchor="w", pady=(0, 22))

        # Username input
        ctk.CTkLabel(form, text="Username", font=F_BOLD, text_color=TEXT).pack(anchor="w")
        self.user = TextEntry(form, "Enter your username", width=320)
        self.user.pack(pady=(4, 14))

        # Password input (hidden by default)
        ctk.CTkLabel(form, text="Password", font=F_BOLD, text_color=TEXT).pack(anchor="w")
        self.password = TextEntry(form, "Enter your password", width=320, show="•")
        self.password.pack(pady=(4, 10))

        # Checkbox to show/hide password
        ctk.CTkCheckBox(form, text="Show password", command=self.toggle_password, font=F_SMALL,
                        text_color=MUTED, fg_color=PRIMARY, hover_color=PRIMARY_HOVER,
                        border_color=BORDER, checkbox_width=18, checkbox_height=18).pack(anchor="w")

        self.error = ctk.CTkLabel(form, text="", font=F_SMALL, text_color=DANGER)
        self.error.pack(pady=(10, 4))

        Btn(form, "Sign in", self.submit, width=320).pack()

        # Press Enter to submit login
        self.user.bind("<Return>", lambda e: self.submit())
        self.password.bind("<Return>", lambda e: self.submit())

        # Automatically focus username after 300 ms
        self.after(300, self.user.focus)

    def toggle_password(self):
        # Switch between hidden and visible password
        self.password.configure(show="" if self.password.cget("show") else "•")

    def submit(self):
        # Send credentials to backend for authentication
        ok, result = data.login(self.user.get(), self.password.get())  # Backend/auth.py

        if ok:
            self.on_login(result)  # Pass user_id, username and role to main app
        else:
            self.error.configure(text=result)  # Display error message