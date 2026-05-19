# =============================================================================
# services/auth_service.py — Authentication & session management
# =============================================================================

from database import db_manager

# In-memory session (single user at a time on mobile)
_session: dict = {}


def signup(full_name: str, email: str, phone: str,
           password: str, confirm_password: str) -> tuple[bool, str]:
    """Validate inputs and create a new user account."""
    from utils.validators import (
        validate_full_name, validate_email, validate_phone, validate_password
    )

    ok, msg = validate_full_name(full_name)
    if not ok:
        return False, msg

    ok, msg = validate_email(email)
    if not ok:
        return False, msg

    ok, msg = validate_phone(phone)
    if not ok:
        return False, msg

    ok, msg = validate_password(password)
    if not ok:
        return False, msg

    if password != confirm_password:
        return False, "Passwords do not match."

    return db_manager.create_user(full_name, email, phone, password)


def login(email: str, password: str) -> tuple[bool, str]:
    """Authenticate user and store session. Returns (success, message)."""
    email = email.strip().lower()
    user = db_manager.authenticate_user(email, password)
    if not user:
        return False, "Invalid email or password."

    _session.clear()
    _session["user_id"] = user["id"]
    _session["full_name"] = user["full_name"]
    _session["email"] = user["email"]
    _session["phone"] = user["phone"]
    _session["is_admin"] = bool(user["is_admin"])
    return True, "Login successful!"


def logout():
    """Clear the current session."""
    _session.clear()


def get_current_user() -> dict:
    """Return current session dict (empty if not logged in)."""
    return dict(_session)


def is_logged_in() -> bool:
    return "user_id" in _session


def is_admin() -> bool:
    return _session.get("is_admin", False)


def refresh_session():
    """Reload user data from DB into session (after profile update)."""
    uid = _session.get("user_id")
    if uid:
        user = db_manager.get_user_by_id(uid)
        if user:
            _session["full_name"] = user["full_name"]
            _session["email"] = user["email"]
            _session["phone"] = user["phone"]
