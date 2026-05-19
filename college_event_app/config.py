# =============================================================================
# config.py — App-wide configuration constants
# =============================================================================

import os

# App Info
APP_NAME = "College Event App"
APP_VERSION = "1.0.0"
ORG_NAME = "Techno India Group"

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets", "images")
DB_PATH = os.path.join(BASE_DIR, "college_events.db")

# Theme
DARK_BG = "#121212"
SURFACE_COLOR = "#1E1E1E"
CARD_COLOR = "#252525"
ACCENT_ORANGE = "#FF6B00"
ACCENT_ORANGE_LIGHT = "#FF8C00"
TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#B3B3B3"
ERROR_COLOR = "#CF6679"
SUCCESS_COLOR = "#4CAF50"
DIVIDER_COLOR = "#2E2E2E"

# Admin credentials (change before production!)
ADMIN_EMAIL = "admin@technoindiagroup.in"
ADMIN_PASSWORD = "Admin@1234"

# ─── Email / SMTP Configuration ───────────────────────────────────────────────
# Gmail App Password setup (takes ~2 minutes):
#   1. Go to: https://myaccount.google.com/security
#   2. Enable "2-Step Verification" (required for App Passwords)
#   3. Go to: https://myaccount.google.com/apppasswords
#   4. Select app: "Mail"  |  Select device: "Windows Computer"
#   5. Click "Generate" → copy the 16-character password shown
#   6. Paste it below (with or without spaces — we strip them automatically)
#
# ERROR 535 "Username and Password not accepted"?
#   → The App Password below has expired or was revoked.
#   → Follow steps 3-6 above to generate a FRESH App Password.
#   → Make sure the Gmail account at SMTP_USER matches where you created it.
#
SMTP_ENABLED = True
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = "ppratyushbbiswas2003@gmail.com"   # ← The Gmail address that OWNS the App Password
SMTP_PASSWORD = "pujmpodremwyfipb"      # ← Replace with your fresh App Password
SMTP_FROM_NAME = "Techno India Group Events"

# Option 2: SendGrid (comment out Gmail block and uncomment below)
# SENDGRID_API_KEY = "SG.your_sendgrid_api_key"
# SENDGRID_FROM = "noreply@technoindiagroup.in"

# Session key names
SESSION_USER_ID = "user_id"
SESSION_USER_NAME = "user_name"
SESSION_USER_EMAIL = "user_email"
SESSION_IS_ADMIN = "is_admin"
