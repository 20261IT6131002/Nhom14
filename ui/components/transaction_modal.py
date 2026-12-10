import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from config import COLORS, FONT_FAMILY
from services.finance_service import parse_amount, validate_date_str
from ui.components.custom_widgets import HoverButton
from ui.components.date_picker import DatePickerPopover

TYPE_DISPLAY_TO_CODE = {
    "Chi tiêu": "EXPENSE",
    "Thu nhập": "INCOME",
}
TYPE_CODE_TO_DISPLAY = {
    "EXPENSE": "Chi tiêu",
    "INCOME": "Thu nhập",
}


class TransactionModal(tk.Toplevel):
    def __init__(self, master, on_save, edit_item: dict = None):
        super().__init__(master)
        self.withdraw()
        self.on_save = on_save
        self.edit_item = edit_item
        self._date_popover = None

        title_text = "Chỉnh sửa giao dịch" if edit_item else "Thêm giao dịch mới"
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
        width = 440
        height = max(390, self.winfo_reqheight() + 12)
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
        head_f = tk.Frame(self, bg=COLORS["card_bg"], padx=20, pady=16)
        head_f.pack(fill=tk.X)
        tk.Label(
            head_f,
            text=title_text,
            font=(FONT_FAMILY, 12, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        ).pack(anchor=tk.W)

        body_f = tk.Frame(self, bg=COLORS["card_bg"], padx=20)
        body_f.pack(fill=tk.BOTH, expand=True)

        def make_field(label_txt, var, is_combo=False, combo_vals=None):
            tk.Label(
                body_f,
                text=label_txt,
                font=(FONT_FAMILY, 8, "bold"),
                bg=COLORS["card_bg"],
                fg=COLORS["text_muted"],
            ).pack(anchor=tk.W, pady=(6, 2))
            if is_combo:
                w = ttk.Combobox(
                    body_f,
                    textvariable=var,
                    values=combo_vals or [],
                    state="readonly",
                    font=(FONT_FAMILY, 9),
                )
                w.pack(fill=tk.X)
                return w
            w = tk.Entry(
                body_f,
                textvariable=var,
                font=(FONT_FAMILY, 9),
                bd=0,
                highlightbackground=COLORS["border"],
                highlightthickness=1,
            )
            w.pack(fill=tk.X, ipady=4)
            return w

        edit = self.edit_item or {}

        self.title_var = tk.StringVar(value=edit.get("Title", edit.get("title", "")))
        title_entry = make_field("Tiêu đề giao dịch", self.title_var)
        title_entry.focus_set()

        type_code = edit.get("TransactionType", edit.get("type", "EXPENSE"))
        type_display = TYPE_CODE_TO_DISPLAY.get(type_code, "Chi tiêu")
        self.type_var = tk.StringVar(value=type_display)
        make_field(
            "Loại giao dịch",
            self.type_var,
            is_combo=True,
            combo_vals=["Chi tiêu", "Thu nhập"],
        )

        amt_raw = edit.get("Amount", edit.get("amount", ""))
        amt_init = f"{float(amt_raw):.0f}" if amt_raw != "" else ""
        self.amt_var = tk.StringVar(value=amt_init)
        make_field("Số tiền (VNĐ)", self.amt_var)

        d_init = str(
            edit.get(
                "TransactionDate",
                edit.get("date", datetime.now().strftime("%Y-%m-%d")),
            )
        )[:10]
        self.selected_date = d_init
        self.date_display_var = tk.StringVar()
        self._set_selected_date(d_init)

        tk.Label(
            body_f,
            text="Ngày giao dịch",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=(6, 2))

        self.date_box = tk.Frame(
            body_f,
            bg=COLORS["bg_main"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            cursor="hand2",
        )
        self.date_box.pack(fill=tk.X)

        date_lbl = tk.Label(
            self.date_box,
            textvariable=self.date_display_var,
            font=(FONT_FAMILY, 9),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            anchor=tk.W,
            padx=8,
            pady=5,
            cursor="hand2",
        )
        date_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        date_icon = tk.Label(
            self.date_box,
            text="📅 Chọn ngày",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["primary_light"],
            fg=COLORS["primary"],
            padx=8,
            pady=4,
            cursor="hand2",
        )
        date_icon.pack(side=tk.RIGHT, padx=2, pady=2)

        for widget in (self.date_box, date_lbl, date_icon):
            widget.bind("<Button-1>", lambda e: self._open_date_picker())

        self.note_var = tk.StringVar(value=edit.get("Note", edit.get("note", "")))
        make_field("Ghi chú", self.note_var)

        btn_row = tk.Frame(self, bg=COLORS["card_bg"], padx=20, pady=16)
        btn_row.pack(fill=tk.X, side=tk.BOTTOM)

        HoverButton(
            btn_row,
            default_bg=COLORS["primary"],
            hover_bg=COLORS["primary_hover"],
            text="Lưu giao dịch",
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

    def _set_selected_date(self, date_str: str):
        self.selected_date = date_str
        try:
            d_obj = datetime.strptime(date_str[:10], "%Y-%m-%d")
            self.date_display_var.set(d_obj.strftime("%d/%m/%Y"))
        except Exception:
            self.date_display_var.set(date_str)

    def _open_date_picker(self):
        if self._date_popover is not None and self._date_popover.winfo_exists():
            self._date_popover._close()
            self._date_popover = None
            return
        self._date_popover = DatePickerPopover(
            self,
            anchor_widget=self.date_box,
            initial_date=self.selected_date,
            on_select=self._set_selected_date,
        )

    def _handle_save(self):
        title_val = self.title_var.get().strip()
        if not title_val:
            messagebox.showerror(
                "Lỗi", "Vui lòng nhập tiêu đề giao dịch.", parent=self
            )
            return

        try:
            amount_val = parse_amount(self.amt_var.get())
        except ValueError:
            messagebox.showerror(
                "Lỗi", "Vui lòng nhập số tiền hợp lệ lớn hơn 0.", parent=self
            )
            return

        try:
            date_val = validate_date_str(self.selected_date)
        except ValueError:
            messagebox.showerror(
                "Lỗi", "Vui lòng chọn ngày hợp lệ.", parent=self
            )
            return

        type_code = TYPE_DISPLAY_TO_CODE.get(self.type_var.get(), "EXPENSE")

        payload = {
            "title": title_val,
            "amount": amount_val,
            "trans_type": type_code,
            "trans_date": date_val,
            "note": self.note_var.get().strip(),
        }
        self.on_save(payload, self.edit_item)
        self.destroy()
