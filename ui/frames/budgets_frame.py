import tkinter as tk
from config import COLORS, FONT_FAMILY
from ui.components.custom_widgets import HoverButton, create_card
from ui.components.kpi_card import KPICard
from services.finance_service import format_currency, get_budget_status


class BudgetsFrame(tk.Frame):
    def __init__(
        self,
        master,
        budgets: list,
        on_set_budget,
        on_edit_budget,
        on_delete_budget,
        on_copy_prev_month=None,
        can_copy_prev: bool = False,
        show_period_tag: bool = False,
    ):
        super().__init__(master, bg=COLORS["bg_main"])
        self.budgets = budgets or []
        self.on_set_budget = on_set_budget
        self.on_edit_budget = on_edit_budget
        self.on_delete_budget = on_delete_budget
        self.on_copy_prev_month = on_copy_prev_month
        self.can_copy_prev = can_copy_prev
        self.show_period_tag = show_period_tag
        self._build_ui()

    def _build_ui(self):
        top_h = tk.Frame(self, bg=COLORS["bg_main"])
        top_h.pack(fill=tk.X, pady=(0, 16))

        tk.Label(
            top_h,
            text="Ngân sách & Hạn mức",
            font=(FONT_FAMILY, 16, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
        ).pack(side=tk.LEFT)

        act_f = tk.Frame(top_h, bg=COLORS["bg_main"])
        act_f.pack(side=tk.RIGHT)

        if self.can_copy_prev and self.on_copy_prev_month:
            HoverButton(
                act_f,
                default_bg=COLORS["primary_light"],
                hover_bg="#dbeafe",
                text="📋 Sao chép tháng trước",
                font=(FONT_FAMILY, 9, "bold"),
                fg=COLORS["primary"],
                padx=12,
                pady=6,
                command=self.on_copy_prev_month,
            ).pack(side=tk.LEFT, padx=(0, 8))

        HoverButton(
            act_f,
            default_bg=COLORS["primary"],
            hover_bg=COLORS["primary_hover"],
            text="+ Đặt hạn mức",
            font=(FONT_FAMILY, 9, "bold"),
            fg="#ffffff",
            padx=14,
            pady=6,
            command=self.on_set_budget,
        ).pack(side=tk.LEFT)

        total_limit = sum(float(b.get("AmountLimit", 0)) for b in self.budgets)
        total_spent = sum(float(b.get("Spent", 0)) for b in self.budgets)
        total_remaining = total_limit - total_spent
        used_pct = (total_spent / total_limit * 100.0) if total_limit > 0 else 0.0

        kpi_row = tk.Frame(self, bg=COLORS["bg_main"])
        kpi_row.pack(fill=tk.X, pady=(0, 18))

        KPICard(
            kpi_row,
            "Tổng hạn mức",
            format_currency(total_limit),
            "VNĐ",
            f"{len(self.budgets)} kỳ đang theo dõi",
            "🎯",
            COLORS["primary"],
            COLORS["primary_light"],
        ).pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        KPICard(
            kpi_row,
            "Tổng đã chi",
            format_currency(total_spent),
            "VNĐ",
            f"Đã dùng {used_pct:.1f}% tổng hạn mức",
            "↘",
            COLORS["expense"],
            COLORS["expense_bg"],
        ).pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))

        rem_positive = total_remaining >= 0
        KPICard(
            kpi_row,
            "Còn lại" if rem_positive else "Vượt hạn mức",
            format_currency(abs(total_remaining)),
            "VNĐ",
            "Trong phạm vi ngân sách" if rem_positive else "Cần điều chỉnh chi tiêu",
            "✓" if rem_positive else "!",
            COLORS["income"] if rem_positive else COLORS["expense"],
            COLORS["income_bg"] if rem_positive else COLORS["expense_bg"],
            highlight_value=True,
        ).pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))

        wrap = create_card(self, padx=20, pady=16)
        wrap.pack(fill=tk.BOTH, expand=True)

        if not self.budgets:
            tk.Label(
                wrap,
                text="Chưa có hạn mức nào trong kỳ này. Nhấn '+ Đặt hạn mức' để tạo mới.",
                font=(FONT_FAMILY, 10),
                bg=COLORS["card_bg"],
                fg=COLORS["text_muted"],
                pady=30,
            ).pack()
            return

        for b in self.budgets:
            row_f = tk.Frame(
                wrap,
                bg=COLORS["bg_main"],
                bd=0,
                highlightbackground=COLORS["border"],
                highlightthickness=1,
                padx=16,
                pady=12,
            )
            row_f.pack(fill=tk.X, pady=6)

            t_row = tk.Frame(row_f, bg=COLORS["bg_main"])
            t_row.pack(fill=tk.X)

            spent = float(b.get("Spent", 0))
            limit = float(b.get("AmountLimit", 0))
            budget_id = b.get("BudgetID")
            status_info = get_budget_status(spent, limit)
            pct = status_info["percentage"]
            clr = COLORS[status_info["color_key"]]
            bg_c = COLORS[status_info["bg_key"]]

            if b.get("Month") and b.get("Year"):
                title_txt = f"📅  Hạn mức tháng {int(b['Month']):02d}/{int(b['Year'])}"
            else:
                title_txt = "📅  Hạn mức chi tiêu tháng"
            tk.Label(
                t_row,
                text=title_txt,
                font=(FONT_FAMILY, 10, "bold"),
                bg=COLORS["bg_main"],
                fg=COLORS["text_main"],
            ).pack(side=tk.LEFT)

            if budget_id is not None:
                HoverButton(
                    t_row,
                    default_bg=COLORS["expense_bg"],
                    hover_bg="#fecdd3",
                    text="🗑 Xóa",
                    font=(FONT_FAMILY, 8, "bold"),
                    fg=COLORS["expense"],
                    padx=8,
                    pady=3,
                    command=lambda b_id=budget_id: self.on_delete_budget(b_id),
                ).pack(side=tk.RIGHT, padx=(6, 0))

            HoverButton(
                t_row,
                default_bg=COLORS["primary_light"],
                hover_bg="#dbeafe",
                text="✏ Sửa",
                font=(FONT_FAMILY, 8, "bold"),
                fg=COLORS["primary"],
                padx=8,
                pady=3,
                command=lambda item=b: self.on_edit_budget(item),
            ).pack(side=tk.RIGHT, padx=(8, 0))

            tk.Label(
                t_row,
                text=status_info["status"],
                font=(FONT_FAMILY, 8, "bold"),
                bg=bg_c,
                fg=clr,
                padx=8,
                pady=3,
            ).pack(side=tk.RIGHT)

            info_row = tk.Frame(row_f, bg=COLORS["bg_main"])
            info_row.pack(fill=tk.X, pady=(8, 4))

            tk.Label(
                info_row,
                text=f"Đã chi: {format_currency(spent)} / {format_currency(limit)} VNĐ",
                font=(FONT_FAMILY, 9),
                bg=COLORS["bg_main"],
                fg=COLORS["text_muted"],
            ).pack(side=tk.LEFT)

            tk.Label(
                info_row,
                text=f"{pct:.1f}%",
                font=(FONT_FAMILY, 9, "bold"),
                bg=COLORS["bg_main"],
                fg=clr,
            ).pack(side=tk.RIGHT)

            track = tk.Canvas(
                row_f, height=8, bg=COLORS["tag_bg"], bd=0, highlightthickness=0
            )
            track.pack(fill=tk.X, pady=(2, 6))

            def draw_bar(event=None, canvas=track, percent=pct, bar_color=clr):
                if not canvas.winfo_exists():
                    return
                canvas.delete("bar")
                w = canvas.winfo_width()
                fill_w = int(w * min(percent, 100) / 100)
                if fill_w > 0:
                    canvas.create_rectangle(
                        0, 0, fill_w, 8, fill=bar_color, width=0, tags="bar"
                    )

            track.bind("<Configure>", draw_bar)
            track.after(50, draw_bar)

            diff = limit - spent
            if diff > 0:
                sub_txt = f"Còn lại {format_currency(diff)} VNĐ"
                sub_clr = COLORS["text_muted"]
            elif diff == 0:
                sub_txt = "Đã dùng vừa đủ hạn mức"
                sub_clr = COLORS["text_muted"]
            else:
                sub_txt = f"Vượt hạn mức {format_currency(abs(diff))} VNĐ"
                sub_clr = COLORS["expense"]

            tk.Label(
                row_f,
                text=sub_txt,
                font=(FONT_FAMILY, 8),
                bg=COLORS["bg_main"],
                fg=sub_clr,
            ).pack(anchor=tk.W)
