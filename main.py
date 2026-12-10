import sys
import tkinter as tk
from tkinter import messagebox

from controllers.app_controller import AppController
from controllers.auth_controller import AuthController
from services.db_service import DatabaseService
from ui.auth_window import AuthWindow
from ui.main_window import MainWindow


def main():
    db = DatabaseService()
    ok, msg = db.ensure_database_and_tables()
    if not ok:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Lỗi kết nối SQL Server",
            f"Không thể kết nối hoặc khởi tạo CSDL trên SQL Server!\n\n"
            f"Chi tiết: {msg}\n\n"
            f"Hướng dẫn khắc phục:\n"
            f"1. Mở file 'config.py' để cập nhật tên Server (DB_SERVER) phù hợp với máy của bạn.\n"
            f"2. Đảm bảo dịch vụ SQL Server (MSSQLSERVER hoặc SQLEXPRESS) đang chạy.\n"
            f"3. Hoặc mở SSMS và chạy script trong thư mục 'services/schema.sql'.",
        )
        root.destroy()
        sys.exit(1)

    while True:
        auth_controller = AuthController(db)
        current_user = auth_controller.restore_session()

        if current_user is None:
            auth_window = AuthWindow(auth_controller)
            auth_window.mainloop()
            current_user = auth_window.authenticated_user
            if not current_user:
                break

        app_controller = AppController(db, current_user)
        app = MainWindow(app_controller)
        app.mainloop()

        if not app.logged_out:
            break


if __name__ == "__main__":
    main()
