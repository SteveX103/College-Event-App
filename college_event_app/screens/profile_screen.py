# =============================================================================
# screens/profile_screen.py — User account & profile dashboard
# =============================================================================

import os
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
from kivy.animation import Animation
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
try:
    from kivymd.uix.fitimage import FitImage
except ImportError:
    from kivy.uix.image import AsyncImage as FitImage

import services.auth_service as auth
import services.event_service as event_svc
from database import db_manager
from config import ASSETS_DIR
from utils.helpers import format_event_date, format_registered_at, get_initials
from components.custom_widgets import show_success_snackbar, show_error_snackbar
from utils.validators import validate_full_name, validate_phone


class ProfileScreen(Screen):

    def load_profile(self):
        user = auth.get_current_user()
        if not user:
            return
        Clock.schedule_once(lambda dt: self._populate(user), 0.05)

    def _populate(self, user: dict):
        # Avatar
        initials = get_initials(user.get("full_name", "?"))
        self.ids.avatar_initials.text = initials
        self.ids.profile_name.text = user.get("full_name", "")
        self.ids.profile_email.text = user.get("email", "")

        # Editable fields
        self.ids.edit_name.text = user.get("full_name", "")
        self.ids.edit_email.text = user.get("email", "")
        self.ids.edit_phone.text = user.get("phone", "")

        # Load registered events
        self._load_registered_events(user["user_id"])

    def _load_registered_events(self, user_id: int):
        container = self.ids.reg_events_container
        container.clear_widgets()
        registrations = event_svc.get_user_registrations(user_id)

        if not registrations:
            self.ids.no_reg_box.opacity = 1
            self.ids.no_reg_box.height = "120dp"
        else:
            self.ids.no_reg_box.opacity = 0
            self.ids.no_reg_box.height = "0dp"
            for i, reg in enumerate(registrations):
                card = self._make_reg_card(reg)
                card.opacity = 0
                container.add_widget(card)
                delay = i * 0.08
                Clock.schedule_once(
                    lambda dt, c=card: Animation(opacity=1, duration=0.3).start(c),
                    delay,
                )

    def _make_reg_card(self, reg: dict) -> MDCard:
        banner_file = reg.get("banner_path", "event_banner_1.png")
        banner_full = os.path.join(ASSETS_DIR, banner_file)
        if not os.path.exists(banner_full):
            banner_full = os.path.join(ASSETS_DIR, "event_banner_1.png")

        card = MDCard(
            orientation="horizontal",
            size_hint_y=None,
            height="80dp",
            md_bg_color=[0.145, 0.145, 0.145, 1],
            radius=[12, 12, 12, 12],
            elevation=0,
            padding=["12dp", "12dp"],
            spacing="12dp",
        )

        # Thumbnail
        img = FitImage(
            source=banner_full,
            size_hint=(None, None),
            size=("56dp", "56dp"),
        )
        card.add_widget(img)

        # Info
        info = BoxLayout(orientation="vertical", spacing="2dp")
        title_lbl = MDLabel(
            text=reg.get("event_title", ""),
            font_style="Subtitle2",
            bold=True,
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            shorten=True,
            shorten_from="right",
            size_hint_y=None,
            height="20dp",
        )
        date_lbl = MDLabel(
            text=format_event_date(reg.get("event_date", ""))[:20],
            font_style="Caption",
            theme_text_color="Custom",
            text_color=[1, 0.42, 0, 0.85],
            size_hint_y=None,
            height="16dp",
        )
        venue_lbl = MDLabel(
            text=reg.get("event_venue", ""),
            font_style="Caption",
            theme_text_color="Custom",
            text_color=[0.6, 0.6, 0.6, 1],
            shorten=True,
            shorten_from="right",
            size_hint_y=None,
            height="16dp",
        )
        info.add_widget(title_lbl)
        info.add_widget(date_lbl)
        info.add_widget(venue_lbl)
        card.add_widget(info)

        return card

    def save_profile(self):
        user = auth.get_current_user()
        if not user:
            return

        name = self.ids.edit_name.text.strip()
        phone = self.ids.edit_phone.text.strip()

        ok, msg = validate_full_name(name)
        if not ok:
            show_error_snackbar(msg)
            return
        ok, msg = validate_phone(phone)
        if not ok:
            show_error_snackbar(msg)
            return

        success, message = db_manager.update_user(user["user_id"], name, phone)
        if success:
            auth.refresh_session()
            self.ids.profile_name.text = name
            self.ids.avatar_initials.text = get_initials(name)
            show_success_snackbar("Profile updated successfully!")
        else:
            show_error_snackbar(message)

    def do_logout(self):
        from kivymd.uix.dialog import MDDialog
        from kivymd.uix.button import MDFlatButton, MDRaisedButton

        dialog = MDDialog(
            title="Logout",
            text="Are you sure you want to log out?",
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=[0.7, 0.7, 0.7, 1],
                ),
                MDRaisedButton(
                    text="LOGOUT",
                    md_bg_color=[0.81, 0.40, 0.46, 1],
                ),
            ],
        )
        # Wire up buttons after dialog creation
        dialog.buttons[0].on_release = lambda: dialog.dismiss()
        dialog.buttons[1].on_release = lambda: self._confirm_logout(dialog)
        dialog.open()

    def _confirm_logout(self, dialog):
        dialog.dismiss()
        auth.logout()
        self.manager.transition.direction = "right"
        self.manager.current = "login"

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"

    def go_to_home(self):
        self.go_back()

    def go_to_tickets(self):
        self.manager.transition.direction = "left"
        self.manager.current = "my_tickets"
