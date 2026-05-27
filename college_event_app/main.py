# =============================================================================
# main.py — College Event App entry point
# =============================================================================

import os
import sys

# Ensure the app directory is in path so all imports resolve correctly
APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

# Kivy environment config (must happen before any kivy imports)
os.environ["KIVY_NO_ENV_CONFIG"] = "1"

from kivy.config import Config
Config.set("graphics", "width", "400")
Config.set("graphics", "height", "780")
Config.set("graphics", "resizable", "0")
Config.set("input", "mouse", "mouse,disable_multitouch")

from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, FadeTransition
from kivy.core.window import Window
from kivy.properties import StringProperty

from kivymd.app import MDApp

import config
from database.db_manager import initialize_database

# ─── Load KV files ────────────────────────────────────────────────────────────
KV_DIR = os.path.join(APP_DIR, "kv")
_KV_FILES = [
    "splash.kv",
    "login.kv",
    "signup.kv",
    "home.kv",
    "event_detail.kv",
    "register_event.kv",
    "profile.kv",
    "admin.kv",
    "my_tickets.kv",
    "qr_scanner.kv",
]

for kv_file in _KV_FILES:
    Builder.load_file(os.path.join(KV_DIR, kv_file))

# ─── Import screens after KV is loaded ────────────────────────────────────────
from screens.splash_screen import SplashScreen
from screens.login_screen import LoginScreen
from screens.signup_screen import SignupScreen
from screens.home_screen import HomeScreen, EventCardWidget
from screens.event_detail_screen import EventDetailScreen
from screens.register_event_screen import RegisterEventScreen
from screens.profile_screen import ProfileScreen
from screens.admin_screen import AdminScreen
from screens.my_tickets_screen import MyTicketsScreen
from screens.qr_scanner_screen import QRScannerScreen
from components.custom_widgets import InfoRow, AvatarCircle  # registers KV rules


class CollegeEventApp(MDApp):

    # Reactive KivyMD property so KV bindings (app.logo_path) work correctly
    logo_path = StringProperty("")

    def build(self):
        # ── Theme ──────────────────────────────────────────────────────────────
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "DeepOrange"
        self.theme_cls.primary_hue = "600"
        self.theme_cls.accent_palette = "Orange"
        self.theme_cls.theme_style_switch_animation = True

        # Window background
        Window.clearcolor = (0.071, 0.071, 0.071, 1)

        # ── Logo path ──────────────────────────────────────────────────────────
        logo_full = os.path.join(config.ASSETS_DIR, "tig_logo.png")
        self.logo_path = logo_full if os.path.exists(logo_full) else ""

        # ── Database ───────────────────────────────────────────────────────────
        initialize_database()

        # ── Screen Manager ────────────────────────────────────────────────────
        sm = ScreenManager(transition=FadeTransition(duration=0.22))

        sm.add_widget(SplashScreen(name="splash"))
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(SignupScreen(name="signup"))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(EventDetailScreen(name="event_detail"))
        sm.add_widget(RegisterEventScreen(name="register_event"))
        sm.add_widget(ProfileScreen(name="profile"))
        sm.add_widget(AdminScreen(name="admin"))
        sm.add_widget(MyTicketsScreen(name="my_tickets"))
        sm.add_widget(QRScannerScreen(name="qr_scanner"))

        sm.current = "splash"
        return sm

    def on_start(self):
        self.title = config.APP_NAME

    def on_stop(self):
        pass


if __name__ == "__main__":
    CollegeEventApp().run()
