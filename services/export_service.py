from datetime import date, datetime

try:
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.table import Table, TableStyleInfo

    HAS_OPENPYXL = True
except ImportError:
    openpyxl = None
    Alignment = None
    Border = None
    Font = None
    PatternFill = None
    Side = None
    Table = None
    TableStyleInfo = None
    HAS_OPENPYXL = False

EXPORT_HEADERS = ["Ngày", "Tiêu đề", "Loại", "Số tiền (VNĐ)", "Ghi chú"]


def _format_export_date(date_val) -> str:
    try:
        if isinstance(date_val, (datetime, date)):
            d_obj = date_val
        elif isinstance(date_val, str) and date_val.strip():
            d_obj = datetime.strptime(date_val.strip()[:10], "%Y-%m-%d")
        else:
            return str(date_val)
        return d_obj.strftime("%d/%m/%Y")
    except Exception:
        return str(date_val)


def _transaction_row(tx: dict) -> list:
    tx_type = tx.get("TransactionType", "")
    type_display = "Thu nhập" if tx_type == "INCOME" else "Chi tiêu"
    return [
        _format_export_date(tx.get("TransactionDate", "")),
        tx.get("Title", ""),
        type_display,
        tx.get("Amount", ""),
        tx.get("Note", ""),
    ]


def export_transactions_to_excel(
    transactions: list, file_path: str, month: int = None, year: int = None
) -> None:
    if not HAS_OPENPYXL:
        raise RuntimeError(
            "Thư viện openpyxl chưa được cài đặt. Hãy chạy: pip install openpyxl"
        )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Giao dịch"

    if month and year and int(month) > 0 and int(year) > 0:
        title_text = f"Thông tin chi tiêu tháng {int(month):02d}/{int(year)}"
    else:
        title_text = "Thông tin chi tiêu tất cả thời gian"

    ws["A1"] = title_text
    ws.merge_cells("A1:E1")
    ws["A1"].font = Font(name="Arial", bold=True, size=14, color="0F172A")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    ws.append([])
    ws.row_dimensions[2].height = 10

    ws.append(EXPORT_HEADERS)
    ws.row_dimensions[3].height = 26

    header_fill = PatternFill(
        fill_type="solid", start_color="F79646", end_color="F79646"
    )
    header_font = Font(name="Arial", bold=True, size=11, color="0F172A")
    header_side = Side(border_style="thin", color="E07A2F")
    header_border = Border(
        left=header_side, right=header_side, top=header_side, bottom=header_side
    )
    header_alignments = {
        1: "center",
        2: "left",
        3: "center",
        4: "center",
        5: "left",
    }
    data_alignments = {
        1: "center",
        2: "left",
        3: "center",
        4: "right",
        5: "left",
    }

    for col_idx in range(1, 6):
        cell = ws.cell(row=3, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = header_border
        cell.alignment = Alignment(
            horizontal=header_alignments[col_idx], vertical="center"
        )

    row_side_h = Side(border_style="thin", color="F4B183")
    row_side_v = Side(border_style="thin", color="F8CBAD")
    row_border = Border(
        left=row_side_v, right=row_side_v, top=row_side_h, bottom=row_side_h
    )
    stripe_even = PatternFill(
        fill_type="solid", start_color="FFFFFF", end_color="FFFFFF"
    )
    stripe_odd = PatternFill(
        fill_type="solid", start_color="FFF7ED", end_color="FFF7ED"
    )
    base_font = Font(name="Arial", size=10, color="0F172A")
    income_font = Font(name="Arial", bold=True, size=10, color="059669")
    expense_font = Font(name="Arial", bold=True, size=10, color="E11D48")
    income_amt_font = Font(name="Arial", size=10, color="059669")
    expense_amt_font = Font(name="Arial", size=10, color="E11D48")

    if not transactions:
        ws.append(["", "", "", "", ""])
        ws.row_dimensions[4].height = 22
        for col_idx in range(1, 6):
            cell = ws.cell(row=4, column=col_idx)
            cell.fill = stripe_even
            cell.border = row_border
            cell.font = base_font
        last_row = 4
    else:
        for idx, tx in enumerate(transactions):
            row_num = 4 + idx
            ws.append(_transaction_row(tx))
            ws.row_dimensions[row_num].height = 22

            is_income = tx.get("TransactionType") == "INCOME"
            row_fill = stripe_even if idx % 2 == 0 else stripe_odd

            for col_idx in range(1, 6):
                cell = ws.cell(row=row_num, column=col_idx)
                cell.fill = row_fill
                cell.border = row_border
                cell.font = base_font
                cell.alignment = Alignment(
                    horizontal=data_alignments[col_idx], vertical="center"
                )

            ws.cell(row=row_num, column=3).font = (
                income_font if is_income else expense_font
            )
            amt_cell = ws.cell(row=row_num, column=4)
            amt_cell.number_format = "#,##0"
            amt_cell.font = income_amt_font if is_income else expense_amt_font

        last_row = 3 + len(transactions)

    table = Table(displayName="BangGiaoDich", ref=f"A3:E{last_row}")
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleLight10",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False,
    )
    ws.add_table(table)

    total_income = sum(
        float(tx.get("Amount", 0) or 0)
        for tx in transactions
        if tx.get("TransactionType") == "INCOME"
    )
    total_expense = sum(
        float(tx.get("Amount", 0) or 0)
        for tx in transactions
        if tx.get("TransactionType") != "INCOME"
    )
    balance = total_income - total_expense

    summary_border_side = Side(border_style="thin", color="CBD5E1")
    summary_border = Border(
        left=summary_border_side,
        right=summary_border_side,
        top=summary_border_side,
        bottom=summary_border_side,
    )
    summary_fill = PatternFill(
        fill_type="solid", start_color="F8FAFC", end_color="F8FAFC"
    )
    summary_rows = [
        ("Tổng thu nhập", total_income, "059669"),
        ("Tổng chi tiêu", total_expense, "E11D48"),
        ("Số dư", balance, "2563EB"),
    ]

    summary_start = last_row + 2
    for offset, (label, val, color_hex) in enumerate(summary_rows):
        r = summary_start + offset
        ws.row_dimensions[r].height = 21

        lbl_cell = ws.cell(row=r, column=1, value=label)
        lbl_cell.font = Font(name="Arial", bold=True, size=10, color="0F172A")
        lbl_cell.fill = summary_fill
        lbl_cell.border = summary_border
        lbl_cell.alignment = Alignment(horizontal="left", vertical="center")

        val_cell = ws.cell(row=r, column=2, value=val)
        val_cell.font = Font(name="Arial", bold=True, size=10, color=color_hex)
        val_cell.fill = summary_fill
        val_cell.border = summary_border
        val_cell.alignment = Alignment(horizontal="right", vertical="center")
        val_cell.number_format = "#,##0"

    col_widths = {
        "A": 18,
        "B": 30,
        "C": 16,
        "D": 22,
        "E": 40,
    }
    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width

    wb.save(file_path)
