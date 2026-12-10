import tkinter as tk
from tkinter import messagebox
from config import APP_TITLE, COLORS, FONT_FAMILY
from ui.components.custom_widgets import create_card
from ui.frames.login_frame import LoginFrame
from ui.frames.register_frame import RegisterFrame


class AuthWindow(tk.Tk):
    def __init__(self, auth_controller):
        super().__init__()
        self.auth_controller = auth_controller
        self.authenticated_user = None
        self.active_frame = None

        self.title(APP_TITLE)
        self.resizable(True, True)
        self.minsize(480, 520)
        self.configure(bg=COLORS["bg_main"])
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()
        self.show_login()

    def _fit_and_center(self):
        self.update_idletasks()
        if self.state() == "zoomed":
            return
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        width = max(480, self.winfo_reqwidth())
        height = min(max(520, self.winfo_reqheight() + 12), max(screen_h - 80, 480))
        x = max((screen_w - width) // 2, 0)
        y = max((screen_h - height) // 2, 0)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_ui(self):
        outer = tk.Frame(self, bg=COLORS["bg_main"])
        outer.grid(row=0, column=0, padx=24, pady=16)

        brand_f = tk.Frame(outer, bg=COLORS["bg_main"])
        brand_f.pack(fill=tk.X, pady=(0, 12))

        logo_row = tk.Frame(brand_f, bg=COLORS["bg_main"])
        logo_row.pack(anchor=tk.CENTER)

        tk.Label(
            logo_row,
            text="💼",
            font=(FONT_FAMILY, 13),
            bg=COLORS["primary"],
            fg="#ffffff",
            width=3,
            height=1,
        ).pack(side=tk.LEFT, padx=(0, 10))
        tk.Label(
            logo_row,
            text="BudgetBuddy",
            font=(FONT_FAMILY, 17, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
        ).pack(side=tk.LEFT)

        tk.Label(
            brand_f,
            text="Quản lý Chi tiêu Cá nhân",
            font=(FONT_FAMILY, 9),
            bg=COLORS["bg_main"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.CENTER, pady=(4, 0))

        card = create_card(outer, padx=22, pady=16)
        card.pack()

        tk.Frame(card, bg=COLORS["card_bg"], width=380, height=1).pack()

        tab_row = tk.Frame(card, bg=COLORS["bg_main"], padx=4, pady=4)
        tab_row.pack(fill=tk.X, pady=(0, 14))

        self.login_tab = tk.Label(
            tab_row,
            text="Đăng nhập",
            font=(FONT_FAMILY, 9, "bold"),
            pady=6,
            cursor="hand2",
        )
        self.login_tab.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.login_tab.bind("<Button-1>", lambda e: self.show_login())

        self.register_tab = tk.Label(
            tab_row,
            text="Tạo tài khoản",
            font=(FONT_FAMILY, 9, "bold"),
            pady=6,
            cursor="hand2",
        )
        self.register_tab.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.register_tab.bind("<Button-1>", lambda e: self.show_register())

        self.form_container = tk.Frame(card, bg=COLORS["card_bg"])
        self.form_container.pack(fill=tk.BOTH, expand=True)

    def _update_tabs(self, active_tab: str):
        if active_tab == "login":
            self.login_tab.config(
                bg=COLORS["card_bg"], fg=COLORS["primary"]
            )
            self.register_tab.config(
                bg=COLORS["bg_main"], fg=COLORS["text_muted"]
            )
        else:
            self.login_tab.config(
                bg=COLORS["bg_main"], fg=COLORS["text_muted"]
            )
            self.register_tab.config(
                bg=COLORS["card_bg"], fg=COLORS["primary"]
            )

    def _clear_form(self):
        for child in self.form_container.winfo_children():
            child.destroy()

    def show_login(self, prefill_email: str = ""):
        self._update_tabs("login")
        self._clear_form()
        frame = LoginFrame(
            self.form_container,
            on_login=self._handle_login,
            on_switch_register=self.show_register,
        )
        frame.pack(fill=tk.BOTH, expand=True)
        if prefill_email:
            frame.prefill_email(prefill_email)
        self.active_frame = frame
        self._fit_and_center()

    def show_register(self):
        self._update_tabs("register")
        self._clear_form()
        frame = RegisterFrame(
            self.form_container,
            on_register=self._handle_register,
            on_switch_login=self.show_login,
        )
        frame.pack(fill=tk.BOTH, expand=True)
        self.active_frame = frame
        self._fit_and_center()

    def _handle_login(self, email: str, password: str, remember_me: bool = False):
        ok, result = self.auth_controller.login(email, password, remember_me)
        if not ok:
            if hasattr(self.active_frame, "show_error"):
                self.active_frame.show_error(str(result))
                self._fit_and_center()
            return
        self.authenticated_user = result
        self.destroy()

    def _handle_register(
        self,
        full_name: str,
        email: str,
        password: str,
        confirm_password: str,
    ):
        ok, result = self.auth_controller.register(
            full_name, email, password, confirm_password
        )
        if not ok:
            if hasattr(self.active_frame, "show_error"):
                self.active_frame.show_error(str(result))
                self._fit_and_center()
            return
        messagebox.showinfo(
            "Đăng ký thành công",
            "Tạo tài khoản thành công! Vui lòng đăng nhập.",
            parent=self,
        )
        self.show_login(prefill_email=result.get("Email", email.strip()))
