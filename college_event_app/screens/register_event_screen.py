# =============================================================================
# screens/register_event_screen.py — Event registration form screen
# =============================================================================

from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from kivy.animation import Animation
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton, MDRaisedButton

import services.event_service as event_svc
import services.auth_service as auth
import services.email_service as email_svc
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

    def load_event(self, event: dict):
        self._current_event = event
        Clock.schedule_once(lambda dt: self._populate(), 0.05)

    def _populate(self):
        ev = self._current_event
        user = auth.get_current_user()

        # Event summary
        self.ids.event_name_label.text = ev.get("title", "")
        self.ids.event_date_label.text = format_event_date(ev.get("date_time", ""))

        # Pre-fill user info
        if user:
            self.ids.reg_name.text = user.get("full_name", "")
            self.ids.reg_email.text = user.get("email", "")
            self.ids.reg_phone.text = user.get("phone", "")

        self.ids.dept_field.text = ""
        self._set_error("")

    def open_dept_menu(self):
        """Open department dropdown."""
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
        name = self.ids.reg_name.text.strip()
        email = self.ids.reg_email.text.strip()
        phone = self.ids.reg_phone.text.strip()
        dept = self.ids.dept_field.text.strip()

        self._set_error("")

        # Validate
        for val, label in [(name, "Full Name"), (email, "Email"), (phone, "Phone"), (dept, "Department")]:
            ok, msg = validate_not_empty(val, label)
            if not ok:
                self._set_error(msg)
                return

        # Show confirmation dialog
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
        ev = self._current_event

        self.ids.reg_spinner.active = True
        self.ids.submit_btn.disabled = True

        Clock.schedule_once(
            lambda dt: self._perform_registration(user, ev), 0.1
        )

    def _perform_registration(self, user, ev):
        dept = self.ids.dept_field.text.strip()
        success, message = event_svc.register_for_event(
            user["user_id"], ev["id"], dept
        )

        self.ids.reg_spinner.active = False
        self.ids.submit_btn.disabled = False

        if success:
            # Send confirmation email (async)
            email_svc.send_confirmation_email(
                user.get("email", ""),
                user.get("full_name", ""),
                ev,
                callback=self._email_callback,
            )
            show_success_snackbar("🎉 Registered successfully!")
            self._show_success_state()
        else:
            show_error_snackbar(message)
            self._set_error(message)

    def _show_success_state(self):
        """Navigate back to event detail with updated button state."""
        Clock.schedule_once(self._go_back_to_detail, 1.5)

    def _go_back_to_detail(self, dt):
        # Refresh event detail
        detail_screen = self.manager.get_screen("event_detail")
        detail_screen.load_event(self._current_event["id"])
        self.manager.transition.direction = "right"
        self.manager.current = "event_detail"

    def _email_callback(self, success: bool, message: str):
        if success:
            show_success_snackbar("Confirmation email sent!")
        # If failed silently — registration still went through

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
