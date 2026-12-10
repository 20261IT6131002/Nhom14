from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
IMAGES_DIR = ASSETS_DIR / "images"
SCHEMA_PATH = BASE_DIR / "services" / "schema.sql"
SESSION_FILE = BASE_DIR / ".session.json"

APP_TITLE = "BudgetBuddy — Quản lý Chi tiêu Cá nhân"
APP_VERSION = "1.0.0"
WINDOW_GEOMETRY = "1380x880"
MIN_WINDOW_SIZE = (1024, 640)
FONT_FAMILY = "Segoe UI"

COLORS = {
    "bg_main": "#f8fafc",
    "card_bg": "#ffffff",
    "border": "#e2e8f0",
    "border_focus": "#3b82f6",
    "text_main": "#0f172a",
    "text_muted": "#64748b",
    "text_dim": "#94a3b8",
    "primary": "#2563eb",
    "primary_hover": "#1d4ed8",
    "primary_light": "#eff6ff",
    "income": "#059669",
    "income_bg": "#ecfdf5",
    "expense": "#e11d48",
    "expense_bg": "#fff1f2",
    "amber": "#d97706",
    "amber_bg": "#fffbeb",
    "tag_bg": "#f1f5f9",
    "tag_leisure_bg": "#dfeafb",
}

NAV_ITEMS = [
    ("dashboard", "Tổng quan", "⊞"),
    ("transactions", "Giao dịch", "⇆"),
    ("budgets", "Ngân sách", "💳"),
    ("settings", "Cài đặt", "⚙"),
]

DB_SERVER = "localhost"
DB_NAME = "BudgetBuddyDB"
USE_WINDOWS_AUTH = True
DB_USER = "sa"
DB_PASSWORD = "your_password"
PREFERRED_DRIVERS = [
    "ODBC Driver 18 for SQL Server",
    "ODBC Driver 17 for SQL Server",
    "SQL Server Native Client 11.0",
    "SQL Server",
]
