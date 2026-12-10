import hashlib
import hmac
import json
import re
import secrets
import config


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000,
    ).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    if not stored_hash or "$" not in stored_hash:
        return False
    salt, expected_digest = stored_hash.split("$", 1)
    actual_digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000,
    ).hex()
    return hmac.compare_digest(actual_digest, expected_digest)


def generate_session_token() -> str:
    return secrets.token_hex(32)


def save_session_token(token: str) -> None:
    with open(config.SESSION_FILE, "w", encoding="utf-8") as f:
        json.dump({"token": token}, f)


def load_session_token() -> str:
    try:
        if not config.SESSION_FILE.exists():
            return ""
        with open(config.SESSION_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return str(data.get("token", "")).strip()
    except Exception:
        return ""


def clear_session_token() -> None:
    try:
        if config.SESSION_FILE.exists():
            config.SESSION_FILE.unlink()
    except Exception:
        pass


def get_user_initials(full_name: str, email: str = "") -> str:
    parts = [p for p in (full_name or "").strip().split() if p]
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    if len(parts) == 1:
        return parts[0][:2].upper()
    local_part = (email or "").strip().split("@")[0]
    if local_part:
        return local_part[:2].upper()
    return "U"


def validate_full_name(full_name: str) -> str:
    if not (full_name or "").strip():
        return "Vui lòng nhập họ và tên."
    return ""


def validate_email(email: str) -> str:
    clean_email = (email or "").strip()
    if not clean_email or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", clean_email):
        return "Vui lòng nhập địa chỉ email hợp lệ."
    return ""


def validate_password(password: str) -> str:
    if not password or len(password) < 6:
        return "Mật khẩu phải có ít nhất 6 ký tự."
    return ""


def validate_confirm_password(password: str, confirm_password: str) -> str:
    if not confirm_password:
        return "Vui lòng xác nhận mật khẩu."
    if password != confirm_password:
        return "Mật khẩu xác nhận không khớp."
    return ""


def validate_register_input(
    full_name: str,
    email: str,
    password: str,
    confirm_password: str,
) -> tuple:
    for err in (
        validate_full_name(full_name),
        validate_email(email),
        validate_password(password),
        validate_confirm_password(password, confirm_password),
    ):
        if err:
            return False, err
    return True, ""
