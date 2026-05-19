# =============================================================================
# screens/signup_screen.py — User registration screen
# =============================================================================

from kivy.uix.screenmanager import Screen
from kivy.animation import Animation
from kivy.clock import Clock

import services.auth_service as auth
from utils.validators import password_strength_label
from components.custom_widgets import show_error_snackbar, show_success_snackbar


class SignupScreen(Screen):

    def on_enter(self):
        Clock.schedule_once(self._entrance_animation, 0.05)

    def _entrance_animation(self, dt):
        for child in self.children:
            child.opacity = 0
            Animation(opacity=1, duration=0.4, t="out_quart").start(child)

    def check_password_strength(self, text: str):
        if not text:
            self.ids.strength_label.text = ""
            self.ids.strength_bar.value = 0
            return

        label, color_hex = password_strength_label(text)
        self.ids.strength_label.text = label

        score_map = {"Weak": 25, "Fair": 50, "Good": 75, "Strong": 100}
        color_map = {
            "Weak":   [0.81, 0.40, 0.46, 1],
            "Fair":   [1.00, 0.65, 0.16, 1],
            "Good":   [1.00, 0.93, 0.34, 1],
            "Strong": [0.40, 0.73, 0.41, 1],
        }
        self.ids.strength_bar.value = score_map.get(label, 0)
        self.ids.strength_bar.color = color_map.get(label, [1, 0.42, 0, 1])
        self.ids.strength_label.theme_text_color = "Custom"
        r, g, b, a = color_map.get(label, [1, 0.42, 0, 1])
        self.ids.strength_label.text_color = (r, g, b, a)

    def do_signup(self):
        name = self.ids.name_field.text.strip()
        email = self.ids.email_field.text.strip()
        phone = self.ids.phone_field.text.strip()
        password = self.ids.password_field.text
        confirm = self.ids.confirm_field.text

        self._set_error("")
        self.ids.spinner.active = True
        self.ids.signup_btn.disabled = True

        Clock.schedule_once(
            lambda dt: self._perform_signup(name, email, phone, password, confirm), 0.1
        )

    def _perform_signup(self, name, email, phone, password, confirm):
        success, message = auth.signup(name, email, phone, password, confirm)

        self.ids.spinner.active = False
        self.ids.signup_btn.disabled = False

        if success:
            show_success_snackbar("Account created! Please sign in.")
            self._clear_fields()
            self.manager.transition.direction = "right"
            self.manager.current = "login"
        else:
            self._set_error(message)

    def _set_error(self, text: str):
        lbl = self.ids.error_label
        lbl.text = text
        if text:
            lbl.opacity = 0
            Animation(opacity=1, duration=0.3).start(lbl)
        else:
            lbl.opacity = 0

    def _clear_fields(self):
        for fid in ["name_field", "email_field", "phone_field",
                     "password_field", "confirm_field"]:
            self.ids[fid].text = ""
        self.ids.strength_bar.value = 0
        self.ids.strength_label.text = ""

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "login"

    def go_to_login(self):
        self.go_back()
