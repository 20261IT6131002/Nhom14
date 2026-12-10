from services.auth_service import (
    clear_session_token,
    generate_session_token,
    load_session_token,
    save_session_token,
    validate_register_input,
)


class AuthController:
    def __init__(self, data_service):
        self.data_service = data_service

    def login(self, email: str, password: str, remember_me: bool = False) -> tuple:
        clean_email = (email or "").strip()
        if not clean_email or not password:
            return False, "Vui lòng nhập email và mật khẩu."
        try:
            ok, result = self.data_service.authenticate_user(clean_email, password)
        except Exception as exc:
            return False, f"Đăng nhập thất bại: {exc}"

        if not ok:
            return False, result

        if remember_me:
            token = generate_session_token()
            try:
                self.data_service.save_user_session(result["UserID"], token)
                save_session_token(token)
            except Exception:
                pass
        else:
            try:
                self.data_service.clear_user_session(result["UserID"])
            except Exception:
                pass
            clear_session_token()

        return True, result

    def restore_session(self):
        token = load_session_token()
        if not token:
            return None
        try:
            user = self.data_service.get_user_by_session_token(token)
        except Exception:
            clear_session_token()
            return None
        if user is None:
            clear_session_token()
        return user

    def register(
        self,
        full_name: str,
        email: str,
        password: str,
        confirm_password: str,
    ) -> tuple:
        ok, error_msg = validate_register_input(
            full_name, email, password, confirm_password
        )
        if not ok:
            return False, error_msg
        try:
            return self.data_service.register_user(full_name, email, password)
        except Exception as exc:
            return False, f"Đăng ký thất bại: {exc}"
