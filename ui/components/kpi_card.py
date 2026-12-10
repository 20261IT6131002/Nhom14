import tkinter as tk
from config import COLORS, FONT_FAMILY


class KPICard(tk.Frame):
    def __init__(
        self,
        master,
        title: str,
        amount: str,
        currency: str,
        subtext: str,
        badge_icon: str,
        accent_color: str,
        badge_bg: str,
        highlight_value: bool = False,
    ):
        super().__init__(
            master,
            bg=COLORS["card_bg"],
            bd=0,
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )

        tk.Frame(self, bg=accent_color, height=3).pack(fill=tk.X, side=tk.TOP)

        body = tk.Frame(self, bg=COLORS["card_bg"], padx=18, pady=14)
        body.pack(fill=tk.BOTH, expand=True)

        top_f = tk.Frame(body, bg=COLORS["card_bg"])
        top_f.pack(fill=tk.X)
        tk.Label(
            top_f,
            text=title,
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(side=tk.LEFT)

        tk.Label(
            top_f,
            text=badge_icon,
            font=(FONT_FAMILY, 10, "bold"),
            bg=badge_bg,
            fg=accent_color,
            width=2,
            height=1,
        ).pack(side=tk.RIGHT)

        amt_f = tk.Frame(body, bg=COLORS["card_bg"])
        amt_f.pack(anchor=tk.W, pady=(6, 2))

        val_color = accent_color if highlight_value else COLORS["text_main"]
        tk.Label(
            amt_f,
            text=amount,
            font=(FONT_FAMILY, 18, "bold"),
            bg=COLORS["card_bg"],
            fg=val_color,
        ).pack(side=tk.LEFT)
        tk.Label(
            amt_f,
            text=f" {currency}",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(side=tk.LEFT, pady=(5, 0))

        tk.Label(
            body,
            text=subtext,
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W)
