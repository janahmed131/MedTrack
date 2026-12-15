"""
Reusable building blocks shared by every screen.
If you want to change how MedTrack looks, change it here (and in theme.py).
"""
from datetime import datetime
import customtkinter as ctk
from PIL import Image, ImageDraw

from gui.theme import *


# ============================================================ LOGO
def make_logo(size=128):
    """Draws the MedTrack logo with Pillow (rounded square + cross + heartbeat)."""
    S = size * 4                                   # draw big, shrink later = smooth edges
    top, bottom = (96, 160, 240), (28, 76, 164)    # blue gradient
    grad = Image.new("RGB", (S, S))
    pen = ImageDraw.Draw(grad)
    for y in range(S):
        t = y / S
        pen.line([(0, y), (S, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.28), fill=255)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)
    m, t, L, up = S / 2, S * 0.17, S * 0.46, S * 0.07          # centre, thickness, length, lift
    r = int(t * 0.3)
    d.rounded_rectangle([m - t / 2, m - L / 2 - up, m + t / 2, m + L / 2 - up], radius=r, fill="white")
    d.rounded_rectangle([m - L / 2, m - t / 2 - up, m + L / 2, m + t / 2 - up], radius=r, fill="white")
    y = S * 0.80                                                # heartbeat line
    pts = [(S * .16, y), (S * .38, y), (S * .46, y - S * .10), (S * .55, y + S * .08), (S * .62, y), (S * .84, y)]
    d.line(pts, fill=(255, 255, 255, 230), width=int(S * 0.035), joint="curve")
    return img.resize((size, size), Image.LANCZOS)


def logo_image(size=40):
    img = make_logo(size * 2)
    return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))


# ============================================================ CARD WITH SHADOW
class Card(ctk.CTkFrame):
    """
    A rounded white card with a soft shadow.
    Tkinter has no real shadows, so we nest 3 frames whose colours get darker
    towards the inside and are pushed 1-2px down: it looks like a blurred shadow.
    Put your widgets inside  card.body
    """
    def __init__(self, parent, **kw):
        super().__init__(parent, fg_color=SHADOW[0], corner_radius=18, **kw)
        holder = self
        for color, radius in ((SHADOW[1], 17), (SHADOW[2], 16)):
            layer = ctk.CTkFrame(holder, fg_color=color, corner_radius=radius)
            layer.pack(fill="both", expand=True, padx=1, pady=(0, 2))
            holder = layer
        self.body = ctk.CTkFrame(holder, fg_color=CARD, corner_radius=15)
        self.body.pack(fill="both", expand=True, padx=1, pady=(0, 1))


# ============================================================ SMALL WIDGETS
_BUTTONS = {   # kind: (colour, hover colour)
    "primary":   (PRIMARY, PRIMARY_HOVER),
    "secondary": (SECONDARY, SECONDARY_HOVER),
    "danger":    (("#C23B47", "#C94652"), ("#A5303B", "#B33B47")),
    "info":      (("#14688F", "#2A7FA8"), ("#0F577A", "#226C90")),
}


def Btn(parent, text, command=None, kind="primary", width=130):
    color, hover = _BUTTONS[kind]
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=38,
                         corner_radius=10, fg_color=color, hover_color=hover,
                         text_color="white", font=F_BOLD)


def TextEntry(parent, placeholder="", width=260, show=None):
    return ctk.CTkEntry(parent, placeholder_text=placeholder, width=width, height=38,
                        corner_radius=10, fg_color=BG, border_width=0,
                        text_color=TEXT, placeholder_text_color=MUTED, font=F_BODY, show=show)


def Dropdown(parent, values, command=None, width=170):
    return ctk.CTkOptionMenu(parent, values=values, command=command, width=width, height=38,
                             corner_radius=10, fg_color=CARD, button_color=PRIMARY,
                             button_hover_color=PRIMARY_HOVER, text_color=TEXT, font=F_BODY,
                             dropdown_fg_color=CARD, dropdown_text_color=TEXT,
                             dropdown_hover_color=ROW_HOVER, dropdown_font=F_BODY)


def Badge(parent, text, kind="ok"):
    color, soft = STATUS[kind]
    return ctk.CTkLabel(parent, text=f" {text} ", fg_color=soft, text_color=color,
                        corner_radius=10, height=24, font=(FONT, 11, "bold"))


def page_header(parent, title, subtitle=""):
    head = ctk.CTkFrame(parent, fg_color="transparent")
    head.pack(fill="x", padx=30, pady=(26, 14))
    left = ctk.CTkFrame(head, fg_color="transparent")
    left.pack(side="left")
    ctk.CTkLabel(left, text=title, font=F_TITLE, text_color=TEXT).pack(anchor="w")
    if subtitle:
        ctk.CTkLabel(left, text=subtitle, font=F_BODY, text_color=MUTED).pack(anchor="w")
    ctk.CTkLabel(head, text="  " + datetime.now().strftime("%A, %d %B %Y") + "  ", font=F_SMALL,
                 fg_color=PRIMARY_SOFT, text_color=PRIMARY_TEXT, corner_radius=12,
                 height=30).pack(side="right")
    return head


# ============================================================ STAT CARD (with count-up effect)
class StatCard(Card):
    def __init__(self, parent, title, value, icon, kind="primary", suffix=""):
        super().__init__(parent)
        color, soft = (PRIMARY, PRIMARY_SOFT) if kind == "primary" else STATUS[kind]
        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=14)
        ctk.CTkLabel(row, text=icon, width=44, height=44, corner_radius=22, fg_color=soft,
                     text_color=color, font=(FONT, 17)).pack(side="left")
        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", padx=(10, 0))
        self.value_label = ctk.CTkLabel(info, text="0", font=F_STAT, text_color=TEXT)
        self.value_label.pack(anchor="w")
        ctk.CTkLabel(info, text=title, font=F_STAT_TITLE, text_color=MUTED).pack(anchor="w")
        self._count_up(value, suffix)

    def _count_up(self, target, suffix, step=0, steps=18):
        """Animation: the number counts up from 0 to its real value."""
        if not self.winfo_exists():
            return
        self.value_label.configure(text=f"{int(target * step / steps):,}{suffix}")
        if step < steps:
            self.after(30, self._count_up, target, suffix, step + 1, steps)


# ============================================================ DATA TABLE
class DataTable(ctk.CTkFrame):
    """
    A modern table built from rows of labels (instead of ttk.Treeview) so it
    follows the light/dark theme, has zebra rows, hover, selection and badges.

    Cell values:   "text"            -> normal text
                   ("Low", "warn")   -> coloured badge (kinds: ok, warn, danger, info)
    """
    def __init__(self, parent, columns, weights=None, on_select=None):
        super().__init__(parent, fg_color="transparent")
        self.on_select = on_select
        self.weights = weights or [1] * len(columns)
        self.selected = None             # list of values of the selected row
        self.selected_id = None          # hidden database id of the selected row (if ids were given)
        self._sel_row = None
        self._rows = []

        head = ctk.CTkFrame(self, fg_color=PRIMARY_SOFT, corner_radius=10, height=38)
        head.pack(fill="x", padx=(0, 16), pady=(0, 6))      # 16px = scrollbar width
        self._configure_columns(head)
        for i, name in enumerate(columns):
            ctk.CTkLabel(head, text=name.upper(), font=(FONT, 11, "bold"), text_color=PRIMARY_TEXT,
                         anchor="w").grid(row=0, column=i, sticky="ew", padx=12, pady=8)
        self.body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True)

    def _configure_columns(self, frame):
        for i, w in enumerate(self.weights):
            frame.grid_columnconfigure(i, weight=w, uniform="col")

    def set_rows(self, rows, ids=None):
        """rows = list of tuples to show;  ids = optional database id for each row (not shown)."""
        for r in self._rows:
            r.destroy()
        self._rows, self._sel_row, self.selected, self.selected_id = [], None, None, None
        if not rows:
            empty = ctk.CTkLabel(self.body, text="Nothing to show", text_color=MUTED, font=F_BODY)
            empty.pack(pady=30)
            self._rows.append(empty)
        for n, values in enumerate(rows):
            row = ctk.CTkFrame(self.body, fg_color=ROW_ALT if n % 2 else CARD, corner_radius=8, height=40)
            row._row_bg = ROW_ALT if n % 2 else CARD
            row._row_vals = [v[0] if isinstance(v, tuple) else v for v in values]
            row._row_id = ids[n] if ids else None
            row.pack(fill="x", pady=1)
            self._configure_columns(row)
            for i, v in enumerate(values):
                if isinstance(v, tuple):
                    Badge(row, v[0], v[1]).grid(row=0, column=i, sticky="w", padx=12, pady=7)
                else:
                    ctk.CTkLabel(row, text=str(v), font=F_BODY, text_color=TEXT,
                                 anchor="w").grid(row=0, column=i, sticky="ew", padx=12, pady=8)
            for w in [row] + row.winfo_children():          # hover + click on the row AND its labels
                w.bind("<Enter>", lambda e, r=row: self._hover(r), add="+")
                w.bind("<Leave>", lambda e, r=row: self._leave(r), add="+")
                w.bind("<Button-1>", lambda e, r=row: self._select(r), add="+")
            self._rows.append(row)

    def _hover(self, row):
        if row is not self._sel_row:
            row.configure(fg_color=ROW_HOVER)

    def _leave(self, row):
        x, y = row.winfo_pointerxy()
        under = row.winfo_containing(x, y)
        if under is not None and str(under).startswith(str(row)):
            return                                          # still inside the row (moved onto a label)
        if row is not self._sel_row:
            row.configure(fg_color=row._row_bg)

    def _select(self, row):
        if self._sel_row is not None and self._sel_row.winfo_exists():
            self._sel_row.configure(fg_color=self._sel_row._row_bg)
        self._sel_row, self.selected, self.selected_id = row, row._row_vals, row._row_id
        row.configure(fg_color=ROW_SEL)
        if self.on_select:
            self.on_select(row._row_vals)


# ============================================================ TOAST (slide-in message)
_ICONS = {"ok": "✔", "warn": "⚠", "danger": "✖", "info": "ℹ"}


def toast(root, message, kind="ok"):
    color, soft = STATUS[kind]
    box = ctk.CTkFrame(root, fg_color=soft, corner_radius=12)
    ctk.CTkLabel(box, text=f"{_ICONS[kind]}   {message}", font=F_BOLD,
                 text_color=color).pack(padx=20, pady=12)

    def slide(offset=40):                                   # slides up 40px -> 0
        if not box.winfo_exists():
            return
        box.place(relx=1.0, rely=1.0, x=-28, y=-28 + offset, anchor="se")
        box.lift()
        if offset > 0:
            box.after(16, slide, offset - 5)
        else:
            box.after(2800, lambda: box.winfo_exists() and box.destroy())
    slide()


# ============================================================ DIALOGS
def center_on(win, owner):
    win.update_idletasks()
    x = owner.winfo_rootx() + (owner.winfo_width() - win.winfo_width()) // 2
    y = owner.winfo_rooty() + (owner.winfo_height() - win.winfo_height()) // 3
    win.geometry(f"+{max(x, 0)}+{max(y, 0)}")


class Dialog(ctk.CTkToplevel):
    """Base popup: logo + title on top, put your widgets in  self.content."""
    def __init__(self, parent, title):
        self.owner = parent.winfo_toplevel()
        super().__init__(self.owner, fg_color=CARD)
        self.title(title)
        self.resizable(False, False)
        self.transient(self.owner)
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=28, pady=(24, 10))
        ctk.CTkLabel(head, image=logo_image(34), text="").pack(side="left")
        ctk.CTkLabel(head, text=title, font=F_HEADING, text_color=PRIMARY).pack(side="left", padx=10)
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=28, pady=(0, 24))

    def show(self):
        center_on(self, self.owner)
        self.after(150, self._grab)         # small delay: needed on Linux/Windows

    def _grab(self):
        try:
            self.grab_set()
            self.focus_force()
        except Exception:
            pass


class FormDialog(Dialog):
    """
    Generic form.  fields = [("Label", "entry"), ("Category", "combo", [options...])]
    on_save(data_dict) may return an error message (string) to keep the form open.
    """
    def __init__(self, parent, title, fields, on_save, values=None):
        super().__init__(parent, title)
        values, self.on_save, self.widgets = values or {}, on_save, {}
        for label, kind, *opts in fields:
            ctk.CTkLabel(self.content, text=label, font=F_BOLD, text_color=TEXT,
                         anchor="w").pack(fill="x", pady=(8, 2))
            if kind == "combo":
                w = ctk.CTkComboBox(self.content, values=opts[0], width=340, height=38, corner_radius=10,
                                    fg_color=BG, border_width=0, button_color=PRIMARY,
                                    button_hover_color=PRIMARY_HOVER, text_color=TEXT, font=F_BODY,
                                    dropdown_fg_color=CARD, dropdown_text_color=TEXT,
                                    dropdown_hover_color=ROW_HOVER, state="readonly")
                w.set(values.get(label, opts[0][0]))
            else:
                w = TextEntry(self.content, width=340)
                if label in values:
                    w.insert(0, str(values[label]))
            w.pack()
            self.widgets[label] = w
        self.error = ctk.CTkLabel(self.content, text="", text_color=DANGER, font=F_SMALL)
        self.error.pack(pady=(10, 0))
        row = ctk.CTkFrame(self.content, fg_color="transparent")
        row.pack(pady=(6, 0))
        Btn(row, "Save", self._save).pack(side="left", padx=6)
        Btn(row, "Cancel", self.destroy, kind="secondary").pack(side="left", padx=6)
        self.show()

    def _save(self):
        data = {k: w.get().strip() for k, w in self.widgets.items()}
        for k, v in data.items():
            if not v:
                self.error.configure(text=f"Please fill in “{k}”")
                return
        problem = self.on_save(data)
        if problem:
            self.error.configure(text=problem)
        else:
            self.destroy()


def confirm(parent, message, on_yes):
    d = Dialog(parent, "Please confirm")
    ctk.CTkLabel(d.content, text=message, font=F_BODY, text_color=TEXT, wraplength=320).pack(pady=(4, 16))
    row = ctk.CTkFrame(d.content, fg_color="transparent")
    row.pack()
    Btn(row, "Yes, delete", lambda: (d.destroy(), on_yes()), kind="danger").pack(side="left", padx=6)
    Btn(row, "Cancel", d.destroy, kind="secondary").pack(side="left", padx=6)
    d.show()


def info_dialog(parent, title, pairs):
    d = Dialog(parent, title)
    for label, value in pairs:
        r = ctk.CTkFrame(d.content, fg_color="transparent")
        r.pack(fill="x", pady=3)
        ctk.CTkLabel(r, text=label, font=F_BODY, text_color=MUTED, width=120, anchor="w").pack(side="left")
        ctk.CTkLabel(r, text=str(value), font=F_BOLD, text_color=TEXT, anchor="w").pack(side="left")
    Btn(d.content, "Close", d.destroy, kind="secondary").pack(pady=(16, 0))
    d.show()
