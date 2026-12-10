from datetime import datetime
from tkinter import filedialog, messagebox

from services.auth_service import clear_session_token
from services.export_service import export_transactions_to_excel
from services.finance_service import filter_transactions_by_query
from ui.components import BudgetModal, PeriodPickerPopover, TransactionModal
from ui.frames import (
    BudgetsFrame,
    DashboardFrame,
    SettingsFrame,
    TransactionsFrame,
)


class AppController:
    def __init__(self, data_service, current_user: dict):
        self.data_service = data_service
        self.current_user = current_user
        self.user_id = current_user["UserID"]
        self.view = None
        self.current_view = "dashboard"
        now = datetime.now()
        self.selected_month = now.month
        self.selected_year = now.year
        self._period_popover = None

    def attach_view(self, view):
        self.view = view
        self.navigate("dashboard")

    def get_period_label(self) -> str:
        if self.selected_month == 0 or self.selected_year == 0:
            return "Tất cả thời gian"
        return f"Tháng {self.selected_month:02d}/{self.selected_year}"

    def open_period_picker(self, anchor_widget):
        if self.view is None:
            return
        if self._period_popover is not None and self._period_popover.winfo_exists():
            self._period_popover._close()
            self._period_popover = None
            return
        self._period_popover = PeriodPickerPopover(
            self.view,
            anchor_widget=anchor_widget,
            selected_month=self.selected_month,
            selected_year=self.selected_year,
            on_select=self.set_period,
        )

    def set_period(self, month: int, year: int):
        self.selected_month = month
        self.selected_year = year
        if self.view is not None:
            self.view.set_period_label(self.get_period_label())
        self.navigate(self.current_view)

    def navigate(self, view_name: str):
        if self.view is None:
            return

        self.current_view = view_name
        self.view.set_active_nav(view_name)
        self.view.clear_content()

        query = self.view.get_search_query()
        container = self.view.content_area
        month = self.selected_month
        year = self.selected_year

        try:
            if view_name == "dashboard":
                stats = self.data_service.get_summary_stats(
                    self.user_id, month=month, year=year
                )
                txs = filter_transactions_by_query(
                    self.data_service.get_transactions(
                        self.user_id, month=month, year=year
                    ),
                    query,
                )
                budgets = self.data_service.get_budget_overview(
                    self.user_id, month=month, year=year
                )
                frame = DashboardFrame(
                    container,
                    user=self.current_user,
                    stats=stats,
                    transactions=txs,
                    budgets=budgets,
                    on_navigate=self.navigate,
                    on_edit_tx=self.open_edit_transaction,
                    on_delete_tx=self.delete_transaction,
                    period_label=self.get_period_label(),
                )
            elif view_name == "transactions":
                txs = filter_transactions_by_query(
                    self.data_service.get_transactions(
                        self.user_id, month=month, year=year
                    ),
                    query,
                )
                frame = TransactionsFrame(
                    container,
                    transactions=txs,
                    on_add=self.open_add_transaction,
                    on_edit=self.open_edit_transaction,
                    on_delete=self.delete_transaction,
                    on_export_excel=self.export_excel,
                )
            elif view_name == "budgets":
                budgets = self.data_service.get_budget_overview(
                    self.user_id, month=month, year=year
                )
                frame = BudgetsFrame(
                    container,
                    budgets=budgets,
                    on_set_budget=self.open_set_budget,
                    on_edit_budget=self.open_edit_budget,
                    on_delete_budget=self.delete_budget,
                    on_copy_prev_month=self.copy_budgets_from_previous_month,
                    can_copy_prev=(month != 0 and year != 0),
                    show_period_tag=(month == 0 or year == 0),
                )
            else:
                db_mode = getattr(self.data_service, "mode", "SQL Server")
                frame = SettingsFrame(
                    container,
                    user=self.current_user,
                    db_mode=db_mode,
                    on_logout=self.logout,
                )
        except Exception as exc:
            messagebox.showerror("Lỗi cơ sở dữ liệu", f"Không thể tải dữ liệu:\n{exc}")
            return

        self.view.set_content(frame)

    def on_search_change(self, query: str):
        if self.view is None or self.view.active_frame is None:
            return
        if hasattr(self.view.active_frame, "update_transactions"):
            try:
                all_txs = self.data_service.get_transactions(
                    self.user_id, month=self.selected_month, year=self.selected_year
                )
            except Exception as exc:
                messagebox.showerror(
                    "Lỗi cơ sở dữ liệu", f"Không thể tìm kiếm giao dịch:\n{exc}"
                )
                return
            filtered = filter_transactions_by_query(all_txs, query)
            self.view.active_frame.update_transactions(filtered)
            self.view.refresh_scrollregion()

    def open_add_transaction(self):
        TransactionModal(
            self.view,
            on_save=self.save_transaction,
        )

    def open_edit_transaction(self, tx: dict):
        TransactionModal(
            self.view,
            on_save=self.save_transaction,
            edit_item=tx,
        )

    def save_transaction(self, payload: dict, edit_item: dict = None):
        try:
            if edit_item:
                tx_id = edit_item.get("TransactionID", edit_item.get("id"))
                self.data_service.update_transaction(
                    self.user_id,
                    tx_id,
                    payload["title"],
                    payload["amount"],
                    payload["trans_type"],
                    payload["trans_date"],
                    payload["note"],
                )
            else:
                self.data_service.add_transaction(
                    self.user_id,
                    payload["title"],
                    payload["amount"],
                    payload["trans_type"],
                    payload["trans_date"],
                    payload["note"],
                )
        except Exception as exc:
            messagebox.showerror(
                "Lỗi cơ sở dữ liệu", f"Không thể lưu giao dịch:\n{exc}"
            )
            return

        self.navigate(self.current_view)

    def delete_transaction(self, tx_id: int):
        if not messagebox.askyesno(
            "Xác nhận xóa", "Bạn có chắc chắn muốn xóa giao dịch này?"
        ):
            return
        try:
            self.data_service.delete_transaction(self.user_id, tx_id)
        except Exception as exc:
            messagebox.showerror(
                "Lỗi cơ sở dữ liệu", f"Không thể xóa giao dịch:\n{exc}"
            )
            return
        self.navigate(self.current_view)

    def _get_total_expense_for_period(self, month: int, year: int) -> float:
        try:
            stats = self.data_service.get_summary_stats(
                self.user_id, month=month, year=year
            )
            return float(stats.get("TotalExpense", 0.0))
        except Exception:
            return 0.0

    def open_set_budget(self):
        now = datetime.now()
        target_month = self.selected_month if self.selected_month else now.month
        target_year = self.selected_year if self.selected_year else now.year
        BudgetModal(
            self.view,
            on_save=self.save_budget,
            default_month=target_month,
            default_year=target_year,
            get_period_spent=self._get_total_expense_for_period,
        )

    def open_edit_budget(self, budget: dict):
        now = datetime.now()
        b_month = int(budget.get("Month") or self.selected_month or now.month)
        b_year = int(budget.get("Year") or self.selected_year or now.year)
        BudgetModal(
            self.view,
            on_save=self.save_budget,
            default_month=b_month,
            default_year=b_year,
            edit_item=budget,
            get_period_spent=self._get_total_expense_for_period,
        )

    def copy_budgets_from_previous_month(self):
        if self.selected_month == 0 or self.selected_year == 0:
            return
        if self.selected_month == 1:
            prev_month, prev_year = 12, self.selected_year - 1
        else:
            prev_month, prev_year = self.selected_month - 1, self.selected_year

        try:
            prev_budgets = self.data_service.get_budget_overview(
                self.user_id, month=prev_month, year=prev_year
            )
        except Exception as exc:
            messagebox.showerror(
                "Lỗi cơ sở dữ liệu", f"Không thể tải ngân sách tháng trước:\n{exc}"
            )
            return

        if not prev_budgets:
            messagebox.showinfo(
                "Thông báo",
                f"Không có hạn mức nào trong tháng {prev_month:02d}/{prev_year} để sao chép.",
            )
            return

        prev_limit = float(prev_budgets[0]["AmountLimit"])
        if not messagebox.askyesno(
            "Sao chép hạn mức",
            f"Sao chép hạn mức {prev_limit:,.0f} VNĐ từ tháng {prev_month:02d}/{prev_year} sang tháng {self.selected_month:02d}/{self.selected_year}?",
        ):
            return

        try:
            self.data_service.set_budget(
                self.user_id,
                self.selected_month,
                self.selected_year,
                prev_limit,
            )
        except Exception as exc:
            messagebox.showerror(
                "Lỗi cơ sở dữ liệu", f"Không thể sao chép ngân sách:\n{exc}"
            )
            return

        self.navigate(self.current_view)
        messagebox.showinfo(
            "Thành công",
            f"Đã sao chép hạn mức sang tháng {self.selected_month:02d}/{self.selected_year}.",
        )

    def save_budget(self, month: int, year: int, limit_amount: float):
        try:
            self.data_service.set_budget(
                self.user_id, month, year, limit_amount
            )
        except Exception as exc:
            messagebox.showerror("Lỗi cơ sở dữ liệu", f"Không thể lưu ngân sách:\n{exc}")
            return
        self.navigate(self.current_view)

    def delete_budget(self, budget_id: int):
        if not messagebox.askyesno(
            "Xác nhận xóa", "Bạn có chắc chắn muốn xóa hạn mức ngân sách này?"
        ):
            return
        try:
            self.data_service.delete_budget(self.user_id, budget_id)
        except Exception as exc:
            messagebox.showerror("Lỗi cơ sở dữ liệu", f"Không thể xóa ngân sách:\n{exc}")
            return
        self.navigate(self.current_view)

    def export_excel(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Tệp Excel", "*.xlsx")],
            initialfile=f"budgetbuddy_sao_ke_{datetime.now().strftime('%Y%m%d')}.xlsx",
        )
        if not file_path:
            return
        try:
            txs = self.data_service.get_transactions(
                self.user_id, month=self.selected_month, year=self.selected_year
            )
            export_transactions_to_excel(
                txs, file_path, month=self.selected_month, year=self.selected_year
            )
            messagebox.showinfo(
                "Xuất dữ liệu thành công",
                f"Đã xuất danh sách giao dịch thành công tới:\n{file_path}",
            )
        except Exception as exc:
            messagebox.showerror("Xuất dữ liệu thất bại", str(exc))

    def logout(self):
        if self.view is None:
            return
        if messagebox.askyesno("Đăng xuất", "Bạn có chắc chắn muốn đăng xuất?"):
            try:
                self.data_service.clear_user_session(self.user_id)
            except Exception:
                pass
            clear_session_token()
            self.view.close_for_logout()
