import tkinter as tk
from tkinter import ttk
from config import APP_TITLE, COLORS, MIN_WINDOW_SIZE, WINDOW_GEOMETRY
from ui.components import Sidebar, Topbar


class MainWindow(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.logged_out = False

        self.title(APP_TITLE)
        self.geometry(WINDOW_GEOMETRY)
        self.minsize(*MIN_WINDOW_SIZE)
        self.configure(bg=COLORS["bg_main"])

        self.active_frame = None
        self.search_query = tk.StringVar()
        self.search_query.trace_add(
            "write", lambda *args: self.controller.on_search_change(self.search_query.get())
        )

        self.bind("<Control-k>", lambda e: self.focus_search())
        self.bind("<Control-K>", lambda e: self.focus_search())

        self._build_layout()
        self.controller.attach_view(self)

    def _build_layout(self):
        self.main_container = tk.Frame(self, bg=COLORS["bg_main"])
        self.main_container.pack(fill=tk.BOTH, expand=True)

        self.sidebar = Sidebar(
            self.main_container,
            user=self.controller.current_user,
            on_navigate=self.controller.navigate,
            on_logout=self.controller.logout,
        )
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        self.workspace_frame = tk.Frame(self.main_container, bg=COLORS["bg_main"])
        self.workspace_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.topbar = Topbar(
            self.workspace_frame,
            search_var=self.search_query,
            period_label=self.controller.get_period_label(),
            on_open_period_picker=self.controller.open_period_picker,
            on_add_transaction=self.controller.open_add_transaction,
        )
        self.topbar.pack(fill=tk.X, side=tk.TOP)

        self.content_wrapper = tk.Frame(self.workspace_frame, bg=COLORS["bg_main"])
        self.content_wrapper.pack(fill=tk.BOTH, expand=True)

        self.content_canvas = tk.Canvas(
            self.content_wrapper, bg=COLORS["bg_main"], bd=0, highlightthickness=0
        )
        self.content_scrollbar = ttk.Scrollbar(
            self.content_wrapper, orient=tk.VERTICAL, command=self.content_canvas.yview
        )
        self.content_canvas.configure(yscrollcommand=self.content_scrollbar.set)

        self.content_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.content_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.content_area = tk.Frame(
            self.content_canvas, bg=COLORS["bg_main"], padx=28, pady=20
        )
        self._canvas_window = self.content_canvas.create_window(
            (0, 0), window=self.content_area, anchor="nw"
        )

        self.content_area.bind("<Configure>", self._on_content_configure)
        self.content_canvas.bind("<Configure>", self._on_canvas_configure)
        self.bind("<MouseWheel>", self._on_mousewheel)
        self.bind("<Button-1>", self._on_window_click, add="+")

    def _on_content_configure(self, event=None):
        self._update_scrollregion()

    def _on_canvas_configure(self, event):
        self.content_canvas.itemconfig(self._canvas_window, width=event.width)
        self._update_scrollregion(canvas_height=event.height)

    def _update_scrollregion(self, canvas_height=None):
        if not self.content_canvas.winfo_exists():
            return
        if canvas_height is None:
            canvas_height = self.content_canvas.winfo_height()
        canvas_width = self.content_canvas.winfo_width()
        req_h = self.content_area.winfo_reqheight()

        if canvas_height > 1 and req_h <= canvas_height:
            self.content_canvas.itemconfig(self._canvas_window, height=canvas_height)
            scroll_h = canvas_height
            self.content_canvas.yview_moveto(0)
        else:
            self.content_canvas.itemconfig(self._canvas_window, height=0)
            scroll_h = max(req_h, canvas_height, 1)

        self.content_canvas.configure(
            scrollregion=(0, 0, max(canvas_width, 1), scroll_h)
        )

    def refresh_scrollregion(self):
        self.after_idle(self._update_scrollregion)

    def _on_mousewheel(self, event):
        if not self.content_canvas.winfo_exists():
            return
        first, last = self.content_canvas.yview()
        if first <= 0.0 and last >= 1.0:
            return
        if event.delta == 0:
            return
        step = int(-1 * (event.delta / 120))
        if step == 0:
            step = -1 if event.delta > 0 else 1
        self.content_canvas.yview_scroll(step, "units")

    def _on_window_click(self, event):
        if self.topbar.is_search_widget(
            event.widget,
            getattr(event, "x_root", None),
            getattr(event, "y_root", None),
        ):
            return
        try:
            focused = self.focus_get()
        except Exception:
            focused = None
        if focused == self.topbar.search_entry:
            self.topbar.exit_search(clear=False, focus_target=self.main_container)

    def set_active_nav(self, view_name: str):
        self.sidebar.set_active(view_name)

    def set_period_label(self, label: str):
        self.topbar.set_period_label(label)

    def clear_content(self):
        for child in self.content_area.winfo_children():
            child.destroy()
        self.active_frame = None
        self.content_canvas.yview_moveto(0)

    def set_content(self, frame: tk.Frame):
        frame.pack(fill=tk.BOTH, expand=True)
        self.active_frame = frame
        self.content_canvas.yview_moveto(0)
        self.refresh_scrollregion()

    def get_search_query(self) -> str:
        return self.search_query.get()

    def focus_search(self):
        self.topbar.focus_search()

    def close_for_logout(self):
        self.logged_out = True
        self.destroy()


BudgetBuddyApp = MainWindow
