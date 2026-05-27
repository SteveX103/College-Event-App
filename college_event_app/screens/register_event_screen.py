# =============================================================================
# screens/register_event_screen.py — Event registration form screen
# =============================================================================

import os
from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.lang import Builder
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton, MDRaisedButton

import services.event_service as event_svc
import services.auth_service as auth
import services.email_service as email_svc
import services.qr_service as qr_svc
from database import db_manager
from utils.helpers import format_event_date
from utils.validators import validate_not_empty
from components.custom_widgets import show_success_snackbar, show_error_snackbar


DEPARTMENTS = [
    "Computer Science & Engineering",
    "Information Technology",
    "Electronics & Communication",
    "Electrical Engineering",
    "Mechanical Engineering",
    "Civil Engineering",
    "Biotechnology",
    "MBA / Management",
    "MCA / Computer Applications",
    "Other",
]


class RegisterEventScreen(Screen):

    _current_event: dict = None
    _dept_menu: MDDropdownMenu = None
    _confirm_dialog: MDDialog = None
    _qr_dialog: MDDialog = None

    def load_event(self, event: dict):
        self._current_event = event
        Clock.schedule_once(lambda dt: self._populate(), 0.05)

    def _populate(self):
        ev = self._current_event
        user = auth.get_current_user()

        self.ids.event_name_label.text = ev.get("title", "")
        self.ids.event_date_label.text = format_event_date(ev.get("date_time", ""))

        if user:
            self.ids.reg_name.text  = user.get("full_name", "")
            self.ids.reg_email.text = user.get("email", "")
            self.ids.reg_phone.text = user.get("phone", "")

        self.ids.dept_field.text = ""
        self._set_error("")

    def open_dept_menu(self):
        items = [
            {
                "text": dept,
                "viewclass": "OneLineListItem",
                "on_release": lambda d=dept: self._select_dept(d),
            }
            for dept in DEPARTMENTS
        ]
        self._dept_menu = MDDropdownMenu(
            caller=self.ids.dept_field,
            items=items,
            width_mult=4,
            max_height=280,
            background_color=[0.145, 0.145, 0.145, 1],
        )
        self._dept_menu.open()

    def _select_dept(self, dept: str):
        self.ids.dept_field.text = dept
        if self._dept_menu:
            self._dept_menu.dismiss()
        self.ids.dept_field.focus = False

    def submit_registration(self):
        name  = self.ids.reg_name.text.strip()
        email = self.ids.reg_email.text.strip()
        phone = self.ids.reg_phone.text.strip()
        dept  = self.ids.dept_field.text.strip()
        self._set_error("")

        for val, label in [(name, "Full Name"), (email, "Email"),
                           (phone, "Phone"), (dept, "Department")]:
            ok, msg = validate_not_empty(val, label)
            if not ok:
                self._set_error(msg)
                return

        self._show_confirm_dialog(name, email, dept)

    def _show_confirm_dialog(self, name, email, dept):
        ev = self._current_event
        if self._confirm_dialog:
            self._confirm_dialog.dismiss()

        self._confirm_dialog = MDDialog(
            title="Confirm Registration",
            text=(
                f"[b]{ev.get('title', '')}[/b]\n\n"
                f"Name: {name}\n"
                f"Email: {email}\n"
                f"Department: {dept}\n\n"
                "Submit your registration?"
            ),
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=[0.7, 0.7, 0.7, 1],
                    on_release=lambda x: self._confirm_dialog.dismiss(),
                ),
                MDRaisedButton(
                    text="CONFIRM",
                    md_bg_color=[1, 0.42, 0, 1],
                    on_release=lambda x: self._do_register(),
                ),
            ],
        )
        self._confirm_dialog.open()

    def _do_register(self):
        if self._confirm_dialog:
            self._confirm_dialog.dismiss()
        user = auth.get_current_user()
        ev   = self._current_event
        self.ids.reg_spinner.active  = True
        self.ids.submit_btn.disabled = True
        Clock.schedule_once(lambda dt: self._perform_registration(user, ev), 0.1)

    def _perform_registration(self, user, ev):
        dept = self.ids.dept_field.text.strip()
        success, message = event_svc.register_for_event(user["user_id"], ev["id"], dept)

        self.ids.reg_spinner.active  = False
        self.ids.submit_btn.disabled = False

        if success:
            show_success_snackbar("🎉 Registered successfully!")

            # Get registration ID
            reg    = db_manager.get_registration_by_user_event(user["user_id"], ev["id"])
            reg_id = reg["id"] if reg else None

            if reg_id:
                # Generate QR asynchronously, then show dialog + send email
                qr_svc.generate_qr_async(
                    reg_id, user["user_id"], ev["id"],
                    callback=lambda ok, result: self._on_qr_ready(
                        ok, result, user, ev, reg_id
                    ),
                )
            else:
                email_svc.send_confirmation_email(
                    user.get("email", ""), user.get("full_name", ""), ev,
                    callback=self._email_callback,
                )
                self._show_success_state()
        else:
            show_error_snackbar(message)
            self._set_error(message)

    def _on_qr_ready(self, ok: bool, qr_path: str, user: dict, ev: dict, reg_id: int):
        """Called from background thread → schedule on main thread."""
        Clock.schedule_once(
            lambda dt: self._handle_qr_result(ok, qr_path, user, ev, reg_id), 0
        )

    def _handle_qr_result(self, ok: bool, qr_path: str, user: dict, ev: dict, reg_id: int):
        """Send email with QR attachment, then show QR dialog."""
        email_svc.send_confirmation_email(
            user.get("email", ""), user.get("full_name", ""), ev,
            qr_image_path=qr_path if ok else None,
            callback=self._email_callback,
        )
        if ok:
            self._show_qr_dialog(qr_path, ev.get("title", ""), reg_id)
        else:
            self._show_success_state()

    def _show_qr_dialog(self, qr_path: str, event_title: str, reg_id: int):
        """Display generated QR code in a popup dialog."""
        safe_path = qr_path.replace("\\", "/") if qr_path else ""
        short_title = event_title[:28]

        content = Builder.load_string(f"""
MDBoxLayout:
    orientation: "vertical"
    spacing: "12dp"
    size_hint_y: None
    height: self.minimum_height
    padding: ["8dp", "8dp"]

    MDLabel:
        text: "Your Event QR Ticket"
        halign: "center"
        font_style: "Subtitle1"
        bold: True
        theme_text_color: "Custom"
        text_color: 1, 0.42, 0, 1
        size_hint_y: None
        height: "24dp"

    MDLabel:
        text: "Show this QR code at the event entry gate"
        halign: "center"
        font_style: "Caption"
        theme_text_color: "Custom"
        text_color: 0.6, 0.6, 0.6, 1
        size_hint_y: None
        height: "18dp"

    MDCard:
        md_bg_color: 1, 1, 1, 1
        radius: [12, 12, 12, 12]
        elevation: 0
        size_hint: None, None
        size: "200dp", "200dp"
        pos_hint: {{"center_x": 0.5}}
        padding: "8dp"

        Image:
            source: "{safe_path}"
            fit_mode: "contain"

    MDLabel:
        text: "Reg #{reg_id}  ·  {short_title}"
        halign: "center"
        font_style: "Caption"
        theme_text_color: "Custom"
        text_color: 0.55, 0.55, 0.55, 1
        size_hint_y: None
        height: "18dp"

    MDLabel:
        text: "QR also sent to your email 📧"
        halign: "center"
        font_style: "Caption"
        theme_text_color: "Custom"
        text_color: 0.4, 0.7, 0.4, 1
        size_hint_y: None
        height: "18dp"
""")

        if self._qr_dialog:
            self._qr_dialog.dismiss()

        self._qr_dialog = MDDialog(
            title="🎫 Registration Complete!",
            type="custom",
            content_cls=content,
            buttons=[
                MDRaisedButton(
                    text="DONE",
                    md_bg_color=[1, 0.42, 0, 1],
                    on_release=lambda x: self._dismiss_qr_and_navigate(),
                ),
            ],
        )
        self._qr_dialog.open()

    def _dismiss_qr_and_navigate(self):
        if self._qr_dialog:
            self._qr_dialog.dismiss()
        self._go_back_to_detail(None)

    def _show_success_state(self):
        Clock.schedule_once(self._go_back_to_detail, 1.5)

    def _go_back_to_detail(self, dt):
        detail_screen = self.manager.get_screen("event_detail")
        detail_screen.load_event(self._current_event["id"])
        self.manager.transition.direction = "right"
        self.manager.current = "event_detail"

    def _email_callback(self, success: bool, message: str):
        if success:
            Clock.schedule_once(
                lambda dt: show_success_snackbar("Confirmation email sent! 📧"), 0
            )

    def _set_error(self, text: str):
        lbl = self.ids.reg_error
        lbl.text = text
        if text:
            lbl.opacity = 0
            Animation(opacity=1, duration=0.3).start(lbl)
        else:
            lbl.opacity = 0

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "event_detail"
