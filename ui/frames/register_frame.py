import tkinter as tk
from config import COLORS, FONT_FAMILY
from services.auth_service import (
    validate_confirm_password,
    validate_email,
    validate_full_name,
    validate_password,
)
from ui.components.custom_widgets import HoverButton


class RegisterFrame(tk.Frame):
    def __init__(self, master, on_register, on_switch_login):
        super().__init__(master, bg=COLORS["card_bg"])
        self.on_register = on_register
        self.on_switch_login = on_switch_login
        self.fields = {}
        self.touched = {}
        self.field_errors = {}
        self._initializing = True
        self._build_ui()
        self._initializing = False

    def _make_entry(self, key: str, label_text: str, is_secret: bool = False):
        tk.Label(
            self,
            text=label_text,
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=(0, 3))

        input_box = tk.Frame(
            self,
            bg=COLORS["bg_main"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        input_box.pack(fill=tk.X)

        var = tk.StringVar()
        entry = tk.Entry(
            input_box,
            textvariable=var,
            font=(FONT_FAMILY, 10),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            bd=0,
            highlightthickness=0,
            show="•" if is_secret else "",
        )
        entry.pack(
            side=tk.LEFT,
            fill=tk.X,
            expand=True,
            padx=(8, 4 if is_secret else 8),
            ipady=5,
        )

        if is_secret:
            is_visible = [False]
            eye_btn = tk.Label(
                input_box,
                text="👁",
                font=(FONT_FAMILY, 11),
                bg=COLORS["bg_main"],
                fg=COLORS["text_muted"],
                padx=8,
                cursor="hand2",
            )
            eye_btn.pack(side=tk.RIGHT, fill=tk.Y)

            def toggle_visibility(event=None):
                is_visible[0] = not is_visible[0]
                entry.config(show="" if is_visible[0] else "•")
                eye_btn.config(
                    fg=COLORS["primary"] if is_visible[0] else COLORS["text_muted"]
                )

            eye_btn.bind("<Button-1>", toggle_visibility)

        err_label = tk.Label(
            self,
            text="",
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["expense"],
            anchor=tk.W,
            wraplength=360,
            justify=tk.LEFT,
        )
        err_label.pack(fill=tk.X, pady=(1, 5))

        self.fields[key] = (var, entry, input_box, err_label)
        self.touched[key] = False
        self.field_errors[key] = ""

        var.trace_add("write", lambda *args, k=key: self._on_field_change(k))
        entry.bind("<FocusIn>", lambda e, k=key: self._on_field_focus_in(k))
        entry.bind("<FocusOut>", lambda e, k=key: self._on_field_blur(k))
        entry.bind("<Return>", lambda e: self._submit())
        return var, entry

    def _build_ui(self):
        tk.Label(
            self,
            text="Tạo tài khoản mới",
            font=(FONT_FAMILY, 14, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        ).pack(anchor=tk.W)
        tk.Label(
            self,
            text="Thiết lập hồ sơ BudgetBuddy cá nhân bằng email của bạn.",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=(2, 10))

        self.full_name_var, self.full_name_entry = self._make_entry(
            "full_name", "Họ và tên"
        )
        self.email_var, self.email_entry = self._make_entry("email", "Email")
        self.password_var, self.password_entry = self._make_entry(
            "password", "Mật khẩu (tối thiểu 6 ký tự)", is_secret=True
        )
        self.confirm_var, self.confirm_entry = self._make_entry(
            "confirm", "Xác nhận mật khẩu", is_secret=True
        )

        self.error_label = tk.Label(
            self,
            text="",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["expense"],
            wraplength=360,
            justify=tk.LEFT,
        )
        self.error_label.pack(anchor=tk.W, pady=(0, 6))

        HoverButton(
            self,
            default_bg=COLORS["primary"],
            hover_bg=COLORS["primary_hover"],
            text="Tạo tài khoản",
            font=(FONT_FAMILY, 10, "bold"),
            fg="#ffffff",
            pady=9,
            command=self._submit,
        ).pack(fill=tk.X, pady=(2, 10))

        switch_row = tk.Frame(self, bg=COLORS["card_bg"])
        switch_row.pack(anchor=tk.CENTER)
        tk.Label(
            switch_row,
            text="Đã có tài khoản?",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(side=tk.LEFT)
        link = tk.Label(
            switch_row,
            text="Đăng nhập",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["primary"],
            cursor="hand2",
        )
        link.pack(side=tk.LEFT, padx=(4, 0))
        link.bind("<Button-1>", lambda e: self.on_switch_login())

        self.full_name_entry.focus_set()

    def _on_field_focus_in(self, key: str):
        _, _, input_box, _ = self.fields[key]
        if not self.field_errors.get(key):
            input_box.config(highlightbackground=COLORS["border_focus"])

    def _on_field_change(self, key: str):
        if self._initializing:
            return
        self.touched[key] = True
        self.error_label.config(text="")
        self._validate_field(key)
        if key == "password" and (self.touched.get("confirm") or self.confirm_var.get()):
            self.touched["confirm"] = True
            self._validate_field("confirm")

    def _on_field_blur(self, key: str):
        if self._initializing:
            return
        self.touched[key] = True
        if not self._validate_field(key):
            return
        _, _, input_box, _ = self.fields[key]
        input_box.config(highlightbackground=COLORS["border"])

    def _set_field_error(self, key: str, message: str):
        _, entry, input_box, err_label = self.fields[key]
        self.field_errors[key] = message
        err_label.config(text=message)
        if message:
            input_box.config(highlightbackground=COLORS["expense"])
        else:
            border = (
                COLORS["border_focus"]
                if self.focus_get() == entry
                else COLORS["border"]
            )
            input_box.config(highlightbackground=border)

    def _validate_field(self, key: str) -> bool:
        if key == "full_name":
            err = validate_full_name(self.full_name_var.get())
        elif key == "email":
            err = validate_email(self.email_var.get())
        elif key == "password":
            err = validate_password(self.password_var.get())
        elif key == "confirm":
            err = validate_confirm_password(
                self.password_var.get(), self.confirm_var.get()
            )
        else:
            err = ""
        self._set_field_error(key, err)
        return err == ""

    def _validate_all(self) -> bool:
        all_valid = True
        for key in ("full_name", "email", "password", "confirm"):
            self.touched[key] = True
            if not self._validate_field(key):
                all_valid = False
        return all_valid

    def _submit(self):
        self.error_label.config(text="")
        if not self._validate_all():
            return
        self.on_register(
            self.full_name_var.get(),
            self.email_var.get(),
            self.password_var.get(),
            self.confirm_var.get(),
        )

    def show_error(self, message: str):
        if "email" in (message or "").lower():
            self._set_field_error("email", message)
            self.error_label.config(text="")
        else:
            self.error_label.config(text=message)
