# =============================================================================
# screens/my_tickets_screen.py — My Tickets / QR code viewer screen
# =============================================================================

import os
import shutil
from datetime import datetime

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.uix.image import Image as KivyImage
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.metrics import dp
from kivy.lang import Builder
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton

import services.auth_service as auth
import services.qr_service as qr_svc
from database import db_manager
from config import ASSETS_DIR, BASE_DIR
from utils.helpers import format_event_date, format_registered_at
from components.custom_widgets import show_success_snackbar, show_error_snackbar


# ─── Ticket Card Widget ───────────────────────────────────────────────────────

class TicketCard(FloatLayout):
    """Premium ticket-style card with QR code display."""

    def __init__(self, ticket_data: dict, **kwargs):
        super().__init__(**kwargs)
        self.ticket_data = ticket_data
        self.size_hint_y = None
        self.height = dp(260)
        self._build_ui()

    def _build_ui(self):
        td = self.ticket_data
        event_title = td.get("event_title", "Event")
        event_date  = format_event_date(td.get("event_date", ""))[:26]
        event_venue = td.get("event_venue", "")
        department  = td.get("department", "")
        organizer   = td.get("organizer", "")
        reg_id      = td.get("registration_id", "")
        reg_at      = format_registered_at(td.get("registered_at", ""))
        qr_path     = td.get("qr_image_path", "")
        is_checked  = bool(td.get("is_checked_in", 0))
        checked_at  = td.get("checked_in_at") or ""

        # ── Outer card ──────────────────────────────────────────────────────
        card = MDCard(
            orientation="vertical",
            md_bg_color=[0.12, 0.12, 0.12, 1],
            radius=[16, 16, 16, 16],
            elevation=0,
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0},
        )
        self.add_widget(card)

        # ── Header strip (gradient-like via canvas) ─────────────────────────
        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(72),
            padding=[dp(16), dp(12)],
            spacing=dp(10),
        )
        with header.canvas.before:
            Color(0.18, 0.18, 0.18, 1)
            self._header_rect = RoundedRectangle(
                pos=header.pos, size=header.size,
                radius=[dp(16), dp(16), 0, 0],
            )
        header.bind(pos=self._update_header_rect, size=self._update_header_rect)

        # Left accent bar
        accent = Widget(size_hint_x=None, size_hint_y=1, width=dp(4))
        with accent.canvas:
            Color(1, 0.42, 0, 1)
            self._accent_rect = Rectangle(pos=accent.pos, size=accent.size)
        accent.bind(pos=self._update_accent, size=self._update_accent)
        header.add_widget(accent)

        # Title + org
        title_box = BoxLayout(orientation="vertical", spacing=dp(2))
        title_lbl = MDLabel(
            text=event_title,
            font_style="H6",
            bold=True,
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            shorten=True,
            shorten_from="right",
            size_hint_y=None,
            height=dp(28),
        )
        org_lbl = MDLabel(
            text=organizer,
            font_style="Caption",
            theme_text_color="Custom",
            text_color=[1, 0.42, 0, 0.9],
            size_hint_y=None,
            height=dp(18),
        )
        title_box.add_widget(title_lbl)
        title_box.add_widget(org_lbl)
        header.add_widget(title_box)

        # Status badge (top-right)
        status_box = BoxLayout(
            size_hint_x=None, width=dp(70),
            size_hint_y=None, height=dp(48),
        )
        if is_checked:
            badge_color = [0.15, 0.55, 0.24, 1]
            badge_text  = "✅ IN"
        else:
            badge_color = [0.10, 0.35, 0.60, 1]
            badge_text  = "🎫 READY"

        status_card = MDCard(
            orientation="vertical",
            md_bg_color=badge_color,
            radius=[8, 8, 8, 8],
            elevation=0,
            size_hint=(None, None),
            size=(dp(62), dp(36)),
        )
        status_lbl = MDLabel(
            text=badge_text,
            halign="center",
            valign="middle",
            font_size="10sp",
            bold=True,
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            size=status_card.size,
            pos=status_card.pos,
        )
        status_card.add_widget(status_lbl)
        status_box.add_widget(status_card)
        header.add_widget(status_box)

        card.add_widget(header)

        # ── Dashed divider ──────────────────────────────────────────────────
        dash_widget = Widget(size_hint_y=None, height=dp(18))
        with dash_widget.canvas:
            Color(0.25, 0.25, 0.25, 1)
            Line(
                points=[dp(20), dash_widget.center_y,
                         dash_widget.width - dp(20), dash_widget.center_y],
                width=1,
                dash_offset=6,
                dash_length=4,
            )
        card.add_widget(dash_widget)

        # ── Body: info + QR ─────────────────────────────────────────────────
        body = BoxLayout(
            orientation="horizontal",
            size_hint_y=1,
            padding=[dp(16), dp(8), dp(12), dp(12)],
            spacing=dp(12),
        )

        # Left: event details
        details = BoxLayout(orientation="vertical", spacing=dp(6), size_hint_x=1)

        for icon, text in [
            ("calendar-month", event_date[:22]),
            ("map-marker", event_venue[:30]),
            ("school", department[:28]),
            ("pound", f"Reg #{reg_id}"),
            ("clock-check-outline", reg_at),
        ]:
            row = BoxLayout(
                orientation="horizontal",
                size_hint_y=None,
                height=dp(22),
                spacing=dp(8),
            )
            from kivymd.uix.label import MDIcon
            icon_lbl = MDIcon(
                icon=icon,
                theme_text_color="Custom",
                text_color=[1, 0.42, 0, 0.8],
                font_size="14sp",
                size_hint_x=None,
                width=dp(18),
            )
            val_lbl = MDLabel(
                text=text,
                font_style="Caption",
                theme_text_color="Custom",
                text_color=[0.82, 0.82, 0.82, 1],
                shorten=True,
                shorten_from="right",
            )
            row.add_widget(icon_lbl)
            row.add_widget(val_lbl)
            details.add_widget(row)

        if is_checked and checked_at:
            ct = checked_at[:16].replace("T", "  ")
            chk_lbl = MDLabel(
                text=f"Checked in at {ct}",
                font_style="Caption",
                theme_text_color="Custom",
                text_color=[0.15, 0.75, 0.35, 1],
                size_hint_y=None,
                height=dp(18),
            )
            details.add_widget(chk_lbl)

        body.add_widget(details)

        # Right: QR image + buttons
        qr_col = BoxLayout(
            orientation="vertical",
            size_hint_x=None,
            width=dp(120),
            spacing=dp(6),
        )

        # QR box with white background
        qr_frame = MDCard(
            orientation="vertical",
            md_bg_color=[1, 1, 1, 1],
            radius=[8, 8, 8, 8],
            elevation=0,
            size_hint_y=None,
            height=dp(110),
            padding=dp(4),
        )
        qr_img = KivyImage(
            source=qr_path if (qr_path and os.path.exists(qr_path)) else "",
            fit_mode="contain",
        )
        qr_frame.add_widget(qr_img)
        qr_col.add_widget(qr_frame)

        # Download button
        dl_btn = MDRaisedButton(
            text="⬇ SAVE",
            md_bg_color=[0.18, 0.18, 0.18, 1],
            text_color=[1, 0.42, 0, 1],
            elevation=0,
            font_size="11sp",
            size_hint=(1, None),
            height=dp(32),
            radius=[8, 8, 8, 8],
        )
        dl_btn.bind(on_release=lambda x, p=qr_path, t=event_title: self._download_qr(p, t))
        qr_col.add_widget(dl_btn)

        body.add_widget(qr_col)
        card.add_widget(body)

    def _update_header_rect(self, *args):
        header = self.children[-1].children[-1] if self.children else None
        try:
            self._header_rect.pos  = self.children[0].children[-1].pos
            self._header_rect.size = self.children[0].children[-1].size
        except Exception:
            pass

    def _update_accent(self, inst, val):
        self._accent_rect.pos  = inst.pos
        self._accent_rect.size = inst.size

    def _download_qr(self, qr_path: str, event_title: str):
        if not qr_path or not os.path.exists(qr_path):
            show_error_snackbar("QR code image not found. Please re-register.")
            return
        downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        os.makedirs(downloads, exist_ok=True)
        safe_title = "".join(c for c in event_title if c.isalnum() or c in " _-")[:30]
        dest = os.path.join(downloads, f"TIG_QR_{safe_title}.png")
        try:
            shutil.copy2(qr_path, dest)
            show_success_snackbar(f"QR saved to Downloads!")
        except Exception as e:
            show_error_snackbar(f"Save failed: {e}")


# ─── Screen ───────────────────────────────────────────────────────────────────

class MyTicketsScreen(Screen):

    def on_enter(self):
        self.load_tickets()

    def load_tickets(self):
        user = auth.get_current_user()
        if not user:
            return
        Clock.schedule_once(lambda dt: self._populate(user["user_id"]), 0.05)

    def _populate(self, user_id: int):
        container = self.ids.tickets_container
        # Remove old ticket cards (keep empty_box at end)
        for child in list(container.children):
            if isinstance(child, TicketCard):
                container.remove_widget(child)

        tickets = db_manager.get_user_qr_codes(user_id)

        empty_box = self.ids.empty_box
        if not tickets:
            empty_box.height = dp(380)
            empty_box.opacity = 1
        else:
            empty_box.height = dp(0)
            empty_box.opacity = 0
            for i, ticket in enumerate(tickets):
                card = TicketCard(ticket_data=ticket)
                card.opacity = 0
                container.add_widget(card, index=len(container.children))
                delay = i * 0.12
                Clock.schedule_once(
                    lambda dt, c=card: Animation(opacity=1, y=c.y, duration=0.35).start(c),
                    delay,
                )

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "profile"

    def go_to_home(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"
