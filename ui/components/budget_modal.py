import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from config import COLORS, FONT_FAMILY
from ui.components.custom_widgets import HoverButton
from ui.components.period_picker import PeriodPickerPopover
from services.finance_service import format_currency, parse_amount


class BudgetModal(tk.Toplevel):
    def __init__(
        self,
        master,
        on_save,
        default_month: int = None,
        default_year: int = None,
        edit_item: dict = None,
        get_period_spent=None,
    ):
        super().__init__(master)
        self.withdraw()
        self.on_save = on_save
        self.edit_item = edit_item
        self.get_period_spent = get_period_spent
        self._period_popover = None

        now = datetime.now()
        init_month = edit_item.get("Month") if edit_item else default_month
        init_year = edit_item.get("Year") if edit_item else default_year
        self.selected_month = int(init_month) if init_month else now.month
        self.selected_year = int(init_year) if init_year else now.year

        title_text = (
            "Chỉnh sửa hạn mức ngân sách"
            if self.edit_item
            else "Đặt hạn mức ngân sách tháng"
        )
        self.title(title_text)
        self.resizable(False, False)
        self.configure(bg=COLORS["card_bg"])
        self.transient(master)

        self._build_ui(title_text)
        self._center_over_master()

        self.deiconify()
        self.lift()
        self.focus_force()
        self.grab_set()

    def _center_over_master(self):
        self.update_idletasks()
        width = 450
        height = max(390, self.winfo_reqheight() + 16)
        if self.master is not None and self.master.winfo_exists():
            mx = self.master.winfo_rootx()
            my = self.master.winfo_rooty()
            mw = self.master.winfo_width()
            mh = self.master.winfo_height()
            x = mx + (mw - width) // 2
            y = my + (mh - height) // 2
        else:
            x = (self.winfo_screenwidth() - width) // 2
            y = (self.winfo_screenheight() - height) // 2
        x = max(0, min(x, self.winfo_screenwidth() - width))
        y = max(0, min(y, self.winfo_screenheight() - height - 40))
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_ui(self, title_text: str):
        head_f = tk.Frame(self, bg=COLORS["card_bg"], padx=22, pady=16)
        head_f.pack(fill=tk.X)
        tk.Label(
            head_f,
            text=title_text,
            font=(FONT_FAMILY, 12, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        ).pack(anchor=tk.W)
        tk.Label(
            head_f,
            text="Thiết lập giới hạn tổng chi tiêu theo tháng để kiểm soát ngân sách hiệu quả.",
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=(2, 0))

        body_f = tk.Frame(self, bg=COLORS["card_bg"], padx=22)
        body_f.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            body_f,
            text="Tháng / Năm áp dụng",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=(2, 3))

        self.period_display_var = tk.StringVar(
            value=f"📅  Tháng {self.selected_month:02d}/{self.selected_year}"
        )
        self.period_box = tk.Frame(
            body_f,
            bg=COLORS["bg_main"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            cursor="hand2",
        )
        self.period_box.pack(fill=tk.X)

        period_lbl = tk.Label(
            self.period_box,
            textvariable=self.period_display_var,
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            anchor=tk.W,
            padx=8,
            pady=6,
            cursor="hand2",
        )
        period_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        period_badge = tk.Label(
            self.period_box,
            text="Chọn tháng ▾",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["primary_light"],
            fg=COLORS["primary"],
            padx=8,
            pady=4,
            cursor="hand2",
        )
        period_badge.pack(side=tk.RIGHT, padx=2, pady=2)

        for widget in (self.period_box, period_lbl, period_badge):
            widget.bind("<Button-1>", lambda e: self._open_period_picker())

        tk.Label(
            body_f,
            text="Số tiền hạn mức (VNĐ)",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=(12, 3))

        limit_init = ""
        if self.edit_item and self.edit_item.get("AmountLimit") is not None:
            limit_init = f"{float(self.edit_item['AmountLimit']):.0f}"
        self.limit_var = tk.StringVar(value=limit_init)
        limit_entry = tk.Entry(
            body_f,
            textvariable=self.limit_var,
            font=(FONT_FAMILY, 10),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            bd=0,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["border_focus"],
            highlightthickness=1,
        )
        limit_entry.pack(fill=tk.X, ipady=5)
        limit_entry.focus_set()

        self.preview_label = tk.Label(
            body_f,
            text="",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["primary"],
            anchor=tk.W,
        )
        self.preview_label.pack(fill=tk.X, pady=(3, 0))

        preset_row = tk.Frame(body_f, bg=COLORS["card_bg"])
        preset_row.pack(fill=tk.X, pady=(8, 0))
        tk.Label(
            preset_row,
            text="Chọn nhanh:",
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(side=tk.LEFT, padx=(0, 6))

        presets = (
            ("500K", "500000"),
            ("1Tr", "1000000"),
            ("2Tr", "2000000"),
            ("3Tr", "3000000"),
            ("5Tr", "5000000"),
        )
        for label, val in presets:
            HoverButton(
                preset_row,
                default_bg=COLORS["primary_light"],
                hover_bg="#dbeafe",
                text=label,
                font=(FONT_FAMILY, 8, "bold"),
                fg=COLORS["primary"],
                padx=8,
                pady=3,
                command=lambda v=val: self.limit_var.set(v),
            ).pack(side=tk.LEFT, padx=(0, 4))

        self.info_box = tk.Frame(
            body_f,
            bg=COLORS["bg_main"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=10,
            pady=8,
        )
        self.info_box.pack(fill=tk.X, pady=(12, 0))
        self.info_label = tk.Label(
            self.info_box,
            text="",
            font=(FONT_FAMILY, 8),
            bg=COLORS["bg_main"],
            fg=COLORS["text_muted"],
            anchor=tk.W,
            wraplength=380,
            justify=tk.LEFT,
        )
        self.info_label.pack(fill=tk.X)

        self.limit_var.trace_add("write", lambda *args: self._update_preview())
        self._update_preview()

        self.bind("<Return>", lambda e: self._handle_save())
        self.bind("<Escape>", lambda e: self.destroy())

        btn_row = tk.Frame(self, bg=COLORS["card_bg"], padx=22, pady=16)
        btn_row.pack(fill=tk.X, side=tk.BOTTOM)

        HoverButton(
            btn_row,
            default_bg=COLORS["primary"],
            hover_bg=COLORS["primary_hover"],
            text="Lưu hạn mức",
            font=(FONT_FAMILY, 9, "bold"),
            fg="#ffffff",
            padx=16,
            pady=6,
            command=self._handle_save,
        ).pack(side=tk.RIGHT)

        tk.Button(
            btn_row,
            text="Hủy",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.destroy,
        ).pack(side=tk.RIGHT, padx=8)

    def _open_period_picker(self):
        if self._period_popover is not None and self._period_popover.winfo_exists():
            self._period_popover._close()
            self._period_popover = None
            return
        self._period_popover = PeriodPickerPopover(
            self,
            anchor_widget=self.period_box,
            selected_month=self.selected_month,
            selected_year=self.selected_year,
            on_select=self._on_period_selected,
            allow_all=False,
        )

    def _on_period_selected(self, month: int, year: int):
        if month == 0 or year == 0:
            return
        self.selected_month = month
        self.selected_year = year
        self.period_display_var.set(f"📅  Tháng {month:02d}/{year}")
        self._update_preview()

    def _update_preview(self):
        if not getattr(self, "preview_label", None):
            return

        limit_val = None
        raw_limit = self.limit_var.get().strip()
        if raw_limit:
            try:
                limit_val = parse_amount(raw_limit)
                self.preview_label.config(
                    text=f"= {format_currency(limit_val)} VNĐ",
                    fg=COLORS["primary"],
                )
            except ValueError:
                self.preview_label.config(
                    text="Nhập số tiền lớn hơn 0",
                    fg=COLORS["expense"],
                )
        else:
            self.preview_label.config(text="", fg=COLORS["text_muted"])

        m = self.selected_month
        y = self.selected_year
        spent = float(self.get_period_spent(m, y)) if self.get_period_spent else 0.0

        if limit_val is not None and 0 < limit_val < spent:
            self.info_box.config(bg=COLORS["amber_bg"])
            self.info_label.config(
                text=f"⚠ Đã chi {format_currency(spent)} VNĐ trong tháng {m:02d}/{y} — hạn mức đang thấp hơn số đã chi.",
                bg=COLORS["amber_bg"],
                fg=COLORS["amber"],
            )
        elif spent > 0:
            self.info_box.config(bg=COLORS["bg_main"])
            self.info_label.config(
                text=f"📊 Tổng đã chi trong tháng {m:02d}/{y}: {format_currency(spent)} VNĐ.",
                bg=COLORS["bg_main"],
                fg=COLORS["text_muted"],
            )
        else:
            self.info_box.config(bg=COLORS["bg_main"])
            self.info_label.config(
                text=f"💡 Chưa có khoản chi nào trong tháng {m:02d}/{y}.",
                bg=COLORS["bg_main"],
                fg=COLORS["text_muted"],
            )

    def _handle_save(self):
        try:
            limit_val = parse_amount(self.limit_var.get())
        except ValueError:
            messagebox.showerror(
                "Lỗi", "Vui lòng nhập số tiền hạn mức hợp lệ lớn hơn 0.", parent=self
            )
            return

        self.on_save(self.selected_month, self.selected_year, limit_val)
        self.destroy()
