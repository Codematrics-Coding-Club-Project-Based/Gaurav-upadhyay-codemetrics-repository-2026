"""
Reusable widget helpers for the Student Management System.
"""
import tkinter as tk
from tkinter import ttk
from theme import *


# ─────────────────────────── LABEL HELPERS ──────────────────────────

def label(parent, text, font=FONT_BODY, fg=TEXT_PRI, bg=None, **kw):
    bg = bg or parent.cget("bg")
    return tk.Label(parent, text=text, font=font, fg=fg, bg=bg, **kw)


def title_label(parent, text, **kw):
    return label(parent, text, font=FONT_TITLE, **kw)


def heading_label(parent, text, **kw):
    return label(parent, text, font=FONT_HEADING, **kw)


def muted_label(parent, text, **kw):
    return label(parent, text, font=FONT_SMALL, fg=TEXT_MUTED, **kw)


# ──────────────────────────── FRAMES ────────────────────────────────

def card_frame(parent, **kw):
    kw.setdefault("bg", BG_CARD)
    kw.setdefault("padx", PAD)
    kw.setdefault("pady", PAD)
    return tk.Frame(parent, **kw)


def dark_frame(parent, **kw):
    kw.setdefault("bg", BG_DARK)
    return tk.Frame(parent, **kw)


# ──────────────────────────── BUTTONS ───────────────────────────────

class ModernButton(tk.Button):
    """Flat coloured button with hover highlight."""

    def __init__(self, parent, text, command=None,
                 bg=ACCENT, fg=TEXT_PRI, hover=None, **kw):
        self._bg    = bg
        self._hover = hover or self._lighten(bg)
        kw.setdefault("relief", "flat")
        kw.setdefault("cursor", "hand2")
        kw.setdefault("font", FONT_SUBHEAD)
        kw.setdefault("padx", 14)
        kw.setdefault("pady", 7)
        kw.setdefault("bd", 0)
        super().__init__(parent, text=text, command=command,
                         bg=bg, fg=fg, activebackground=self._hover,
                         activeforeground=fg, **kw)
        self.bind("<Enter>", lambda e: self.config(bg=self._hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))

    @staticmethod
    def _lighten(hex_color, amount=30):
        h = hex_color.lstrip("#")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        r = min(255, r + amount)
        g = min(255, g + amount)
        b = min(255, b + amount)
        return f"#{r:02x}{g:02x}{b:02x}"


def danger_button(parent, text, command=None, **kw):
    return ModernButton(parent, text=text, command=command, bg=DANGER, **kw)


def success_button(parent, text, command=None, **kw):
    return ModernButton(parent, text=text, command=command, bg=SUCCESS, **kw)


def info_button(parent, text, command=None, **kw):
    return ModernButton(parent, text=text, command=command, bg=INFO, **kw)


# ──────────────────────────── ENTRIES ───────────────────────────────

def styled_entry(parent, textvariable=None, width=20, **kw):
    kw.setdefault("relief", "flat")
    kw.setdefault("font", FONT_BODY)
    kw.setdefault("bg", BG_INPUT)
    kw.setdefault("fg", TEXT_PRI)
    kw.setdefault("insertbackground", TEXT_PRI)
    kw.setdefault("bd", 4)
    e = tk.Entry(parent, textvariable=textvariable, width=width, **kw)
    e.bind("<FocusIn>",  lambda ev: e.config(bg=BG_HOVER))
    e.bind("<FocusOut>", lambda ev: e.config(bg=BG_INPUT))
    return e


def styled_combobox(parent, values=(), textvariable=None, width=18, **kw):
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Dark.TCombobox",
                    fieldbackground=BG_INPUT,
                    background=BG_INPUT,
                    foreground=TEXT_PRI,
                    arrowcolor=TEXT_SEC,
                    bordercolor=BORDER,
                    lightcolor=BG_INPUT,
                    darkcolor=BG_INPUT)
    style.map("Dark.TCombobox",
              fieldbackground=[("readonly", BG_INPUT)],
              selectbackground=[("readonly", BG_SELECTED)])
    cb = ttk.Combobox(parent, values=values, textvariable=textvariable,
                      width=width, style="Dark.TCombobox", state="readonly", **kw)
    return cb


# ──────────────────────────── TREEVIEW ──────────────────────────────

def styled_treeview(parent, columns, headings, col_widths=None):
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Dark.Treeview",
                    background=BG_CARD,
                    foreground=TEXT_PRI,
                    fieldbackground=BG_CARD,
                    rowheight=30,
                    font=FONT_BODY,
                    bordercolor=BORDER,
                    borderwidth=0)
    style.configure("Dark.Treeview.Heading",
                    background=BG_SIDEBAR,
                    foreground=ACCENT,
                    font=FONT_SUBHEAD,
                    relief="flat",
                    borderwidth=0)
    style.map("Dark.Treeview",
              background=[("selected", BG_SELECTED)],
              foreground=[("selected", TEXT_PRI)])
    style.map("Dark.Treeview.Heading",
              background=[("active", BG_HOVER)])

    frame = tk.Frame(parent, bg=BG_DARK)

    tree = ttk.Treeview(frame, columns=columns, show="headings",
                        style="Dark.Treeview")

    for col, heading in zip(columns, headings):
        tree.heading(col, text=heading,
                     command=lambda c=col: sort_tree(tree, c, False))
        w = (col_widths or {}).get(col, 120)
        tree.column(col, width=w, anchor="w", minwidth=60)

    # Scrollbars
    vsb = ttk.Scrollbar(frame, orient="vertical",   command=tree.yview)
    hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    # Alternating row colours
    tree.tag_configure("odd",  background=BG_CARD)
    tree.tag_configure("even", background="#1E2130")

    return frame, tree


def sort_tree(tree, col, reverse):
    data = [(tree.set(k, col), k) for k in tree.get_children("")]
    try:
        data.sort(key=lambda t: float(t[0]), reverse=reverse)
    except ValueError:
        data.sort(reverse=reverse)
    for index, (_, k) in enumerate(data):
        tree.move(k, "", index)
        tag = "even" if index % 2 == 0 else "odd"
        tree.item(k, tags=(tag,))
    tree.heading(col, command=lambda: sort_tree(tree, col, not reverse))


def refresh_row_tags(tree):
    for i, iid in enumerate(tree.get_children()):
        tag = "even" if i % 2 == 0 else "odd"
        tree.item(iid, tags=(tag,))


# ──────────────────────── SEPARATOR / BADGE ─────────────────────────

def hsep(parent, bg=BORDER):
    return tk.Frame(parent, height=1, bg=bg)


def badge(parent, text, color=ACCENT):
    return tk.Label(parent, text=text, font=FONT_SMALL,
                    fg="#FFFFFF", bg=color,
                    padx=6, pady=2, relief="flat")


# ─────────────────────────── FORM ROW ───────────────────────────────

def form_row(parent, lbl_text, widget, row, col=0, label_width=16):
    lbl = tk.Label(parent, text=lbl_text, font=FONT_BODY,
                   fg=TEXT_SEC, bg=parent.cget("bg"),
                   width=label_width, anchor="w")
    lbl.grid(row=row, column=col,   sticky="w", padx=(0, 8), pady=4)
    widget.grid(row=row, column=col+1, sticky="ew", padx=(0, 4), pady=4)
    return lbl, widget


# ────────────────────────── STAT CARD ───────────────────────────────

class StatCard(tk.Frame):
    def __init__(self, parent, title, value, icon="", color=ACCENT, **kw):
        super().__init__(parent, bg=BG_CARD, padx=18, pady=14, **kw)
        tk.Label(self, text=icon, font=("Segoe UI Emoji", 22),
                 bg=BG_CARD, fg=color).pack(anchor="w")
        tk.Label(self, text=str(value), font=(FONT_FAMILY, 26, "bold"),
                 bg=BG_CARD, fg=color).pack(anchor="w", pady=(4, 0))
        tk.Label(self, text=title, font=FONT_SMALL,
                 bg=BG_CARD, fg=TEXT_SEC).pack(anchor="w")
        # Accent bar at bottom
        tk.Frame(self, height=3, bg=color).pack(fill="x", side="bottom")


# ─────────────────────── SEARCH BAR ─────────────────────────────────

class SearchBar(tk.Frame):
    def __init__(self, parent, on_search, placeholder="Search students…", **kw):
        super().__init__(parent, bg=BG_CARD, **kw)
        self._ph   = placeholder
        self._var  = tk.StringVar()
        self._var.trace_add("write", lambda *_: on_search(self._var.get()))

        tk.Label(self, text="🔍", font=("Segoe UI Emoji", 12),
                 bg=BG_CARD, fg=TEXT_SEC).pack(side="left", padx=(8, 4))

        self._entry = tk.Entry(self, textvariable=self._var,
                               font=FONT_BODY, bg=BG_CARD, fg=TEXT_PRI,
                               relief="flat", insertbackground=TEXT_PRI,
                               bd=0)
        self._entry.pack(side="left", fill="x", expand=True, ipady=8)
        self._entry.insert(0, placeholder)
        self._entry.config(fg=TEXT_MUTED)
        self._entry.bind("<FocusIn>",  self._clear_ph)
        self._entry.bind("<FocusOut>", self._restore_ph)

    def _clear_ph(self, _):
        if self._entry.get() == self._ph:
            self._entry.delete(0, "end")
            self._entry.config(fg=TEXT_PRI)

    def _restore_ph(self, _):
        if not self._entry.get():
            self._entry.insert(0, self._ph)
            self._entry.config(fg=TEXT_MUTED)

    def get(self):
        v = self._var.get()
        return "" if v == self._ph else v
