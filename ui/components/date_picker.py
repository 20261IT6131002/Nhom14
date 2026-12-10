import calendar
import tkinter as tk
from datetime import date, datetime
from config import COLORS, FONT_FAMILY


class DatePickerPopover(tk.Toplevel):
    def __init__(self, master, anchor_widget, initial_date: str, on_select):
        super().__init__(master)
        self.withdraw()
        self.anchor_widget = anchor_widget
        self.on_select = on_select

        try:
            parsed = datetime.strptime(str(initial_date).strip()[:10], "%Y-%m-%d").date()
        except Exception:
            parsed = date.today()

        self.selected_date = parsed
        self.display_year = parsed.year
        self.display_month = parsed.month
        self._cal = calendar.Calendar(firstweekday=0)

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

        nav = tk.Frame(container, bg=COLORS["card_bg"])
        nav.pack(fill=tk.X, pady=(0, 8))

        tk.Button(
            nav,
            text="«",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            bd=0,
            width=3,
            pady=3,
            cursor="hand2",
            command=lambda: self._shift_year(-1),
        ).pack(side=tk.LEFT, padx=(0, 3))

        tk.Button(
            nav,
            text="‹",
            font=(FONT_FAMILY, 10, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            bd=0,
            width=3,
            pady=2,
            cursor="hand2",
            command=lambda: self._shift_month(-1),
        ).pack(side=tk.LEFT)

        self.header_label = tk.Label(
            nav,
            text="",
            font=(FONT_FAMILY, 10, "bold"),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
        )
        self.header_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Button(
            nav,
            text="»",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            bd=0,
            width=3,
            pady=3,
            cursor="hand2",
            command=lambda: self._shift_year(1),
        ).pack(side=tk.RIGHT, padx=(3, 0))

        tk.Button(
            nav,
            text="›",
            font=(FONT_FAMILY, 10, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            bd=0,
            width=3,
            pady=2,
            cursor="hand2",
            command=lambda: self._shift_month(1),
        ).pack(side=tk.RIGHT)

        weekdays = tk.Frame(container, bg=COLORS["card_bg"])
        weekdays.pack(fill=tk.X, pady=(2, 4))
        for idx, day_name in enumerate(["T2", "T3", "T4", "T5", "T6", "T7", "CN"]):
            tk.Label(
                weekdays,
                text=day_name,
                font=(FONT_FAMILY, 8, "bold"),
                bg=COLORS["card_bg"],
                fg=COLORS["expense"] if idx == 6 else COLORS["text_muted"],
                width=4,
            ).grid(row=0, column=idx, padx=2)

        self.days_frame = tk.Frame(container, bg=COLORS["card_bg"])
        self.days_frame.pack(fill=tk.BOTH, expand=True)

        self._render_days()

        tk.Frame(container, bg=COLORS["border"], height=1).pack(
            fill=tk.X, pady=(8, 8)
        )

        footer = tk.Frame(container, bg=COLORS["card_bg"])
        footer.pack(fill=tk.X)

        tk.Button(
            footer,
            text="Hôm nay",
            font=(FONT_FAMILY, 8, "bold"),
            bg=COLORS["primary_light"],
            fg=COLORS["primary"],
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=lambda: self._choose(date.today()),
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))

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

    def _render_days(self):
        for child in self.days_frame.winfo_children():
            child.destroy()

        self.header_label.config(
            text=f"Tháng {self.display_month:02d} / {self.display_year}"
        )

        today = date.today()
        weeks = self._cal.monthdatescalendar(self.display_year, self.display_month)
        while len(weeks) < 6:
            last_day = weeks[-1][-1]
            next_week = [
                date.fromordinal(last_day.toordinal() + offset)
                for offset in range(1, 8)
            ]
            weeks.append(next_week)

        for r, week in enumerate(weeks[:6]):
            for c, d_obj in enumerate(week):
                in_month = d_obj.month == self.display_month
                is_selected = d_obj == self.selected_date
                is_today = d_obj == today

                if is_selected:
                    bg = COLORS["primary"]
                    fg = "#ffffff"
                    active_bg = COLORS["primary_hover"]
                    active_fg = "#ffffff"
                elif is_today:
                    bg = COLORS["primary_light"]
                    fg = COLORS["primary"]
                    active_bg = COLORS["primary_light"]
                    active_fg = COLORS["primary"]
                elif in_month:
                    bg = COLORS["bg_main"]
                    fg = COLORS["text_main"]
                    active_bg = COLORS["primary_light"]
                    active_fg = COLORS["primary"]
                else:
                    bg = COLORS["card_bg"]
                    fg = COLORS["text_dim"]
                    active_bg = COLORS["bg_main"]
                    active_fg = COLORS["text_muted"]

                tk.Button(
                    self.days_frame,
                    text=str(d_obj.day),
                    font=(FONT_FAMILY, 8, "bold" if (is_selected or is_today) else "normal"),
                    bg=bg,
                    fg=fg,
                    activebackground=active_bg,
                    activeforeground=active_fg,
                    bd=0,
                    width=4,
                    pady=4,
                    cursor="hand2",
                    command=lambda chosen=d_obj: self._choose(chosen),
                ).grid(row=r, column=c, padx=2, pady=2)

    def _shift_month(self, delta: int):
        new_month = self.display_month + delta
        new_year = self.display_year
        if new_month < 1:
            new_month = 12
            new_year -= 1
        elif new_month > 12:
            new_month = 1
            new_year += 1
        if new_year < 2000:
            return
        self.display_month = new_month
        self.display_year = new_year
        self._render_days()

    def _shift_year(self, delta: int):
        new_year = self.display_year + delta
        if new_year < 2000:
            return
        self.display_year = new_year
        self._render_days()

    def _close(self):
        try:
            self.grab_release()
        except Exception:
            pass
        master = self.master
        if self.winfo_exists():
            self.destroy()
        if master is not None and master.winfo_exists():
            try:
                master.grab_set()
                master.focus_force()
            except Exception:
                pass

    def _choose(self, chosen_date: date):
        date_str = chosen_date.strftime("%Y-%m-%d")
        self._close()
        self.on_select(date_str)

    def _position_below_anchor(self):
        self.update_idletasks()
        pop_w = self.winfo_reqwidth()
        pop_h = self.winfo_reqheight()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        anchor_x = self.anchor_widget.winfo_rootx()
        anchor_y = self.anchor_widget.winfo_rooty()
        anchor_h = self.anchor_widget.winfo_height()

        x = anchor_x
        y = anchor_y + anchor_h + 4

        if x < 8:
            x = 8
        if x + pop_w > screen_w - 8:
            x = max(screen_w - pop_w - 8, 8)
        if y + pop_h > screen_h - 40:
            y = max(anchor_y - pop_h - 4, 8)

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
