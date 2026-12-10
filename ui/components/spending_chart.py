import tkinter as tk
from config import COLORS, FONT_FAMILY
from services.finance_service import format_currency, format_short_amount

try:
    import matplotlib

    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    HAS_MATPLOTLIB = True
except ImportError:
    Figure = None
    FigureCanvasTkAgg = None
    HAS_MATPLOTLIB = False


class SpendingChartCard(tk.Frame):
    def __init__(
        self,
        master,
        total_income: float = 0.0,
        total_expense: float = 0.0,
        bordered: bool = True,
        width: int = None,
    ):
        frame_kw = {"bg": COLORS["card_bg"], "bd": 0}
        if bordered:
            frame_kw.update(
                {"highlightbackground": COLORS["border"], "highlightthickness": 1}
            )
        if width is not None:
            frame_kw["width"] = width
            frame_kw["height"] = 295

        super().__init__(master, **frame_kw)
        if width is not None:
            self.pack_propagate(False)

        self.total_income = max(0.0, float(total_income or 0.0))
        self.total_expense = max(0.0, float(total_expense or 0.0))
        self._build_ui()

    def _build_ui(self):
        h = tk.Frame(self, bg=COLORS["card_bg"])
        h.pack(fill=tk.X, padx=18, pady=(12, 6))
        tk.Label(
            h,
            text="Phân tích thu chi",
            font=(FONT_FAMILY, 11, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        ).pack(side=tk.LEFT)
        tk.Label(
            h,
            text="•••",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_dim"],
        ).pack(side=tk.RIGHT)

        total_flow = self.total_income + self.total_expense

        chart_frame = tk.Frame(self, bg=COLORS["card_bg"], height=170)
        chart_frame.pack(fill=tk.X, padx=14)

        if total_flow <= 0:
            tk.Label(
                chart_frame,
                text="Chưa có dữ liệu thu chi",
                font=(FONT_FAMILY, 9),
                bg=COLORS["card_bg"],
                fg=COLORS["text_muted"],
                pady=56,
            ).pack(fill=tk.BOTH, expand=True)
            return

        items = [
            ("Thu nhập", self.total_income, COLORS["income"]),
            ("Chi tiêu", self.total_expense, COLORS["expense"]),
        ]
        pie_items = [(label, amt, color) for label, amt, color in items if amt > 0]

        if HAS_MATPLOTLIB:
            fig = Figure(figsize=(3.1, 1.9), dpi=90, facecolor=COLORS["card_bg"])
            fig.subplots_adjust(left=0.04, right=0.96, top=0.96, bottom=0.04)
            ax = fig.add_subplot(111)

            values = [amt for _, amt, _ in pie_items]
            slice_colors = [color for _, _, color in pie_items]
            ax.pie(
                values,
                colors=slice_colors,
                startangle=90,
                radius=1.0,
                wedgeprops=dict(width=0.30, edgecolor=COLORS["card_bg"], linewidth=2),
            )
            ax.set(aspect="equal")
            ax.axis("off")
            ax.set_xlim(-1.08, 1.08)
            ax.set_ylim(-1.08, 1.08)

            amt_text = format_currency(total_flow)
            amt_size = (
                10 if len(amt_text) <= 9 else (8.5 if len(amt_text) <= 12 else 7.5)
            )
            ax.text(
                0,
                0.24,
                "Tổng thu chi",
                ha="center",
                va="center",
                fontsize=8,
                color=COLORS["text_muted"],
            )
            ax.text(
                0,
                -0.02,
                amt_text,
                ha="center",
                va="center",
                fontsize=amt_size,
                fontweight="bold",
                color=COLORS["text_main"],
            )
            ax.text(
                0,
                -0.26,
                "VNĐ",
                ha="center",
                va="center",
                fontsize=7.5,
                color=COLORS["text_muted"],
            )

            canvas = FigureCanvasTkAgg(fig, master=chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        else:
            can = tk.Canvas(
                chart_frame,
                width=176,
                height=176,
                bg=COLORS["card_bg"],
                bd=0,
                highlightthickness=0,
            )
            can.pack(pady=4)
            if len(pie_items) == 1:
                can.create_oval(
                    8,
                    8,
                    168,
                    168,
                    fill=pie_items[0][2],
                    outline=COLORS["card_bg"],
                    width=2,
                )
            else:
                start = 90.0
                for _, amt, color in pie_items:
                    extent = amt / total_flow * 360.0
                    can.create_arc(
                        8,
                        8,
                        168,
                        168,
                        start=start,
                        extent=extent,
                        fill=color,
                        outline=COLORS["card_bg"],
                        width=2,
                    )
                    start += extent

            can.create_oval(
                34,
                34,
                142,
                142,
                fill=COLORS["card_bg"],
                outline=COLORS["card_bg"],
            )
            can.create_text(
                88,
                70,
                text="Tổng thu chi",
                font=(FONT_FAMILY, 7),
                fill=COLORS["text_muted"],
            )
            can.create_text(
                88,
                88,
                text=format_currency(total_flow),
                font=(FONT_FAMILY, 9, "bold"),
                fill=COLORS["text_main"],
            )
            can.create_text(
                88,
                106,
                text="VNĐ",
                font=(FONT_FAMILY, 7),
                fill=COLORS["text_muted"],
            )

        legend_container = tk.Frame(self, bg=COLORS["card_bg"])
        legend_container.pack(fill=tk.BOTH, expand=True, padx=18, pady=(4, 12))

        for label, amt, color in items:
            pct = (amt / total_flow * 100.0) if total_flow > 0 else 0.0
            row_l = tk.Frame(legend_container, bg=COLORS["card_bg"])
            row_l.pack(fill=tk.X, pady=3)

            tk.Label(
                row_l, text="●", font=(FONT_FAMILY, 8), bg=COLORS["card_bg"], fg=color
            ).pack(side=tk.LEFT, padx=(0, 6))
            tk.Label(
                row_l,
                text=label,
                font=(FONT_FAMILY, 8),
                bg=COLORS["card_bg"],
                fg=COLORS["text_muted"],
                anchor=tk.W,
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)
            tk.Label(
                row_l,
                text=format_short_amount(amt),
                font=(FONT_FAMILY, 8, "bold"),
                bg=COLORS["card_bg"],
                fg=COLORS["text_main"],
                width=8,
                anchor=tk.E,
            ).pack(side=tk.LEFT)
            tk.Label(
                row_l,
                text=f"{pct:.2f}%",
                font=(FONT_FAMILY, 8),
                bg=COLORS["card_bg"],
                fg=COLORS["text_muted"],
                width=8,
                anchor=tk.E,
            ).pack(side=tk.RIGHT)
