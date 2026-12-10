import tkinter as tk
from config import COLORS, FONT_FAMILY, NAV_ITEMS
from services.auth_service import get_user_initials


class Sidebar(tk.Frame):
    def __init__(self, master, user: dict, on_navigate, on_logout):
        super().__init__(
            master,
            bg=COLORS["card_bg"],
            width=230,
            bd=0,
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        self.pack_propagate(False)
        self.user = user or {}
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self.nav_buttons = {}
        self._build_ui()

    def _build_ui(self):
        brand_f = tk.Frame(self, bg=COLORS["card_bg"], height=70)
        brand_f.pack(fill=tk.X, padx=18, pady=(20, 10))

        logo_box = tk.Label(
            brand_f,
            text="💼",
            font=(FONT_FAMILY, 12),
            bg=COLORS["primary"],
            fg="#ffffff",
            width=3,
            height=1,
            relief="flat",
        )
        logo_box.pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(
            brand_f,
            text="BudgetBuddy",
            font=(FONT_FAMILY, 13, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        ).pack(side=tk.LEFT, anchor=tk.W)

        tk.Label(
            self,
            text="KHÔNG GIAN LÀM VIỆC",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_dim"],
        ).pack(anchor=tk.W, padx=22, pady=(15, 8))

        for key, name, icon in NAV_ITEMS:
            btn_f = tk.Frame(self, bg=COLORS["card_bg"], cursor="hand2")
            btn_f.pack(fill=tk.X, padx=14, pady=2)

            btn_lbl = tk.Label(
                btn_f,
                text=f"  {icon}   {name}",
                font=(FONT_FAMILY, 10, "normal"),
                bg=COLORS["card_bg"],
                fg=COLORS["text_muted"],
                anchor=tk.W,
                padx=10,
                pady=8,
            )
            btn_lbl.pack(fill=tk.X)

            btn_f.bind("<Button-1>", lambda e, k=key: self.on_navigate(k))
            btn_lbl.bind("<Button-1>", lambda e, k=key: self.on_navigate(k))
            self.nav_buttons[key] = (btn_f, btn_lbl)

        spacer = tk.Frame(self, bg=COLORS["card_bg"])
        spacer.pack(fill=tk.BOTH, expand=True)

        footer_f = tk.Frame(self, bg=COLORS["card_bg"])
        footer_f.pack(fill=tk.X, side=tk.BOTTOM, padx=16, pady=16)

        sec_f = tk.Frame(footer_f, bg=COLORS["card_bg"])
        sec_f.pack(fill=tk.X, pady=(0, 10))
        tk.Label(
            sec_f,
            text="🛡️",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["income"],
        ).pack(side=tk.LEFT, padx=(0, 6))
        tk.Label(
            sec_f,
            text="Tài chính của bạn được bảo vệ",
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(side=tk.LEFT)

        tk.Frame(footer_f, bg=COLORS["border"], height=1).pack(fill=tk.X, pady=(0, 12))

        user_f = tk.Frame(footer_f, bg=COLORS["card_bg"])
        user_f.pack(fill=tk.X)

        full_name = self.user.get("FullName") or self.user.get("Email") or "Người dùng"
        email = self.user.get("Email") or ""
        initials = get_user_initials(full_name, email)

        tk.Label(
            user_f,
            text=initials,
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["primary_light"],
            fg=COLORS["primary"],
            width=3,
            height=1,
        ).pack(side=tk.LEFT, padx=(0, 10))

        details_f = tk.Frame(user_f, bg=COLORS["card_bg"])
        details_f.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(
            details_f,
            text=full_name,
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
            anchor=tk.W,
        ).pack(fill=tk.X)
        tk.Label(
            details_f,
            text=email,
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
            anchor=tk.W,
        ).pack(fill=tk.X)

        logout_btn = tk.Label(
            user_f,
            text="🚪",
            font=(FONT_FAMILY, 11),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
            cursor="hand2",
        )
        logout_btn.pack(side=tk.RIGHT)
        logout_btn.bind("<Button-1>", lambda e: self.on_logout())

    def set_active(self, view_name: str):
        for key, (frame, label) in self.nav_buttons.items():
            if key == view_name:
                frame.config(bg=COLORS["primary_light"])
                label.config(
                    bg=COLORS["primary_light"],
                    fg=COLORS["primary"],
                    font=(FONT_FAMILY, 10, "bold"),
                )
            else:
                frame.config(bg=COLORS["card_bg"])
                label.config(
                    bg=COLORS["card_bg"],
                    fg=COLORS["text_muted"],
                    font=(FONT_FAMILY, 10, "normal"),
                )
