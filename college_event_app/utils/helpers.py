# =============================================================================
# utils/helpers.py — Date formatting and miscellaneous utilities
# =============================================================================

import os
from datetime import datetime
from config import ASSETS_DIR


def format_event_date(dt_str: str) -> str:
    """Convert ISO date string to friendly format: 'June 14, 2026 • 10:00 AM'"""
    try:
        dt = datetime.fromisoformat(dt_str)
        return dt.strftime("%B %d, %Y  •  %I:%M %p")
    except Exception:
        return dt_str


def format_deadline(dt_str: str) -> str:
    """Format deadline with urgency label."""
    try:
        dt = datetime.fromisoformat(dt_str)
        now = datetime.now()
        delta = dt - now
        formatted = dt.strftime("%b %d, %Y")
        if delta.days < 0:
            return f"Closed  ({formatted})"
        elif delta.days == 0:
            return f"Today!  ({formatted})"
        elif delta.days <= 3:
            return f"Only {delta.days} day(s) left  ({formatted})"
        else:
            return f"Register by {formatted}"
    except Exception:
        return dt_str


def format_registered_at(dt_str: str) -> str:
    """Short registration timestamp format."""
    try:
        dt = datetime.fromisoformat(dt_str)
        return dt.strftime("Registered on %b %d, %Y")
    except Exception:
        return dt_str


def get_initials(full_name: str) -> str:
    """Return uppercase initials from a full name (max 2 chars)."""
    parts = full_name.strip().split()
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][0].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def banner_path(filename: str) -> str:
    """Resolve a banner filename to its full path."""
    path = os.path.join(ASSETS_DIR, filename)
    return path if os.path.exists(path) else ""


def is_registration_open(deadline_str: str) -> bool:
    """Return True if registration deadline has not passed."""
    try:
        dt = datetime.fromisoformat(deadline_str)
        return datetime.now() < dt
    except Exception:
        return True


def short_description(text: str, max_len: int = 100) -> str:
    """Truncate long descriptions for card previews."""
    text = text.strip()
    if len(text) <= max_len:
        return text
    return text[:max_len].rstrip() + "…"
