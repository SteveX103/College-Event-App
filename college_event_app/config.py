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
# Option 1: Gmail SMTP  (use a Gmail App Password, NOT your regular password)
#   Generate one at: https://myaccount.google.com/apppasswords
SMTP_ENABLED = False          # Set True once credentials are configured
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = "your_email@gmail.com"       # ← Replace with your Gmail
SMTP_PASSWORD = "your_app_password_here" # ← Replace with App Password
SMTP_FROM_NAME = "Techno India Group Events"

# Option 2: SendGrid (comment out Gmail block and uncomment below)
# SENDGRID_API_KEY = "SG.your_sendgrid_api_key"
# SENDGRID_FROM = "noreply@technoindiagroup.in"

# Session key names
SESSION_USER_ID = "user_id"
SESSION_USER_NAME = "user_name"
SESSION_USER_EMAIL = "user_email"
SESSION_IS_ADMIN = "is_admin"
