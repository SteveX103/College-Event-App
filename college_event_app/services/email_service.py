# =============================================================================
# services/email_service.py — SMTP email confirmation sender
# =============================================================================

import smtplib
import threading
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import config


def _build_html_body(user_name: str, event: dict) -> str:
    from utils.helpers import format_event_date, format_deadline
    return f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{ font-family: Arial, sans-serif; background: #121212; color: #ffffff; margin: 0; padding: 0; }}
    .container {{ max-width: 600px; margin: 0 auto; background: #1E1E1E; border-radius: 12px; overflow: hidden; }}
    .header {{ background: #FF6B00; padding: 30px 40px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 24px; color: #fff; }}
    .header p {{ margin: 6px 0 0; color: rgba(255,255,255,0.85); font-size: 14px; }}
    .body {{ padding: 36px 40px; }}
    .greeting {{ font-size: 18px; margin-bottom: 20px; }}
    .event-card {{ background: #252525; border-left: 4px solid #FF6B00; border-radius: 8px; padding: 20px 24px; margin: 20px 0; }}
    .event-card h2 {{ color: #FF6B00; margin: 0 0 14px; font-size: 20px; }}
    .detail {{ display: flex; align-items: flex-start; margin-bottom: 10px; }}
    .label {{ color: #B3B3B3; min-width: 90px; font-size: 13px; text-transform: uppercase; letter-spacing: 0.5px; }}
    .value {{ color: #fff; font-size: 14px; }}
    .badge {{ display: inline-block; background: #FF6B00; color: #fff; padding: 6px 14px; border-radius: 20px; font-size: 13px; font-weight: bold; margin-top: 20px; }}
    .footer {{ background: #121212; padding: 20px 40px; text-align: center; color: #666; font-size: 12px; }}
    .logo {{ font-size: 20px; font-weight: bold; color: #FF6B00; margin-bottom: 4px; }}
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
        <span class="badge">✅ Confirmed</span>
      </div>

      <p>Please carry your college ID card to the event. For any queries, contact the organizer.</p>
      <p style="color: #B3B3B3; font-size: 13px;">See you there! 🚀</p>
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


def send_confirmation_email(to_email: str, user_name: str, event: dict,
                             callback=None):
    """
    Send registration confirmation email asynchronously.
    callback(success: bool, message: str) called when done.
    """
    if not config.SMTP_ENABLED:
        if callback:
            callback(False, "Email sending is disabled. Configure SMTP in config.py.")
        return

    def _send():
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"Registration Confirmed: {event.get('title', 'Event')}"
            msg["From"] = f"{config.SMTP_FROM_NAME} <{config.SMTP_USER}>"
            msg["To"] = to_email

            plain_text = (
                f"Hi {user_name},\n\n"
                f"Your registration for '{event.get('title', '')}' is confirmed!\n\n"
                f"Date: {event.get('date_time', '')}\n"
                f"Venue: {event.get('venue', '')}\n"
                f"Organizer: {event.get('organizer', '')}\n\n"
                f"See you there!\n\nTechno India Group"
            )
            msg.attach(MIMEText(plain_text, "plain"))
            msg.attach(MIMEText(_build_html_body(user_name, event), "html"))

            with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=15) as server:
                server.ehlo()
                server.starttls()
                server.login(config.SMTP_USER, config.SMTP_PASSWORD)
                server.sendmail(config.SMTP_USER, to_email, msg.as_string())

            if callback:
                callback(True, f"Confirmation email sent to {to_email}")
        except Exception as e:
            if callback:
                callback(False, f"Email failed: {str(e)}")

    thread = threading.Thread(target=_send, daemon=True)
    thread.start()
