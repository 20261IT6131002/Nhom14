import tkinter as tk
from config import COLORS, FONT_FAMILY
from ui.components.kpi_card import KPICard
from ui.components.transaction_table import TransactionTable
from ui.components.spending_chart import SpendingChartCard
from ui.components.custom_widgets import create_card
from services.finance_service import (
    format_currency,
    format_short_amount,
    get_budget_status,
)


class DashboardFrame(tk.Frame):
    def __init__(
        self,
        master,
        user: dict,
        stats: dict,
        transactions: list,
        budgets: list,
        on_navigate,
        on_edit_tx,
        on_delete_tx,
        period_label: str = "Tổng quan tháng",
    ):
        super().__init__(master, bg=COLORS["bg_main"])
        self.user = user or {}
        self.stats = stats or {}
        self.transactions = transactions or []
        self.budgets = budgets or []
        self.on_navigate = on_navigate
        self.on_edit_tx = on_edit_tx
        self.on_delete_tx = on_delete_tx
        self.period_label = period_label
        self.tx_table = None
        self._build_ui()

    def _build_ui(self):
        total_income = float(self.stats.get("TotalIncome", 0))
        total_expense = float(self.stats.get("TotalExpense", 0))
        balance = float(self.stats.get("Balance", 0))
        retention = (balance / total_income * 100.0) if total_income > 0 else 0.0

        display_name = (
            self.user.get("FullName")
            or self.user.get("Email")
            or "Bạn"
        )

        header_f = tk.Frame(self, bg=COLORS["bg_main"])
        header_f.pack(fill=tk.X, pady=(0, 16))

        left_h = tk.Frame(header_f, bg=COLORS["bg_main"])
        left_h.pack(side=tk.LEFT)
        tk.Label(
            left_h,
            text="Tổng quan tài chính của bạn",
            font=(FONT_FAMILY, 17, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
        ).pack(anchor=tk.W)
        tk.Label(
            left_h,
            text=f"Chào mừng trở lại, {display_name}. Đây là tình hình tài chính của bạn.",
            font=(FONT_FAMILY, 9),
            bg=COLORS["bg_main"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W, pady=(2, 0))

        right_h = tk.Frame(header_f, bg=COLORS["bg_main"])
        right_h.pack(side=tk.RIGHT, anchor=tk.S)
        tk.Label(
            right_h,
            text=f"{self.period_label}  ·  VNĐ",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_muted"],
        ).pack()

        kpi_row = tk.Frame(self, bg=COLORS["bg_main"])
        kpi_row.pack(fill=tk.X, pady=(0, 18))

        KPICard(
            kpi_row,
            "Tổng thu nhập",
            format_currency(total_income),
            "VNĐ",
            "Khoản thu trong kỳ",
            "↗",
            COLORS["income"],
            COLORS["income_bg"],
        ).pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 0))

        KPICard(
            kpi_row,
            "Tổng chi tiêu",
            format_currency(total_expense),
            "VNĐ",
            "Khoản chi trong kỳ",
            "↘",
            COLORS["expense"],
            COLORS["expense_bg"],
        ).pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))

        KPICard(
            kpi_row,
            "Số dư hiện tại",
            format_currency(balance),
            "VNĐ",
            f"Giữ lại {retention:.1f}% thu nhập",
            "💼",
            COLORS["primary"],
            COLORS["primary_light"],
            highlight_value=True,
        ).pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))

        mid_row = tk.Frame(self, bg=COLORS["bg_main"])
        mid_row.pack(fill=tk.BOTH, expand=True, pady=(0, 18))

        recent_card = create_card(mid_row)
        recent_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 14))
        self._build_recent_transactions_card(recent_card)

        chart_card = SpendingChartCard(
            mid_row,
            total_income=total_income,
            total_expense=total_expense,
            bordered=True,
            width=430,
        )
        chart_card.pack(side=tk.RIGHT, fill=tk.BOTH)

        self._build_budget_goals_section()

    def _build_recent_transactions_card(self, card: tk.Frame):
        head = tk.Frame(card, bg=COLORS["card_bg"], padx=18, pady=12)
        head.pack(fill=tk.X)

        h_left = tk.Frame(head, bg=COLORS["card_bg"])
        h_left.pack(side=tk.LEFT)
        tk.Label(
            h_left,
            text="Giao dịch gần đây",
            font=(FONT_FAMILY, 11, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        ).pack(anchor=tk.W)
        tk.Label(
            h_left,
            text="Các khoản thu chi mới nhất",
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(anchor=tk.W)

        view_all = tk.Label(
            head,
            text="Xem tất cả ↗",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["primary"],
            cursor="hand2",
        )
        view_all.pack(side=tk.RIGHT)
        view_all.bind("<Button-1>", lambda e: self.on_navigate("transactions"))

        self.tx_table = TransactionTable(
            card, on_edit=self.on_edit_tx, on_delete=self.on_delete_tx, compact=True
        )
        self.tx_table.pack(fill=tk.BOTH, expand=True)
        self.tx_table.populate(self.transactions[:6])

        foot = tk.Frame(
            card,
            bg=COLORS["card_bg"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=16,
            pady=8,
        )
        foot.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Label(
            foot,
            text="Hiển thị tối đa 6 giao dịch gần nhất",
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
        ).pack(side=tk.LEFT)
        tk.Label(
            foot,
            text="Mới nhất trước",
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_dim"],
        ).pack(side=tk.RIGHT)

    def _build_budget_goals_section(self):
        head = tk.Frame(self, bg=COLORS["bg_main"])
        head.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            head,
            text="Hạn mức ngân sách tháng",
            font=(FONT_FAMILY, 11, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
        ).pack(side=tk.LEFT)

        manage_btn = tk.Label(
            head,
            text="Quản lý ngân sách →",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["primary"],
            cursor="hand2",
        )
        manage_btn.pack(side=tk.RIGHT)
        manage_btn.bind("<Button-1>", lambda e: self.on_navigate("budgets"))

        cards_row = tk.Frame(self, bg=COLORS["bg_main"])
        cards_row.pack(fill=tk.X)

        if not self.budgets:
            empty_card = create_card(cards_row, padx=16, pady=14)
            empty_card.pack(fill=tk.X)
            tk.Label(
                empty_card,
                text="Chưa có hạn mức ngân sách tháng nào. Nhấn 'Quản lý ngân sách →' để thiết lập.",
                font=(FONT_FAMILY, 9),
                bg=COLORS["card_bg"],
                fg=COLORS["text_muted"],
            ).pack(anchor=tk.W)
            return

        for idx, item in enumerate(self.budgets[:3]):
            card = create_card(cards_row, padx=16, pady=12)
            card.pack(
                side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0 if idx == 0 else 12, 0)
            )

            spent_amt = float(item.get("Spent", 0))
            limit_amt = float(item.get("AmountLimit", 0))
            status_info = get_budget_status(spent_amt, limit_amt)
            pct = status_info["percentage"]
            status_clr = COLORS[status_info["color_key"]]
            status_bg = COLORS[status_info["bg_key"]]

            top_f = tk.Frame(card, bg=COLORS["card_bg"])
            top_f.pack(fill=tk.X)

            if item.get("Month") and item.get("Year"):
                title_txt = f"📅  Hạn mức tháng {int(item['Month']):02d}/{int(item['Year'])}"
            else:
                title_txt = "📅  Hạn mức chi tiêu tháng"
            tk.Label(
                top_f,
                text=title_txt,
                font=(FONT_FAMILY, 9, "bold"),
                bg=COLORS["card_bg"],
                fg=COLORS["text_main"],
            ).pack(side=tk.LEFT)

            tk.Label(
                top_f,
                text=status_info["status"],
                font=(FONT_FAMILY, 8, "bold"),
                bg=status_bg,
                fg=status_clr,
                padx=6,
                pady=2,
            ).pack(side=tk.RIGHT)

            val_f = tk.Frame(card, bg=COLORS["card_bg"])
            val_f.pack(fill=tk.X, pady=(8, 4))

            tk.Label(
                val_f,
                text=f"{format_short_amount(spent_amt)} / {format_short_amount(limit_amt)} VNĐ",
                font=(FONT_FAMILY, 9, "bold"),
                bg=COLORS["card_bg"],
                fg=COLORS["text_main"],
            ).pack(side=tk.LEFT)
            tk.Label(
                val_f,
                text=f"{pct:.0f}%",
                font=(FONT_FAMILY, 9, "bold"),
                bg=COLORS["card_bg"],
                fg=status_clr,
            ).pack(side=tk.RIGHT)

            track = tk.Canvas(card, height=6, bg=COLORS["tag_bg"], bd=0, highlightthickness=0)
            track.pack(fill=tk.X, pady=(2, 6))

            def draw_bar(event=None, canvas=track, percent=pct, clr=status_clr):
                if not canvas.winfo_exists():
                    return
                canvas.delete("bar")
                w = canvas.winfo_width()
                fill_w = int(w * min(percent, 100) / 100)
                if fill_w > 0:
                    canvas.create_rectangle(0, 0, fill_w, 6, fill=clr, width=0, tags="bar")

            track.bind("<Configure>", draw_bar)
            track.after(50, draw_bar)

            diff = limit_amt - spent_amt
            if diff > 0:
                sub_txt = f"Còn lại {format_currency(diff)} VNĐ"
                sub_clr = COLORS["text_muted"]
            elif diff == 0:
                sub_txt = "Đã dùng hết hạn mức"
                sub_clr = COLORS["text_muted"]
            else:
                sub_txt = f"Vượt hạn mức {format_currency(abs(diff))} VNĐ"
                sub_clr = COLORS["expense"]

            tk.Label(
                card, text=sub_txt, font=(FONT_FAMILY, 8), bg=COLORS["card_bg"], fg=sub_clr
            ).pack(anchor=tk.W)

    def update_transactions(self, transactions: list):
        if self.tx_table is not None:
            self.tx_table.populate(transactions[:6])
