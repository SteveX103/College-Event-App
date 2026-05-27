# =============================================================================
# services/qr_service.py — QR Code generation, verification, and check-in
# =============================================================================

import hashlib
import hmac
import json
import os
import io
import threading
from datetime import datetime

import config
from database import db_manager

# ─── Paths ────────────────────────────────────────────────────────────────────
QR_CODES_DIR = os.path.join(config.BASE_DIR, "assets", "qr_codes")
_SECRET_KEY = b"CEA_QR_HMAC_SECRET_2026_TIG"


# ─── Token utilities ──────────────────────────────────────────────────────────

def _generate_token(registration_id: int, user_id: int, event_id: int) -> str:
    """Generate a secure HMAC-SHA256 token for the registration."""
    payload = f"{registration_id}:{user_id}:{event_id}"
    return hmac.new(_SECRET_KEY, payload.encode("utf-8"), hashlib.sha256).hexdigest()


def _verify_token(token: str, registration_id: int, user_id: int, event_id: int) -> bool:
    """Constant-time comparison of provided vs expected token."""
    expected = _generate_token(registration_id, user_id, event_id)
    return hmac.compare_digest(expected, token)


# ─── QR Image Generation ──────────────────────────────────────────────────────

def _generate_qr_image(payload_str: str, registration_id: int) -> str:
    """
    Generate a styled QR PNG with the app's dark+orange theme.
    Returns the absolute path to the saved PNG.
    """
    import qrcode
    from PIL import Image, ImageDraw, ImageFont

    os.makedirs(QR_CODES_DIR, exist_ok=True)
    out_path = os.path.join(QR_CODES_DIR, f"{registration_id}.png")

    # ── Create QR matrix ────────────────────────────────────────────────────
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=2,
    )
    qr.add_data(payload_str)
    qr.make(fit=True)

    # ── Render with orange-on-dark theme ────────────────────────────────────
    qr_img = qr.make_image(fill_color="#FF6B00", back_color="#1A1A1A")
    qr_img = qr_img.convert("RGBA")

    # ── Add a white padding frame ────────────────────────────────────────────
    qr_w, qr_h = qr_img.size
    pad = 24
    canvas_w = qr_w + pad * 2
    canvas_h = qr_h + pad * 2 + 40   # extra space at bottom for label

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (255, 255, 255, 255))
    canvas.paste(qr_img, (pad, pad))

    # ── Add "Scan to Enter" label at bottom ─────────────────────────────────
    draw = ImageDraw.Draw(canvas)
    label = f"TIG Event Entry  •  Reg #{registration_id}"
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), label, font=font)
    text_w = bbox[2] - bbox[0]
    x_text = (canvas_w - text_w) // 2
    y_text = qr_h + pad + 8
    draw.text((x_text, y_text), label, fill="#FF6B00", font=font)

    canvas.save(out_path, "PNG")
    return out_path


# ─── Public API ───────────────────────────────────────────────────────────────

def generate_qr_for_registration(registration_id: int, user_id: int,
                                   event_id: int) -> tuple[bool, str]:
    """
    Generate token + QR image, store in DB.
    Returns (success, qr_image_path_or_error_message).
    Idempotent: returns existing path if already generated.
    """
    # Check if already generated
    existing = db_manager.get_qr_code_by_registration(registration_id)
    if existing and os.path.exists(existing["qr_image_path"]):
        return True, existing["qr_image_path"]

    try:
        token = _generate_token(registration_id, user_id, event_id)
        payload = json.dumps({
            "rid": registration_id,
            "uid": user_id,
            "eid": event_id,
            "tok": token,
        }, separators=(",", ":"))

        qr_path = _generate_qr_image(payload, registration_id)

        ok, msg = db_manager.create_qr_code(
            registration_id, user_id, event_id, token, qr_path
        )
        if ok:
            return True, qr_path
        return False, msg
    except Exception as e:
        return False, str(e)


def generate_qr_async(registration_id: int, user_id: int, event_id: int,
                       callback=None):
    """
    Generate QR in a background thread.
    callback(success: bool, qr_path: str) called when done.
    """
    def _run():
        ok, result = generate_qr_for_registration(registration_id, user_id, event_id)
        if callback:
            callback(ok, result)

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()


def verify_and_checkin(qr_data_str: str, admin_id: int) -> dict:
    """
    Parse QR payload, verify token, prevent duplicates, record check-in.

    Returns:
        {
          "success": bool,
          "status": "success" | "duplicate" | "invalid" | "error",
          "message": str,
          "user_name": str,
          "event_title": str,
          "department": str,
          "checked_in_at": str,   # on duplicate only
        }
    """
    try:
        payload = json.loads(qr_data_str)
        rid = payload.get("rid")
        uid = payload.get("uid")
        eid = payload.get("eid")
        tok = payload.get("tok")

        if not all([rid is not None, uid is not None, eid is not None, tok]):
            return _err("invalid", "⛔ Invalid QR code format.")

        # Verify HMAC token
        if not _verify_token(tok, rid, uid, eid):
            return _err("invalid", "⛔ QR code is invalid or has been tampered with.")

        # Confirm token exists in DB
        qr_rec = db_manager.get_qr_code_by_token(tok)
        if not qr_rec:
            return _err("invalid", "⛔ QR code not recognised. Please re-register.")

        # Duplicate check-in guard
        if db_manager.is_checked_in(rid):
            info = db_manager.get_checkin_info(rid) or {}
            checked_at = info.get("checked_in_at", "")[:16].replace("T", "  ")
            return {
                "success": False,
                "status": "duplicate",
                "message": f"⚠️ Already checked in at {checked_at}",
                "user_name": info.get("full_name", ""),
                "event_title": info.get("event_title", ""),
                "department": info.get("department", ""),
                "checked_in_at": checked_at,
            }

        # Perform check-in
        ok, msg = db_manager.create_check_in(qr_rec["id"], rid, uid, eid, admin_id)
        if ok:
            user = db_manager.get_user_by_id(uid) or {}
            event = db_manager.get_event_by_id(eid) or {}
            conn = db_manager.get_connection()
            reg_row = conn.execute(
                "SELECT department FROM registrations WHERE id=?", (rid,)
            ).fetchone()
            conn.close()
            dept = dict(reg_row).get("department", "") if reg_row else ""
            return {
                "success": True,
                "status": "success",
                "message": "✅ Check-in Successful!",
                "user_name": user.get("full_name", ""),
                "event_title": event.get("title", ""),
                "department": dept,
                "checked_in_at": "",
            }
        return _err("error", f"Check-in failed: {msg}")

    except json.JSONDecodeError:
        return _err("invalid", "⛔ Could not read QR data. Please try again.")
    except Exception as e:
        return _err("error", f"Unexpected error: {str(e)}")


def verify_by_registration_id(reg_id_str: str, admin_id: int) -> dict:
    """Manual entry fallback: verify by registration ID."""
    try:
        rid = int(reg_id_str.strip())
    except ValueError:
        return _err("invalid", "Please enter a valid Registration ID (numbers only).")

    qr_rec = db_manager.get_qr_code_by_registration(rid)
    if not qr_rec:
        return _err("invalid", f"No QR code found for Registration #{rid}. "
                               "Has the participant registered?")

    payload_str = json.dumps({
        "rid": rid,
        "uid": qr_rec["user_id"],
        "eid": qr_rec["event_id"],
        "tok": qr_rec["token"],
    }, separators=(",", ":"))
    return verify_and_checkin(payload_str, admin_id)


def decode_qr_from_image(image_path: str) -> tuple[bool, str]:
    """
    Decode QR code from an image file.
    Returns (success, decoded_string_or_error).
    Requires pyzbar or zxing; gracefully falls back if unavailable.
    """
    try:
        from pyzbar.pyzbar import decode as pyzbar_decode
        from PIL import Image
        img = Image.open(image_path)
        results = pyzbar_decode(img)
        if results:
            return True, results[0].data.decode("utf-8")
        return False, "No QR code detected in the image."
    except ImportError:
        return False, "QR image decoding not available (pyzbar not installed)."
    except Exception as e:
        return False, f"Could not read image: {str(e)}"


# ─── Internal helpers ─────────────────────────────────────────────────────────

def _err(status: str, message: str) -> dict:
    return {
        "success": False,
        "status": status,
        "message": message,
        "user_name": "",
        "event_title": "",
        "department": "",
        "checked_in_at": "",
    }
