import tkinter as tk
from config import COLORS, FONT_FAMILY
from ui.components.custom_widgets import HoverButton


class Topbar(tk.Frame):
    def __init__(
        self,
        master,
        search_var: tk.StringVar,
        period_label: str,
        on_open_period_picker,
        on_add_transaction,
    ):
        super().__init__(
            master,
            bg=COLORS["card_bg"],
            height=68,
            bd=0,
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        self.pack_propagate(False)
        self.search_var = search_var
        self.period_label = period_label
        self.on_open_period_picker = on_open_period_picker
        self.on_add_transaction = on_add_transaction
        self._build_ui()

    def _build_ui(self):
        inner = tk.Frame(self, bg=COLORS["card_bg"])
        inner.pack(fill=tk.BOTH, expand=True, padx=28)

        right_f = tk.Frame(inner, bg=COLORS["card_bg"])
        right_f.pack(side=tk.RIGHT, pady=14)

        self.date_btn = tk.Button(
            right_f,
            text=f"📅 {self.period_label} ▾",
            font=(FONT_FAMILY, 9),
            bg=COLORS["card_bg"],
            fg=COLORS["text_main"],
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            command=lambda: self.on_open_period_picker(self.date_btn),
        )
        self.date_btn.pack(side=tk.LEFT, padx=(0, 12))

        HoverButton(
            right_f,
            default_bg=COLORS["primary"],
            hover_bg=COLORS["primary_hover"],
            text="+ Thêm giao dịch",
            font=(FONT_FAMILY, 9, "bold"),
            fg="#ffffff",
            padx=16,
            pady=7,
            command=self.on_add_transaction,
        ).pack(side=tk.LEFT)

        self.search_box = tk.Frame(
            inner,
            bg=COLORS["bg_main"],
            bd=0,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["border_focus"],
            highlightthickness=1,
            padx=8,
            pady=2,
            cursor="xterm",
        )
        self.search_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 24), pady=14)

        self.search_icon = tk.Label(
            self.search_box,
            text="🔍",
            font=(FONT_FAMILY, 9),
            bg=COLORS["bg_main"],
            fg=COLORS["text_dim"],
            cursor="xterm",
        )
        self.search_icon.pack(side=tk.LEFT, padx=(4, 6))

        self.search_controls = tk.Frame(self.search_box, bg=COLORS["bg_main"])
        self.search_controls.pack(side=tk.RIGHT)

        self.shortcut_lbl = tk.Label(
            self.search_controls,
            text="Ctrl K",
            font=(FONT_FAMILY, 8),
            bg=COLORS["card_bg"],
            fg=COLORS["text_muted"],
            bd=0,
            padx=5,
            pady=1,
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            cursor="xterm",
        )
        self.shortcut_lbl.pack(side=tk.RIGHT, padx=(6, 2))

        self.clear_btn = tk.Label(
            self.search_controls,
            text="✕",
            font=(FONT_FAMILY, 9, "bold"),
            bg=COLORS["bg_main"],
            fg=COLORS["text_muted"],
            padx=4,
            cursor="hand2",
        )
        self.clear_btn.bind("<Button-1>", self._on_clear_click)

        self.search_entry = tk.Entry(
            self.search_box,
            textvariable=self.search_var,
            font=(FONT_FAMILY, 9),
            bg=COLORS["bg_main"],
            fg=COLORS["text_main"],
            insertbackground=COLORS["text_main"],
            bd=0,
            highlightthickness=0,
            takefocus=True,
        )
        self.search_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=4)

        for widget in (
            self.search_box,
            self.search_icon,
            self.search_controls,
            self.shortcut_lbl,
        ):
            widget.bind("<Button-1>", self._on_box_click)

        self.search_entry.bind(
            "<Button-1>",
            lambda e: self.search_entry.focus_set(),
            add="+",
        )
        self.search_entry.bind(
            "<FocusIn>",
            lambda e: self.search_box.config(
                highlightbackground=COLORS["border_focus"]
            ),
        )
        self.search_entry.bind(
            "<FocusOut>",
            lambda e: self.search_box.config(highlightbackground=COLORS["border"]),
        )
        self.search_entry.bind("<Escape>", lambda e: self.exit_search(clear=True))

        self.search_var.trace_add("write", lambda *args: self._sync_clear_btn())
        self._sync_clear_btn()

    def _on_box_click(self, event=None):
        self.focus_search()
        return "break"

    def _on_clear_click(self, event=None):
        self.exit_search(clear=True)
        return "break"

    def _sync_clear_btn(self):
        if not self.clear_btn.winfo_exists():
            return
        if self.search_var.get():
            if not self.clear_btn.winfo_manager():
                self.clear_btn.pack(side=tk.RIGHT, padx=(4, 0))
        else:
            self.clear_btn.pack_forget()

    def is_search_widget(self, widget, x_root=None, y_root=None) -> bool:
        if widget in (
            self.search_box,
            self.search_icon,
            self.search_entry,
            self.search_controls,
            self.clear_btn,
            self.shortcut_lbl,
        ):
            return True
        if widget is not None:
            box_path = str(self.search_box)
            widget_path = str(widget)
            if widget_path == box_path or widget_path.startswith(box_path + "."):
                return True
        if x_root is not None and y_root is not None and self.search_box.winfo_exists():
            bw = self.search_box.winfo_width()
            bh = self.search_box.winfo_height()
            if bw > 1 and bh > 1:
                bx = self.search_box.winfo_rootx()
                by = self.search_box.winfo_rooty()
                if bx <= x_root <= bx + bw and by <= y_root <= by + bh:
                    return True
        return False

    def exit_search(self, clear: bool = False, focus_target=None):
        if clear:
            self.search_var.set("")
        target = focus_target if focus_target is not None else self
        if target is not None and target.winfo_exists():
            target.focus_set()
        if self.search_box.winfo_exists():
            self.search_box.config(highlightbackground=COLORS["border"])

    def set_period_label(self, label: str):
        self.period_label = label
        self.date_btn.config(text=f"📅 {label} ▾")

    def focus_search(self):
        self.search_entry.focus_set()
        self.search_entry.icursor(tk.END)
