# 💰 BudgetBuddy - Ứng dụng Quản lý Chi tiêu Cá nhân

> **Tên môn học:** Lập trình Python nâng cao  
> **Nhóm thực hiện:** Nhóm 14  
> **Công nghệ:** Python (Tkinter/TTK) · Microsoft SQL Server (`pyodbc`) · Matplotlib · OpenPyXL

---

## 📖 1. Giới thiệu đề tài

**BudgetBuddy** là ứng dụng desktop quản lý tài chính cá nhân theo mô hình, giúp người dùng theo dõi thu chi hàng ngày, thiết lập hạn mức chi tiêu theo tháng, xem biểu đồ trực quan và xuất báo cáo Excel chuyên nghiệp. Dữ liệu được lưu trữ tập trung trên **Microsoft SQL Server**, hỗ trợ nhiều tài khoản người dùng độc lập.

---

## ✨ 2. Các chức năng chính

1. **Đăng ký & Đăng nhập bằng Email:**
   - Đăng ký tài khoản mới và đăng nhập trực tiếp bằng **Email** cùng **Mật khẩu**.
   - Kiểm tra dữ liệu hợp lệ theo thời gian thực ngay bên dưới từng ô nhập (họ tên, email, độ dài mật khẩu, xác nhận mật khẩu).
   - Tùy chọn **Duy trì đăng nhập**: lưu phiên đăng nhập an toàn thông qua `SessionToken` trong SQL Server và tệp cục bộ `.session.json`, tự động vào thẳng màn hình chính ở lần mở tiếp theo và xóa phiên khi đăng xuất.

2. **Quản lý Giao dịch Thu / Chi:**
   - Bao gồm thêm mới, chỉnh sửa và xóa giao dịch.
   - Phân loại trực quan theo hai loại **Thu nhập** (nền xanh lá) và **Chi tiêu** (nền đỏ).
   - Chọn ngày giao dịch bằng lịch trực quan, hỗ trợ ghi chú chi tiết.

3. **Bộ lọc theo Kỳ & Thanh tìm kiếm nhanh:**
   - Chọn lọc dữ liệu theo từng **Tháng / Năm** hoặc **Tất cả thời gian**.
   - Thanh tìm kiếm hỗ trợ phím tắt `Ctrl + K`, nút xóa nhanh `✕`, phím `Esc`, lọc tức thời theo tiêu đề, loại giao dịch và ghi chú.

4. **Tổng quan Tài chính & Biểu đồ Thu – Chi:**
   - Hiển thị 3 thẻ chỉ số KPI theo kỳ: **Tổng thu nhập**, **Tổng chi tiêu** và **Số dư hiện tại** kèm tỉ lệ giữ lại thu nhập.
   - Tích hợp biểu đồ tròn **Phân tích thu chi** thể hiện trực tiếp tỉ trọng giữa **Thu nhập** và **Chi tiêu** cùng tổng thu chi ở tâm.

5. **Quản lý Ngân sách & Hạn mức tháng:**
   - Thiết lập hạn mức tổng chi tiêu cho từng tháng/năm bằng bảng chọn kỳ.
   - Hỗ trợ nút chọn nhanh hạn mức, hiển thị định dạng tiền theo thời gian thực và cảnh báo nếu hạn mức thấp hơn số đã chi.
   - Hỗ trợ **Sao chép tháng trước**, chỉnh sửa, xóa hạn mức, hiển thị 3 thẻ KPI tổng hợp và thanh tiến độ cảnh báo theo 3 mức:
     - 🟢 **An toàn (< 80%):** Chi tiêu trong tầm kiểm soát.
     - 🟡 **Sắp vượt mức (80% – 100%):** Cần lưu ý mức chi tiêu.
     - 🔴 **Vượt hạn mức (> 100%):** Tổng chi đã vượt giới hạn tháng.

6. **Xuất sao kê Excel:**
   - Xuất danh sách giao dịch theo kỳ đang chọn ra file Excel có định dạng bảng chuyên nghiệp kèm bộ lọc ở tiêu đề cột.
   - Chi tiêu và bảng tóm tắt **Tổng thu nhập – Tổng chi tiêu – Số dư** ở góc trái dưới bảng.

---

## 🗄️ 3. Thiết kế Cơ sở dữ liệu (SQL Server)

Hệ thống sử dụng cơ sở dữ liệu `BudgetBuddyDB` với 3 bảng quan hệ:

- **`Users`**: Lưu thông tin tài khoản và phiên đăng nhập (`UserID`, `FullName`, `Email`, `PasswordHash`, `SessionToken`, `CreatedAt`).
- **`Transactions`**: Lưu lịch sử giao dịch thu/chi (`TransactionID`, `UserID`, `Title`, `Amount`, `TransactionType` [`EXPENSE` | `INCOME`], `TransactionDate`, `Note`, `CreatedAt`).
- **`Budgets`**: Lưu hạn mức chi tiêu theo tháng cho mỗi người dùng (`BudgetID`, `UserID`, `Month`, `Year`, `LimitAmount`, `CreatedAt`, ràng buộc duy nhất `UQ_User_Month_Year (UserID, Month, Year)`).

---

## 📁 4. Cấu trúc thư mục dự án

```text
Nhom14-PythonNC/
│
├── main.py                          # Điểm khởi chạy ứng dụng (kết nối DB, khôi phục phiên, đăng nhập -> giao diện chính)
├── config.py                        # Cấu hình chung (SQL Server, đường dẫn, kích thước cửa sổ, bảng màu, font, menu)
├── dev_reload.py                    # Công cụ tự động khởi động lại ứng dụng khi chỉnh sửa mã nguồn .py
├── requirements.txt                 # Danh sách thư viện Python bên thứ ba
├── README.md                        # Tài liệu giới thiệu và hướng dẫn dự án
│
├── assets/                          # Tài nguyên tĩnh
│   ├── icons/                       # Thư mục chứa icon
│   └── images/                      # Thư mục chứa hình ảnh
│
├── ui/                              # Tầng giao diện người dùng (Tkinter)
│   ├── __init__.py
│   ├── auth_window.py               # Cửa sổ Đăng nhập / Tạo tài khoản
│   ├── main_window.py               # Cửa sổ chính, vùng cuộn nội dung và điều hướng
│   ├── frames/                      # Các màn hình chức năng (Frame)
│   │   ├── __init__.py
│   │   ├── login_frame.py           # Giao diện đăng nhập bằng email & duy trì đăng nhập
│   │   ├── register_frame.py        # Giao diện tạo tài khoản mới
│   │   ├── dashboard_frame.py       # Màn hình Tổng quan tài chính
│   │   ├── transactions_frame.py    # Màn hình Sổ giao dịch & xuất Excel
│   │   ├── budgets_frame.py         # Màn hình Ngân sách & Hạn mức tháng
│   │   └── settings_frame.py        # Màn hình Cài đặt & thông tin tài khoản
│   └── components/                  # Các widget tái sử dụng
│       ├── __init__.py
│       ├── custom_widgets.py        # HoverButton, create_card
│       ├── sidebar.py               # Thanh điều hướng bên trái & thông tin người dùng
│       ├── topbar.py                # Thanh tìm kiếm nhanh (Ctrl+K), chọn kỳ & nút thêm giao dịch
│       ├── kpi_card.py              # Thẻ hiển thị chỉ số tài chính
│       ├── transaction_table.py     # Bảng hiển thị giao dịch kèm nút Sửa / Xóa
│       ├── spending_chart.py        # Biểu đồ tròn phân tích Thu nhập – Chi tiêu
│       ├── period_picker.py         # Popover chọn Tháng / Năm hoặc Tất cả thời gian
│       ├── date_picker.py           # Popover lịch chọn ngày (dd/mm/yyyy)
│       ├── transaction_modal.py     # Hộp thoại thêm / chỉnh sửa giao dịch
│       └── budget_modal.py          # Hộp thoại đặt / chỉnh sửa hạn mức tháng
│
├── controllers/                     # Điều phối luồng xử lý giữa UI và Services
│   ├── __init__.py
│   ├── auth_controller.py           # Xử lý đăng ký, đăng nhập và khôi phục phiên
│   └── app_controller.py            # Điều phối màn hình, giao dịch, ngân sách và xuất Excel
│
└── services/                        # Nghiệp vụ, kết nối CSDL và xử lý tệp
    ├── __init__.py
    ├── auth_service.py              # Băm mật khẩu PBKDF2-SHA256, kiểm tra form & quản lý token phiên
    ├── db_service.py                # Kết nối SQL Server (pyodbc), tự động nâng cấp schema & truy vấn dữ liệu
    ├── finance_service.py           # Định dạng tiền/ngày, kiểm tra số tiền, lọc từ khóa & trạng thái ngân sách
    ├── export_service.py            # Xuất bảng sao kê Excel (.xlsx) có định dạng
    └── schema.sql                   # Script SQL khởi tạo cơ sở dữ liệu BudgetBuddyDB
```

---

## 🚀 5. Hướng dẫn cài đặt & Khởi chạy

### Bước 1: Cài đặt thư viện Python
Mở Terminal / PowerShell tại thư mục dự án và chạy:
```bash
pip install -r requirements.txt
```
*(Gồm các thư viện: `pyodbc>=4.0.35`, `matplotlib>=3.7.0`, `openpyxl>=3.1.0`)*

### Bước 2: Cấu hình kết nối SQL Server
Mở file `config.py` và kiểm tra các tham số kết nối:
- **`DB_SERVER`**: Tên máy chủ SQL Server (mặc định là `localhost`, hoặc tên dạng `TEN_MAY\SQLEXPRESS`).
- **`USE_WINDOWS_AUTH`**: Để `True` nếu dùng Windows Authentication, hoặc đặt `False` và cập nhật `DB_USER` / `DB_PASSWORD`.

> **Lưu ý:** Khi chạy lần đầu, ứng dụng sẽ tự động tạo cơ sở dữ liệu `BudgetBuddyDB`, tạo đủ các bảng và tự động nâng cấp cấu trúc bảng cũ nếu có. Bạn cũng có thể chạy thủ công file `services/schema.sql` trong SQL Server Management Studio (SSMS).

### Bước 3: Chạy ứng dụng
```bash
python main.py
```
Hoặc chạy kèm chế độ tự tải lại khi đang phát triển giao diện:
```bash
python dev_reload.py
```

---
