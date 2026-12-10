import tkinter as tk
from config import COLORS


class HoverButton(tk.Button):
    def __init__(self, master, default_bg, hover_bg, **kw):
        super().__init__(
            master,
            bg=default_bg,
            activebackground=hover_bg,
            relief="flat",
            cursor="hand2",
            **kw,
        )
        self.default_bg = default_bg
        self.hover_bg = hover_bg
        self.bind("<Enter>", lambda e: self.config(bg=self.hover_bg))
        self.bind("<Leave>", lambda e: self.config(bg=self.default_bg))


def create_card(parent, **kwargs) -> tk.Frame:
    defaults = {
        "bg": COLORS["card_bg"],
        "bd": 0,
        "highlightbackground": COLORS["border"],
        "highlightthickness": 1,
    }
    defaults.update(kwargs)
    return tk.Frame(parent, **defaults)
