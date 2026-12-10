import tkinter as tk
from config import COLORS, FONT_FAMILY
from ui.components.custom_widgets import HoverButton, create_card
from ui.components.transaction_table import TransactionTable


class TransactionsFrame(tk.Frame):
    def __init__(
        self,
        master,
        transactions: list,
        on_add,
        on_edit,
        on_delete,
        on_export_excel,
    ):
        super().__init__(master, bg=COLORS["bg_main"])
        self.transactions = transactions or []
        self.on_add = on_add
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.on_export_excel = on_export_excel
        self.tx_table = None
        self._build_ui()

    def _build_ui(self):
        top_h = tk.Frame(self, bg=COLORS["bg_main"])
        top_h.pack(fill=tk.X, pady=(0, 16))

        tk.Label(
            top_h,
            text="Sổ giao dịch",
            font=(FONT_FAMILY, 16, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
        ).pack(side=tk.LEFT)

        act_f = tk.Frame(top_h, bg=COLORS["bg_main"])
        act_f.pack(side=tk.RIGHT)

        HoverButton(
            act_f,
            default_bg=COLORS["primary"],
            hover_bg=COLORS["primary_hover"],
            text="+ Thêm giao dịch",
            font=(FONT_FAMILY, 9, "bold"),
            fg="#ffffff",
            padx=14,
            pady=6,
            command=self.on_add,
        ).pack(side=tk.LEFT, padx=(0, 6))

        HoverButton(
            act_f,
            default_bg=COLORS["income"],
            hover_bg="#047857",
            text="Xuất Excel",
            font=(FONT_FAMILY, 9, "bold"),
            fg="#ffffff",
            padx=14,
            pady=6,
            command=self.on_export_excel,
        ).pack(side=tk.LEFT)

        card = create_card(self)
        card.pack(fill=tk.BOTH, expand=True)

        self.tx_table = TransactionTable(
            card, on_edit=self.on_edit, on_delete=self.on_delete, compact=False
        )
        self.tx_table.pack(fill=tk.BOTH, expand=True)
        self.tx_table.populate(self.transactions)

    def update_transactions(self, transactions: list):
        if self.tx_table is not None:
            self.tx_table.populate(transactions)
