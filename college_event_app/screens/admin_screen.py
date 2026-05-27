# =============================================================================
# screens/admin_screen.py — Admin CRUD panel for events
# =============================================================================

import os
import shutil

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image as KivyImage
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.metrics import dp
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.filemanager import MDFileManager

import services.event_service as event_svc
import services.auth_service as auth
from database import db_manager
from config import ASSETS_DIR
from components.custom_widgets import show_success_snackbar, show_error_snackbar


class AdminScreen(Screen):

    _add_dialog: MDDialog = None
    _edit_dialog: MDDialog = None
    _file_manager: MDFileManager = None
    _pending_form = None          # form whose banner_path will be updated
    _selected_banner: str = ""    # full path to chosen image file

    def on_enter(self):
        if not auth.is_admin():
            self.manager.current = "home"
            return
        self.load_admin_data()

    def load_admin_data(self):
        events = event_svc.get_all_events()
        regs   = event_svc.get_all_registrations()
        conn   = db_manager.get_connection()
        users_count   = len(conn.execute("SELECT id FROM users").fetchall())
        checkins_count = db_manager.get_total_check_ins()
        conn.close()

        self.ids.stat_events.text        = str(len(events))
        self.ids.stat_registrations.text = str(len(regs))
        self.ids.stat_users.text         = str(users_count)
        self.ids.stat_checkins.text      = str(checkins_count)

        self._render_events(events)

    def _render_events(self, events: list):
        container = self.ids.admin_events_list
        container.clear_widgets()

        for i, ev in enumerate(events):
            card = self._make_event_row(ev)
            card.opacity = 0
            container.add_widget(card)
            Clock.schedule_once(
                lambda dt, c=card: Animation(opacity=1, duration=0.25).start(c),
                i * 0.05,
            )

    def _make_event_row(self, ev: dict) -> MDCard:
        card = MDCard(
            orientation="vertical",
            size_hint_y=None,
            height="110dp",
            md_bg_color=[0.145, 0.145, 0.145, 1],
            radius=[12, 12, 12, 12],
            elevation=0,
            padding=["16dp", "12dp"],
            spacing="4dp",
        )

        # Title row
        top_row = BoxLayout(orientation="horizontal", size_hint_y=None, height="32dp")
        title_lbl = MDLabel(
            text=ev["title"],
            font_style="Subtitle1",
            bold=True,
            theme_text_color="Custom",
            text_color=[1, 1, 1, 1],
            shorten=True,
            shorten_from="right",
        )
        top_row.add_widget(title_lbl)
        card.add_widget(top_row)

        # Venue + date
        meta_row = BoxLayout(orientation="horizontal", size_hint_y=None, height="20dp")
        meta_lbl = MDLabel(
            text=f"📍 {ev.get('venue','')}   •   {ev.get('date_time','')[:10]}",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=[0.6, 0.6, 0.6, 1],
        )
        meta_row.add_widget(meta_lbl)
        card.add_widget(meta_row)

        # Organizer
        org_row = BoxLayout(orientation="horizontal", size_hint_y=None, height="18dp")
        org_lbl = MDLabel(
            text=f"👤 {ev.get('organizer','')}",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=[1, 0.42, 0, 0.8],
        )
        org_row.add_widget(org_lbl)
        card.add_widget(org_row)

        # Action buttons
        btn_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height="34dp",
            spacing="8dp",
        )
        btn_row.add_widget(BoxLayout())  # spacer

        edit_btn = MDRaisedButton(
            text="EDIT",
            md_bg_color=[0.2, 0.3, 0.5, 1],
            text_color=[1, 1, 1, 1],
            size_hint=(None, None),
            size=("80dp", "30dp"),
            font_size="12sp",
            elevation=0,
        )
        edit_btn.bind(on_release=lambda x, e=ev: self.show_edit_dialog(e))

        del_btn = MDRaisedButton(
            text="DELETE",
            md_bg_color=[0.5, 0.1, 0.1, 1],
            text_color=[1, 1, 1, 1],
            size_hint=(None, None),
            size=("80dp", "30dp"),
            font_size="12sp",
            elevation=0,
        )
        del_btn.bind(on_release=lambda x, e=ev: self.confirm_delete(e))

        btn_row.add_widget(edit_btn)
        btn_row.add_widget(del_btn)
        card.add_widget(btn_row)

        return card

    # ─── Add Event Dialog ─────────────────────────────────────────────────────

    def show_add_event_dialog(self):
        self._selected_banner = ""
        content = self._build_event_form()
        if self._add_dialog:
            self._add_dialog.dismiss()
        self._pending_form = content
        self._add_dialog = MDDialog(
            title="Add New Event",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=[0.7, 0.7, 0.7, 1],
                    on_release=lambda x: self._add_dialog.dismiss(),
                ),
                MDRaisedButton(
                    text="ADD EVENT",
                    md_bg_color=[1, 0.42, 0, 1],
                    elevation=0,
                    on_release=lambda x: self._submit_add(content),
                ),
            ],
        )
        self._add_dialog.open()

    def _submit_add(self, form):
        title = form.ids.f_title.text.strip()
        desc = form.ids.f_desc.text.strip()
        venue = form.ids.f_venue.text.strip()
        dt = form.ids.f_datetime.text.strip()
        deadline = form.ids.f_deadline.text.strip()
        organizer = form.ids.f_organizer.text.strip()

        # Determine banner filename
        banner_filename = self._copy_selected_banner() or "event_banner_1.png"

        success, message = event_svc.add_event(
            title, desc, venue, dt, deadline, organizer, banner_filename
        )
        if success:
            if self._add_dialog:
                self._add_dialog.dismiss()
            self._selected_banner = ""
            show_success_snackbar("Event added!")
            self.load_admin_data()
        else:
            show_error_snackbar(message)

    # ─── Edit Event Dialog ────────────────────────────────────────────────────

    def show_edit_dialog(self, ev: dict):
        self._selected_banner = ev.get("banner_path", "")
        content = self._build_event_form(ev)
        if self._edit_dialog:
            self._edit_dialog.dismiss()
        self._pending_form = content
        self._edit_dialog = MDDialog(
            title="Edit Event",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=[0.7, 0.7, 0.7, 1],
                    on_release=lambda x: self._edit_dialog.dismiss(),
                ),
                MDRaisedButton(
                    text="SAVE",
                    md_bg_color=[1, 0.42, 0, 1],
                    elevation=0,
                    on_release=lambda x: self._submit_edit(content, ev["id"], ev),
                ),
            ],
        )
        self._edit_dialog.open()

    def _submit_edit(self, form, event_id: int, old_ev: dict):
        title = form.ids.f_title.text.strip()
        desc = form.ids.f_desc.text.strip()
        venue = form.ids.f_venue.text.strip()
        dt = form.ids.f_datetime.text.strip()
        deadline = form.ids.f_deadline.text.strip()
        organizer = form.ids.f_organizer.text.strip()

        # Update banner if a new file was picked
        banner_filename = self._copy_selected_banner()
        if not banner_filename:
            banner_filename = old_ev.get("banner_path", "event_banner_1.png")

        success, message = event_svc.update_event(
            event_id, title, desc, venue, dt, deadline, organizer, banner_filename
        )
        if success:
            if self._edit_dialog:
                self._edit_dialog.dismiss()
            self._selected_banner = ""
            show_success_snackbar("Event updated!")
            self.load_admin_data()
        else:
            show_error_snackbar(message)

    # ─── Delete ───────────────────────────────────────────────────────────────

    def confirm_delete(self, ev: dict):
        dialog = MDDialog(
            title="Delete Event",
            text=f"Delete '[b]{ev['title']}[/b]'? This cannot be undone.",
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=[0.7, 0.7, 0.7, 1],
                ),
                MDRaisedButton(
                    text="DELETE",
                    md_bg_color=[0.81, 0.40, 0.46, 1],
                    elevation=0,
                ),
            ],
        )
        dialog.buttons[0].on_release = lambda: dialog.dismiss()
        dialog.buttons[1].on_release = lambda: self._do_delete(dialog, ev["id"])
        dialog.open()

    def _do_delete(self, dialog, event_id: int):
        dialog.dismiss()
        success, message = event_svc.delete_event(event_id)
        if success:
            show_success_snackbar("Event deleted.")
            self.load_admin_data()
        else:
            show_error_snackbar(message)

    # ─── Image Picker ─────────────────────────────────────────────────────────

    def open_image_picker(self):
        """Open MDFileManager to choose a banner image."""
        self._file_manager = MDFileManager(
            exit_manager=self._close_file_manager,
            select_path=self._on_image_selected,
            ext=[".png", ".jpg", ".jpeg", ".webp"],
        )
        # Start in user's home/Pictures directory
        start_path = os.path.expanduser("~")
        pictures = os.path.join(start_path, "Pictures")
        self._file_manager.show(pictures if os.path.isdir(pictures) else start_path)

    def _close_file_manager(self, *args):
        if self._file_manager:
            self._file_manager.close()

    def _on_image_selected(self, path: str):
        """Called when user selects a file in MDFileManager."""
        self._close_file_manager()
        if not os.path.isfile(path):
            show_error_snackbar("Please select a valid image file.")
            return

        self._selected_banner = path

        # Update preview in the open form
        form = self._pending_form
        if form:
            try:
                form.ids.banner_preview.source = path
                # Shorten display label
                form.ids.banner_label.text = f"📷 {os.path.basename(path)}"
            except Exception:
                pass

    def _copy_selected_banner(self) -> str:
        """
        Copy the selected image into assets/images/ and return just the filename.
        Returns "" if no new file was selected (caller keeps old banner).
        """
        src = self._selected_banner
        if not src or not os.path.isfile(src):
            return ""
        ext = os.path.splitext(src)[1].lower()
        filename = f"event_custom_{os.path.basename(src)}"
        dest = os.path.join(ASSETS_DIR, filename)
        try:
            shutil.copy2(src, dest)
            return filename
        except Exception as e:
            show_error_snackbar(f"Could not copy image: {e}")
            return ""

    # ─── Shared Form Builder ──────────────────────────────────────────────────

    def _build_event_form(self, ev: dict = None) -> MDBoxLayout:
        """Build the add/edit event form including banner image picker."""
        from kivy.lang import Builder

        current_banner = ""
        if ev:
            banner_file = ev.get("banner_path", "")
            full_path = os.path.join(ASSETS_DIR, banner_file)
            current_banner = full_path if os.path.exists(full_path) else ""

        form = Builder.load_string("""
MDBoxLayout:
    orientation: "vertical"
    spacing: "10dp"
    size_hint_y: None
    height: self.minimum_height
    padding: ["4dp", "8dp", "4dp", "8dp"]

    MDTextField:
        id: f_title
        hint_text: "Event Title *"
        mode: "fill"
        size_hint_y: None
        height: "52dp"

    MDTextField:
        id: f_organizer
        hint_text: "Organizer *"
        mode: "fill"
        size_hint_y: None
        height: "52dp"

    MDTextField:
        id: f_venue
        hint_text: "Venue *"
        mode: "fill"
        size_hint_y: None
        height: "52dp"

    MDTextField:
        id: f_datetime
        hint_text: "Date & Time  (YYYY-MM-DDTHH:MM) *"
        mode: "fill"
        size_hint_y: None
        height: "52dp"

    MDTextField:
        id: f_deadline
        hint_text: "Registration Deadline (YYYY-MM-DDTHH:MM) *"
        mode: "fill"
        size_hint_y: None
        height: "52dp"

    MDTextField:
        id: f_desc
        hint_text: "Description"
        mode: "fill"
        multiline: True
        size_hint_y: None
        height: "80dp"

    # ── Banner Image Picker ────────────────────────────────────────────────
    MDBoxLayout:
        orientation: "vertical"
        size_hint_y: None
        height: "160dp"
        spacing: "6dp"

        MDLabel:
            text: "Event Banner Image"
            font_size: "12sp"
            theme_text_color: "Custom"
            text_color: 0.6, 0.6, 0.6, 1
            size_hint_y: None
            height: "18dp"

        Image:
            id: banner_preview
            source: ""
            fit_mode: "cover"
            size_hint_y: None
            height: "100dp"

        MDBoxLayout:
            orientation: "horizontal"
            size_hint_y: None
            height: "36dp"
            spacing: "8dp"

            MDLabel:
                id: banner_label
                text: "No image selected"
                font_size: "11sp"
                theme_text_color: "Custom"
                text_color: 0.6, 0.6, 0.6, 1
                shorten: True
                shorten_from: "right"

            MDRaisedButton:
                text: "CHOOSE IMAGE"
                md_bg_color: 0.2, 0.2, 0.2, 1
                text_color: 1, 0.42, 0, 1
                elevation: 0
                font_size: "11sp"
                size_hint: None, None
                size: "140dp", "32dp"
                on_release: app.root.get_screen("admin").open_image_picker()
""")
        if ev:
            form.ids.f_title.text = ev.get("title", "")
            form.ids.f_organizer.text = ev.get("organizer", "")
            form.ids.f_venue.text = ev.get("venue", "")
            form.ids.f_datetime.text = ev.get("date_time", "")
            form.ids.f_deadline.text = ev.get("deadline", "")
            form.ids.f_desc.text = ev.get("description", "")
            if current_banner:
                form.ids.banner_preview.source = current_banner
                form.ids.banner_label.text = f"📷 {ev.get('banner_path','')}"

        return form

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"

    def go_to_qr_scanner(self):
        self.manager.transition.direction = "left"
        self.manager.current = "qr_scanner"
