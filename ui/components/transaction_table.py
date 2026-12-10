import tkinter as tk
from config import COLORS, FONT_FAMILY
from services.finance_service import format_currency, format_display_date
from ui.components.custom_widgets import HoverButton


class TransactionTable(tk.Frame):
    def __init__(self, master, on_edit, on_delete, compact: bool = False):
        super().__init__(master, bg=COLORS["card_bg"])
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.compact = compact
        self.grid_container = tk.Frame(self, bg=COLORS["card_bg"])
        self.grid_container.pack(fill=tk.BOTH, expand=True)
        self._configure_columns()
        self._build_header()

    def _configure_columns(self):
        col_specs = [
            (0, 0, 72 if self.compact else 90),
            (1, 1, 140),
            (2, 1, 130 if self.compact else 200),
            (3, 0, 84 if self.compact else 96),
            (4, 0, 115 if self.compact else 140),
            (5, 0, 116 if self.compact else 160),
        ]
        for col_idx, weight, minsize in col_specs:
            self.grid_container.grid_columnconfigure(
                col_idx, weight=weight, minsize=minsize
            )

    def _build_header(self):
        pad_y = 7 if self.compact else 9
        font_sz = 8 if self.compact else 9

        header_bg = tk.Frame(self.grid_container, bg=COLORS["bg_main"])
        header_bg.grid(row=0, column=0, columnspan=6, sticky="nsew")

        headers = [
            (0, "Ngày", "w", (14, 6)),
            (1, "Tiêu đề", "w", (6, 8)),
            (2, "Ghi chú", "w", (6, 8)),
            (3, "Loại", "w", (6, 8)),
            (4, "Số tiền · VNĐ", "e", (6, 10)),
            (5, "Thao tác", "e", (8, 14)),
        ]
        for col_idx, text, sticky, padx in headers:
            tk.Label(
                self.grid_container,
                text=text,
                font=(FONT_FAMILY, font_sz, "bold"),
                bg=COLORS["bg_main"],
                fg=COLORS["text_muted"],
                anchor=sticky,
            ).grid(row=0, column=col_idx, sticky=sticky, padx=padx, pady=pad_y)

        tk.Frame(self.grid_container, bg=COLORS["border"], height=1).grid(
            row=1, column=0, columnspan=6, sticky="ew"
        )

    def populate(self, transactions: list):
        for child in self.grid_container.winfo_children():
            child.destroy()

        self._configure_columns()
        self._build_header()

        if not transactions:
            tk.Label(
                self.grid_container,
                text="Chưa có giao dịch nào.",
                font=(FONT_FAMILY, 9),
                bg=COLORS["card_bg"],
                fg=COLORS["text_muted"],
                pady=24,
            ).grid(row=2, column=0, columnspan=6, sticky="ew")
            return

        btn_font_sz = 8 if self.compact else 9
        btn_pad_x = 8 if self.compact else 10
        btn_pad_y = 3 if self.compact else 4
        edit_text = "Sửa" if self.compact else "✏ Sửa"
        del_text = "Xóa" if self.compact else "🗑 Xóa"

        for idx, item in enumerate(transactions):
            row_idx = 2 + idx * 2
            d_str = format_display_date(item.get("TransactionDate", item.get("date", "")))
            title_val = item.get("Title", item.get("title", ""))
            note_raw = str(item.get("Note", item.get("note", "")) or "").strip()
            max_len = 24 if self.compact else 40
            if len(note_raw) > max_len:
                note_val = note_raw[: max_len - 1] + "…"
            else:
                note_val = note_raw or "—"
            type_val = item.get("TransactionType", item.get("type", "EXPENSE"))
            amt_val = float(item.get("Amount", item.get("amount", 0)))
            t_id = item.get("TransactionID", item.get("id", 0))

            if type_val == "INCOME":
                row_bg = COLORS["income_bg"]
                pill_bg = "#d1fae5"
                pill_fg = COLORS["income"]
                amt_color = COLORS["income"]
                type_text = "Thu nhập"
                amt_str = f"+{format_currency(amt_val)}"
            else:
                row_bg = COLORS["expense_bg"]
                pill_bg = "#ffe4e6"
                pill_fg = COLORS["expense"]
                amt_color = COLORS["expense"]
                type_text = "Chi tiêu"
                amt_str = f"−{format_currency(amt_val)}"

            tk.Frame(self.grid_container, bg=row_bg).grid(
                row=row_idx, column=0, columnspan=6, sticky="nsew"
            )

            tk.Label(
                self.grid_container,
                text=d_str,
                font=(FONT_FAMILY, 8),
                bg=row_bg,
                fg=COLORS["text_muted"],
                anchor="w",
            ).grid(row=row_idx, column=0, sticky="w", padx=(14, 6), pady=8)

            tk.Label(
                self.grid_container,
                text=title_val,
                font=(FONT_FAMILY, 9, "bold"),
                bg=row_bg,
                fg=COLORS["text_main"],
                anchor="w",
            ).grid(row=row_idx, column=1, sticky="w", padx=(6, 8), pady=8)

            tk.Label(
                self.grid_container,
                text=note_val,
                font=(FONT_FAMILY, 8 if self.compact else 9),
                bg=row_bg,
                fg=COLORS["text_muted"] if note_raw else COLORS["text_dim"],
                anchor="w",
            ).grid(row=row_idx, column=2, sticky="w", padx=(6, 8), pady=8)

            tk.Label(
                self.grid_container,
                text=type_text,
                font=(FONT_FAMILY, 8, "bold"),
                bg=pill_bg,
                fg=pill_fg,
                padx=8,
                pady=2,
            ).grid(row=row_idx, column=3, sticky="w", padx=(6, 8), pady=8)

            tk.Label(
                self.grid_container,
                text=amt_str,
                font=(FONT_FAMILY, 9, "bold"),
                bg=row_bg,
                fg=amt_color,
                anchor="e",
            ).grid(row=row_idx, column=4, sticky="e", padx=(6, 10), pady=8)

            act_f = tk.Frame(self.grid_container, bg=row_bg)
            act_f.grid(row=row_idx, column=5, sticky="e", padx=(8, 14), pady=6)

            HoverButton(
                act_f,
                default_bg=COLORS["primary_light"],
                hover_bg="#dbeafe",
                text=edit_text,
                font=(FONT_FAMILY, btn_font_sz, "bold"),
                fg=COLORS["primary"],
                padx=btn_pad_x,
                pady=btn_pad_y,
                command=lambda tx=item: self.on_edit(tx),
            ).pack(side=tk.LEFT, padx=(0, 6))

            HoverButton(
                act_f,
                default_bg="#ffe4e6",
                hover_bg="#fecdd3",
                text=del_text,
                font=(FONT_FAMILY, btn_font_sz, "bold"),
                fg=COLORS["expense"],
                padx=btn_pad_x,
                pady=btn_pad_y,
                command=lambda tx_id=t_id: self.on_delete(tx_id),
            ).pack(side=tk.LEFT)

            tk.Frame(self.grid_container, bg=COLORS["border"], height=1).grid(
                row=row_idx + 1, column=0, columnspan=6, sticky="ew"
            )
