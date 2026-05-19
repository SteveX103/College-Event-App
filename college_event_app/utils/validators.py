# =============================================================================
# utils/validators.py — Input validation helpers
# =============================================================================

import re


def validate_email(email: str) -> tuple[bool, str]:
    """Returns (is_valid, error_message)."""
    email = email.strip()
    if not email:
        return False, "Email is required."
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, email):
        return False, "Please enter a valid email address."
    return True, ""


def validate_phone(phone: str) -> tuple[bool, str]:
    """Returns (is_valid, error_message). Accepts 10-digit Indian numbers."""
    phone = phone.strip().replace(" ", "").replace("-", "")
    if not phone:
        return False, "Phone number is required."
    if not phone.isdigit():
        return False, "Phone number must contain only digits."
    if len(phone) != 10:
        return False, "Phone number must be 10 digits."
    return True, ""


def validate_password(password: str) -> tuple[bool, str]:
    """Returns (is_valid, error_message). Min 8 chars, 1 upper, 1 digit."""
    if not password:
        return False, "Password is required."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter."
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit."
    return True, ""


def validate_full_name(name: str) -> tuple[bool, str]:
    name = name.strip()
    if not name:
        return False, "Full name is required."
    if len(name) < 3:
        return False, "Name must be at least 3 characters."
    if not all(c.isalpha() or c.isspace() for c in name):
        return False, "Name must contain only letters and spaces."
    return True, ""


def validate_not_empty(value: str, field_name: str = "Field") -> tuple[bool, str]:
    if not value or not value.strip():
        return False, f"{field_name} is required."
    return True, ""


def password_strength_label(password: str) -> tuple[str, str]:
    """Returns (label, color_hex) for password strength indicator."""
    score = 0
    if len(password) >= 8:
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        score += 1

    if score <= 1:
        return "Weak", "#CF6679"
    elif score == 2:
        return "Fair", "#FFA726"
    elif score == 3:
        return "Good", "#FFEE58"
    else:
        return "Strong", "#66BB6A"
