# =============================================================================
# screens/qr_scanner_screen.py — Admin QR code entry verification screen
# =============================================================================

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.metrics import dp
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel

import services.auth_service as auth
import services.qr_service as qr_svc
from database import db_manager
from components.custom_widgets import show_success_snackbar, show_error_snackbar

# Result colour themes
_THEME_SUCCESS   = ([0.06, 0.35, 0.12, 1], "✅", [0.12, 0.80, 0.35, 1])
_THEME_DUPLICATE = ([0.35, 0.28, 0.04, 1], "⚠️", [1.00, 0.75, 0.20, 1])
_THEME_INVALID   = ([0.35, 0.06, 0.10, 1], "⛔", [1.00, 0.35, 0.40, 1])


class QRScannerScreen(Screen):

    _scan_log: list = []   # recent check-in records (max 8)

    def on_enter(self):
        if not auth.is_admin():
            self.manager.current = "home"
            return
        self.clear_result()

    # ─── Verify Entry ─────────────────────────────────────────────────────────

    def verify_entry(self):
        reg_id_str = self.ids.reg_id_field.text.strip()
        if not reg_id_str:
            show_error_snackbar("Please enter a Registration ID.")
            return

        user = auth.get_current_user()
        admin_id = user.get("user_id", 0)

        self.ids.verify_btn.disabled = True
        self.ids.verify_btn.text = "Verifying…"

        Clock.schedule_once(
            lambda dt: self._do_verify(reg_id_str, admin_id), 0.1
        )

    def _do_verify(self, reg_id_str: str, admin_id: int):
        result = qr_svc.verify_by_registration_id(reg_id_str, admin_id)

        self.ids.verify_btn.disabled = False
        self.ids.verify_btn.text = "VERIFY & CHECK-IN"

        self._show_result(result)

        if result["success"]:
            self.ids.reg_id_field.text = ""
            self._add_to_log(result, reg_id_str)
            show_success_snackbar("✅ Check-in recorded!")
        else:
            show_error_snackbar(result["message"][:60])

    # ─── Result display ───────────────────────────────────────────────────────

    def _show_result(self, result: dict):
        status = result.get("status", "error")

        if status == "success":
            bg_color, icon, title_color = _THEME_SUCCESS
            title = "Check-in Successful!"
        elif status == "duplicate":
            bg_color, icon, title_color = _THEME_DUPLICATE
            title = "Already Checked In"
        else:
            bg_color, icon, title_color = _THEME_INVALID
            title = "Verification Failed"

        rc = self.ids.result_card
        rc.md_bg_color = bg_color
        rc.opacity = 0
        rc.height = dp(200)

        self.ids.result_status_icon.text = icon
        self.ids.result_title.text = title
        self.ids.result_title.text_color = title_color
        self.ids.result_name.text  = result.get("user_name", "")
        self.ids.result_event.text = result.get("event_title", "")
        self.ids.result_dept.text  = result.get("department", "")

        Animation(opacity=1, duration=0.3).start(rc)

    def clear_result(self):
        rc = self.ids.result_card
        rc.height  = dp(0)
        rc.opacity = 0
        self.ids.result_status_icon.text = ""
        self.ids.result_title.text = ""
        self.ids.result_name.text  = ""
        self.ids.result_event.text = ""
        self.ids.result_dept.text  = ""
        if hasattr(self, 'ids') and 'reg_id_field' in self.ids:
            self.ids.reg_id_field.text = ""

    # ─── Recent check-in log ──────────────────────────────────────────────────

    def _add_to_log(self, result: dict, reg_id: str):
        self._scan_log.insert(0, {
            "name":   result.get("user_name", ""),
            "event":  result.get("event_title", "")[:26],
            "reg_id": reg_id,
        })
        self._scan_log = self._scan_log[:8]
        self._render_log()

    def _render_log(self):
        container = self.ids.recent_container
        container.clear_widgets()

        header = self.ids.recent_header
        if self._scan_log:
            header.height  = dp(36)
            header.opacity = 1
            self.ids.recent_count.text = f"{len(self._scan_log)} scans"
        else:
            header.height  = dp(0)
            header.opacity = 0

        for entry in self._scan_log:
            row = MDCard(
                orientation="horizontal",
                md_bg_color=[0.15, 0.22, 0.15, 1],
                radius=[10, 10, 10, 10],
                elevation=0,
                size_hint_y=None,
                height=dp(52),
                padding=[dp(14), dp(8)],
                spacing=dp(10),
            )
            check_lbl = MDLabel(
                text="✅",
                font_size="20sp",
                size_hint_x=None,
                width=dp(28),
                valign="middle",
            )
            info = BoxLayout(orientation="vertical", spacing=dp(2))
            name_lbl = MDLabel(
                text=entry["name"],
                font_style="Subtitle2",
                bold=True,
                theme_text_color="Custom",
                text_color=[1, 1, 1, 0.9],
                size_hint_y=None,
                height=dp(20),
                shorten=True,
                shorten_from="right",
            )
            evt_lbl = MDLabel(
                text=f"#{entry['reg_id']}  •  {entry['event']}",
                font_style="Caption",
                theme_text_color="Custom",
                text_color=[0.6, 0.6, 0.6, 1],
                size_hint_y=None,
                height=dp(16),
                shorten=True,
                shorten_from="right",
            )
            info.add_widget(name_lbl)
            info.add_widget(evt_lbl)
            row.add_widget(check_lbl)
            row.add_widget(info)
            container.add_widget(row)

    # ─── Navigation ───────────────────────────────────────────────────────────

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "admin"
