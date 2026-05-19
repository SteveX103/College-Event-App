# =============================================================================
# screens/event_detail_screen.py — Full event detail view
# =============================================================================

import os
from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from kivy.animation import Animation

import services.event_service as event_svc
import services.auth_service as auth
from config import ASSETS_DIR
from utils.helpers import format_event_date, format_deadline, is_registration_open
from components.custom_widgets import show_error_snackbar


class EventDetailScreen(Screen):

    _current_event: dict = None

    def load_event(self, event_id: int):
        event = event_svc.get_event(event_id)
        if not event:
            show_error_snackbar("Event not found.")
            return
        self._current_event = event
        Clock.schedule_once(lambda dt: self._populate(event), 0.05)

    def _populate(self, event: dict):
        # Banner
        banner_file = event.get("banner_path", "event_banner_1.png")
        banner_full = os.path.join(ASSETS_DIR, banner_file)
        if not os.path.exists(banner_full):
            banner_full = os.path.join(ASSETS_DIR, "event_banner_1.png")
        self.ids.banner_img.source = banner_full

        # Top bar title
        self.ids.top_bar.title = event["title"][:28] + ("…" if len(event["title"]) > 28 else "")

        # Title
        self.ids.event_title.text = event["title"]

        # Info rows
        self.ids.detail_date.text = format_event_date(event["date_time"])
        self.ids.detail_venue.text = event.get("venue", "TBD")
        self.ids.detail_organizer.text = event.get("organizer", "TIG")
        self.ids.detail_deadline.text = format_deadline(event["deadline"])

        # Description
        self.ids.detail_description.text = event.get("description", "No description available.")

        # Registration status
        open_reg = is_registration_open(event["deadline"])
        if open_reg:
            self.ids.status_label.text = "Registration Open"
            self.ids.status_badge.md_bg_color = [1, 0.42, 0, 0.2]
            self.ids.status_label.text_color = [1, 0.42, 0, 1]
        else:
            self.ids.status_label.text = "Registration Closed"
            self.ids.status_badge.md_bg_color = [0.5, 0.5, 0.5, 0.2]
            self.ids.status_label.text_color = [0.6, 0.6, 0.6, 1]

        # Check if already registered
        user = auth.get_current_user()
        if user:
            already = event_svc.is_user_registered(user["user_id"], event["id"])
            if already:
                self.ids.register_btn.text = "✓  ALREADY REGISTERED"
                self.ids.register_btn.disabled = True
                self.ids.register_btn.md_bg_color = [0.2, 0.5, 0.2, 1]
            elif not open_reg:
                self.ids.register_btn.text = "REGISTRATION CLOSED"
                self.ids.register_btn.disabled = True
                self.ids.register_btn.md_bg_color = [0.3, 0.3, 0.3, 1]
            else:
                self.ids.register_btn.text = "REGISTER NOW"
                self.ids.register_btn.disabled = False
                self.ids.register_btn.md_bg_color = [1, 0.42, 0, 1]

        # Entrance animation
        self.opacity = 0
        Animation(opacity=1, duration=0.3, t="out_quart").start(self)

    def go_to_registration(self):
        if not auth.is_logged_in():
            show_error_snackbar("Please log in to register.")
            self.manager.current = "login"
            return
        if self._current_event is None:
            return
        reg_screen = self.manager.get_screen("register_event")
        reg_screen.load_event(self._current_event)
        self.manager.transition.direction = "left"
        self.manager.current = "register_event"

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"
