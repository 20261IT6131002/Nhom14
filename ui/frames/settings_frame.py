import tkinter as tk
from config import APP_VERSION, COLORS, FONT_FAMILY
from ui.components.custom_widgets import HoverButton, create_card


class SettingsFrame(tk.Frame):
    def __init__(self, master, user: dict, db_mode: str, on_logout):
        super().__init__(master, bg=COLORS["bg_main"])
        self.user = user or {}
        self.db_mode = db_mode
        self.on_logout = on_logout
        self._build_ui()

    def _build_ui(self):
        top_h = tk.Frame(self, bg=COLORS["bg_main"])
        top_h.pack(fill=tk.X, pady=(0, 16))
        tk.Label(
            top_h,
            text="Tài khoản & Cài đặt",
            font=(FONT_FAMILY, 16, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
        ).pack(side=tk.LEFT)

        card = create_card(self, padx=24, pady=24)
        card.pack(fill=tk.X)

        full_name = self.user.get("FullName") or "Người dùng"
        email = self.user.get("Email") or ""

        tk.Label(
            card,
            text=f"Họ và tên: {full_name}",
            font=(FONT_FAMILY, 11, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        ).pack(anchor=tk.W)
        tk.Label(
            card,
            text=f"Email: {email}",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=4)
        tk.Label(
            card,
            text="Đơn vị tiền tệ: VNĐ (Việt Nam Đồng)",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=4)
        tk.Label(
            card,
            text=f"Nguồn dữ liệu: {self.db_mode}",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=4)
        tk.Label(
            card,
            text=f"Phiên bản ứng dụng: {APP_VERSION}",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=(4, 16))

        HoverButton(
            card,
            default_bg=COLORS["expense"],
            hover_bg="#be123c",
            text="Đăng xuất",
            font=(FONT_FAMILY, 9, "bold"),
            fg="#ffffff",
            padx=16,
            pady=8,
            command=self.on_logout,
        ).pack(anchor=tk.W)
