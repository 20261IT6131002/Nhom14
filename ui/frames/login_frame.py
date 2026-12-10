import tkinter as tk
from config import COLORS, FONT_FAMILY
from services.auth_service import validate_email
from ui.components.custom_widgets import HoverButton


class LoginFrame(tk.Frame):
    def __init__(self, master, on_login, on_switch_register):
        super().__init__(master, bg=COLORS["card_bg"])
        self.on_login = on_login
        self.on_switch_register = on_switch_register
        self.remember_me_var = tk.BooleanVar(value=False)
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
            ipady=7,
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
        err_label.pack(fill=tk.X, pady=(1, 7))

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
            text="Đăng nhập tài khoản",
            font=(FONT_FAMILY, 14, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        ).pack(anchor=tk.W)
        tk.Label(
            self,
            text="Nhập email và mật khẩu để truy cập không gian của bạn.",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=(2, 16))

        self.email_var, self.email_entry = self._make_entry("email", "Email")
        self.password_var, self.password_entry = self._make_entry(
            "password", "Mật khẩu", is_secret=True
        )

        tk.Checkbutton(
            self,
            text="Duy trì đăng nhập",
            variable=self.remember_me_var,
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
            activebackground=COLORS["card_bg"],
            cursor="hand2",
        ).pack(anchor=tk.W, pady=(0, 6))

        self.error_label = tk.Label(
            self,
            text="",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["expense"],
            wraplength=360,
            justify=tk.LEFT,
        )
        self.error_label.pack(anchor=tk.W, pady=(0, 8))

        HoverButton(
            self,
            default_bg=COLORS["primary"],
            hover_bg=COLORS["primary_hover"],
            text="Đăng nhập",
            font=(FONT_FAMILY, 10, "bold"),
            fg="#ffffff",
            pady=9,
            command=self._submit,
        ).pack(fill=tk.X, pady=(4, 14))

        switch_row = tk.Frame(self, bg=COLORS["card_bg"])
        switch_row.pack(anchor=tk.CENTER)
        tk.Label(
            switch_row,
            text="Chưa có tài khoản?",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(side=tk.LEFT)
        link = tk.Label(
            switch_row,
            text="Tạo tài khoản",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["primary"],
            cursor="hand2",
        )
        link.pack(side=tk.LEFT, padx=(4, 0))
        link.bind("<Button-1>", lambda e: self.on_switch_register())

        self.email_entry.focus_set()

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
        if key == "email":
            err = validate_email(self.email_var.get())
        elif key == "password":
            err = "" if self.password_var.get() else "Vui lòng nhập mật khẩu."
        else:
            err = ""
        self._set_field_error(key, err)
        return err == ""

    def _validate_all(self) -> bool:
        all_valid = True
        for key in ("email", "password"):
            self.touched[key] = True
            if not self._validate_field(key):
                all_valid = False
        return all_valid

    def _submit(self):
        self.error_label.config(text="")
        if not self._validate_all():
            return
        self.on_login(
            self.email_var.get(),
            self.password_var.get(),
            self.remember_me_var.get(),
        )

    def show_error(self, message: str):
        self.error_label.config(text=message)

    def prefill_email(self, email: str):
        self._initializing = True
        self.email_var.set(email)
        self.password_var.set("")
        self.touched["email"] = False
        self.touched["password"] = False
        self._set_field_error("email", "")
        self._set_field_error("password", "")
        self.error_label.config(text="")
        self._initializing = False
        self.password_entry.focus_set()
