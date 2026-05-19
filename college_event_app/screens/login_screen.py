# =============================================================================
# screens/login_screen.py — User login screen
# =============================================================================

from kivy.uix.screenmanager import Screen
from kivy.animation import Animation
from kivy.clock import Clock
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivymd.uix.textfield import MDTextField

import services.auth_service as auth
from components.custom_widgets import show_error_snackbar, show_success_snackbar


class LoginScreen(Screen):

    _dialog: MDDialog = None

    def on_enter(self):
        Clock.schedule_once(self._entrance_animation, 0.05)

    def _entrance_animation(self, dt):
        from kivy.animation import Animation
        for child in self.children:
            child.opacity = 0
            Animation(opacity=1, duration=0.4, t="out_quart").start(child)

    def do_login(self):
        email = self.ids.email_field.text.strip()
        password = self.ids.password_field.text

        # Clear errors
        self._set_error("")

        if not email or not password:
            self._set_error("Please fill in both fields.")
            return

        # Show spinner, disable button
        self.ids.spinner.active = True
        self.ids.login_btn.disabled = True

        Clock.schedule_once(lambda dt: self._perform_login(email, password), 0.1)

    def _perform_login(self, email, password):
        success, message = auth.login(email, password)

        self.ids.spinner.active = False
        self.ids.login_btn.disabled = False

        if success:
            show_success_snackbar(f"Welcome back, {auth.get_current_user()['full_name']}!")
            self.manager.transition.direction = "left"
            self.manager.current = "home"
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

    def go_to_signup(self):
        self.manager.transition.direction = "left"
        self.manager.current = "signup"

    def show_forgot_password(self):
        if self._dialog:
            self._dialog.dismiss()

        email_field = MDTextField(
            hint_text="Enter your registered email",
            mode="fill",
            fill_color_normal=[0.12, 0.12, 0.12, 1],
            radius=[8, 8, 8, 8],
        )

        self._dialog = MDDialog(
            title="Forgot Password",
            type="custom",
            content_cls=email_field,
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=[0.7, 0.7, 0.7, 1],
                    on_release=lambda x: self._dialog.dismiss(),
                ),
                MDRaisedButton(
                    text="SEND RESET",
                    md_bg_color=[1, 0.42, 0, 1],
                    on_release=lambda x: self._handle_forgot(email_field.text),
                ),
            ],
        )
        self._dialog.open()

    def _handle_forgot(self, email: str):
        if self._dialog:
            self._dialog.dismiss()
        if email.strip():
            show_success_snackbar("Password reset instructions sent (feature coming soon).")
        else:
            show_error_snackbar("Please enter your email address.")
