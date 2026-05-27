# =============================================================================
# services/email_service.py — SMTP email confirmation sender
# Supports Gmail App Password (STARTTLS port 587) + SSL fallback (port 465)
#
# GMAIL SETUP:
#   1. Enable 2-Step Verification: myaccount.google.com/security
#   2. Create App Password:        myaccount.google.com/apppasswords
#   3. Paste the 16-char key into config.py SMTP_PASSWORD
#      (spaces are OK — we strip them automatically)
# =============================================================================

import os
import smtplib
import threading
import logging
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.base import MIMEBase
from email import encoders

import config

logger = logging.getLogger(__name__)

# Local email log (written when SMTP fails so no receipt is ever lost)
_EMAIL_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "..", "email_log.txt")


# ─── HTML template ────────────────────────────────────────────────────────────

def _build_html_body(user_name: str, event: dict, qr_image_path: str = None) -> str:
    from utils.helpers import format_event_date, format_deadline
    badge_section = ""
    if qr_image_path and os.path.exists(qr_image_path):
        badge_section = """
        <div style="text-align:center;margin-top:24px;">
          <p style="color:#B3B3B3;font-size:13px;margin-bottom:12px;">Your QR Entry Ticket — show this at the gate:</p>
          <img src="cid:qr_code_image" alt="QR Code" width="180" height="180"
               style="border:8px solid #fff;border-radius:12px;display:block;margin:0 auto;" />
          <p style="color:#B3B3B3;font-size:12px;margin-top:10px;">Scan this QR code for event entry</p>
        </div>
        """
    return f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{ font-family: Arial, sans-serif; background:#121212; color:#fff; margin:0; padding:0; }}
    .container {{ max-width:600px; margin:0 auto; background:#1E1E1E; border-radius:12px; overflow:hidden; }}
    .header {{ background:linear-gradient(135deg,#FF6B00,#FF8C00); padding:30px 40px; text-align:center; }}
    .header h1 {{ margin:0; font-size:26px; color:#fff; }}
    .header p {{ margin:8px 0 0; color:rgba(255,255,255,.85); font-size:14px; }}
    .body {{ padding:36px 40px; }}
    .greeting {{ font-size:18px; margin-bottom:20px; }}
    .event-card {{ background:#252525; border-left:4px solid #FF6B00; border-radius:8px; padding:20px 24px; margin:20px 0; }}
    .event-card h2 {{ color:#FF6B00; margin:0 0 14px; font-size:20px; }}
    .detail {{ display:flex; align-items:flex-start; margin-bottom:10px; }}
    .label {{ color:#B3B3B3; min-width:100px; font-size:13px; text-transform:uppercase; letter-spacing:.5px; }}
    .value {{ color:#fff; font-size:14px; }}
    .badge {{ display:inline-block; background:#FF6B00; color:#fff; padding:8px 18px; border-radius:20px; font-size:13px; font-weight:bold; margin-top:20px; }}
    .footer {{ background:#121212; padding:20px 40px; text-align:center; color:#666; font-size:12px; }}
    .logo {{ font-size:20px; font-weight:bold; color:#FF6B00; margin-bottom:4px; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>🎉 Registration Confirmed!</h1>
      <p>Techno India Group — College Event App</p>
    </div>
    <div class="body">
      <p class="greeting">Hi <strong>{user_name}</strong>,</p>
      <p>Your registration has been confirmed. We're excited to have you join us!</p>
      <div class="event-card">
        <h2>{event.get('title', '')}</h2>
        <div class="detail">
          <span class="label">📅 Date</span>
          <span class="value">&nbsp; {format_event_date(event.get('date_time', ''))}</span>
        </div>
        <div class="detail">
          <span class="label">📍 Venue</span>
          <span class="value">&nbsp; {event.get('venue', '')}</span>
        </div>
        <div class="detail">
          <span class="label">👤 Organizer</span>
          <span class="value">&nbsp; {event.get('organizer', '')}</span>
        </div>
        <div class="detail">
          <span class="label">⏰ Deadline</span>
          <span class="value">&nbsp; {format_deadline(event.get('deadline', ''))}</span>
        </div>
        <span class="badge">✅ Registration Confirmed</span>
      </div>
      <p>Please carry your college ID card to the event.</p>
      {badge_section}
      <p style="color:#B3B3B3;font-size:13px;">See you there! 🚀</p>
    </div>
    <div class="footer">
      <div class="logo">Techno India Group</div>
      <p>This is an automated email. Please do not reply.</p>
      <p>© 2026 Techno India Group. All rights reserved.</p>
    </div>
  </div>
</body>
</html>
"""


def _build_message(to_email: str, user_name: str, event: dict,
                   qr_image_path: str = None) -> MIMEMultipart:
    msg = MIMEMultipart("related")
    msg["Subject"] = f"✅ Registration Confirmed: {event.get('title', 'Event')}"
    msg["From"] = f"{config.SMTP_FROM_NAME} <{config.SMTP_USER}>"
    msg["To"] = to_email

    alt = MIMEMultipart("alternative")
    plain = (
        f"Hi {user_name},\n\n"
        f"Your registration for '{event.get('title', '')}' is confirmed!\n\n"
        f"Date: {event.get('date_time', '')}\n"
        f"Venue: {event.get('venue', '')}\n"
        f"Organizer: {event.get('organizer', '')}\n\n"
        f"Please carry your college ID card.\nSee you there!\n\n"
        f"— Techno India Group"
    )
    alt.attach(MIMEText(plain, "plain", "utf-8"))
    alt.attach(MIMEText(_build_html_body(user_name, event, qr_image_path), "html", "utf-8"))
    msg.attach(alt)

    # Attach QR image as inline part
    if qr_image_path and os.path.exists(qr_image_path):
        try:
            with open(qr_image_path, "rb") as qr_file:
                qr_data = qr_file.read()
            qr_part = MIMEImage(qr_data, _subtype="png")
            qr_part.add_header("Content-ID", "<qr_code_image>")
            qr_part.add_header(
                "Content-Disposition", "inline",
                filename=f"TIG_QR_Ticket.png"
            )
            msg.attach(qr_part)
        except Exception as e:
            logger.warning(f"Could not attach QR image: {e}")

    return msg


# ─── Local log (fallback receipt) ─────────────────────────────────────────────

def _log_email(to_email: str, user_name: str, event: dict,
               success: bool, errors: list = None):
    """Write a local receipt so registrations are never silently lost."""
    try:
        log_path = os.path.normpath(_EMAIL_LOG)
        with open(log_path, "a", encoding="utf-8") as f:
            status = "SENT" if success else "FAILED"
            f.write(
                f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {status}\n"
                f"  To      : {to_email}\n"
                f"  Name    : {user_name}\n"
                f"  Event   : {event.get('title', '')}\n"
                f"  Date    : {event.get('date_time', '')}\n"
            )
            if errors:
                f.write(f"  Errors  : {' | '.join(str(e) for e in errors)}\n")
    except Exception:
        pass   # Never crash the app over logging


def _friendly_error(raw: str) -> str:
    """Convert raw SMTP error to user-friendly hint."""
    raw_lower = raw.lower()
    if "535" in raw or "badcredentials" in raw_lower or "username and password" in raw_lower:
        return (
            "Email not sent — Gmail rejected the credentials.\n"
            "Fix: Open config.py → regenerate App Password at\n"
            "myaccount.google.com/apppasswords and update SMTP_PASSWORD."
        )
    if "534" in raw or "less secure" in raw_lower:
        return (
            "Email not sent — Enable 2-Step Verification and use an App Password.\n"
            "Guide: myaccount.google.com/apppasswords"
        )
    if "timeout" in raw_lower or "timed out" in raw_lower:
        return "Email not sent — SMTP connection timed out. Check your internet."
    if "getaddrinfo" in raw_lower or "network" in raw_lower:
        return "Email not sent — No internet connection."
    return f"Email not sent — {raw[:120]}"


# ─── Public API ───────────────────────────────────────────────────────────────

def send_confirmation_email(to_email: str, user_name: str, event: dict,
                             qr_image_path: str = None, callback=None):
    """
    Send registration confirmation email with optional QR code attachment.
    callback(success: bool, message: str) called when done.
    """
    if not config.SMTP_ENABLED:
        logger.info("Email: SMTP disabled in config.py — skipping.")
        _log_email(to_email, user_name, event, success=False,
                   errors=["SMTP_ENABLED=False"])
        if callback:
            callback(False, "Email disabled. Set SMTP_ENABLED=True in config.py.")
        return

    if not config.SMTP_USER or not config.SMTP_PASSWORD:
        if callback:
            callback(False, "Email not configured. Add SMTP credentials to config.py.")
        return

    def _send():
        # Gmail App Passwords are shown WITH spaces ("abcd efgh ijkl mnop")
        # but smtplib.login() needs them WITHOUT spaces → strip here.
        smtp_user = config.SMTP_USER.strip()
        smtp_pass = config.SMTP_PASSWORD.replace(" ", "").strip()

        msg = _build_message(to_email, user_name, event, qr_image_path)
        errors = []

        # ── Attempt 1: STARTTLS on port 587 ────────────────────────────────
        try:
            with smtplib.SMTP(config.SMTP_HOST, 587, timeout=20) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(smtp_user, smtp_pass)
                server.sendmail(smtp_user, to_email, msg.as_string())
            logger.info(f"Email sent via STARTTLS to {to_email}")
            _log_email(to_email, user_name, event, success=True)
            if callback:
                callback(True, f"Confirmation email sent to {to_email}")
            return
        except Exception as e:
            errors.append(str(e))
            logger.warning(f"Email STARTTLS failed: {e}")

        # ── Attempt 2: SSL on port 465 ──────────────────────────────────────
        try:
            with smtplib.SMTP_SSL(config.SMTP_HOST, 465, timeout=20) as server:
                server.ehlo()
                server.login(smtp_user, smtp_pass)
                server.sendmail(smtp_user, to_email, msg.as_string())
            logger.info(f"Email sent via SSL to {to_email}")
            _log_email(to_email, user_name, event, success=True)
            if callback:
                callback(True, f"Confirmation email sent to {to_email}")
            return
        except Exception as e:
            errors.append(str(e))
            logger.warning(f"Email SSL failed: {e}")

        # ── Both failed — write local receipt so the record isn't lost ──────
        _log_email(to_email, user_name, event, success=False, errors=errors)
        logger.error(f"Email failed for {to_email}: {' | '.join(errors)}")
        if callback:
            callback(False, _friendly_error(errors[0]))

    thread = threading.Thread(target=_send, daemon=True)
    thread.start()
