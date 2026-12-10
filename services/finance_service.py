from datetime import datetime, date


def format_currency(amount) -> str:
    return f"{float(amount):,.0f}"


def format_short_amount(amount) -> str:
    val = float(amount)
    if abs(val) >= 1_000_000:
        return f"{val / 1_000_000:.1f}Tr"
    return f"{val / 1_000:.0f}K"


def format_display_date(date_val) -> str:
    try:
        if isinstance(date_val, (datetime, date)):
            d_obj = date_val
        elif isinstance(date_val, str):
            d_obj = datetime.strptime(date_val.strip()[:10], "%Y-%m-%d")
        else:
            return str(date_val)
        return d_obj.strftime("%d/%m")
    except Exception:
        return str(date_val)


def parse_amount(raw_text: str) -> float:
    cleaned = str(raw_text).replace(",", "").replace(".", "").strip()
    if not cleaned:
        raise ValueError("Số tiền không được để trống.")
    value = float(cleaned)
    if value <= 0:
        raise ValueError("Số tiền phải lớn hơn 0.")
    return value


def validate_date_str(raw_date: str) -> str:
    cleaned = str(raw_date).strip()
    datetime.strptime(cleaned, "%Y-%m-%d")
    return cleaned


def get_budget_status(spent: float, limit: float) -> dict:
    spent_val = float(spent)
    limit_val = float(limit)
    pct = (spent_val / limit_val * 100.0) if limit_val > 0 else 0.0

    if pct < 80:
        return {
            "percentage": pct,
            "status": "An toàn",
            "color_key": "income",
            "bg_key": "income_bg",
        }
    if pct <= 100:
        return {
            "percentage": pct,
            "status": "Sắp vượt mức",
            "color_key": "amber",
            "bg_key": "amber_bg",
        }
    return {
        "percentage": pct,
        "status": "Vượt hạn mức",
        "color_key": "expense",
        "bg_key": "expense_bg",
    }


def filter_transactions_by_query(transactions: list, query: str) -> list:
    q = (query or "").strip().lower()
    if not q:
        return list(transactions)

    def type_label(tx_type: str) -> str:
        return "thu nhập" if tx_type == "INCOME" else "chi tiêu"

    return [
        tx
        for tx in transactions
        if q in str(tx.get("Title", "")).lower()
        or q in str(tx.get("TransactionType", "")).lower()
        or q in type_label(str(tx.get("TransactionType", "")))
        or q in str(tx.get("Note", "")).lower()
    ]
