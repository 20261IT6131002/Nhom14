import tkinter as tk
from datetime import datetime
from config import COLORS, FONT_FAMILY


class PeriodPickerPopover(tk.Toplevel):
    def __init__(
        self,
        master,
        anchor_widget,
        selected_month: int,
        selected_year: int,
        on_select,
        allow_all: bool = True,
    ):
        super().__init__(master)
        self.withdraw()
        self.anchor_widget = anchor_widget
        self.selected_month = selected_month
        self.selected_year = selected_year
        self.display_year = selected_year if selected_year else datetime.now().year
        self.on_select = on_select
        self.allow_all = allow_all

        self.overrideredirect(True)
        self.configure(
            bg=COLORS["card_bg"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        self.transient(master)

        self._build_ui()
        self._position_below_anchor()

        self.deiconify()
        self.lift()
        self.attributes("-topmost", True)
        self.update()
        self.focus_force()
        self.grab_set()

        self.bind("<Escape>", lambda e: self._close())
        self.bind("<Button-1>", self._on_global_click)

    def _build_ui(self):
        container = tk.Frame(self, bg=COLORS["card_bg"], padx=12, pady=12)
        container.pack(fill=tk.BOTH, expand=True)

        year_row = tk.Frame(container, bg=COLORS["card_bg"])
        year_row.pack(fill=tk.X, pady=(0, 10))

        prev_btn = tk.Button(
            year_row,
            text="◀",
            font=(FONT_FAMILY, 9),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            bd=0,
            width=3,
            pady=3,
            cursor="hand2",
            command=lambda: self._change_year(-1),
        )
        prev_btn.pack(side=tk.LEFT)

        self.year_label = tk.Label(
            year_row,
            text=str(self.display_year),
            font=(FONT_FAMILY, 11, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        )
        self.year_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        next_btn = tk.Button(
            year_row,
            text="▶",
            font=(FONT_FAMILY, 9),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            bd=0,
            width=3,
            pady=3,
            cursor="hand2",
            command=lambda: self._change_year(1),
        )
        next_btn.pack(side=tk.RIGHT)

        self.grid_frame = tk.Frame(container, bg=COLORS["card_bg"])
        self.grid_frame.pack(fill=tk.BOTH, expand=True)
        self.month_buttons = {}

        for m in range(1, 13):
            r = (m - 1) // 4
            c = (m - 1) % 4
            btn = tk.Button(
                self.grid_frame,
                text=f"Thg {m}",
                font=(FONT_FAMILY, 9, "bold"),
                bd=0,
                width=7,
                pady=6,
                cursor="hand2",
                command=lambda month=m: self._choose(month, self.display_year),
            )
            btn.grid(row=r, column=c, padx=3, pady=3)
            self.month_buttons[m] = btn

        self._refresh_month_styles()

        tk.Frame(container, bg=COLORS["border"], height=1).pack(
            fill=tk.X, pady=(10, 8)
        )

        footer = tk.Frame(container, bg=COLORS["card_bg"])
        footer.pack(fill=tk.X)

        now = datetime.now()
        tk.Button(
            footer,
            text="Tháng này",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["primary_light"],
            fg=COLORS["primary"],
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=lambda: self._choose(now.month, now.year),
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))

        if self.allow_all:
            all_active = self.selected_month == 0 and self.selected_year == 0
            tk.Button(
                footer,
                text="Tất cả",
                font=(FONT_FAMILY, 8, "bold"),
                bg=COLORS["primary"] if all_active else COLORS["bg_main"],
                fg="#ffffff" if all_active else COLORS["text_main"],
                bd=0,
                padx=10,
                pady=5,
                cursor="hand2",
                command=lambda: self._choose(0, 0),
            ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 0))
        else:
            tk.Button(
                footer,
                text="Đóng",
                font=(FONT_FAMILY, 8, "bold"),
                bg=COLORS["bg_main"],
                fg=COLORS["text_main"],
                bd=0,
                padx=10,
                pady=5,
                cursor="hand2",
                command=self._close,
            ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 0))

    def _refresh_month_styles(self):
        for m, btn in self.month_buttons.items():
            is_selected = (
                m == self.selected_month and self.display_year == self.selected_year
            )
            if is_selected:
                btn.config(
                    bg=COLORS["primary"],
                    fg="#ffffff",
                    activebackground=COLORS["primary_hover"],
                    activeforeground="#ffffff",
                )
            else:
                btn.config(
                    bg=COLORS["bg_main"],
                    fg=COLORS["text_main"],
                    activebackground=COLORS["primary_light"],
                    activeforeground=COLORS["primary"],
                )

    def _change_year(self, delta: int):
        new_year = self.display_year + delta
        if new_year < 2000:
            return
        self.display_year = new_year
        self.year_label.config(text=str(self.display_year))
        self._refresh_month_styles()

    def _close(self):
        try:
            self.grab_release()
        except Exception:
            pass
        master = self.master
        if self.winfo_exists():
            self.destroy()
        if isinstance(master, tk.Toplevel) and master.winfo_exists():
            try:
                master.grab_set()
                master.focus_force()
            except Exception:
                pass

    def _choose(self, month: int, year: int):
        self._close()
        self.on_select(month, year)

    def _position_below_anchor(self):
        self.update_idletasks()
        pop_w = self.winfo_reqwidth()
        pop_h = self.winfo_reqheight()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        anchor_x = self.anchor_widget.winfo_rootx()
        anchor_y = self.anchor_widget.winfo_rooty()
        anchor_w = self.anchor_widget.winfo_width()
        anchor_h = self.anchor_widget.winfo_height()

        if anchor_w >= pop_w:
            x = anchor_x + (anchor_w - pop_w) // 2
        else:
            x = anchor_x + anchor_w - pop_w
        y = anchor_y + anchor_h + 6

        if x < 8:
            x = 8
        if x + pop_w > screen_w - 8:
            x = max(screen_w - pop_w - 8, 8)
        if y + pop_h > screen_h - 40:
            y = max(anchor_y - pop_h - 6, 8)

        self.geometry(f"{pop_w}x{pop_h}+{x}+{y}")

    def _on_global_click(self, event):
        if self.winfo_width() <= 1:
            return
        px = self.winfo_rootx()
        py = self.winfo_rooty()
        pw = self.winfo_width()
        ph = self.winfo_height()
        if not (px <= event.x_root <= px + pw and py <= event.y_root <= py + ph):
            self._close()
