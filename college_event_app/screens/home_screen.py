# =============================================================================
# screens/home_screen.py — Main event listing screen
# =============================================================================

import os
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.properties import StringProperty, NumericProperty
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
try:
    from kivymd.uix.fitimage import FitImage
except ImportError:
    from kivy.uix.image import AsyncImage as FitImage

import services.event_service as event_svc
import services.auth_service as auth
from config import ASSETS_DIR
from utils.helpers import format_event_date, short_description


class EventCardWidget(MDCard):
    event_id = NumericProperty(0)
    event_title = StringProperty("")
    date_label = StringProperty("")
    venue = StringProperty("")
    short_desc = StringProperty("")
    organizer = StringProperty("")
    banner_source = StringProperty("")
    _on_tap_callback = None

    def on_tap(self):
        if self._on_tap_callback:
            self._on_tap_callback(self.event_id)


class HomeScreen(Screen):

    _search_visible = False
    _all_events: list = []

    def on_enter(self):
        if not auth.is_logged_in():
            self.manager.current = "login"
            return
        Clock.schedule_once(self._load_events, 0.1)

    def _load_events(self, dt):
        self._all_events = event_svc.get_all_events()
        self._render_events(self._all_events)

    def _render_events(self, events: list):
        container = self.ids.events_container
        container.clear_widgets()

        if not events:
            self.ids.empty_state.opacity = 1
            self.ids.empty_state.height = "200dp"
            self.ids.count_badge.text = "0 events"
            return

        self.ids.empty_state.opacity = 0
        self.ids.empty_state.height = "0dp"
        self.ids.count_badge.text = f"{len(events)} event{'s' if len(events) != 1 else ''}"

        for i, ev in enumerate(events):
            banner_file = ev.get("banner_path", "event_banner_1.png")
            banner_full = os.path.join(ASSETS_DIR, banner_file)
            if not os.path.exists(banner_full):
                banner_full = os.path.join(ASSETS_DIR, "event_banner_1.png")

            card = EventCardWidget(
                event_id=ev["id"],
                event_title=ev["title"],
                date_label=format_event_date(ev["date_time"])[:10],
                venue=ev.get("venue", ""),
                short_desc=short_description(ev.get("description", ""), 80),
                organizer=ev.get("organizer", ""),
                banner_source=banner_full,
            )
            card._on_tap_callback = self._open_event

            # Staggered entrance animation
            card.opacity = 0
            container.add_widget(card)
            delay = i * 0.07
            Clock.schedule_once(
                lambda dt, c=card: Animation(opacity=1, duration=0.35, t="out_quart").start(c),
                delay,
            )

    def _open_event(self, event_id: int):
        detail_screen = self.manager.get_screen("event_detail")
        detail_screen.load_event(event_id)
        self.manager.transition.direction = "left"
        self.manager.current = "event_detail"

    def on_search(self, query: str):
        if query.strip():
            results = event_svc.search_events(query)
        else:
            results = self._all_events
        self._render_events(results)

    def toggle_search(self):
        search_card = self.ids.search_bar_card
        search_field = self.ids.search_field
        if not self._search_visible:
            anim = Animation(height=58, opacity=1, duration=0.25, t="out_quart")
            anim.start(search_card)
            Clock.schedule_once(lambda dt: setattr(search_field, "focus", True), 0.3)
            self._search_visible = True
        else:
            anim = Animation(height=0, opacity=0, duration=0.2, t="in_quart")
            anim.start(search_card)
            search_field.text = ""
            self.on_search("")
            self._search_visible = False

    def go_to_profile(self):
        profile = self.manager.get_screen("profile")
        profile.load_profile()
        self.manager.transition.direction = "left"
        self.manager.current = "profile"

    def go_to_admin(self):
        if not auth.is_admin():
            from components.custom_widgets import show_error_snackbar
            show_error_snackbar("Admin access required.")
            return
        admin = self.manager.get_screen("admin")
        admin.load_admin_data()
        self.manager.transition.direction = "left"
        self.manager.current = "admin"
