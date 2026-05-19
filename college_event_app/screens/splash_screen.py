# =============================================================================
# screens/splash_screen.py — Animated splash screen
# =============================================================================

from kivy.uix.screenmanager import Screen
from kivy.clock import Clock
from kivy.animation import Animation


class SplashScreen(Screen):

    def on_enter(self):
        Clock.schedule_once(self._start_animation, 0.2)

    def _start_animation(self, dt):
        logo = self.ids.logo_img
        title = self.ids.app_title
        org = self.ids.org_label
        dots = self.ids.dots_box

        # Logo: scale up + fade in
        logo.opacity = 0
        anim_logo = Animation(opacity=1, duration=0.6, t="out_quart")
        anim_logo.start(logo)

        # Title: fade in after logo
        def show_title(dt):
            Animation(opacity=1, duration=0.5, t="out_quart").start(title)

        def show_org(dt):
            Animation(opacity=1, duration=0.5, t="out_quart").start(org)

        def show_dots(dt):
            Animation(opacity=1, duration=0.4).start(dots)
            self._animate_dots()

        Clock.schedule_once(show_title, 0.5)
        Clock.schedule_once(show_org, 0.8)
        Clock.schedule_once(show_dots, 1.1)
        Clock.schedule_once(self._navigate_to_login, 2.8)

    def _animate_dots(self):
        """Pulse the loading dots."""
        dots = [self.ids.dot1, self.ids.dot2, self.ids.dot3]
        for i, dot in enumerate(dots):
            delay = i * 0.2
            anim = (
                Animation(opacity=1.0, duration=0.3) +
                Animation(opacity=0.2, duration=0.3)
            )
            anim.repeat = True
            Clock.schedule_once(lambda dt, d=dot, a=anim: a.start(d), delay)

    def _navigate_to_login(self, dt):
        from services.auth_service import is_logged_in
        if is_logged_in():
            self.manager.transition.direction = "left"
            self.manager.current = "home"
        else:
            self.manager.transition.direction = "left"
            self.manager.current = "login"
